import cv2
import numpy as np
import os
import time
from src.hand_detector import HandDetector
from src.utils import GESTURES, save_labels, load_labels


RAW_LABELS_PATH = 'data/raw/labels.json'


class DatasetCollector:
    def __init__(self, num_samples_per_gesture=300):
        self.detector    = None
        self.num_samples = num_samples_per_gesture
        self.gestures    = GESTURES[1:]   # exclude 'none'
        self.data        = []

    def _open_camera(self):
        backend_candidates = [
            getattr(cv2, 'CAP_DSHOW', None),
            None,
            getattr(cv2, 'CAP_MSMF', None),
        ]

        camera_indices = [0, 1, 2]

        for camera_index in camera_indices:
            for backend in backend_candidates:
                cap = cv2.VideoCapture(camera_index) if backend is None else cv2.VideoCapture(camera_index, backend)
                if not cap or not cap.isOpened():
                    if cap:
                        cap.release()
                    continue

                try:
                    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                except Exception:
                    pass

                # Accept the camera only if it actually returns a real frame.
                ok = False
                for _ in range(15):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        ok = True
                        break
                    time.sleep(0.03)

                if ok:
                    return cap, camera_index

                cap.release()

        return None, None

    def _warm_up_camera(self, cap, frames=20, delay=0.03):
        if cap is None:
            return
        for _ in range(frames):
            cap.read()
            time.sleep(delay)

    def _close_detector(self):
        detector_obj = getattr(self, 'detector', None)
        if detector_obj is None:
            return
        try:
            detector_obj.detector.close()
        except Exception:
            pass
        try:
            detector_obj.detector = None
        except Exception:
            pass
        self.detector = None

    def collect(self, custom_gestures=None):
        """
        Collect data for gestures.
        custom_gestures: list of gesture names to collect (subset of GESTURES)
                        If None, collects all GESTURES.
        """
        self.data = []
        gestures_to_collect = custom_gestures if custom_gestures else self.gestures

        # Maintain a stable dataset label map across multiple collection runs.
        dataset_labels = load_labels(file_path=RAW_LABELS_PATH, fallback=[])
        for g in gestures_to_collect:
            if g not in dataset_labels:
                dataset_labels.append(g)
        gesture_to_idx = {name: i for i, name in enumerate(dataset_labels)}

        cap, cam_idx = self._open_camera()
        if cap is None:
            print('Could not open camera (tried indices 0, 1, 2).')
            print('Close other apps using camera (Zoom/Teams/Camera) and try again.')
            return np.array([])
        self._warm_up_camera(cap)
        self.detector = HandDetector()

        print(f'Using camera index: {cam_idx}')
        gesture_idx = 0
        count       = 0
        recording   = False
        read_failures = 0
        max_failures_before_reopen = 8
        reconnect_attempts = 0
        max_reconnect_attempts = 5

        print('\n=== SignSpeak Data Collector ===')
        print(f'Gestures to collect: {gestures_to_collect}')
        print('SPACE = start/stop recording  |  ESC = skip to next  |  Q = quit\n')

        try:
            while gesture_idx < len(gestures_to_collect):
                ret, frame = cap.read()
                if not ret:
                    read_failures += 1
                    if read_failures >= max_failures_before_reopen:
                        reconnect_attempts += 1
                        print(f'Camera frame read failed. Reconnecting camera ({reconnect_attempts}/{max_reconnect_attempts})...')
                        cap.release()
                        time.sleep(0.2)
                        cap, cam_idx = self._open_camera()
                        read_failures = 0
                        if cap is None or reconnect_attempts >= max_reconnect_attempts:
                            print('Camera reconnect failed. Exiting collector.')
                            break
                        self._warm_up_camera(cap)
                        print(f'Reconnected camera index: {cam_idx}')
                    time.sleep(0.03)
                    continue

                read_failures = 0
                reconnect_attempts = 0

                frame = cv2.flip(frame, 1)
                h, w  = frame.shape[:2]

                landmarks, frame, num_hands = self.detector.find_landmarks(frame, draw=True)

                gesture_name = gestures_to_collect[gesture_idx]

                # Overlay
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, 0), (w, 100), (10, 12, 25), -1)
                cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)

                status_color = (0, 255, 150) if recording else (180, 180, 255)
                status_text  = 'RECORDING' if recording else 'Press SPACE to record'
                cv2.putText(frame, f'Gesture: {gesture_name.upper()}  [{count}/{self.num_samples}]',
                           (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 220, 255), 2)
                cv2.putText(frame, status_text,
                           (15, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

                # Hand count
                hc = (0, 255, 150) if num_hands >= 1 else (100, 100, 130)
                cv2.putText(frame, f'{num_hands} hand detected',
                           (w - 180, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, hc, 1)

                # Progress bar
                if count > 0:
                    prog = int((count / self.num_samples) * (w - 40))
                    cv2.rectangle(frame, (20, h - 20), (w - 20, h - 5), (20, 20, 40), -1)
                    cv2.rectangle(frame, (20, h - 20), (20 + prog, h - 5), (0, 255, 150), -1)

                if recording and np.any(landmarks != 0):
                    class_id = gesture_to_idx[gesture_name]
                    self.data.append(np.append(landmarks, class_id))
                    count += 1
                    if count >= self.num_samples:
                        print(f'  ✓ Done: "{gesture_name}" ({count} samples)')
                        gesture_idx += 1
                        count       = 0
                        recording   = False

                cv2.imshow('SignSpeak - Data Collector', frame)
                key = cv2.waitKey(1) & 0xFF

                if key == ord('q'):
                    break
                elif key == 32:   # SPACE
                    recording = not recording
                    if recording:
                        print(f'  → Recording: "{gesture_name}"')
                elif key == 27:   # ESC — skip
                    if count > 0:
                        print(f'  Skipped "{gesture_name}" with {count} samples.')
                    gesture_idx += 1
                    count     = 0
                    recording = False

        except KeyboardInterrupt:
            print('Interrupted.')
        finally:
            cap.release()
            cv2.destroyAllWindows()
            # Explicit close avoids mediapipe __del__ shutdown traceback.
            self._close_detector()

        if not self.data:
            print('No data collected.')
            return np.array([])

        os.makedirs('data/raw', exist_ok=True)
        filepath = 'data/raw/dataset.csv'
        data_np = np.array(self.data)

        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            with open(filepath, 'ab') as fh:
                np.savetxt(fh, data_np, delimiter=',')
            print(f'\n✓ Data appended to {filepath}')
        else:
            np.savetxt(filepath, data_np, delimiter=',')
            print(f'\n✓ Data saved to {filepath}')

        # Save dataset label map; trainer will export final model labels.
        save_labels(dataset_labels, file_path=RAW_LABELS_PATH)
        return np.array(self.data)

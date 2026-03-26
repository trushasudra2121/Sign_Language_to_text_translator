import cv2
import numpy as np
import os
from datetime import datetime
from src.hand_detector import HandDetector
from src.utils import GESTURES, save_labels


class DatasetCollector:
    def __init__(self, num_samples_per_gesture=300):
        self.detector    = HandDetector()
        self.num_samples = num_samples_per_gesture
        self.gestures    = GESTURES[1:]   # exclude 'none'
        self.data        = []

    def collect(self, custom_gestures=None):
        """
        Collect data for gestures.
        custom_gestures: list of gesture names to collect (subset of GESTURES)
                        If None, collects all GESTURES.
        """
        gestures_to_collect = custom_gestures if custom_gestures else self.gestures
        cap         = cv2.VideoCapture(0)
        gesture_idx = 0
        count       = 0
        recording   = False

        print('\n=== SignSpeak Data Collector ===')
        print(f'Gestures to collect: {gestures_to_collect}')
        print('SPACE = start/stop recording  |  ESC = skip to next  |  Q = quit\n')

        try:
            while gesture_idx < len(gestures_to_collect):
                ret, frame = cap.read()
                if not ret:
                    break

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
                    self.data.append(np.append(landmarks, gesture_idx))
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

        if not self.data:
            print('No data collected.')
            return np.array([])

        os.makedirs('data/raw', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath  = f'data/raw/{timestamp}.csv'
        np.savetxt(filepath, self.data, delimiter=',')
        print(f'\n✓ Data saved to {filepath}')

        # Save label list used
        save_labels(gestures_to_collect)
        return np.array(self.data)

import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode


def _safe_hand_landmarker_del(self):
    try:
        self.close()
    except Exception:
        pass


HandLandmarker.__del__ = _safe_hand_landmarker_del


class HandDetector:
    def __init__(self, static_image_mode=False, max_num_hands=2,
                 min_detection_confidence=0.7, min_tracking_confidence=0.5):

        base_options = mp_python.BaseOptions(model_asset_path='hand_landmarker.task')

        # Always use IMAGE mode to avoid timestamp issues on Windows
        options = HandLandmarkerOptions(
            base_options=base_options,
            running_mode=RunningMode.IMAGE,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self.detector = HandLandmarker.create_from_options(options)
        self._hand_connections = [
            (0,1),(1,2),(2,3),(3,4),
            (0,5),(5,6),(6,7),(7,8),
            (0,9),(9,10),(10,11),(11,12),
            (0,13),(13,14),(14,15),(15,16),
            (0,17),(17,18),(18,19),(19,20),
            (5,9),(9,13),(13,17)
        ]

    def close(self):
        detector = getattr(self, 'detector', None)
        if detector is None:
            return
        try:
            detector.close()
        except RuntimeError:
            pass
        except Exception:
            pass
        self.detector = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass

    def find_landmarks(self, image, draw=True):
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

        result = self.detector.detect(mp_image)

        landmarks = []
        h, w, _ = image.shape

        num_hands = 0
        if result.hand_landmarks:
            num_hands = len(result.hand_landmarks)
            for hand_index, hand in enumerate(result.hand_landmarks):
                # Extract landmarks first (faster)
                if not landmarks:
                    for lm in hand:
                        landmarks.extend([lm.x, lm.y, lm.z])
                
                # Only draw if needed
                if draw:
                    color = (0, 255, 150) if hand_index == 0 else (255, 180, 60)
                    line_color = (0, 200, 200) if hand_index == 0 else (255, 120, 0)

                    for lm in hand:
                        cx, cy = int(lm.x * w), int(lm.y * h)
                        cv2.circle(image, (cx, cy), 5, color, -1)

                    for connection in self._hand_connections:
                        x0 = int(hand[connection[0]].x * w)
                        y0 = int(hand[connection[0]].y * h)
                        x1 = int(hand[connection[1]].x * w)
                        y1 = int(hand[connection[1]].y * h)
                        cv2.line(image, (x0, y0), (x1, y1), line_color, 2)

        if len(landmarks) >= 63:
            landmarks = landmarks[:63]
        else:
            landmarks += [0.0] * (63 - len(landmarks))

        return np.array(landmarks), image, num_hands

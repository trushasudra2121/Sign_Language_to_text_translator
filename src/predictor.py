import joblib
import numpy as np
from collections import deque
from src.utils import load_labels, smooth_predictions, argmax_safe, GESTURES


class GesturePredictor:
    def __init__(self):
        self.model   = joblib.load('models/gesture_model.pkl')
        self.scaler  = joblib.load('models/scaler.pkl')
        self.labels  = load_labels(fallback=GESTURES[1:])
        self.history = deque(maxlen=5)  # reduced from 10 for faster response

    def predict(self, landmarks):
        landmarks_scaled = self.scaler.transform(landmarks.reshape(1, -1))
        probs            = self.model.predict_proba(landmarks_scaled)[0]

        smoothed_probs = smooth_predictions(self.history, probs)
        smoothed_idx   = argmax_safe(smoothed_probs)
        smoothed_conf  = float(np.max(smoothed_probs))

        class_ids = getattr(self.model, 'classes_', None)
        class_id = int(class_ids[smoothed_idx]) if class_ids is not None else int(smoothed_idx)

        if smoothed_conf > 0.65 and 0 <= class_id < len(self.labels):  # reduced from 0.7 for faster detection
            gesture = self.labels[class_id]
        elif smoothed_conf > 0.65:
            gesture = f'class_{class_id}'
        else:
            gesture = 'none'
        return gesture, smoothed_conf

import joblib
import numpy as np
from collections import deque
from src.utils import load_labels, smooth_predictions, argmax_safe, GESTURES


class GesturePredictor:
    def __init__(self):
        self.model   = joblib.load('models/gesture_model.pkl')
        self.scaler  = joblib.load('models/scaler.pkl')
        self.labels  = load_labels(fallback=GESTURES[1:])
        self.history = deque(maxlen=10)

    def predict(self, landmarks):
        landmarks_scaled = self.scaler.transform(landmarks.reshape(1, -1))
        probs            = self.model.predict_proba(landmarks_scaled)[0]

        smoothed_probs = smooth_predictions(self.history, probs)
        smoothed_idx   = argmax_safe(smoothed_probs)
        smoothed_conf  = float(np.max(smoothed_probs))

        gesture = self.labels[smoothed_idx] if smoothed_conf > 0.7 else 'none'
        return gesture, smoothed_conf

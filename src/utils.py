import numpy as np
import os
import json
from datetime import datetime

GESTURES = [
    'none',

    # Basic
    'hello', 'bye', 'yes', 'no', 'please', 'stop', 'done',

    # Core actions
    'help', 'eat', 'drink',

    # Objects
    'water', 'food', 'medicine', 'book', 'phone',

    # Sentence words
    'i', 'need', 'want', 'am',

    # Emotions / states
    'hungry', 'thirsty', 'sick',

    # Greetings
    'good', 'morning', 'afternoon', 'night',

    # Questions
    'how', 'are',

    # Actions
    'go', 'home', 'call', 'doctor',

    # Polite / variants
    'thank_you', 'thank'
]
LABELS_PATH = 'models/labels.json'

def save_labels(labels, file_path=LABELS_PATH):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as fh:
        json.dump(labels, fh)


def load_labels(file_path=LABELS_PATH, fallback=None):
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as fh:
            labels = json.load(fh)
        if labels:
            return labels
    return fallback if fallback is not None else GESTURES[1:]


def smooth_predictions(pred_history, new_pred, alpha=0.85):
    """Exponential moving average for stable predictions (optimized alpha=0.85 for faster response)."""
    if not pred_history:
        pred_history.append(new_pred)
        return new_pred
    smoothed = alpha * new_pred + (1 - alpha) * pred_history[-1]
    pred_history.append(smoothed)
    return pred_history[-1]


def argmax_safe(probs):
    return np.argmax(probs)


def log_history(gesture, sentence):
    os.makedirs('history', exist_ok=True)
    with open('history/log.txt', 'a', encoding='utf-8') as f:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        f.write(f'{timestamp} - Gesture: {gesture}, Sentence: {sentence}\n')


def build_sentence(current_word, last_words, max_words=10):
    """Add word if different from last word."""
    if current_word != 'none' and (not last_words or current_word != last_words[-1]):
        last_words.append(current_word)
    sentence = ' '.join(list(last_words)[-max_words:])
    return sentence, last_words

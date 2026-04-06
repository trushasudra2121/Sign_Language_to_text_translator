"""
SignSpeak — Flask Web App
Uses your working HandDetector + GesturePredictor
Run: python app.py  →  http://localhost:5000
"""

from flask import Flask, render_template, Response, jsonify, request
import cv2
import numpy as np
import threading
import time
import requests
import os
from collections import deque
from src.sentence_builder import build_sentence

from src.hand_detector import HandDetector
from src.predictor     import GesturePredictor
from src.utils         import load_labels, log_history

import atexit

app = Flask(__name__)

# ── Load detector + predictor ─────────────────────────────────────────────
try:
    detector  = HandDetector(max_num_hands=2, min_detection_confidence=0.6)
    predictor = GesturePredictor()
    labels    = load_labels()
    model_loaded = True
    print(f'✓ Model loaded — gestures: {labels}')
except Exception as e:
    detector     = None
    predictor    = None
    labels       = []
    model_loaded = False
    print(f'⚠ Model load error: {e}')


def shutdown_detector():
    global detector
    try:
        if detector is not None:
            detector.close()
    except Exception:
        pass
    detector = None


atexit.register(shutdown_detector)

# ── State ─────────────────────────────────────────────────────────────────
state = {
    'gesture':       '',      # current detected gesture
    'confidence':    0.0,
    'sentence':      '',      # committed sentence (accumulated text)
    'current_word':  '',      # word being shown right now (preview)
    'hand_detected': False,
    'num_hands':     0,
    'corrected':     '',
    'correcting':    False,
    'word_history':  [],      # list of committed words
    # internal
    '_gesture_buffer': deque(maxlen=15),  # stability buffer for current gesture
    '_last_committed': '',      # last word that was committed
    '_last_commit_time': 0,     # timestamp of last commit
}
state_lock = threading.Lock()

# ── Tuning parameters ─────────────────────────────────────────────────────
COMMIT_COOLDOWN  = 0.8   # seconds between committing (prevents rapid repeats of same sign)
BUFFER_REQUIRED  = 4     # frames gesture must be stable (~130ms at 30fps)
CONFIDENCE_THRESHOLD = 0.65  # minimum confidence to consider a gesture


def reset_state():
    with state_lock:
        state['gesture'] = ''
        state['confidence'] = 0.0
        state['sentence'] = ''
        state['current_word'] = ''
        state['hand_detected'] = False
        state['num_hands'] = 0
        state['corrected'] = ''
        state['correcting'] = False
        state['word_history'] = []
        state['_gesture_buffer'].clear()
        state['_last_committed'] = ''
        state['_last_commit_time'] = 0

# ── Grammar correction ─────────────────────────────────────────────────────
def correct_grammar_async(text):
    def _call():
        with state_lock:
            state['correcting'] = True
        try:
            payload = {
                'model': 'claude-sonnet-4-20250514',
                'max_tokens': 300,
                'system': (
                    'You correct sign-language-to-text output into natural English. '
                    'Return ONLY the corrected sentence. No quotes or explanation. '
                    'Capitalise first word and add punctuation.'
                ),
                'messages': [{'role': 'user', 'content': f'Correct: {text}'}]
            }
            resp = requests.post(
                'https://api.anthropic.com/v1/messages',
                headers={'Content-Type': 'application/json'},
                json=payload, timeout=8
            )
            if resp.ok:
                with state_lock:
                    state['corrected'] = resp.json()['content'][0]['text'].strip()
        except Exception as e:
            print(f'Grammar API error: {e}')
        finally:
            with state_lock:
                state['correcting'] = False
    threading.Thread(target=_call, daemon=True).start()

# ── Video stream ───────────────────────────────────────────────────────────
def generate_frames():
    def _open_camera():
        # Prefer old/default behavior first, then Windows-specific fallbacks.
        candidates = [
            ('default', None),
            ('dshow', getattr(cv2, 'CAP_DSHOW', None)),
            ('msmf', getattr(cv2, 'CAP_MSMF', None)),
        ]

        for _, backend in candidates:
            cap_obj = cv2.VideoCapture(0) if backend is None else cv2.VideoCapture(0, backend)
            if cap_obj and cap_obj.isOpened():
                cap_obj.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap_obj.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                return cap_obj
            if cap_obj:
                cap_obj.release()
        return None

    cap = _open_camera()
    last_ok_time = time.time()

    while True:
        if cap is None:
            cap = _open_camera()
            if cap is None:
                # Keep stream alive with a status frame while reconnecting.
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(frame, 'Camera reconnecting...', (165, 230),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 220, 255), 2)
                ret2, buf2 = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                if ret2:
                    yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buf2.tobytes() + b'\r\n')
                time.sleep(0.15)
                continue

        ret, frame = cap.read()
        if not ret:
            # Handle temporary camera glitches by reconnecting instead of ending stream.
            if cap:
                cap.release()
            cap = None
            continue

        last_ok_time = time.time()

        frame = cv2.flip(frame, 1)
        h, w  = frame.shape[:2]

        gesture    = 'none'
        confidence = 0.0
        num_hands  = 0

        if model_loaded:
            landmarks, frame, num_hands = detector.find_landmarks(frame, draw=True)

            if np.any(landmarks != 0):
                gesture, confidence = predictor.predict(landmarks)

        # ── Stability buffer + commit logic ───────────────────────────────
        with state_lock:
            state['hand_detected'] = num_hands > 0
            state['num_hands']     = num_hands
            state['gesture']       = gesture if gesture != 'none' else ''
            state['confidence']    = round(confidence * 100, 1)
            state['current_word']  = gesture if gesture != 'none' else ''

            buf = state['_gesture_buffer']
            now = time.time()

            if gesture != 'none':
                buf.append(gesture)
            else:
                buf.clear()

            # Commit when gesture is stable and meets confidence threshold
            if (len(buf) == BUFFER_REQUIRED
                    and len(set(buf)) == 1
                    and gesture != 'none'
                    and confidence >= CONFIDENCE_THRESHOLD):
                stable = gesture
                # Check cooldown: allow same or different gesture after cooldown period
                time_since_last = now - state['_last_commit_time']
                
                # Allow commit if:
                # 1. Different gesture (no cooldown)
                # 2. Same gesture but cooldown has passed
                if stable != state['_last_committed'] or time_since_last > COMMIT_COOLDOWN:
                    # ✓ Append word to sentence
                    if state['sentence']:
                        state['sentence'] += stable + ' '
                    else:
                        state['sentence'] = stable + ' '
                    
                    # Add to history
                    state['word_history'].append(stable)

                    # Limit history to recent words only
                    if len(state['word_history']) > 50:
                        state['word_history'].pop(0)

                    # Build sentence from history
                    final_sentence = build_sentence(state['word_history'])
                    state['sentence'] = final_sentence + (' ' if final_sentence else '')

                    # Update tracking variables
                    state['_last_committed'] = stable
                    state['_last_commit_time'] = now
                    buf.clear()

                    log_history(stable, state['sentence'])

        # ── Camera overlays ───────────────────────────────────────────────
        # Top header
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 70), (8, 10, 20), -1)
        cv2.addWeighted(overlay, 0.82, frame, 0.18, 0, frame)

        # Hand count
        hc = (0, 255, 150) if num_hands > 0 else (80, 80, 100)
        cv2.putText(frame, f'{num_hands} hand detected',
                   (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, hc, 1)

        # Gesture badge
        if gesture != 'none' and confidence > 0.6:
            color = (80, 200, 255)
            bw    = max(100, len(gesture) * 18 + 30)
            cv2.rectangle(frame, (w - bw - 10, 8), (w - 8, 70), (10, 10, 22), -1)
            cv2.rectangle(frame, (w - bw - 10, 8), (w - 8, 70), color, 2)
            fs = 1.1 if len(gesture) <= 4 else (0.8 if len(gesture) <= 8 else 0.65)
            cv2.putText(frame, gesture.upper(), (w - bw + 6, 52),
                       cv2.FONT_HERSHEY_SIMPLEX, fs, color, 2)

            # Stability progress bar (shows how close to committing)
            with state_lock:
                buf_len = len(state['_gesture_buffer'])
            prog = int((w - 40) * (buf_len / BUFFER_REQUIRED))
            cv2.rectangle(frame, (20, h - 10), (w - 20, h - 3), (20, 20, 35), -1)
            cv2.rectangle(frame, (20, h - 10), (20 + prog, h - 3),
                         (0, 255, 150) if buf_len >= BUFFER_REQUIRED else (0, 180, 255), -1)

        # Confidence bar
        if gesture != 'none':
            cbar = int((w - 40) * confidence)
            cv2.rectangle(frame, (20, h - 20), (w - 20, h - 12), (20, 20, 35), -1)
            cv2.rectangle(frame, (20, h - 20), (20 + cbar, h - 12),
                         (100, 255, 180) if confidence > 0.8 else (255, 200, 60), -1)
            cv2.putText(frame, f'{confidence*100:.0f}%',
                       (w - 55, h - 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

        ret2, buf2 = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret2:
            continue
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buf2.tobytes() + b'\r\n')

        # Safety: if webcam stalls for too long, force reopen.
        if time.time() - last_ok_time > 2.5:
            if cap:
                cap.release()
            cap = None

    if cap:
        cap.release()

# ── Routes ─────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    reset_state()
    return render_template('index.html',
                           model_loaded=model_loaded,
                           gestures=labels)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/state')
def get_state():
    with state_lock:
        return jsonify({
            'gesture':      state['gesture'],
            'confidence':   state['confidence'],
            'sentence':     state['sentence'],
            'current_word': state['current_word'],
            'hand_detected':state['hand_detected'],
            'num_hands':    state['num_hands'],
            'word_history': state['word_history'][-10:],
            'corrected':    state['corrected'],
            'correcting':   state['correcting'],
        })

@app.route('/clear', methods=['POST'])
def clear():
    with state_lock:
        state['gesture']       = ''
        state['confidence']    = 0.0
        state['sentence']      = ''
        state['current_word']  = ''
        state['hand_detected'] = False
        state['num_hands']     = 0
        state['corrected']     = ''
        state['correcting']    = False
        state['word_history']  = []
        state['_gesture_buffer'].clear()
        state['_last_committed'] = ''
        state['_last_commit_time'] = 0
    return jsonify({'ok': True})

@app.route('/backspace', methods=['POST'])
def backspace():
    with state_lock:
        s = state['sentence'].rstrip()
        if ' ' in s:
            state['sentence'] = s.rsplit(' ', 1)[0] + ' '
        else:
            state['sentence'] = ''
        if state['word_history']:
            state['word_history'].pop()
    return jsonify({'ok': True})

@app.route('/set_sentence', methods=['POST'])
def set_sentence():
    data = request.get_json()
    with state_lock:
        state['sentence'] = data.get('text', '')
    return jsonify({'ok': True})

@app.route('/fix_grammar', methods=['POST'])
def fix_grammar():
    with state_lock:
        text    = state['sentence'].strip()
        already = state['correcting']
    if text and not already:
        correct_grammar_async(text)
        return jsonify({'ok': True, 'triggered': True})
    return jsonify({'ok': True, 'triggered': False})

@app.route('/apply_correction', methods=['POST'])
def apply_correction():
    with state_lock:
        c = state['corrected']
        if c:
            state['sentence']  = c.rstrip() + ' '
            state['corrected'] = ''
    return jsonify({'ok': True})

@app.route('/speak', methods=['POST'])
def speak():
    data = request.get_json()
    text = data.get('text', '').strip()
    if text:
        try:
            from src.tts import TextToSpeech
            tts = TextToSpeech()
            tts.speak(text)
        except Exception:
            pass
    return jsonify({'ok': True})

if __name__ == '__main__':
    reset_state()
    print('\n=== SignSpeak — Sign Language Translator ===')
    print('Open: http://localhost:5000\n')
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)

# SignSpeak — Sign Language to Text Translator

Real-time sign language translator using MediaPipe Tasks API, SVM model, Flask web interface, and AI grammar correction.

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Download MediaPipe model:

```bash
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

3. Run:

```bash
python app.py
```

Open **http://localhost:5000**

## Project Structure

- `app.py` — Main Flask web app
- `src/` — Hand detector, predictor, model trainer, TTS
- `models/` — Pre-trained gesture model & labels
- `templates/` — Web UI (HTML/CSS/JS)
- `data/raw/` — Collected gesture data

## Available Gestures

The model recognizes 11 gestures: hello, yes, no, thank_you, please, stop, help, eat, drink, i, you

## Adding Custom Gestures

```bash
python collect_data.py   # Collect data (SPACE to record, Q to save)
python train_model.py    # Retrain model
python app.py            # Run
```

## Web App Features

- Live camera feed with hand skeleton overlay
- Gesture detection with ~1.5s hold to add word
- Grammar correction via AI
- Text-to-speech output
- Keyboard shortcuts: Backspace (remove word), Delete (clear), G (fix grammar)

## How It Works

1. MediaPipe detects 21 hand landmarks
2. Features normalized with StandardScaler
3. SVM + Random Forest ensemble predicts gesture
4. Exponential smoothing stabilizes predictions over 10 frames
5. 12-frame stability buffer & 1.8s cooldown prevent false positives

## Troubleshooting

- **hand_landmarker.task not found** → Download the model file
- **No gesture detected** → Lower `BUFFER_REQUIRED` to 8 in app.py
- **Wrong gestures** → Recollect data with better lighting
- **Camera error** → Check camera permissions

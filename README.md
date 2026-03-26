# Sign_Language_to_text_translator
# SignSpeak — Sign Language to Text Translator

Real-time sign language translator using your working MediaPipe Tasks API,
SVM model, Flask web interface, and AI grammar correction.

---

## 📁 Project Structure

```
signspeakv2/
├── app.py                  ← Main Flask web app
├── collect_data.py         ← Collect new gesture data
├── train_model.py          ← Train/retrain the model
├── delete_sign.py          ← Delete specific gesture data
├── requirements.txt
├── hand_landmarker.task    ← MediaPipe model file (download below)
├── src/
│   ├── hand_detector.py    ← Your working hand detector
│   ├── predictor.py        ← Gesture predictor with smoothing
│   ├── model_trainer.py    ← SVM + RF ensemble trainer
│   ├── dataset_collector.py← Data collection logic
│   ├── tts.py              ← Text to speech
│   └── utils.py            ← Helpers, labels, smoothing
├── models/
│   ├── gesture_model.pkl   ← Trained model (already included!)
│   ├── scaler.pkl          ← Feature scaler (already included!)
│   └── labels.json         ← Gesture labels (already included!)
├── data/raw/               ← Collected CSV files go here
├── templates/index.html    ← Web UI
├── static/css/style.css
└── static/js/app.js
```

---

## 🚀 Setup

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Download MediaPipe hand model
```bash
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

Or download manually from:
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

### Step 3 — Run the web app
```bash
python app.py
```

Open: **http://localhost:5000**

---

## 🎯 Available Gestures (already trained!)

The included model already recognizes these 11 gestures:

| Gesture | Meaning |
|---------|---------|
| hello | Hello / Hi |
| yes | Yes |
| no | No |
| thank_you | Thank you |
| please | Please |
| stop | Stop |
| help | Help me |
| eat | Eat / Food |
| drink | Drink / Water |
| i | I / Me |
| you | You |

---

## ➕ Adding New Gestures

### Step 1 — Collect data
```bash
python collect_data.py
```
- Type gesture names when prompted (e.g. `good,bad,sorry`)
- Press **SPACE** to start/stop recording
- Press **ESC** to skip to next gesture
- Press **Q** to quit and save

### Step 2 — Retrain
```bash
python train_model.py
```

### Step 3 — Run app
```bash
python app.py
```

---

## 🌐 How the Web App Works

| Feature | Description |
|---------|-------------|
| Left panel | Live camera with hand skeleton overlay |
| Right panel | Sentence built from detected gestures |
| Hold gesture | ~1.5s hold → word added to sentence |
| Fix Grammar | Claude AI corrects the sentence |
| Apply | Replace raw text with corrected version |
| 🔊 Speak | Browser text-to-speech reads sentence aloud |
| Copy | Copies sentence to clipboard |
| Backspace | Removes last word |
| Clear All | Resets everything |

### Keyboard Shortcuts
| Key | Action |
|-----|--------|
| `Backspace` | Remove last word |
| `Delete` | Clear everything |
| `G` | Fix grammar |

---

## 🧠 How Detection Works

1. **MediaPipe Tasks API** detects 21 hand landmarks per frame
2. Landmarks (63 features) fed to **StandardScaler** for normalization
3. **SVM + Random Forest ensemble** predicts gesture with probability
4. **Exponential smoothing** over last 10 frames for stable predictions
5. **Stability buffer** of 12 frames — gesture must be consistent before committing
6. **1.8s cooldown** prevents same word being added repeatedly

---

## 🔧 Tuning Detection

In `app.py`:
```python
COMMIT_COOLDOWN = 1.8   # seconds between word commits (lower = faster)
BUFFER_REQUIRED = 12    # frames needed for stable detection (lower = more sensitive)
```

In `src/predictor.py`:
```python
smoothed_conf > 0.6     # confidence threshold (lower = more detections)
```

---

## ⚠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `hand_landmarker.task not found` | Download the file (Step 2 above) |
| Hand detected but no gesture | Lower `BUFFER_REQUIRED` to 8 |
| Wrong gestures detected | Recollect data with better lighting |
| Camera not opening | Check camera permissions |
| `mediapipe` error | Use `pip install mediapipe==0.10.9` |

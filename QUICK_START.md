# Quick Start Guide - Continuous Sign Detection

## 🚀 What's New?

Your Sign Language Translator now **detects and appends multiple signs continuously** into a growing sentence!

## 📖 How to Use (Simple)

1. **Show a sign to the camera**
   - Hold it steady for about 1 second
   - Keep your hand clear and visible

2. **Word is automatically added**
   - No button clicking needed
   - Text appears in the display area

3. **Keep showing more signs**
   - Next sign automatically appends
   - Sentence grows naturally

4. **Edit or clear as needed**
   - Backspace: Remove last word
   - Clear: Start over
   - Copy: Copy to clipboard
   - Speak: Hear it aloud

## ✨ Example

**Signs you show**: `HELLO` → `HOW` → `ARE` → `YOU`

**Output appears as**: `hello how are you`

## ⚙️ System Features

| Feature                | Details                                              |
| ---------------------- | ---------------------------------------------------- |
| **Auto-Append**        | Each new sign adds to existing text (no replacement) |
| **Back-to-back Signs** | Show signs in sequence to build sentences            |
| **Cooldown**           | 0.8 second pause needed before repeating same sign   |
| **Confidence Check**   | Only recognizes signs at 65%+ confidence             |
| **Stability Check**    | Gesture must be stable for ~130ms before committing  |
| **Real-time**          | Updates every 150ms for smooth experience            |

## 🎯 Pro Tips

✅ **Best Results**:

- Position hand clearly in frame
- Hold gesture steady and distinct
- Wait ~0.3s between different signs (natural pause)
- Use good lighting
- Keep hand at consistent distance

❌ **Avoid**:

- Quick jerky movements
- Partially visible hands
- Low lighting conditions
- Holding same gesture too long (triggers cooldown)
- Empty background (helps detection)

## 🛠️ If Something Goes Wrong

| Problem            | Solution                                 |
| ------------------ | ---------------------------------------- |
| Sign not detecting | Increase hand visibility, check lighting |
| Same word repeated | Wait longer between repeats              |
| Too sensitive      | Adjust confidence threshold              |
| Too slow           | Speed up buffer requirement              |
| Crashes            | Check camera permissions                 |

## 📊 What You'll See

- **Text Display**: Shows accumulated sentence
- **Current Word**: Blue highlight of word being added
- **Word History**: Chips showing all words added
- **Stats**: Word count, character count, sign count
- **Gesture Badge**: Shows detected gesture on camera
- **Head-up Display**: Real-time detection info

## 💡 Examples

### Simple Greeting

Show signs: `HELLO` → `HELP`  
Output: `hello help`

### Complete Sentence

Show signs: `I` → `WANT` → `WATER` → `PLEASE`  
Output: `i want water please`

### With Repetition

Show sign: `YES` (hold for 1 sec) → Release  
Output: `yes` (only once, not repeated)  
Wait 0.8 sec → Show `YES` again  
Output: `yes yes`

## 🎮 Controls

| Control             | Action                 |
| ------------------- | ---------------------- |
| Show sign           | Detect and append      |
| Backspace key       | Remove last word       |
| Delete key          | Clear all              |
| Click Backspace btn | Remove last word       |
| Click Clear btn     | Reset everything       |
| Click Copy btn      | Copy to clipboard      |
| Click Speak btn     | Read aloud             |
| Click Theme btn     | Toggle dark/light mode |

## 📱 Browser Support

- Chrome/Chromium: ✅ Full support
- Firefox: ✅ Good support
- Safari: ✅ Supported
- Mobile: ⚠️ Limited (camera access needed)

## 🔧 Advanced Tuning

Edit `app.py` to change these values:

```python
COMMIT_COOLDOWN = 0.8      # Seconds between same sign
BUFFER_REQUIRED = 4        # Frames for stability
CONFIDENCE_THRESHOLD = 0.65 # Min confidence 0-1
```

Lower values = faster but less stable
Higher values = slower but more accurate

---

**Ready to build sentences with your signs? Start the app and begin signing!** 🎬

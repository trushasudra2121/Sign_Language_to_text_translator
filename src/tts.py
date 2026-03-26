import threading


class TextToSpeech:
    def __init__(self):
        self._lock   = threading.Lock()
        self._thread = None
        self._engine = None
        self._init_engine()

    def _init_engine(self):
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine.setProperty('rate', 150)
            self._engine.setProperty('volume', 0.9)
        except Exception as e:
            print(f'TTS not available: {e}')

    def speak(self, text):
        if self._engine and text and text.strip():
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(
                    target=self._worker, args=(text,), daemon=True
                )
                self._thread.start()

    def _worker(self, text):
        with self._lock:
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception:
                pass

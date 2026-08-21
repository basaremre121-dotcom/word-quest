# audio_engine.py
import threading
import pyttsx3
import speech_recognition as sr
import winsound


class AudioEngine:
    _lock = threading.Lock()

    @staticmethod
    def _speak_worker(text):
        """Arayüzü kilitlemeyen arka plan seslendirme işçisi."""
        with AudioEngine._lock:
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 150)
                engine.say(text)
                engine.runAndWait()
                engine.stop()
            except Exception:
                pass

    @classmethod
    def speak(cls, text):
        """Kelimeyi UI'ı dondurmadan arka planda okur."""
        if not text:
            return
        t = threading.Thread(target=cls._speak_worker, args=(text,), daemon=True)
        t.start()

    @staticmethod
    def play_sound(sound_type):
        """Windows yerleşik ses frekanslarıyla sıfır gecikmeli retro ses efektleri."""
        def _play():
            try:
                if sound_type == "correct":
                    winsound.Beep(880, 80)
                    winsound.Beep(1200, 100)
                elif sound_type == "combo":
                    winsound.Beep(1000, 60)
                    winsound.Beep(1400, 80)
                    winsound.Beep(1800, 120)
                elif sound_type == "wrong":
                    winsound.Beep(300, 180)
                elif sound_type == "win":
                    winsound.Beep(523, 80)
                    winsound.Beep(659, 80)
                    winsound.Beep(784, 120)
                    winsound.Beep(1046, 200)
                elif sound_type == "slash":
                    winsound.Beep(1500, 40)
                    winsound.Beep(700, 60)
                elif sound_type == "monster_dead":
                    winsound.Beep(600, 100)
                    winsound.Beep(400, 120)
                    winsound.Beep(200, 250)
            except Exception:
                pass

        threading.Thread(target=_play, daemon=True).start()

    @staticmethod
    def record_and_recognize(on_success_callback, on_error_callback):
        """Mikrofonu dinleyip metne çeviren asenkron kayıt sistemi."""
        def _listen_task():
            recognizer = sr.Recognizer()
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.6)
                    audio = recognizer.listen(source, timeout=4, phrase_time_limit=4)
                    text = recognizer.recognize_google(audio, language="tr-TR")
                    on_success_callback(text)
            except sr.WaitTimeoutError:
                on_error_callback("⚠️ Ses algılanamadı (Zaman aşımı)")
            except sr.UnknownValueError:
                on_error_callback("⚠️ Ne dediğin anlaşılamadı")
            except Exception as e:
                on_error_callback(f"⚠️ Hata: {str(e)[:25]}")

        threading.Thread(target=_listen_task, daemon=True).start()
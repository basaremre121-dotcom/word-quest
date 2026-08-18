# audio_engine.py
import threading
import winsound
import os

SPEECH_AVAILABLE = False
try:
    import speech_recognition as sr
    import sounddevice as sd
    import scipy.io.wavfile as wav
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False

TTS_AVAILABLE = False
try:
    import pyttsx3
    TTS_AVAILABLE = True
except Exception:
    TTS_AVAILABLE = False


class AudioEngine:
    @staticmethod
    def speak(text):
        if TTS_AVAILABLE:
            def _speak():
                try:
                    engine = pyttsx3.init()
                    engine.setProperty('rate', 150)
                    engine.say(text)
                    engine.runAndWait()
                except Exception:
                    pass
            threading.Thread(target=_speak, daemon=True).start()

    @staticmethod
    def play_sound(sound_type):
        def _beep():
            try:
                if sound_type == "correct":
                    winsound.Beep(1200, 80)
                elif sound_type == "slash":
                    winsound.Beep(1600, 50)
                    winsound.Beep(2000, 80)
                elif sound_type == "combo":
                    winsound.Beep(1400, 60)
                    winsound.Beep(1800, 90)
                elif sound_type == "wrong":
                    winsound.Beep(400, 150)
                elif sound_type == "win":
                    winsound.Beep(1200, 100)
                    winsound.Beep(1600, 100)
                    winsound.Beep(2000, 200)
                elif sound_type == "boss_hit":
                    winsound.Beep(800, 80)
                    winsound.Beep(1400, 120)
                elif sound_type == "monster_dead":
                    winsound.Beep(600, 100)
                    winsound.Beep(900, 120)
                    winsound.Beep(1500, 300)
            except Exception:
                pass
        threading.Thread(target=_beep, daemon=True).start()

    @staticmethod
    def record_and_recognize(on_success, on_error):
        if not SPEECH_AVAILABLE:
            on_error("⚠️ Ses kütüphaneleri eksik!")
            return

        def _worker():
            temp_filename = "temp_voice.wav"
            try:
                samplerate = 16000
                duration = 2.0
                recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype='int16')
                sd.wait()

                wav.write(temp_filename, samplerate, recording)

                r = sr.Recognizer()
                with sr.AudioFile(temp_filename) as source:
                    audio_data = r.record(source)
                    text = r.recognize_google(audio_data, language="tr-TR")

                on_success(text.lower())
            except Exception:
                on_error("❌ Ses anlaşılamadı!")
            finally:
                if os.path.exists(temp_filename):
                    try:
                        os.remove(temp_filename)
                    except Exception:
                        pass

        threading.Thread(target=_worker, daemon=True).start()
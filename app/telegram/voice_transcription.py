from pydub import AudioSegment
import os
import tempfile


def transcribe_voice(file_path: str) -> str:
    import speech_recognition as sr
    try:
        audio = AudioSegment.from_ogg(file_path)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            temp_wav = tmp_file.name
            audio.export(temp_wav, format="wav")

        recognizer = sr.Recognizer()
        with sr.AudioFile(temp_wav) as source:

            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(audio_data, language="ru-RU")

        os.unlink(temp_wav)
        return text

    except sr.UnknownValueError as e:
        return "Не удалось распознать речь (плохое качество или шум)"
    except sr.RequestError as e:
        return f"Ошибка сервиса распознавания: {e}"
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Ошибка: {str(e)[:100]}"
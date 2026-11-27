import io
import speech_recognition as sr
from .base import BaseService, register


@register
class SpeechToText(BaseService):
    name = "stt"

    def run(self, file_bytes, language="en-IN", **_):
        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(file_bytes)) as source:
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio, language=language)
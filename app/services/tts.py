import os
import subprocess
import sys
import uuid
from .base import BaseService, register

AUDIO_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "audio")
)

SCRIPT = (
    "import sys, pyttsx3\n"
    "engine = pyttsx3.init()\n"
    "engine.save_to_file(sys.argv[1], sys.argv[2])\n"
    "engine.runAndWait()\n"
)


@register
class TextToSpeech(BaseService):
    name = "tts"

    def run(self, text, **_):
        os.makedirs(AUDIO_DIR, exist_ok=True)
        filename = f"{uuid.uuid4().hex}.wav"
        path = os.path.join(AUDIO_DIR, filename)
        subprocess.run([sys.executable, "-c", SCRIPT, text[:3000], path],
                       check=True, timeout=120)
        return filename
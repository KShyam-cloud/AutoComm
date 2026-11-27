from deep_translator import GoogleTranslator
from .base import BaseService, register


@register
class Translator(BaseService):
    name = "translate"

    def run(self, text, target="en", **_):
        # Split long text into chunks because of the free API's length limit
        chunks = [text[i:i + 4500] for i in range(0, len(text), 4500)]
        translator = GoogleTranslator(source="auto", target=target)
        return " ".join(translator.translate(chunk) for chunk in chunks)
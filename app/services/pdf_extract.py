import pymupdf
from .base import BaseService, register


@register
class PdfExtract(BaseService):
    name = "pdf_extract"

    def run(self, file_bytes, **_):
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text.strip()
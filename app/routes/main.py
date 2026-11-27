from flask import Blueprint, render_template, request, send_from_directory
from .. import db
from ..models import Job
from ..services.base import SERVICES

bp = Blueprint("main", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    result, text = None, ""
    if request.method == "POST":
        text = request.form.get("text", "").strip()
        if text:
            result = SERVICES["summarize"].run(text)
            db.session.add(Job(service="summarize", input_text=text, output_text=result))
            db.session.commit()
    jobs = Job.query.order_by(Job.created_at.desc()).limit(5).all()
    return render_template("index.html", result=result, text=text, jobs=jobs)


#PHASE - 2 - PDF Extraction Service

@bp.route("/pdf", methods=["GET", "POST"])
def pdf():
    text, summary, error = "", "", None
    if request.method == "POST":
        file = request.files.get("pdf")
        if not file or not file.filename.lower().endswith(".pdf"):
            error = "Please upload a .pdf file."
        else:
            text = SERVICES["pdf_extract"].run(file.read())
            if not text:
                error = "No text found. The PDF may be scanned images."
            else:
                summary = SERVICES["summarize"].run(text)
                db.session.add(Job(service="pdf_extract", input_text=file.filename, output_text=summary))
                db.session.commit()
    return render_template("pdf.html", text=text, summary=summary, error=error)


#Phase 3: Translation Service

LANGUAGES = {
    "English": "en", "Hindi": "hi", "Telugu": "te", "Tamil": "ta",
    "French": "fr", "Spanish": "es", "German": "de",
}

@bp.route("/translate", methods=["GET", "POST"])
def translate():
    text, result, error, target = "", "", None, "hi"
    if request.method == "POST":
        text = request.form.get("text", "").strip()
        target = request.form.get("target", "hi")
        if not text:
            error = "Please enter some text."
        elif target not in LANGUAGES.values():
            error = "Unsupported language."
        else:
            try:
                result = SERVICES["translate"].run(text, target=target)
                db.session.add(Job(service="translate", input_text=text, output_text=result))
                db.session.commit()
            except Exception as e:
                error = f"Translation failed: {e}"
    return render_template(
        "translate.html", text=text, result=result, error=error,
        target=target, languages=LANGUAGES,
    )


from ..services.tts import AUDIO_DIR

STT_LANGUAGES = {
    "English": "en-IN", "Hindi": "hi-IN", "Telugu": "te-IN", "Tamil": "ta-IN",
}


@bp.route("/tts", methods=["GET", "POST"])
def tts():
    text, audio, error = "", None, None
    if request.method == "POST":
        text = request.form.get("text", "").strip()
        if not text:
            error = "Please enter some text."
        else:
            try:
                audio = SERVICES["tts"].run(text)
                db.session.add(Job(service="tts", input_text=text, output_text=audio))
                db.session.commit()
            except Exception as e:
                error = f"Text-to-speech failed: {e}"
    return render_template("tts.html", text=text, audio=audio, error=error)


@bp.route("/audio/<filename>")
def audio_file(filename):
    return send_from_directory(AUDIO_DIR, filename)


@bp.route("/stt", methods=["GET", "POST"])
def stt():
    result, error, lang = "", None, "en-IN"
    if request.method == "POST":
        file = request.files.get("audio")
        lang = request.form.get("language", "en-IN")
        if not file or not file.filename.lower().endswith(".wav"):
            error = "Please upload a .wav file."
        elif lang not in STT_LANGUAGES.values():
            error = "Unsupported language."
        else:
            try:
                result = SERVICES["stt"].run(file.read(), language=lang)
                db.session.add(Job(service="stt", input_text=file.filename, output_text=result))
                db.session.commit()
            except Exception as e:
                error = f"Could not convert speech: {e}"
    return render_template("stt.html", result=result, error=error,
                           lang=lang, languages=STT_LANGUAGES)


from sqlalchemy import func
from ..models import ProcessedEmail


@bp.route("/dashboard")
def dashboard():
    service = request.args.get("service", "")
    query = Job.query.order_by(Job.created_at.desc())
    if service:
        query = query.filter_by(service=service)
    jobs = query.limit(20).all()
    counts = db.session.query(Job.service, func.count(Job.id)).group_by(Job.service).all()
    total = sum(c for _, c in counts)
    emails = ProcessedEmail.query.count()
    return render_template("dashboard.html", jobs=jobs, counts=counts,
                           total=total, emails=emails, service=service)
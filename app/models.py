from datetime import datetime
from . import db


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    service = db.Column(db.String(50), nullable=False)
    input_text = db.Column(db.Text)
    output_text = db.Column(db.Text)
    status = db.Column(db.String(20), default="done")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ProcessedEmail(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.String(255), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
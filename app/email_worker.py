import email
import imaplib
import os
from email.header import decode_header, make_header

from . import db
from .models import Job, ProcessedEmail
from .services.base import SERVICES


def _decode(value):
    return str(make_header(decode_header(value or "")))


def _get_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and not part.get_filename():
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        return ""
    payload = msg.get_payload(decode=True)
    return payload.decode(msg.get_content_charset() or "utf-8", errors="replace") if payload else ""


def check_inbox(app):
    address = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_APP_PASSWORD")
    host = os.getenv("IMAP_HOST", "imap.gmail.com")
    if not address or not password:
        print("[email] EMAIL_ADDRESS or EMAIL_APP_PASSWORD missing in .env")
        return

    with app.app_context():
        try:
            mail = imaplib.IMAP4_SSL(host)
            mail.login(address, password)
            mail.select("INBOX")
            _, data = mail.search(None, "UNSEEN")

            for num in data[0].split():
                # BODY.PEEK keeps the email unread, so we only rely on our own table
                _, msg_data = mail.fetch(num, "(BODY.PEEK[])")
                msg = email.message_from_bytes(msg_data[0][1])
                message_id = msg.get("Message-ID") or f"{address}-{num.decode()}"

                if ProcessedEmail.query.filter_by(message_id=message_id).first():
                    continue

                subject = _decode(msg.get("Subject"))
                body = _get_body(msg).strip()
                if body:
                    summary = SERVICES["summarize"].run(body)
                    db.session.add(Job(
                        service="email",
                        input_text=f"{subject}\n\n{body}",
                        output_text=summary,
                    ))
                db.session.add(ProcessedEmail(message_id=message_id))
                db.session.commit()
                print(f"[email] processed: {subject}")

            mail.logout()
        except Exception as e:
            db.session.rollback()
            print(f"[email] error: {e}")
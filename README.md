# AutoComm

![AutoComm screenshot](docs/screenshot.png)

**Python (Flask) app that automates communication: summarize text, PDFs and emails, plus speech conversion.**

AutoComm puts several everyday language tools in one web app and automates the main one: it watches a Gmail inbox and summarizes every new email by itself, with no clicks needed.

## Features

| Feature | What it does | How it works |
|---|---|---|
| **Text summarizer** | Shortens long text to its key sentences | Extractive: scores sentences by word frequency |
| **PDF extractor** | Pulls text out of a PDF and summarizes it | PyMuPDF |
| **Translator** | Translates text between languages | `deep-translator` (online, see Limitations) |
| **Text to speech** | Turns text into a `.wav` audio file | `pyttsx3` (offline, Windows voices) |
| **Speech to text** | Turns a `.wav` recording into text | `SpeechRecognition` (online) |
| **Email automation** | Checks Gmail every 60 seconds, summarizes new emails, saves the result | IMAP + APScheduler |

Every result is saved as a **job** in SQLite and shown under "Recent jobs".

## Design idea: modular services

Each feature is a separate **service** class that registers itself in a central registry:

```python
@register
class Summarizer(BaseService):
    name = "summarize"
```

At startup, the app factory imports every file in `app/services/`. Routes look services up by name (`SERVICES["summarize"]`), so **adding a new feature means adding one file** without changing the core code. The email worker reuses the same summarizer service.

## Tech stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, SQLite
- **Front end:** HTML, CSS, Jinja templates
- **Libraries:** PyMuPDF, deep-translator, pyttsx3, SpeechRecognition, APScheduler, python-dotenv
- **Email:** `imaplib` over Gmail IMAP with an app password

## Project structure

```
AutoComm/
├── app/
│   ├── __init__.py          # create_app(): wires everything together
│   ├── models.py            # Job and ProcessedEmail tables
│   ├── email_worker.py      # Reads Gmail and processes new emails
│   ├── services/
│   │   ├── __init__.py      # Auto-loads every service file
│   │   ├── base.py          # Service registry and base class
│   │   ├── summarizer.py
│   │   ├── pdf_extract.py
│   │   ├── translator.py
│   │   ├── tts.py
│   │   └── stt.py
│   ├── routes/
│   │   └── main.py          # URLs / pages
│   ├── templates/           # HTML pages
│   └── static/              # CSS
├── data/                    # SQLite database and audio (not in Git)
├── config.py
├── run.py                   # Start the app here
├── requirements.txt
└── .env                     # Secrets (not in Git)
```

## Setup (Windows)

**1. Clone and open the folder**

```powershell
git clone https://github.com/KShyam-cloud/AutoComm.git
cd AutoComm
```

**2. Create and activate a virtual environment** (Python 3.12 recommended)

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
```

**3. Install the libraries**

```powershell
pip install -r requirements.txt
```

**4. Create a `.env` file** in the project root

```
SECRET_KEY=change-me
EMAIL_ADDRESS=your-test-gmail@gmail.com
EMAIL_APP_PASSWORD=your16characterapppassword
IMAP_HOST=imap.gmail.com
```

Use a **separate test Gmail account** with 2-Step Verification on, and create an **app password** (Google Account, Security, App passwords). Never use your normal password, and never commit `.env`.

**5. Run**

```powershell
python run.py
```

Open http://127.0.0.1:5000

## Pages

| URL | Page |
|---|---|
| `/` | Summarizer and recent jobs |
| `/pdf` | PDF extractor |
| `/translate` | Translator |
| `/tts` | Text to speech |
| `/stt` | Speech to text |

## How the email pipeline works

1. A background scheduler runs `check_inbox` every 60 seconds.
2. It connects to Gmail over IMAP and fetches **unread** emails.
3. For each email, it summarizes the body with the summarizer service and saves a `Job`.
4. The email's unique Message-ID is stored in a `ProcessedEmail` table, so the same email is never processed twice.

This is **near real-time** (polling), not instant push.

## Limitations

- The summarizer is **extractive**: it selects existing sentences and does not understand meaning.
- **Translation** uses free online services, which can rate-limit some networks. It is built as a swappable service, so the provider can be changed by editing one file.
- **Speech to text** accepts `.wav` files, needs internet, and works best on clips under about a minute.
- **Text to speech** uses the voices installed on Windows and sounds robotic.
- The email worker only summarizes. It does not reply to emails yet.
- Built and tested on Windows with a single user. There is no login system.

## Roadmap

- Dashboard with job statistics
- Automated tests with `pytest`
- Docker packaging
- Optional offline translation and Whisper speech recognition
- Send the summary back by email

## What I learned

- Structuring a Flask project with an app factory and blueprints
- Designing a plug-in style service registry
- Background jobs with APScheduler and duplicate protection
- Handling secrets with environment variables
- Debugging real issues: import errors, API rate limits, and library version changes

## Author

**K Shyam** - [github.com/KShyam-cloud](https://github.com/KShyam-cloud)

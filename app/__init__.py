import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(os.path.join(app.root_path, "..", "data"), exist_ok=True)

    db.init_app(app)

    from .services import load_services
    load_services()

    from .routes.main import bp
    app.register_blueprint(bp)

    with app.app_context():
        from . import models  # noqa: F401
        db.create_all()


        # Run the email check every 60 seconds (only in the real server process,
    # not in Flask's debug reloader parent process)
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
        from apscheduler.schedulers.background import BackgroundScheduler
        from .email_worker import check_inbox

        scheduler = BackgroundScheduler()
        scheduler.add_job(check_inbox, "interval", seconds=60, args=[app],
                          max_instances=1, coalesce=True)
        scheduler.start()

    return app
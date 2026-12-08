import os
from pathlib import Path
from flask import Flask
from config import Config
from database import init_database
from routes.api import api_bp
from routes.auth import auth_bp
from routes.pages import pages_bp

APP_DIR = Path(__file__).resolve().parent


def create_app():
    app = Flask(
        __name__,
        template_folder=str(APP_DIR / "templates"),
        static_folder=str(APP_DIR / "static"),
    )
    app.config.from_object(Config)
    try:
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    except OSError:
        pass

    init_database()

    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=Config.FLASK_PORT, debug=False)

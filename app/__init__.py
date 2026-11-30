from flask import Flask
from config import Config

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    from app.routes import main
    
    app.register_blueprint(main)

    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=False
    )

    return app
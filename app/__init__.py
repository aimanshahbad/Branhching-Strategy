
from flask import Flask

from app.routes import api


def create_app():
    app = Flask(__name__)

    # Temporary in-memory payment storage
    app.config["PAYMENTS"] = {}

    # Register API routes
    app.register_blueprint(api)

    return app

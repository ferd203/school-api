from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .db import close_db, init_db
from .routesv1 import bp


def create_app(testconfig=None):
    app = Flask(__name__)

    app.config["DATABASE"] = "./db/schoolapi.db"

    if testconfig:
        app.config.from_mapping(testconfig)

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    app.register_blueprint(bp)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        response = error.get_response()
        response.data = app.json.dumps({
            "error": error.description
        })
        response.content_type = "application/json"

        return response

    @app.get("/")
    def index():
        return jsonify({"message": "School REST API"})

    return app
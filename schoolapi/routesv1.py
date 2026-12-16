from dataclasses import asdict
from datetime import datetime

from flask import Blueprint, request, jsonify
from werkzeug.exceptions import HTTPException

from . import service


bp = Blueprint("school", __name__)


def get_request_data():
    data = request.get_json()

    if not isinstance(data, dict):
        raise ValueError("A JSON object is required")

    return data


@bp.errorhandler(ValueError)
def handle_validation_error(error):
    return jsonify({"error": str(error)}), 400


@bp.errorhandler(service.SchoolNotFoundError)
def handle_school_not_found(error):
    return jsonify({"error": str(error)}), 404


@bp.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify({"error": error.description}), error.code


@bp.post("/school")
def create_school():
    data = get_request_data()

    school = service.create_school(data)

    return jsonify(asdict(school)), 201


@bp.post("/school/<int:school_id>/student")
def create_student(school_id):
    data = get_request_data()

    student = service.create_student(school_id, data)

    return jsonify(asdict(student)), 201


@bp.get("/school/<int:school_id>/in")
def get_students_in(school_id):
    now = datetime.now()

    result = service.get_students_in(school_id, now)

    response = jsonify(asdict(result))
    response.headers["Cache-Control"] = "no-store"

    return response, 200


@bp.get("/school/<int:school_id>/out")
def get_students_out(school_id):
    now = datetime.now()

    result = service.get_students_out(school_id, now)

    response = jsonify(asdict(result))
    response.headers["Cache-Control"] = "no-store"

    return response, 200
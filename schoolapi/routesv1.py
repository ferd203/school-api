from dataclasses import asdict
from datetime import datetime

from flask import Blueprint, request, jsonify, url_for
from werkzeug.exceptions import HTTPException

from . import service


bp = Blueprint("school", __name__)


def school_resources(school_id):
    return [
        {
            "uri": "student",
            "url": url_for(
                "school.create_student",
                school_id=school_id
            ),
            "method": "POST"
        },
        {
            "uri": "in",
            "url": url_for(
                "school.get_students_in",
                school_id=school_id
            ),
            "method": "GET"
        },
        {
            "uri": "out",
            "url": url_for(
                "school.get_students_out",
                school_id=school_id
            ),
            "method": "GET"
        },
        {
            "uri": "home",
            "url": url_for("school.index"),
            "method": "GET"
        }
    ]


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


@bp.get("/")
def index():
    return jsonify({
        "resources": [
            {
                "uri": "school",
                "url": url_for("school.create_school"),
                "method": "POST"
            }
        ]
    })


@bp.post("/school")
def create_school():
    data = get_request_data()
    school = service.create_school(data)

    result = asdict(school)
    result["resources"] = school_resources(school.school_id)

    return jsonify(result), 201


@bp.post("/school/<int:school_id>/student")
def create_student(school_id):
    data = get_request_data()
    student = service.create_student(school_id, data)

    result = asdict(student)
    result["resources"] = school_resources(school_id)

    return jsonify(result), 201


@bp.get("/school/<int:school_id>/in")
def get_students_in(school_id):
    now = datetime.now()

    students = service.get_students_in(school_id, now)

    result = asdict(students)
    result["resources"] = school_resources(school_id)

    response = jsonify(result)
    response.headers["Cache-Control"] = "no-store"

    return response, 200


@bp.get("/school/<int:school_id>/out")
def get_students_out(school_id):
    now = datetime.now()

    students = service.get_students_out(school_id, now)

    result = asdict(students)
    result["resources"] = school_resources(school_id)

    response = jsonify(result)
    response.headers["Cache-Control"] = "no-store"

    return response, 200
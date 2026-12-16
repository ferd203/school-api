from datetime import datetime

from . import repos
from .models import Student, Schedule
from .dtomodels import (
    DTOSchool,
    DTOStudent,
    DTOSchedule,
    DTOStudents
)


class SchoolNotFoundError(Exception):
    pass


def check_school(school_id: int):
    school = repos.get_school(school_id)

    if school is None:
        raise SchoolNotFoundError("School not found")

    return school


def validate_name(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} is required")

    return value.strip()


def create_school(data: dict) -> DTOSchool:
    name = validate_name(data.get("name"), "name")

    school = repos.create_school(name)

    return DTOSchool(
        school_id=school.school_id,
        name=school.name
    )


def validate_schedules(data: list) -> list[Schedule]:
    if not isinstance(data, list) or len(data) != 7:
        raise ValueError("Exactly 7 schedules are required")

    schedules = []
    days = set()

    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Invalid schedule")

        day = item.get("day")
        arrival = item.get("arrival_time")
        departure = item.get("departure_time")

        if type(day) is not int or day not in range(7):
            raise ValueError("Day must be between 0 and 6")

        if day in days:
            raise ValueError("Duplicate day")

        try:
            arrival = datetime.strptime(
                arrival, "%H:%M"
            ).strftime("%H:%M")

            departure = datetime.strptime(
                departure, "%H:%M"
            ).strftime("%H:%M")

        except (ValueError, TypeError):
            raise ValueError("Time must use HH:MM format")

        if arrival > departure:
            raise ValueError(
                "Arrival must be before or equal to departure"
            )

        days.add(day)

        schedules.append(
            Schedule(
                day=day,
                arrival_time=arrival,
                departure_time=departure
            )
        )

    return sorted(schedules, key=lambda schedule: schedule.day)


def to_dto(student: Student) -> DTOStudent:
    return DTOStudent(
        student_id=student.student_id,
        school_id=student.school_id,
        last_name=student.last_name,
        first_name=student.first_name,
        schedules=[
            DTOSchedule(
                day=schedule.day,
                arrival_time=schedule.arrival_time,
                departure_time=schedule.departure_time
            )
            for schedule in student.schedules
        ]
    )


def create_student(
    school_id: int,
    data: dict
) -> DTOStudent:

    check_school(school_id)

    last_name = validate_name(
        data.get("last_name"), "last_name"
    )

    first_name = validate_name(
        data.get("first_name"), "first_name"
    )

    schedules = validate_schedules(
        data.get("schedules")
    )

    student = repos.create_student(
        school_id,
        last_name,
        first_name,
        schedules
    )

    return to_dto(student)


def is_student_in(
    student: Student,
    now: datetime
) -> bool:

    current_day = now.weekday()
    current_time = now.strftime("%H:%M")

    for schedule in student.schedules:
        if schedule.day == current_day:
            return (
                schedule.arrival_time
                <= current_time
                < schedule.departure_time
            )

    return False


def get_students_by_presence(
    school_id: int,
    present: bool,
    now: datetime
) -> DTOStudents:

    check_school(school_id)

    students = repos.get_students(school_id)

    result = [
        to_dto(student)
        for student in students
        if is_student_in(student, now) == present
    ]

    return DTOStudents(
        count=len(result),
        students=result
    )


def get_students_in(
    school_id: int,
    now: datetime
) -> DTOStudents:

    return get_students_by_presence(
        school_id, True, now
    )


def get_students_out(
    school_id: int,
    now: datetime
) -> DTOStudents:

    return get_students_by_presence(
        school_id, False, now
    )
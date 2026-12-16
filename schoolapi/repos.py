from .db import get_db
from .models import School, Student, Schedule


def create_school(name: str) -> School:
    db = get_db()

    with db:
        cursor = db.execute(
            "INSERT INTO schools (name) VALUES (?)",
            (name,)
        )

    return School(
        school_id=cursor.lastrowid,
        name=name
    )


def get_school(school_id: int) -> School | None:
    db = get_db()

    row = db.execute(
        "SELECT * FROM schools WHERE school_id = ?",
        (school_id,)
    ).fetchone()

    if row is None:
        return None

    return School(
        school_id=row["school_id"],
        name=row["name"]
    )


def create_student(
    school_id: int,
    last_name: str,
    first_name: str,
    schedules: list[Schedule]
) -> Student:

    db = get_db()

    with db:
        cursor = db.execute(
            """
            INSERT INTO students
                (school_id, last_name, first_name)
            VALUES (?, ?, ?)
            """,
            (school_id, last_name, first_name)
        )

        student_id = cursor.lastrowid

        db.executemany(
            """
            INSERT INTO schedules
                (student_id, day, arrival_time, departure_time)
            VALUES (?, ?, ?, ?)
            """,
            [
                (
                    student_id,
                    schedule.day,
                    schedule.arrival_time,
                    schedule.departure_time
                )
                for schedule in schedules
            ]
        )

    return Student(
        student_id=student_id,
        school_id=school_id,
        last_name=last_name,
        first_name=first_name,
        schedules=schedules
    )


def get_students(school_id: int) -> list[Student]:
    db = get_db()

    rows = db.execute(
        """
        SELECT
            st.student_id,
            st.school_id,
            st.last_name,
            st.first_name,
            sc.day,
            sc.arrival_time,
            sc.departure_time
        FROM students st
        LEFT JOIN schedules sc
            ON st.student_id = sc.student_id
        WHERE st.school_id = ?
        ORDER BY st.student_id, sc.day
        """,
        (school_id,)
    ).fetchall()

    students = {}

    for row in rows:
        student_id = row["student_id"]

        if student_id not in students:
            students[student_id] = Student(
                student_id=student_id,
                school_id=row["school_id"],
                last_name=row["last_name"],
                first_name=row["first_name"]
            )

        if row["day"] is not None:
            students[student_id].schedules.append(
                Schedule(
                    day=row["day"],
                    arrival_time=row["arrival_time"],
                    departure_time=row["departure_time"]
                )
            )

    return list(students.values())
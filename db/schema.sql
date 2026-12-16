CREATE TABLE IF NOT EXISTS schools (
    school_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    last_name TEXT NOT NULL,
    first_name TEXT NOT NULL,
    school_id INTEGER NOT NULL REFERENCES schools(school_id)
);

CREATE TABLE IF NOT EXISTS schedules (
    student_id INTEGER NOT NULL REFERENCES students(student_id),
    day INTEGER NOT NULL CHECK(day BETWEEN 0 AND 6),
    arrival_time TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    PRIMARY KEY (student_id, day),
    CHECK(arrival_time <= departure_time)
);
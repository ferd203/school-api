from dataclasses import dataclass, field


@dataclass
class School:
    school_id: int
    name: str


@dataclass
class Schedule:
    day: int
    arrival_time: str
    departure_time: str


@dataclass
class Student:
    student_id: int
    school_id: int
    last_name: str
    first_name: str
    schedules: list[Schedule] = field(default_factory=list)
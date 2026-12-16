from dataclasses import dataclass, field


@dataclass
class DTOSchool:
    school_id: int
    name: str


@dataclass
class DTOSchedule:
    day: int
    arrival_time: str
    departure_time: str


@dataclass
class DTOStudent:
    student_id: int
    school_id: int
    last_name: str
    first_name: str
    schedules: list[DTOSchedule] = field(default_factory=list)


@dataclass
class DTOStudents:
    count: int
    students: list[DTOStudent] = field(default_factory=list)
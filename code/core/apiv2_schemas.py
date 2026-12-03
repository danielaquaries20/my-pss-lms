from datetime import datetime
from ninja import Schema


class TeacherSchema(Schema):
    id: int
    username: str
    email: str | None = None

    class Config:
        from_orm = True


class CourseSchema(Schema):
    id: int
    name: str
    description: str
    price: int
    image: str | None = None 
    teacher: TeacherSchema
    created_at: datetime
    updated_at: datetime

    class Config:
        from_orm = True


class CourseIn(Schema):
    name: str
    description: str
    price: int

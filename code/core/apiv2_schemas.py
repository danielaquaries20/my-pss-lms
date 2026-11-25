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
    image: str | None = None  # ninja otomatis convert ke URL
    teacher: TeacherSchema
    created_at: datetime
    updated_at: datetime

    class Config:
        from_orm = True


# Tambahan skema input untuk endpoint POST/PUT courses di api_v3.py
class CourseIn(Schema):
    name: str
    description: str
    price: int

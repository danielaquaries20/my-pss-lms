from typing import Optional
from ninja import Schema


class UserSchema(Schema):
    id: int
    username: str
    email: Optional[str] = None
    first_name: str = ""
    last_name: str = ""
    is_staff: bool = False


class UserCreateSchema(Schema):
    username: str
    password: str
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    is_staff: bool = False


class UserUpdateSchema(Schema):
    username: Optional[str] = None
    password: Optional[str] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_staff: Optional[bool] = None

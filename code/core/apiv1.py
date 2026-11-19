import re
from typing import List
from django.contrib.auth.models import User
from ninja import NinjaAPI, Schema
from pydantic import field_validator

apiv1 = NinjaAPI()


@apiv1.get("hello/")
def helloApi(request):
    return "Menyala abangkuh ..."


@apiv1.get("calc/{nil1}/{opr}/{nil2}")
def calculator(request, nil1: int, opr: str, nil2: int):
    hasil = nil1 + nil2
    if opr == "-":
        hasil = nil1 - nil2
    elif opr == "x":
        hasil = nil1 * nil2

    return {
        "nilai1": nil1,
        "nilai2": nil2,
        "operator": opr,
        "hasil": hasil,
    }


@apiv1.post("hello/")
def helloPost(request):
    if "nama" in request.POST:
        return f"Selamat menikmati ya {request.POST['nama']}"
    return "Selamat tinggal dan pergi lagi"


@apiv1.put("users/{id}")
def userupdate(request, id: int):
    nama_baru = request.POST.get("nama", "(tanpa nama baru)")
    return f"User dengan id {id} Nama aslinya adalah Herdiono kemudian diganti menjadi {nama_baru}"


@apiv1.delete("users/{id}")
def userDelete(request, id: int):
    return f"Hapus user dengan id: {id}"


class Kalkulator(Schema):
    nil1: int
    nil2: int
    opr: str
    hasil: int = 0

    def calcHasil(self):
        hasil = self.nil1 + self.nil2
        if self.opr == "-":
            hasil = self.nil1 - self.nil2
        elif self.opr == "x":
            hasil = self.nil1 * self.nil2
        return hasil


class Register(Schema):
    username: str
    password: str
    email: str
    first_name: str
    last_name: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        if len(value) < 5:
            raise ValueError("Username harus minimal terdiri dari 5 karakter")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password harus minimal terdiri dari 8 karakter")
        pattern = r"^(?=.*[A-Za-z])(?=.*\d).+$"
        if not re.match(pattern, value):
            raise ValueError("Password harus mengandung huruf dan angka")
        return value


class UserOut(Schema):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str


@apiv1.post("calc")
def postCalc(request, skim: Kalkulator):
    skim.hasil = skim.calcHasil()
    return skim


@apiv1.post("register/", response=UserOut)
def register(request, data: Register):
    """Endpoint untuk registrasi pengguna dengan validasi inputan:
    username: minimal terdiri dari 5 karakter
    password: minimal terdiri dari 8 karakter dan harus mengandung huruf dan angka
    """
    newUser = User.objects.create_user(
        username=data.username,
        password=data.password,
        email=data.email,
        first_name=data.first_name,
        last_name=data.last_name,
    )
    return newUser


@apiv1.get("users", response=List[UserOut])
def list_users(request):
    return User.objects.all()

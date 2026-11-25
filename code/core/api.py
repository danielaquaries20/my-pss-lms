from typing import List
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Schema
from ninja.errors import HttpError
from ninja_simple_jwt.auth.ninja_auth import HttpJwtAuth
from ninja_simple_jwt.auth.views.api import mobile_auth_router
from .models import Comment, Course, CourseContent, CourseMember

api = NinjaAPI(
    title="SimpleLMS API - Pertemuan 9 (JWT)",
    version="2.0.0",
    urls_namespace="apijwt",
)

api.add_router("/auth/", mobile_auth_router)

apiAuth = HttpJwtAuth()


# ==========================================
# BAGIAN 1: PYDANTIC SCHEMA
# ==========================================


class CourseMemberOut(Schema):
    id: int
    user_id: int
    course_id: int
    course_name: str

    @staticmethod
    def resolve_user_id(obj):
        return obj.user_id_id

    @staticmethod
    def resolve_course_id(obj):
        return obj.course_id_id

    @staticmethod
    def resolve_course_name(obj):
        return obj.course_id.name


class CommentIn(Schema):
    comment: str
    content_id: int


# ==========================================
# BAGIAN 2: ENDPOINT TERPROTEKSI JWT
# ==========================================


@api.get("mycourses/", auth=apiAuth, response=List[CourseMemberOut])
def getMyCourses(request):
    user = User.objects.get(pk=request.user.id)
    mycourses = CourseMember.objects.filter(user_id=user).select_related(
        "course_id", "user_id"
    )
    return mycourses


@api.post("course/{id}/enroll/", auth=apiAuth, response=CourseMemberOut)
def courseEnrollment(request, id: int):
    user = User.objects.get(pk=request.user.id)
    course = get_object_or_404(Course, pk=id)
    enrollment, _ = CourseMember.objects.get_or_create(user_id=user, course_id=course)
    return enrollment


@api.post("comments/", auth=apiAuth)
def postComment(request, data: CommentIn):
    user = User.objects.get(pk=request.user.id)
    content = CourseContent.objects.filter(id=data.content_id).first()
    if not content:
        raise HttpError(404, "Konten materi tidak ditemukan")

    coursemember = CourseMember.objects.filter(
        user_id=user, course_id=content.course_id
    )
    if coursemember.exists():
        member = coursemember.first()
        Comment.objects.create(
            comment=data.comment, member_id=member, content_id=content
        )
        return "berhasil"
    return "tidak boleh komentar di sini"

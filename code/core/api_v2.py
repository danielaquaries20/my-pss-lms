from typing import Any, List, Optional
from django.shortcuts import get_object_or_404
from ninja import NinjaAPI, Query, Schema
from ninja.pagination import PaginationBase, paginate
from ninja_simple_jwt.auth.ninja_auth import HttpJwtAuth
from ninja_simple_jwt.auth.views.api import mobile_auth_router

from .apiv2_schemas import CourseSchema
from .models import Comment, Course, CourseContent, CourseMember, User
from .throttling import SimpleRateThrottle


# ======================
# Response & Input Schemas
# ======================
class UserOut(Schema):
    id: int
    username: str
    email: str


class CourseOut(Schema):
    id: int
    name: str
    description: str
    price: float


class CourseMemberOut(Schema):
    id: int
    user_id: int
    course_id: int

    @staticmethod
    def resolve_user_id(obj):
        return obj.user_id_id  # _id_id karena field FK bernama user_id

    @staticmethod
    def resolve_course_id(obj):
        return obj.course_id_id


class CommentOut(Schema):
    id: int
    comment: str
    user_id: int
    content_id: int

    @staticmethod
    def resolve_user_id(obj):
        return obj.member_id.user_id_id


class CommentIn(Schema):
    comment: str
    content_id: int


class SuccessOut(Schema):
    success: bool
    comment_id: Optional[int] = None


# ======================
# Custom Pagination
# ======================
class CustomPagination(PaginationBase):
    class Input(Schema):
        skip: int = 0
        limit: int = 5

    class Output(Schema):
        items: List[Any]
        total: int
        per_page: int

    def paginate_queryset(self, queryset, pagination: Input, **params):
        skip = pagination.skip
        limit = pagination.limit
        return {
            "items": queryset[skip : skip + limit],
            "total": queryset.count(),
            "per_page": limit,
        }


# ======================
# Ninja API Instance (Tunggal)
# ======================
api_v2 = NinjaAPI(
    title="SimpleLMS API v2",
    version="2.0.0",
    urls_namespace="apiv2",
    throttle=[SimpleRateThrottle()],
)

api_v2.add_router("/auth/", mobile_auth_router)
apiAuth = HttpJwtAuth()


# ======================
# Endpoints
# ======================


# 1. List users (paginated + optional search)
@api_v2.get("/users", response=List[UserOut])
@paginate(CustomPagination)
def list_users(request, search: Optional[str] = None):
    qs = User.objects.all()
    if search:
        qs = qs.filter(username__icontains=search)
    return qs


# 2. My Courses (logged in user)
@api_v2.get("/mycourses/", response=List[CourseMemberOut], auth=apiAuth)
@paginate(CustomPagination)
def my_courses(request):
    user_id = request.user.id
    return CourseMember.objects.filter(user_id=user_id)


# 3. Enroll course
@api_v2.post("/course/{id}/enroll/", response=CourseMemberOut, auth=apiAuth)
def enroll_course(request, id: int):
    user = request.user
    course = get_object_or_404(Course, pk=id)
    enrollment, _ = CourseMember.objects.get_or_create(user_id=user, course_id=course)
    return enrollment


# 4. Post comment
@api_v2.post("/comments/", response=SuccessOut, auth=apiAuth)
def post_comment(request, data: CommentIn):
    user = request.user
    content = CourseContent.objects.filter(pk=data.content_id).first()
    if not content:
        return {"success": False, "comment_id": None}

    member = CourseMember.objects.filter(
        user_id=user, course_id=content.course_id
    ).first()
    if not member:
        return {"success": False, "comment_id": None}

    comment = Comment.objects.create(
        comment=data.comment, member_id=member, content_id=content
    )
    return {"success": True, "comment_id": comment.id}


# 5. List comments for a content (paginated)
@api_v2.get("/content/{id}/comments/", response=List[CommentOut])
@paginate(CustomPagination)
def list_comments(request, id: int):
    return Comment.objects.filter(content_id=id)


# 6. List courses (Pagination + Filtering + Sorting)
@api_v2.get("/courses", response=List[CourseSchema])
@paginate(CustomPagination)
def list_courses(
    request,
    search: Optional[str] = Query(None),
    price: Optional[str] = Query(None),
    sort: str = Query("id"),
):
    queryset = Course.objects.all()

    # FILTERING
    if search:
        queryset = queryset.filter(name__icontains=search)

    if price and price.isdigit():
        queryset = queryset.filter(price=int(price))

    # SORTING (aman dengan whitelist)
    allowed_sort = ["id", "-id", "name", "-name", "price", "-price"]
    if sort in allowed_sort:
        queryset = queryset.order_by(sort)

    return queryset

from django.db import models
from django.contrib.auth.models import User
import os
import re
from django.core.exceptions import ValidationError


class Course(models.Model):
    name = models.CharField("nama kursus", max_length=255)
    description = models.TextField("deskripsi", blank=True, default="")
    price = models.IntegerField("harga", default=10000)
    image = models.ImageField("gambar", upload_to="course", blank=True, null=True)
    teacher = models.ForeignKey(
        User, verbose_name="pengajar", on_delete=models.RESTRICT
    )
    max_students = models.IntegerField("kapasitas maksimal", null=True, blank=True)
    created_at = models.DateTimeField("dibuat pada", auto_now_add=True)
    updated_at = models.DateTimeField("diperbarui pada", auto_now=True)

    class Meta:
        verbose_name = "Mata Kuliah"
        verbose_name_plural = "Data Mata Kuliah"

    def __str__(self) -> str:
        return self.name + ":" + str(self.price)


ROLE_OPTIONS = [
    ("std", "Siswa"),
    ("ast", "Asisten"),
]


class CourseMember(models.Model):
    course_id = models.ForeignKey(
        Course, verbose_name="matkul", on_delete=models.RESTRICT
    )
    user_id = models.ForeignKey(User, verbose_name="siswa", on_delete=models.RESTRICT)
    roles = models.CharField("peran", max_length=3, choices=ROLE_OPTIONS, default="std")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subscriber Matkul"
        verbose_name_plural = "Subscriber Matkul"

    def __str__(self) -> str:
        return f"{self.course_id} : {self.user_id}"


class CourseContent(models.Model):
    name = models.CharField("judul konten", max_length=200)
    description = models.TextField("deskripsi", default="-")
    video_url = models.CharField("URL Video", max_length=200, null=True, blank=True)
    file_attachment = models.FileField("File", null=True, blank=True)
    course_id = models.ForeignKey(
        Course, verbose_name="matkul", on_delete=models.RESTRICT
    )
    parent_id = models.ForeignKey(
        "self", verbose_name="induk", on_delete=models.RESTRICT, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Konten Matkul"
        verbose_name_plural = "Konten Matkul"

    def __str__(self) -> str:
        return "[" + str(self.course_id) + "] " + self.name

    @property
    def file_extension(self):
        """Mengambil ekstensi file (misal: .png, .pdf, .pptx)"""
        if self.file_attachment:
            return os.path.splitext(self.file_attachment.name)[1].lower()
        return ""

    @property
    def youtube_embed_url(self):
        """Mengambil ID YouTube murni dan mengarahkan ke nocookie embed"""
        if not self.video_url:
            return None
        match = re.search(
            r"(?:youtu\.be\/|v=|\/embed\/)([0-9A-Za-z_-]{11})", self.video_url
        )
        if match:
            return f"https://www.youtube-nocookie.com/embed/{match.group(1)}"
        return self.video_url


class Enrollment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default="pending")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("course", "student")

    def clean(self):
        if self.course and self.course.max_students is not None:
            qs = Enrollment.objects.filter(course=self.course)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.count() >= self.course.max_students:
                raise ValidationError("Kursus sudah penuh.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.student.username} - {self.course.name} ({self.status})"


class Comment(models.Model):
    content_id = models.ForeignKey(
        CourseContent, verbose_name="konten", on_delete=models.CASCADE
    )
    member_id = models.ForeignKey(
        CourseMember, verbose_name="pengguna", on_delete=models.CASCADE
    )
    comment = models.TextField("komentar")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Komentar"
        verbose_name_plural = "Komentar"

    def __str__(self) -> str:
        return f"Komen: {self.content_id.name} - {self.member_id.user_id.username}"

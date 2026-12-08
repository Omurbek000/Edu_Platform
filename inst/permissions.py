from rest_framework import permissions

from .models import Course


def _course_of(obj):
    """Поднимается по связям до Course: Lesson/Exam/Question/Answers и т.д."""
    for _ in range(4):
        if isinstance(obj, Course):
            return obj
        if hasattr(obj, "course"):
            obj = obj.course
        elif hasattr(obj, "exam"):
            obj = obj.exam
        elif hasattr(obj, "questions"):
            obj = obj.questions
        else:
            return None
    return None


class IsOwner(permissions.BasePermission):
    """Только учителя."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'Teacher'


class IsStudent(permissions.BasePermission):
    """Только студенты."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'Client'


class IsCourseOwner(permissions.BasePermission):
    """Учитель может редактировать только свой курс."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role == 'Teacher'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.created_by.teacher_id == request.user.id


class IsCourseContentOwner(permissions.BasePermission):
    """Учитель управляет контентом (уроки, задания, экзамены,
    вопросы, ответы) только внутри своих курсов."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.role == 'Teacher'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        course = _course_of(obj)
        return course is not None and course.created_by.teacher_id == request.user.id


class IsReviewOwner(permissions.BasePermission):
    """Студент может менять только свой отзыв."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user.student_id == request.user.id

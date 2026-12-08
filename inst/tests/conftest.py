import pytest
from rest_framework.test import APIClient

from inst.models import Category, Course, Exam, Student, Teacher, UserProfile

PASSWORD = 'StrongPass123!'


def make_user(username, role):
    user = UserProfile.objects.create_user(
        username=username,
        email=f'{username}@example.com',
        password=PASSWORD,
        full_name=username,
        role=role,
    )
    if role == 'Teacher':
        Teacher.objects.create(
            teacher=user, bio='bio', experience=1, teacher_role='Teacher'
        )
    else:
        Student.objects.create(student=user, student_role='Client')
    return user


def api_for(user=None):
    client = APIClient()
    if user is not None:
        client.force_authenticate(user=user)
    return client


@pytest.fixture
def teacher_user(db):
    return make_user('teacher', 'Teacher')


@pytest.fixture
def other_teacher_user(db):
    return make_user('teacher2', 'Teacher')


@pytest.fixture
def student_user(db):
    return make_user('student', 'Client')


@pytest.fixture
def other_student_user(db):
    return make_user('student2', 'Client')


@pytest.fixture
def anonymous_api():
    return APIClient()


@pytest.fixture
def teacher_api(teacher_user):
    return api_for(teacher_user)


@pytest.fixture
def other_teacher_api(other_teacher_user):
    return api_for(other_teacher_user)


@pytest.fixture
def student_api(student_user):
    return api_for(student_user)


@pytest.fixture
def other_student_api(other_student_user):
    return api_for(other_student_user)


@pytest.fixture
def category(db):
    return Category.objects.create(category_name='Programming')


@pytest.fixture
def course(teacher_user, category):
    return Course.objects.create(
        category=category,
        course_name='Django',
        description='desc',
        level='Beginner',
        price='100.00',
        created_by=teacher_user.teacher.first(),
    )


@pytest.fixture
def exam(course):
    return Exam.objects.create(
        name_exam='Final', course=course, passing_score=60, duration=30
    )

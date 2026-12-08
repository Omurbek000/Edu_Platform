import pytest

pytestmark = pytest.mark.django_db


def test_foreign_teacher_cannot_update_course(other_teacher_api, course):
    response = other_teacher_api.patch(
        f'/courses/{course.id}/update/', {'price': '999.00'}, format='json'
    )
    assert response.status_code == 403

    course.refresh_from_db()
    assert str(course.price) == '100.00'


def test_foreign_teacher_cannot_delete_course(other_teacher_api, course):
    response = other_teacher_api.delete(f'/courses/{course.id}/delete/')
    assert response.status_code == 403


def test_foreign_teacher_cannot_update_lesson(other_teacher_api, teacher_api, course):
    response = teacher_api.post('/lessons/create/', {
        'name_lesson': 'Intro',
        'video_url': 'https://example.com/video',
        'content': 'text',
        'course': course.id,
    }, format='json')
    lesson_id = response.json()['id']

    response = other_teacher_api.patch(
        f'/lessons/{lesson_id}/update/', {'name_lesson': 'Hacked'}, format='json'
    )
    assert response.status_code == 403


def test_cannot_add_lesson_to_foreign_course(other_teacher_api, course):
    response = other_teacher_api.post('/lessons/create/', {
        'name_lesson': 'Intro',
        'video_url': 'https://example.com/video',
        'content': 'text',
        'course': course.id,
    }, format='json')

    assert response.status_code == 400


def test_student_cannot_create_course(student_api, category):
    response = student_api.post('/courses/create/', {
        'course_name': 'Hack',
        'description': 'x',
        'level': 'Beginner',
        'price': '1.00',
        'category': category.id,
    }, format='json')

    assert response.status_code == 403


def test_anonymous_cannot_create_course(anonymous_api, category):
    response = anonymous_api.post('/courses/create/', {
        'course_name': 'Hack',
        'description': 'x',
        'level': 'Beginner',
        'price': '1.00',
        'category': category.id,
    }, format='json')

    assert response.status_code == 401


def test_anonymous_cannot_create_answers(anonymous_api, exam):
    response = anonymous_api.post('/answers/create/', {
        'answer_text': 'x',
        'questions': 1,
    }, format='json')

    assert response.status_code == 401


def test_teacher_cannot_create_review(teacher_api, course):
    response = teacher_api.post('/reviews/create/', {
        'course': course.id,
        'rating': 5,
        'comment': 'nice',
    }, format='json')

    assert response.status_code == 403

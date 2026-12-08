import pytest

from inst.models import Answers, Course, Question

pytestmark = pytest.mark.django_db


def test_teacher_creates_course(teacher_api, teacher_user, category):
    response = teacher_api.post('/courses/create/', {
        'course_name': 'Python',
        'description': 'desc',
        'level': 'Beginner',
        'price': '150.00',
        'category': category.id,
    }, format='json')

    assert response.status_code == 201
    body = response.json()
    assert body['course_name'] == 'Python'
    course = Course.objects.get(id=body['id'])
    assert course.created_by.teacher == teacher_user


def test_teacher_creates_and_updates_lesson(teacher_api, course):
    response = teacher_api.post('/lessons/create/', {
        'name_lesson': 'Intro',
        'video_url': 'https://example.com/video',
        'content': 'text',
        'course': course.id,
    }, format='json')

    assert response.status_code == 201
    lesson_id = response.json()['id']

    response = teacher_api.patch(f'/lessons/{lesson_id}/update/', {
        'name_lesson': 'Updated',
    }, format='json')

    assert response.status_code == 200
    assert response.json()['name_lesson'] == 'Updated'


def test_full_exam_flow_and_answers_hidden(teacher_api, exam):
    response = teacher_api.post('/questions/create/', {
        'name_question': 'Q1',
        'text': '2+2?',
        'exam': exam.id,
    }, format='json')
    assert response.status_code == 201
    question_id = response.json()['id']

    response = teacher_api.post('/answers/create/', {
        'answer_text': '4',
        'true_answers': True,
        'questions': question_id,
    }, format='json')
    assert response.status_code == 201
    assert Answers.objects.filter(questions_id=question_id).count() == 1

    response = teacher_api.get('/answers/')
    assert response.status_code == 200
    items = response.json()['results']
    assert items
    assert all('true_answers' not in item for item in items)


def test_course_list_is_paginated_and_filtered(teacher_api, course):
    response = teacher_api.get('/courses/?min_price=50')
    assert response.status_code == 200
    assert 'results' in response.json()

    response = teacher_api.get('/courses/?min_price=1000')
    assert response.json()['count'] == 0


def test_cannot_add_question_to_foreign_exam(other_teacher_api, exam):
    response = other_teacher_api.post('/questions/create/', {
        'name_question': 'Hack',
        'text': 'x',
        'exam': exam.id,
    }, format='json')

    assert response.status_code == 400
    assert 'exam' in response.json()

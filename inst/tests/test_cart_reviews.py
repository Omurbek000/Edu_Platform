import pytest

from inst.models import Cart, Certificate, CourseReview

pytestmark = pytest.mark.django_db


def test_cart_created_once_per_student(student_api, student_user):
    response = student_api.post('/cart/create/', {}, format='json')
    assert response.status_code == 201
    first_id = response.json()['id']

    response = student_api.post('/cart/create/', {}, format='json')
    assert response.status_code == 201
    assert response.json()['id'] == first_id
    assert Cart.objects.filter(user=student_user).count() == 1


def test_cart_items_unique(student_api, course):
    student_api.post('/cart/create/', {}, format='json')

    response = student_api.post(
        '/cart-items/create/', {'course': course.id}, format='json'
    )
    assert response.status_code == 201

    response = student_api.post(
        '/cart-items/create/', {'course': course.id}, format='json'
    )
    assert response.status_code == 400


def test_cart_is_private(student_api, other_student_api, course):
    student_api.post('/cart/create/', {}, format='json')
    student_api.post('/cart-items/create/', {'course': course.id}, format='json')

    response = other_student_api.get('/cart/')
    assert response.status_code == 200
    assert response.json()['count'] == 0

    response = other_student_api.get('/cart-items/')
    assert response.status_code == 200
    assert response.json()['count'] == 0


def test_review_create_and_duplicate(student_api, student_user, course):
    response = student_api.post('/reviews/create/', {
        'course': course.id,
        'rating': 5,
        'comment': 'ok',
    }, format='json')
    assert response.status_code == 201
    assert CourseReview.objects.filter(
        user__student=student_user, course=course
    ).count() == 1

    response = student_api.post('/reviews/create/', {
        'course': course.id,
        'rating': 4,
        'comment': 'dup',
    }, format='json')
    assert response.status_code == 400


def test_review_edit_only_by_author(student_api, other_student_api, student_user, course):
    review = CourseReview.objects.create(
        user=student_user.student.first(),
        course=course,
        rating=5,
        comment='ok',
    )

    response = other_student_api.patch(
        f'/reviews/{review.id}/update/', {'rating': 1}, format='json'
    )
    assert response.status_code == 403

    response = student_api.patch(
        f'/reviews/{review.id}/update/', {'rating': 4}, format='json'
    )
    assert response.status_code == 200

    review.refresh_from_db()
    assert review.rating == 4


def test_certificates_are_private(
    student_api, other_student_api, anonymous_api, student_user, course
):
    Certificate.objects.create(
        student=student_user.student.first(),
        course=course,
        certificate_url='https://example.com/cert.pdf',
    )

    response = student_api.get('/certificates/')
    assert response.status_code == 200
    assert response.json()['count'] == 1

    response = other_student_api.get('/certificates/')
    assert response.json()['count'] == 0

    response = anonymous_api.get('/certificates/')
    assert response.status_code == 401

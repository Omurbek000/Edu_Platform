import pytest

from inst.models import Student, Teacher, UserProfile

pytestmark = pytest.mark.django_db

PASSWORD = 'StrongPass123!'


def test_register_cannot_set_admin_role(anonymous_api):
    response = anonymous_api.post('/register/', {
        'username': 'hacker',
        'email': 'hacker@example.com',
        'password': PASSWORD,
        'password2': PASSWORD,
        'full_name': 'Hacker',
        'role': 'Admin',
    }, format='json')

    assert response.status_code == 201
    assert response.json()['user']['role'] == 'Client'
    assert UserProfile.objects.get(username='hacker').role == 'Client'


def test_register_password_mismatch(anonymous_api):
    response = anonymous_api.post('/register/', {
        'username': 'user1',
        'email': 'user1@example.com',
        'password': PASSWORD,
        'password2': 'OtherPass123!',
        'full_name': 'User One',
    }, format='json')

    assert response.status_code == 400
    assert 'password' in response.json()


def test_register_weak_password(anonymous_api):
    response = anonymous_api.post('/register/', {
        'username': 'weak',
        'email': 'weak@example.com',
        'password': '12345678',
        'password2': '12345678',
        'full_name': 'Weak',
    }, format='json')

    assert response.status_code == 400
    assert 'password' in response.json()


def test_teacher_register_creates_profile(anonymous_api):
    response = anonymous_api.post('/register/teacher/', {
        'username': 'newteacher',
        'email': 'newteacher@example.com',
        'password': PASSWORD,
        'password2': PASSWORD,
        'full_name': 'New Teacher',
        'bio': 'bio',
        'experience': 5,
    }, format='json')

    assert response.status_code == 201
    assert response.json()['user']['role'] == 'Teacher'
    assert Teacher.objects.filter(teacher__username='newteacher').exists()


def test_student_register_creates_profile(anonymous_api):
    response = anonymous_api.post('/register/student/', {
        'username': 'newstudent',
        'email': 'newstudent@example.com',
        'password': PASSWORD,
        'password2': PASSWORD,
        'full_name': 'New Student',
    }, format='json')

    assert response.status_code == 201
    assert response.json()['user']['role'] == 'Client'
    assert Student.objects.filter(student__username='newstudent').exists()


def test_login_returns_tokens(anonymous_api, student_user):
    response = anonymous_api.post('/login/', {
        'username': student_user.username,
        'password': PASSWORD,
    }, format='json')

    assert response.status_code == 200
    body = response.json()
    assert body['access']
    assert body['refresh']
    assert body['user']['role'] == 'Client'


def test_login_wrong_password(anonymous_api, student_user):
    response = anonymous_api.post('/login/', {
        'username': student_user.username,
        'password': 'WrongPass123!',
    }, format='json')

    assert response.status_code == 400


def test_logout_blacklists_refresh_token(anonymous_api, student_user):
    tokens = anonymous_api.post('/login/', {
        'username': student_user.username,
        'password': PASSWORD,
    }, format='json').json()

    anonymous_api.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    response = anonymous_api.post('/logout/', {
        'refresh': tokens['refresh'],
    }, format='json')

    assert response.status_code == 205

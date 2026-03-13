import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_creation_utilisateur_etudiant():
    user = User.objects.create_user(username='etudiant1', password='test1234', role='etudiant')
    assert user.is_etudiant is True
    assert user.is_professeur is False


@pytest.mark.django_db
def test_creation_utilisateur_professeur():
    user = User.objects.create_user(username='prof1', password='test1234', role='professeur')
    assert user.is_professeur is True
    assert user.is_etudiant is False


@pytest.mark.django_db
def test_register_api(client):
    response = client.post('/api/auth/register/', {
        'username': 'newuser',
        'email': 'new@esmt.sn',
        'password': 'password123',
        'password2': 'password123',
        'role': 'etudiant',
    }, content_type='application/json')
    assert response.status_code == 201


@pytest.mark.django_db
def test_login_jwt(client):
    User.objects.create_user(username='testuser', password='test1234')
    response = client.post('/api/token/', {
        'username': 'testuser',
        'password': 'test1234',
    }, content_type='application/json')
    assert response.status_code == 200
    assert 'access' in response.json()
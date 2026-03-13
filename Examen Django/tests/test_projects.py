import pytest
from django.contrib.auth import get_user_model
from projects.models import Project

User = get_user_model()


@pytest.fixture
def creator(db):
    return User.objects.create_user(username='creator', password='test1234', role='professeur')


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username='other', password='test1234', role='etudiant')


@pytest.fixture
def project(db, creator):
    return Project.objects.create(title='Projet Test', created_by=creator)


@pytest.mark.django_db
def test_creer_projet(creator):
    p = Project.objects.create(title='Mon Projet', created_by=creator)
    assert p.title == 'Mon Projet'
    assert p.is_creator(creator) is True


@pytest.mark.django_db
def test_non_createur_ne_peut_pas_modifier(client, creator, other_user, project):
    client.force_login(other_user)
    response = client.post(f'/projects/{project.pk}/edit/', {'title': 'Hack'})
    assert response.status_code == 403


@pytest.mark.django_db
def test_ajouter_membre(project, other_user):
    project.members.add(other_user)
    assert project.is_member(other_user) is True


@pytest.mark.django_db
def test_retirer_membre(project, other_user):
    project.members.add(other_user)
    project.members.remove(other_user)
    assert project.is_member(other_user) is False
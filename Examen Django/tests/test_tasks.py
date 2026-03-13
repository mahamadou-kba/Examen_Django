import pytest
from django.utils import timezone
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from projects.models import Project
from tasks.models import Task
from tasks.views import calculer_stats

User = get_user_model()


@pytest.fixture
def professeur(db):
    return User.objects.create_user(username='prof', password='test1234', role='professeur')


@pytest.fixture
def etudiant(db):
    return User.objects.create_user(username='etu', password='test1234', role='etudiant')


@pytest.fixture
def projet(db, professeur):
    return Project.objects.create(title='Projet', created_by=professeur)


@pytest.mark.django_db
def test_tache_terminee_a_temps(projet, professeur):
    task = Task.objects.create(
        project=projet,
        title='Tâche test',
        deadline=date.today() + timedelta(days=5),
        status='done',
        created_by=professeur,
        assigned_to=professeur
    )
    assert task.completed_on_time is True


@pytest.mark.django_db
def test_etudiant_ne_peut_pas_assigner_professeur(client, etudiant, professeur):
    projet = Project.objects.create(title='P', created_by=etudiant)
    projet.members.add(professeur)
    client.force_login(etudiant)
    response = client.post('/api/tasks/', {
        'project': projet.pk,
        'title': 'Tâche',
        'deadline': str(date.today() + timedelta(days=3)),
        'status': 'todo',
        'assigned_to_id': professeur.pk,
    }, content_type='application/json')
    assert response.status_code == 400


@pytest.mark.django_db
def test_prime_100_pourcent(projet, professeur):
    for i in range(5):
        Task.objects.create(
            project=projet, title=f'T{i}',
            deadline=date.today() + timedelta(days=10),
            status='done', created_by=professeur,
            assigned_to=professeur, completed_on_time=True,
            year=date.today().year, quarter=1
        )
    stats = calculer_stats(professeur, year=date.today().year, quarter=1)
    assert stats['prime'] == 100000


@pytest.mark.django_db
def test_prime_90_pourcent(projet, professeur):
    for i in range(9):
        Task.objects.create(
            project=projet, title=f'T{i}',
            deadline=date.today() + timedelta(days=10),
            status='done', created_by=professeur,
            assigned_to=professeur, completed_on_time=True,
            year=date.today().year, quarter=2
        )
    Task.objects.create(
        project=projet, title='Late',
        deadline=date.today() - timedelta(days=5),
        status='done', created_by=professeur,
        assigned_to=professeur, completed_on_time=False,
        year=date.today().year, quarter=2
    )
    stats = calculer_stats(professeur, year=date.today().year, quarter=2)
    assert stats['prime'] == 30000


@pytest.mark.django_db
def test_pas_de_prime_moins_de_90(projet, professeur):
    for i in range(5):
        Task.objects.create(
            project=projet, title=f'T{i}',
            deadline=date.today() - timedelta(days=5),
            status='done', created_by=professeur,
            assigned_to=professeur, completed_on_time=False,
            year=date.today().year, quarter=3
        )
    stats = calculer_stats(professeur, year=date.today().year, quarter=3)
    assert stats['prime'] == 0
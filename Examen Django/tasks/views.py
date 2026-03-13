
# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Task
from .forms import TaskForm, TaskStatusForm
from .serializers import TaskSerializer, TaskCreateSerializer, StatsSerializer
from projects.models import Project
from accounts.models import CustomUser


def calculer_stats(user, year=None, quarter=None):
    """Calcule les statistiques et la prime d'un utilisateur."""
    tasks = Task.objects.filter(assigned_to=user)
    if year:
        tasks = tasks.filter(year=year)
    if quarter:
        tasks = tasks.filter(quarter=quarter)

    total = tasks.count()
    done = tasks.filter(status='done').count()
    on_time = tasks.filter(status='done', completed_on_time=True).count()

    completion_rate = round((done / total * 100), 2) if total > 0 else 0
    on_time_rate = round((on_time / total * 100), 2) if total > 0 else 0

    prime = 0
    if user.is_professeur:
        if on_time_rate == 100:
            prime = 100000
        elif on_time_rate >= 90:
            prime = 30000

    return {
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'total_tasks': total,
        'done_tasks': done,
        'on_time_tasks': on_time,
        'completion_rate': completion_rate,
        'on_time_rate': on_time_rate,
        'prime': prime,
        'quarter': quarter,
        'year': year,
    }


# ─────────────────────────────────────────────
# VUES DJANGO TEMPLATES
# ─────────────────────────────────────────────

@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut ajouter des tâches.")
    if request.method == 'POST':
        form = TaskForm(request.POST, project=project, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, 'Tâche créée.')
            return redirect('projects:detail', pk=project_pk)
    else:
        form = TaskForm(project=project, user=request.user)
    return render(request, 'tasks/form.html', {
        'form': form, 'project': project, 'title': 'Nouvelle tâche'
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project

    # Permission : créateur du projet ou utilisateur assigné (seulement son statut)
    is_creator = project.is_creator(request.user)
    is_assigned = task.assigned_to == request.user

    if not is_creator and not is_assigned:
        return HttpResponseForbidden("Permission refusée.")

    if request.method == 'POST':
        if is_creator:
            form = TaskForm(request.POST, instance=task, project=project, user=request.user)
        else:
            # Assigné : seulement le statut
            form = TaskStatusForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tâche mise à jour.')
            return redirect('projects:detail', pk=project.pk)
    else:
        if is_creator:
            form = TaskForm(instance=task, project=project, user=request.user)
        else:
            form = TaskStatusForm(instance=task)

    return render(request, 'tasks/form.html', {
        'form': form, 'project': project,
        'title': 'Modifier la tâche', 'task': task,
        'is_creator': is_creator,
    })


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut supprimer des tâches.")
    if request.method == 'POST':
        project_pk = project.pk
        task.delete()
        messages.success(request, 'Tâche supprimée.')
        return redirect('projects:detail', pk=project_pk)
    return render(request, 'tasks/form.html', {'task': task, 'delete_confirm': True})


@login_required
def stats_view(request):
    users = CustomUser.objects.all()
    year = request.GET.get('year')
    quarter = request.GET.get('quarter')
    stats_list = []
    for user in users:
        stats_list.append(calculer_stats(
            user,
            year=int(year) if year else None,
            quarter=int(quarter) if quarter else None
        ))
    import datetime
    current_year = datetime.date.today().year
    years_choices = []
    for y in range(2020, current_year + 1):
        years_choices.append({
            'value': y,
            'selected': str(y) == str(year)
        })

    quarters_choices = [
        {'value': 1, 'label': 'T1 (Jan-Mar)', 'selected': str(quarter) == '1'},
        {'value': 2, 'label': 'T2 (Avr-Jun)', 'selected': str(quarter) == '2'},
        {'value': 3, 'label': 'T3 (Jul-Sep)', 'selected': str(quarter) == '3'},
        {'value': 4, 'label': 'T4 (Oct-Déc)', 'selected': str(quarter) == '4'},
    ]

    return render(request, 'tasks/stats.html', {
        'stats_list': stats_list,
        'years_choices': years_choices,
        'quarters_choices': quarters_choices,
    })


# ─────────────────────────────────────────────
# VUES API REST
# ─────────────────────────────────────────────

class TaskListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TaskCreateSerializer
        return TaskSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Task.objects.filter(project__created_by=user) | \
             Task.objects.filter(project__members=user)
        qs = qs.distinct()

        # Filtres
        project_id = self.request.query_params.get('project')
        status_f = self.request.query_params.get('status')
        assigned_id = self.request.query_params.get('assigned_to')
        year = self.request.query_params.get('year')
        quarter = self.request.query_params.get('quarter')

        if project_id:
            qs = qs.filter(project__id=project_id)
        if status_f:
            qs = qs.filter(status=status_f)
        if assigned_id:
            qs = qs.filter(assigned_to__id=assigned_id)
        if year:
            qs = qs.filter(year=year)
        if quarter:
            qs = qs.filter(quarter=quarter)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class TaskDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return (Task.objects.filter(project__created_by=user) |
                Task.objects.filter(project__members=user)).distinct()

    def update(self, request, *args, **kwargs):
        task = self.get_object()
        user = request.user
        is_creator = task.project.is_creator(user)
        is_assigned = task.assigned_to == user

        if not is_creator and not is_assigned:
            return Response({'error': 'Permission refusée.'},
                            status=status.HTTP_403_FORBIDDEN)

        # Assigné : seulement le statut
        if not is_creator and is_assigned:
            allowed = {'status'}
            for key in request.data:
                if key not in allowed:
                    return Response(
                        {'error': 'Vous pouvez uniquement modifier le statut.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        task = self.get_object()
        if not task.project.is_creator(request.user):
            return Response({'error': 'Permission refusée.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class StatsAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        year = request.query_params.get('year')
        quarter = request.query_params.get('quarter')
        user_id = request.query_params.get('user_id')

        if user_id:
            users = CustomUser.objects.filter(pk=user_id)
        else:
            users = CustomUser.objects.filter(role='professeur')

        stats_list = []
        for user in users:
            stats_list.append(calculer_stats(
                user,
                year=int(year) if year else None,
                quarter=int(quarter) if quarter else None
            ))
        return Response(stats_list)
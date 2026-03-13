
# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Project
from .forms import ProjectForm, AddMemberForm
from .serializers import ProjectSerializer
from accounts.models import CustomUser
from accounts.serializers import UserSerializer


# ─────────────────────────────────────────────
# VUES DJANGO TEMPLATES
# ─────────────────────────────────────────────

@login_required
def project_list(request):
    owned = Project.objects.filter(created_by=request.user)
    member = request.user.member_projects.exclude(created_by=request.user)
    return render(request, 'projects/list.html', {
        'owned_projects': owned,
        'member_projects': member,
    })


@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            messages.success(request, 'Projet créé avec succès.')
            return redirect('projects:detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/form.html', {'form': form, 'title': 'Nouveau projet'})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_member(request.user):
        return HttpResponseForbidden("Accès interdit.")
    add_member_form = AddMemberForm()
    tasks = project.tasks.all()
    status_filter = request.GET.get('status')
    user_filter = request.GET.get('user')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if user_filter:
        tasks = tasks.filter(assigned_to__id=user_filter)
    return render(request, 'projects/detail.html', {
        'project': project,
        'tasks': tasks,
        'add_member_form': add_member_form,
        'is_creator': project.is_creator(request.user),
        'status_filter': status_filter,
        'user_filter': user_filter,
        'members': project.members.all(),
    })


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut modifier ce projet.")
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Projet modifié.')
            return redirect('projects:detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/form.html', {'form': form, 'title': 'Modifier le projet'})


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut supprimer ce projet.")
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Projet supprimé.')
        return redirect('projects:list')
    return render(request, 'projects/confirm_delete.html', {'project': project})


@login_required
def add_member(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut gérer les membres.")
    if request.method == 'POST':
        form = AddMemberForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            project.members.add(user)
            messages.success(request, f'{user.username} ajouté au projet.')
    return redirect('projects:detail', pk=pk)


@login_required
def remove_member(request, pk, user_id):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        return HttpResponseForbidden("Seul le créateur peut gérer les membres.")
    user = get_object_or_404(CustomUser, pk=user_id)
    project.members.remove(user)
    messages.success(request, f'{user.username} retiré du projet.')
    return redirect('projects:detail', pk=pk)


# ─────────────────────────────────────────────
# VUES API REST
# ─────────────────────────────────────────────

class ProjectListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(Q(created_by=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ProjectDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(
            created_by=user
        ) | Project.objects.filter(members=user)

    def update(self, request, *args, **kwargs):
        project = self.get_object()
        if project.created_by != request.user:
            return Response({'error': 'Seul le créateur peut modifier ce projet.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        if project.created_by != request.user:
            return Response({'error': 'Seul le créateur peut supprimer ce projet.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


class ProjectMembersAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if not project.is_member(request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)
        return Response(UserSerializer(project.members.all(), many=True).data)

    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if project.created_by != request.user:
            return Response({'error': 'Permission refusée.'}, status=status.HTTP_403_FORBIDDEN)
        user_id = request.data.get('user_id')
        user = get_object_or_404(CustomUser, pk=user_id)
        project.members.add(user)
        return Response({'message': f'{user.username} ajouté.'})

    def delete(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if project.created_by != request.user:
            return Response({'error': 'Permission refusée.'}, status=status.HTTP_403_FORBIDDEN)
        user_id = request.data.get('user_id')
        user = get_object_or_404(CustomUser, pk=user_id)
        project.members.remove(user)
        return Response({'message': f'{user.username} retiré.'})
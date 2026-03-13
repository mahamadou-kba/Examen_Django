from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('project/<int:project_pk>/new/', views.task_create, name='create'),
    path('<int:pk>/edit/', views.task_edit, name='edit'),
    path('<int:pk>/delete/', views.task_delete, name='delete'),
    path('stats/', views.stats_view, name='stats'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('', views.TaskListCreateAPIView.as_view(), name='api-task-list'),
    path('<int:pk>/', views.TaskDetailAPIView.as_view(), name='api-task-detail'),
    path('stats/', views.StatsAPIView.as_view(), name='api-stats'),
]
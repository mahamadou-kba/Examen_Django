from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProjectListCreateAPIView.as_view(), name='api-project-list'),
    path('<int:pk>/', views.ProjectDetailAPIView.as_view(), name='api-project-detail'),
    path('<int:pk>/members/', views.ProjectMembersAPIView.as_view(), name='api-project-members'),
]
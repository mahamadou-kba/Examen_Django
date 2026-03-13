from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterAPIView.as_view(), name='api-register'),
    path('me/', views.MeAPIView.as_view(), name='api-me'),
    path('profile/', views.ProfileAPIView.as_view(), name='api-profile'),
    path('change-password/', views.ChangePasswordAPIView.as_view(), name='api-change-password'),
    path('users/', views.UsersListAPIView.as_view(), name='api-users-list'),
]
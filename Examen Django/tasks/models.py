
# Create your models here.
from django.db import models
from django.conf import settings
from django.utils import timezone
from projects.models import Project


class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'À faire'),
        ('in_progress', 'En cours'),
        ('done', 'Terminé'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_tasks'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_tasks'
    )
    # Statistiques
    quarter = models.IntegerField(null=True, blank=True)
    year = models.IntegerField(null=True, blank=True)
    completed_on_time = models.BooleanField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['deadline']

    def __str__(self):
        return f"{self.title} [{self.get_status_display()}]"

    def save(self, *args, **kwargs):
        if self.deadline:
            self.year = self.deadline.year
            self.quarter = (self.deadline.month - 1) // 3 + 1
        if self.status == 'done':
            if self.completed_on_time is None:
                today = timezone.now().date()
                self.completed_on_time = today <= self.deadline
        else:
            self.completed_on_time = None
        super().save(*args, **kwargs)
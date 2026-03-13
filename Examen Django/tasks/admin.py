
# Register your models here.
from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'assigned_to', 'deadline',
                    'quarter', 'year', 'completed_on_time']
    list_filter = ['status', 'quarter', 'year', 'assigned_to__role']
    search_fields = ['title', 'description']
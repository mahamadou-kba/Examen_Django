import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion.settings')
django.setup()

from tasks.models import Task
from accounts.models import CustomUser
from tasks.views import calculer_stats

with open('debug_output.txt', 'w', encoding='utf-8') as f:
    f.write("--- All Tasks in DB ---\n")
    all_tasks = Task.objects.all()
    f.write(f"Total tasks count: {all_tasks.count()}\n")
    for t in all_tasks:
        f.write(f"Task: {t.title}, AssignedTo: {t.assigned_to}, Status: {t.status}, Creator: {t.created_by}\n")

    f.write("\n--- All Users ---\n")
    for u in CustomUser.objects.all():
        f.write(f"User: {u.username}, Role: {u.role}, ID: {u.id}\n")

    username = 'etudiant'
    try:
        user = CustomUser.objects.get(username=username)
        f.write(f"\n--- Stats for {username} ---\n")
        f.write(f"Role: {user.role}, ID: {user.id}\n")
        stats = calculer_stats(user)
        f.write(f"Calculated stats: {stats}\n")
    except CustomUser.DoesNotExist:
        f.write(f"\nUser {username} not found.\n")

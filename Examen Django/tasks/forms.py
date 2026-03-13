from django import forms
from .models import Task
from accounts.models import CustomUser


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'deadline', 'status', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'assigned_to': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, project=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if project:
            # Seuls les membres du projet peuvent être assignés
            members_qs = project.members.all()
            # Règle : les étudiants NE PEUVENT PAS assigner un professeur
            if user and user.is_etudiant:
                members_qs = members_qs.filter(role='etudiant')
            self.fields['assigned_to'].queryset = members_qs
        else:
            self.fields['assigned_to'].queryset = CustomUser.objects.none()


class TaskStatusForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
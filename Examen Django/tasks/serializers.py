from rest_framework import serializers
from .models import Task
from accounts.serializers import UserSerializer
from projects.serializers import ProjectSerializer


class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        source='assigned_to',
        queryset=__import__('accounts').models.CustomUser.objects.all(),
        required=False,
        allow_null=True
    )
    created_by = UserSerializer(read_only=True)
    project_title = serializers.CharField(source='project.title', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'project', 'project_title', 'title', 'description',
            'deadline', 'status', 'assigned_to', 'assigned_to_id',
            'created_by', 'quarter', 'year', 'completed_on_time',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'quarter', 'year',
                            'completed_on_time', 'created_at', 'updated_at']

    def validate(self, data):
        request = self.context.get('request')
        assigned_to = data.get('assigned_to')
        # Règle : étudiant ne peut pas assigner un professeur
        if request and request.user.is_etudiant and assigned_to:
            if assigned_to.is_professeur:
                raise serializers.ValidationError(
                    "Un étudiant ne peut pas assigner un professeur à une tâche."
                )
        return data


class TaskCreateSerializer(serializers.ModelSerializer):
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        source='assigned_to',
        queryset=__import__('accounts').models.CustomUser.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Task
        fields = ['project', 'title', 'description', 'deadline', 'status', 'assigned_to_id']

    def validate(self, data):
        request = self.context.get('request')
        project = data.get('project')
        assigned_to = data.get('assigned_to')

        # Seul le créateur peut ajouter des tâches
        if project and request and project.created_by != request.user:
            raise serializers.ValidationError(
                "Seul le créateur du projet peut ajouter des tâches."
            )
        # Étudiant ne peut pas assigner un professeur
        if request and request.user.is_etudiant and assigned_to:
            if assigned_to.is_professeur:
                raise serializers.ValidationError(
                    "Un étudiant ne peut pas assigner un professeur."
                )
        return data


class StatsSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    username = serializers.CharField()
    role = serializers.CharField()
    total_tasks = serializers.IntegerField()
    done_tasks = serializers.IntegerField()
    on_time_tasks = serializers.IntegerField()
    completion_rate = serializers.FloatField()
    on_time_rate = serializers.FloatField()
    prime = serializers.IntegerField()
    quarter = serializers.IntegerField(allow_null=True)
    year = serializers.IntegerField(allow_null=True)
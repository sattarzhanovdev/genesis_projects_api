from rest_framework import serializers
from .models import Project, Task, Subtask

# core/serializers.py
from rest_framework import serializers
from .models import Project, Task, Subtask

class SubtaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subtask
        fields = ("id", "text", "done", "order")

    def validate_order(self, v):
        # на всякий случай приводим к int и не даём уходить в минус
        try:
            v = int(v)
        except Exception:
            v = 0
        return max(0, v)

class TaskSerializer(serializers.ModelSerializer):
    subtasks = SubtaskSerializer(many=True, required=False)
    project_title = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = (
            "id","title","project","project_title","desc","due","priority",
            "status","estimate","created_at","subtasks",
        )
        read_only_fields = ("created_at",)

    def get_project_title(self, obj):
        return obj.project.title if obj.project else ""

    def create(self, validated_data):
        subs = validated_data.pop("subtasks", [])
        task = super().create(validated_data)
        for i, s in enumerate(subs):
            # НЕ передаём order дважды
            order = s.get("order", i)
            Subtask.objects.create(task=task, text=s.get("text",""), done=bool(s.get("done")), order=order)
        return task

    def update(self, instance, validated_data):
        subs = validated_data.pop("subtasks", None)
        task = super().update(instance, validated_data)
        if subs is not None:
            instance.subtasks.all().delete()
            for i, s in enumerate(subs):
                order = s.get("order", i)
                Subtask.objects.create(task=instance, text=s.get("text",""), done=bool(s.get("done")), order=order)
        return task

class ProjectSerializer(serializers.ModelSerializer):
    tasks_count = serializers.IntegerField(read_only=True)
    class Meta:
        model = Project
        fields = (
            "id","title","client","desc","due","priority",
            "status","progress","created_at","tasks_count"
        )
        read_only_fields = ("created_at","tasks_count")
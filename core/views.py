from django.db.models import Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Project, Task, Subtask
from .serializers import ProjectSerializer, TaskSerializer, SubtaskSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().annotate(tasks_count=Count("tasks"))
    serializer_class = ProjectSerializer
    filter_backends = []  # Поиск/сортировка через DRF global settings
    search_fields = ["title", "client", "desc"]
    ordering_fields = ["created_at", "due", "progress"]
    ordering = ["-created_at"]

    @action(detail=True, methods=["patch"])
    def set_progress(self, request, pk=None):
        project = self.get_object()
        progress = int(request.data.get("progress", project.progress))
        progress = max(0, min(100, progress))
        project.progress = progress
        project.save(update_fields=["progress"])
        return Response(ProjectSerializer(project).data)

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.select_related("project").prefetch_related("subtasks").all()
    serializer_class = TaskSerializer
    search_fields = ["title", "desc", "project__title"]
    ordering_fields = ["created_at", "due", "priority"]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = super().get_queryset()
        # простые фильтры: ?project=<id or title>&priority=high&status=inprogress
        p = self.request.query_params
        project = p.get("project")
        if project:
            if project.isdigit():
                qs = qs.filter(project_id=int(project))
            else:
                qs = qs.filter(project__title__iexact=project)
        prio = p.get("priority")
        if prio:
            qs = qs.filter(priority=prio)
        status = p.get("status")
        if status:
            qs = qs.filter(status=status)
        return qs

    @action(detail=True, methods=["patch"])
    def move(self, request, pk=None):
        """PATCH /api/tasks/{id}/move/  body: {"status":"done"}"""
        task = self.get_object()
        status = request.data.get("status")
        if status in dict(Task._meta.get_field("status").choices):
            task.status = status
            task.save(update_fields=["status"])
        return Response(TaskSerializer(task).data)

class SubtaskViewSet(viewsets.ModelViewSet):
    queryset = Subtask.objects.select_related("task").all()
    serializer_class = SubtaskSerializer
    ordering = ["order", "id"]

    def get_queryset(self):
        qs = super().get_queryset()
        task_id = self.request.query_params.get("task")
        if task_id:
            qs = qs.filter(task_id=task_id)
        return qs
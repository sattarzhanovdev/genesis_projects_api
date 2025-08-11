from django.contrib import admin
from .models import Project, Task, Subtask

class SubtaskInline(admin.TabularInline):
    model = Subtask
    extra = 0

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "priority", "status", "due", "created_at")
    list_filter = ("priority", "status", "project")
    search_fields = ("title", "desc")
    inlines = [SubtaskInline]

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "client", "priority", "status", "progress", "due", "created_at")
    list_filter = ("priority", "status")
    search_fields = ("title", "client", "desc")

admin.site.register(Subtask)
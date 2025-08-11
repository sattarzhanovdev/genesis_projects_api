from django.db import models

class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        abstract = True
        ordering = ("-created_at",)

PRIORITY_CHOICES = (
    ("high", "High"),
    ("med", "Medium"),
    ("low", "Low"),
)

STATUS_CHOICES = (
    ("backlog", "Backlog"),
    ("inprogress", "In Progress"),
    ("done", "Done"),
)

class Project(TimeStamped):
    title = models.CharField(max_length=200)
    client = models.CharField(max_length=200, blank=True, default="")
    desc = models.TextField(blank=True, default="")
    due = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="med")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="inprogress")
    progress = models.PositiveIntegerField(default=0)  # 0..100

    def __str__(self):
        return self.title

class Task(TimeStamped):
    title = models.CharField(max_length=200)
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="tasks")
    desc = models.TextField(blank=True, default="")
    due = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="med")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="inprogress")
    estimate = models.DecimalField(max_digits=6, decimal_places=2, default=0)  # часы

    def __str__(self):
        return self.title

class Subtask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="subtasks")
    text = models.CharField(max_length=300)
    done = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "id")

    def __str__(self):
        return f"{self.text} ({'done' if self.done else 'todo'})"
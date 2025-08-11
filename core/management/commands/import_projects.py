import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from core.models import Project, Task, Subtask

PRIORITIES = {"high", "med", "low"}
STATUSES = {"backlog", "inprogress", "done"}

class Command(BaseCommand):
    help = "Импорт задач из tasks.json (привязка к проектам по названию)"

    def add_arguments(self, parser):
        parser.add_argument("--file", default="tasks.json", help="Путь к JSON (по умолчанию tasks.json)")
        parser.add_argument("--create-missing-projects", action="store_true",
                            help="Создавать проекты, если не найдены по названию")

    @transaction.atomic
    def handle(self, *args, **opts):
        path = opts["file"]
        create_missing = opts["create_missing_projects"]
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        imported = 0
        for item in data:
            title = item["title"].strip()
            proj_title = (item.get("project") or "").strip()

            # находим или создаём проект по названию
            project = None
            if proj_title:
                project = Project.objects.filter(title__iexact=proj_title).first()
                if not project and create_missing:
                    project = Project.objects.create(title=proj_title)

            # нормализация полей
            due = None
            if item.get("due"):
                try:
                    due = datetime.strptime(item["due"], "%Y-%m-%d").date()
                except ValueError:
                    pass

            priority = item.get("priority", "med")
            if priority not in PRIORITIES: priority = "med"

            status = item.get("status", "backlog")
            if status not in STATUSES: status = "backlog"

            estimate = float(item.get("estimate") or 0)

            # апсерт по (title, project)
            task, created = Task.objects.update_or_create(
                title=title,
                project=project,
                defaults={
                    "desc": item.get("desc", ""),
                    "due": due,
                    "priority": priority,
                    "status": status,
                    "estimate": estimate,
                },
            )

            # подзадачи: пересобираем список
            task.subtasks.all().delete()
            subs = item.get("subtasks") or []
            for i, s in enumerate(subs):
                Subtask.objects.create(
                    task=task,
                    text=s.get("text", "").strip(),
                    done=bool(s.get("done")),
                    order=i,
                )

            # при необходимости перенесём createdAt из JSON (обходит auto_now_add)
            created_at_ms = item.get("createdAt")
            if created_at_ms:
                try:
                    dt = datetime.utcfromtimestamp(int(created_at_ms) / 1000.0)
                    # прямое обновление поля
                    Task.objects.filter(pk=task.pk).update(created_at=dt)
                except Exception:
                    pass

            imported += 1

        self.stdout.write(self.style.SUCCESS(f"Импортировано задач: {imported}"))
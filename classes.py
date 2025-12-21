import json
from dataclasses import dataclass
from typing import List

@dataclass
class Task:
    title: str
    description: str
    due_date: str  # формат: 'YYYY-MM-DD'

class TaskManager:
    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename
        self.tasks: List[Task] = []
        self.load_from_file()

    def add_task(self, task: Task) -> None:
        self.tasks.append(task)
        self.save_to_file()

    def delete_task(self, index: int) -> None:
        if 0 <= index < len(self.tasks):
            del self.tasks[index]
            self.save_to_file()

    def save_to_file(self) -> None:
        data = [
            {"title": t.title, "description": t.description, "due_date": t.due_date}
            for t in self.tasks
        ]
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def load_from_file(self) -> None:
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.tasks = [Task(**item) for item in raw]
        except FileNotFoundError:
            self.tasks = []
        except Exception:
            # если файл битый — не падаем, стартуем с пустым списком
            self.tasks = []

import argparse
import json
import os
from typing import List, Dict


# === ОШИБКИ ПРИЛОЖЕНИЯ ===
class TodoError(Exception):
    """Базовый класс ошибок приложения"""
    pass


class TaskNotFoundError(TodoError):
    """Задача не найдена"""
    def __init__(self, task_id):
        super().__init__(f"Task with ID {task_id} not found")


# === РАБОТА С ФАЙЛАМИ ===
class Storage:
    def __init__(self, filename: str = "tasks.json"):
        self.filename = filename

    def load(self) -> List[Dict]:
        """Загрузить задачи из файла"""
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save(self, data: List[Dict]):
        """Сохранить задачи в файл"""
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


# === БИЗНЕС-ЛОГИКА ===
class TodoManager:
    def __init__(self):
        self.storage = Storage()
        self.tasks = self.storage.load()

    def add_task(self, text: str) -> int:
        """Добавить задачу, вернуть её ID"""
        task_id = len(self.tasks) + 1
        task = {
            "id": task_id,
            "text": text,
            "done": False
        }
        self.tasks.append(task)
        self.storage.save(self.tasks)
        return task_id

    def get_tasks(self) -> List[Dict]:
        """Получить список всех задач"""
        return self.tasks

    def complete_task(self, task_id: int):
        """Отметить задачу выполненной"""
        for task in self.tasks:
            if task["id"] == task_id:
                task["done"] = True
                self.storage.save(self.tasks)
                return
        raise TaskNotFoundError(task_id)

    def delete_task(self, task_id: int):
        """Удалить задачу по ID"""
        for i, task in enumerate(self.tasks):
            if task["id"] == task_id:
                del self.tasks[i]
                self.storage.save(self.tasks)
                return
        raise TaskNotFoundError(task_id)


# === ИНТЕРФЕЙС КОМАНДНОЙ СТРОКИ (CLI) ===
def main():
    parser = argparse.ArgumentParser(description="Todo list CLI utility")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Команда add: добавить задачу
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("text", help="Task text")

    # Команда list: показать все задачи
    subparsers.add_parser("list", help="List all tasks")

    # Команда complete: отметить задачу выполненной
    complete_parser = subparsers.add_parser("complete", help="Mark task as done")
    complete_parser.add_argument("task_id", type=int, help="Task ID")

    # Команда delete: удалить задачу
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", type=int, help="Task ID")

    args = parser.parse_args()
    manager = TodoManager()

    try:
        if args.command == "add":
            task_id = manager.add_task(args.text)
            print(f"Added task #{task_id}: {args.text}")
        elif args.command == "list":
            tasks = manager.get_tasks()
            if not tasks:
                print("No tasks found.")
            else:
                print("Your tasks:")
                for task in tasks:
                    status = "✓" if task["done"] else "○"
                    print(f" #{task['id']}. {task['text']} [{status}]")
        elif args.command == "complete":
            manager.complete_task(args.task_id)
            print(f"Task #{args.task_id} marked as done!")
        elif args.command == "delete":
            manager.delete_task(args.task_id)
            print(f"Task #{args.task_id} deleted!")
    except TaskNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()

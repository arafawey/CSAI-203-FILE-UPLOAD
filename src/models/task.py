from datetime import datetime, timedelta
from data import tasks


def get_task(task_id):
    return tasks.get(task_id)


def delete_task(task_id):
    tasks.pop(task_id, None)


def get_tasks(search=""):
    return {task_id: task for task_id, task in tasks.items() if search.lower() in task["title"].lower()}


def toggle_complete(task_id):
    task = tasks[task_id]
    task["is_completed"] = not task["is_completed"]
    task["stage"] = "Done" if task["is_completed"] else "In Progress"


def change_stage(task_id, stage):
    tasks[task_id]["stage"] = stage
    tasks[task_id]["is_completed"] = stage == "Done"


def get_due_reminders():
    now = datetime.now()
    due = []
    for task in tasks.values():
        if task.get("reminder") and task["due_date"] and task["due_time"] and not task["is_completed"]:
            deadline = datetime.strptime(task["due_date"] + " " + task["due_time"], "%Y-%m-%d %H:%M")
            if deadline - timedelta(minutes=task["reminder"]) <= now < deadline:
                due.append(task)
    return due


def create_task(form):
    task_id = max(tasks, default=0) + 1
    tasks[task_id] = {
        "id": task_id,
        "title": form["title"],
        "description": form["description"],
        "due_date": form["due_date"],
        "due_time": form["due_time"],
        "priority": form["priority"],
        "assigned_to": form.get("assigned_to", ""),
        "stage": "To Do",
        "is_completed": False,
    }


def update_task(task_id, form):
    tasks[task_id].update(
        {
            "title": form["title"],
            "description": form["description"],
            "due_date": form["due_date"],
            "due_time": form["due_time"],
            "priority": form["priority"],
            "assigned_to": form.get("assigned_to", ""),
        }
    )

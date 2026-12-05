from data import tasks
def get_task(task_id):
    return tasks.get(task_id)
def get_tasks():
    return tasks
def create_task(form):
    task_id= max(tasks,default=0)+1
    tasks[task_id] = {
        "id": task_id,
        "title": form["title"],
        "description": form["description"],
        "due_date": form["due_date"],
        "due_time": form["due_time"],
        "priority": form["priority"],
        "assigned_to":form.get("assigned_to",""),
        "stage":"To Do",
        "is_completed": False,
    }
def update_task(task_id,form):
    tasks[task_id].update(
        {
            "title": form["title"],
            "description": form["description"],
            "due_date": form["due_date"],
            "due_time": form["due_time"],
            "priority": form["priority"],
            "assigned_to":form.get("assigned_to",""),
        }
    )

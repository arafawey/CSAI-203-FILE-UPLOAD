from data import tasks


def get_task(task_id):
    return tasks.get(task_id)


def delete_task(task_id):
    tasks.pop(task_id, None)

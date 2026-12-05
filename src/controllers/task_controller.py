from flask import Blueprint, render_template, request, redirect
from src.models.task import get_task, delete_task, toggle_complete, change_stage

task_bp = Blueprint("task", __name__)


@task_bp.route("/tasks/<int:task_id>/delete", methods=["GET", "POST"])
def delete(task_id):
    task = get_task(task_id)
    if task is None:
        return redirect("/board")
    if request.method == "POST":
        delete_task(task_id)
        return redirect("/board")
    return render_template("delete_task.html", task=task)


@task_bp.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete(task_id):
    toggle_complete(task_id)
    return redirect("/board")


@task_bp.route("/tasks/<int:task_id>/stage", methods=["POST"])
def stage(task_id):
    change_stage(task_id, request.form["stage"])
    return "", 204

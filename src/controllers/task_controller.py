from flask import Blueprint, render_template, request, redirect
from data import users
from src.models.task import get_task, delete_task, toggle_complete, change_stage, create_task, update_task

task_bp = Blueprint("task", __name__)


@task_bp.route("/tasks/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        if request.form["title"].strip() == "":
            return render_template("task_form.html", heading="New Task", task=request.form, users=users.values(), error="Title is required")
        create_task(request.form)
        return redirect("/board")
    return render_template("task_form.html", heading="New Task", task={"priority": "Medium"}, users=users.values())


@task_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit(task_id):
    task = get_task(task_id)
    if task is None:
        return redirect("/board")
    if request.method == "POST":
        if request.form["title"].strip() == "":
            return render_template("task_form.html", heading="Edit Task", task=request.form, users=users.values(), error="Title is required")
        update_task(task_id, request.form)
        return redirect("/board")
    return render_template("task_form.html", heading="Edit Task", task=task, users=users.values())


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

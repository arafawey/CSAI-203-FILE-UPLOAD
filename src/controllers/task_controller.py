from flask import Blueprint, request, redirect
from src.models.task import toggle_complete, change_stage

task_bp = Blueprint("task", __name__)


@task_bp.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete(task_id):
    toggle_complete(task_id)
    return redirect("/board")


@task_bp.route("/tasks/<int:task_id>/stage", methods=["POST"])
def stage(task_id):
    change_stage(task_id, request.form["stage"])
    return "", 204

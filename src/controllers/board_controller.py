from flask import Blueprint, render_template, request
from src.models.task import get_tasks, get_due_reminders

board_bp = Blueprint("board", __name__, template_folder="templates")


@board_bp.route("/board")
def board():
    search = request.args.get("search", "")
    return render_template("board.html", tasks=get_tasks(search), search=search, reminders=get_due_reminders())

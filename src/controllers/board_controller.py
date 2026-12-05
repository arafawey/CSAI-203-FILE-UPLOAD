from flask import Blueprint, render_template
from src.models.task import get_tasks
board_bp = Blueprint("board", __name__, template_folder="templates")


@board_bp.route("/board")
def board():
    return render_template("board.html", tasks=get_tasks())

from flask import Blueprint, render_template

board_bp = Blueprint("board", __name__, template_folder="templates")


@board_bp.route("/board")
def board():
    return render_template("board.html")

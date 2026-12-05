from flask import Flask, request, redirect, session

app = Flask(
    __name__, template_folder="src/views/templates", static_folder="src/views/static"
)
app.secret_key = "team-kanban-board"


@app.before_request
def require_login():
    if "user_id" not in session and request.endpoint not in ("auth.login", "auth.signup", "static"):
        return redirect("/login")


@app.route("/")
def home():
    return "Home Page"


from src.controllers.board_controller import board_bp
from src.controllers.auth_controller import auth_bp
from src.controllers.task_controller import task_bp

app.register_blueprint(board_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(task_bp)

if __name__ == "__main__":
    app.run(debug=True)

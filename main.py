from flask import Flask

app = Flask(
    __name__, template_folder="src/views/templates", static_folder="src/views/static"
)


@app.route("/")
def home():
    return "Home Page"


from src.controllers.board_controller import board_bp
from src.controllers.task_controller import task_bp

app.register_blueprint(board_bp)
app.register_blueprint(task_bp)

if __name__ == "__main__":
    app.run(debug=True)

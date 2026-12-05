from flask import Blueprint, render_template, request, redirect, session
from src.models.user import find_user_by_email, create_user, check_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = check_user(request.form["email"], request.form["password"])
        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect("/board")
        return render_template("login.html", error="Wrong email or password")
    return render_template("login.html")


@auth_bp.route("/signup", methods=["POST"])
def signup():
    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]
    if find_user_by_email(email):
        return render_template("login.html", signup_error="This email is already used")
    create_user(name, email, password)
    return render_template("login.html", message="Account created, you can sign in now")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")

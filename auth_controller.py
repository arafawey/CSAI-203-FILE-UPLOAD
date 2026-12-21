"""
AuthController (MVC Controller).
Handles Login and Logout.
"""

from flask import flash, redirect, render_template, request, session, url_for
from models.user import find_user_by_email, find_user_by_id


class AuthController:
    def __init__(self, db):
        self.db = db

    # Return the logged-in user, or None
    def get_current_user(self):
        user_id = session.get("user_id")
        if user_id is None:
            return None
        return find_user_by_id(self.db, user_id)

    # Show login page or verify email and password
    def login(self):
        if self.get_current_user() is not None:
            return redirect(url_for("board_page"))

        error = None
        email = ""

        if request.method == "POST":
            email = request.form.get("email", "").strip()
            password = request.form.get("password", "")

            user = find_user_by_email(self.db, email)
            if user is not None and user.check_password(password):
                session["user_id"] = user.id
                session["username"] = user.username
                session["role"] = user.role
                return redirect(url_for("board_page"))
            else:
                error = "Wrong email or password"

        return render_template("login.html", error=error, email=email)

    # Sign out the user
    def logout(self):
        session.clear()
        flash("You have been signed out.")
        return redirect(url_for("login_page"))

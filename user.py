"""
User Model.
Represents a registered user or admin.
Passwords are hashed with SHA-256 before saving to MySQL.
"""

import hashlib


# Convert plain password text into a secure hash
def hash_password(password):
    encoded = password.encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class User:
    def __init__(self, user_id, username, email, password_hash, role="user"):
        self.id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role

    # Check if the entered password matches the saved hash
    def check_password(self, plain_password):
        if plain_password == "":
            return False
        if hash_password(plain_password) == self.password_hash:
            return True
        return False

    # Return True if this user is an admin
    def is_admin(self):
        if self.role == "admin":
            return True
        return False


# Find one user in MySQL by email
def find_user_by_email(db, email):
    clean_email = email.strip().lower()
    row = db.get_one("SELECT * FROM users WHERE LOWER(email) = %s", (clean_email,))
    if row is None:
        return None
    return User(
        row["userID"],
        row["userName"],
        row["email"],
        row["password"],
        row["role"],
    )


# Find one user in MySQL by ID
def find_user_by_id(db, user_id):
    row = db.get_one("SELECT * FROM users WHERE userID = %s", (user_id,))
    if row is None:
        return None
    return User(
        row["userID"],
        row["userName"],
        row["email"],
        row["password"],
        row["role"],
    )


# Get a list of all users in MySQL
def get_all_users(db):
    rows = db.get_all("SELECT * FROM users ORDER BY userID ASC")
    users = []
    for row in rows:
        user = User(
            row["userID"],
            row["userName"],
            row["email"],
            row["password"],
            row["role"],
        )
        users.append(user)
    return users

"""
User Model.
Represents a registered user or admin.
Passwords are securely hashed using Werkzeug (salted PBKDF2/scrypt) before saving to MySQL.
"""

from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password):
    """Convert plain password text into a salted password hash."""
    return generate_password_hash(password)


class User:
    def __init__(self, user_id, username, email, password_hash, role="user"):
        self.id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role

    def check_password(self, plain_password):
        """Return True if the entered password matches the stored hash."""
        if not plain_password:
            return False
        return check_password_hash(self.password_hash, plain_password)

    def is_admin(self):
        """Return True if this user has the admin role."""
        return self.role == "admin"


def find_user_by_email(db, email):
    """Find one user in MySQL by email (case-insensitive)."""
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


def find_user_by_id(db, user_id):
    """Find one user in MySQL by primary key ID."""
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


def get_all_users(db):
    """Return a list of all registered users ordered by ID."""
    rows = db.get_all("SELECT * FROM users ORDER BY userID ASC")
    return [
        User(
            row["userID"],
            row["userName"],
            row["email"],
            row["password"],
            row["role"],
        )
        for row in rows
    ]

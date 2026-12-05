from werkzeug.security import generate_password_hash, check_password_hash
from data import users


def find_user_by_email(email):
    for user in users.values():
        if user["email"] == email:
            return user
    return None


def create_user(name, email, password):
    user_id = len(users) + 1
    users[user_id] = {
        "id": user_id,
        "name": name,
        "email": email,
        "password": generate_password_hash(password),
        "is_admin": False,
    }
    return users[user_id]


def check_user(email, password):
    user = find_user_by_email(email)
    if user and check_password_hash(user["password"], password):
        return user
    return None

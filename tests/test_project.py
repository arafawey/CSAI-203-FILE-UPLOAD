"""
Automated Unit & Integration Tests (pytest + pytest-cov).
Uses a separate MySQL test database (`kanban_test_db`).
Run with:
    pytest --cov=src --cov-report=term-missing
"""

import os
import sys
from datetime import datetime
import pytest

# Add src/ folder so Python can import project modules
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from app import build_app
from models.board import Board
from models.database import DatabaseConnection
from models.factory import EntityFactory
from models.observer import ActivityObserver, ReminderObserver, TaskNotifier
from models.task import Task
from models.user import find_user_by_email, get_all_users


@pytest.fixture
def test_db():
    """Prepare a clean MySQL test database before each test."""
    DatabaseConnection.reset_instance()
    db_name = os.environ.get("TEST_DB_NAME", "kanban_test_db")
    db = DatabaseConnection.get_instance(db_name)

    tables = ["task_tags", "reminders", "tasks", "tags", "activity_logs", "users"]
    for table in tables:
        db.run_sql("DELETE FROM " + table)

    yield db
    DatabaseConnection.reset_instance()


@pytest.fixture
def client():
    """Create a Flask test client connected to the test database."""
    db_name = os.environ.get("TEST_DB_NAME", "kanban_test_db")
    app = build_app(db_name)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client
    DatabaseConnection.reset_instance()


def sign_in(client, email, password):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


# --- 1. Singleton Pattern Tests ---
def test_singleton_database(test_db):
    same_db = DatabaseConnection.get_instance()
    assert same_db is test_db

    test_db.save_setting("demo_key", "1")
    assert test_db.get_setting("demo_key") == "1"
    test_db.save_setting("demo_key", "0")
    assert test_db.get_setting("demo_key") == "0"
    assert test_db.get_setting("missing_key", "default") == "default"


def test_singleton_rejects_invalid_db_name():
    DatabaseConnection.reset_instance()
    with pytest.raises(ValueError):
        DatabaseConnection.get_instance("bad-db; DROP TABLE users;")
    DatabaseConnection.reset_instance()


# --- 2. Factory Pattern Tests ---
def test_factory_saves_user_to_db(test_db):
    factory = EntityFactory(test_db)
    user = factory.create_user("Mona", "mona@example.com", "pass123", "user")

    assert user.id is not None
    assert user.password_hash != "pass123"
    assert user.check_password("pass123") is True
    assert user.check_password("wrong") is False
    assert user.check_password("") is False
    assert user.is_admin() is False

    saved_user = find_user_by_email(test_db, "mona@example.com")
    assert saved_user is not None
    assert saved_user.id == user.id
    assert len(get_all_users(test_db)) == 1


def test_factory_rejects_bad_user_inputs(test_db):
    factory = EntityFactory(test_db)
    factory.create_user("Ali", "ali@example.com", "1234")

    with pytest.raises(ValueError):
        factory.create_user("", "a@b.com", "1234")
    with pytest.raises(ValueError):
        factory.create_user("Bob", "not-an-email", "1234")
    with pytest.raises(ValueError):
        factory.create_user("Bob", "bob@b.com", "12")
    with pytest.raises(ValueError):
        factory.create_user("Bob", "bob@b.com", "1234", "manager")
    with pytest.raises(ValueError):
        factory.create_user("Ali 2", "ali@example.com", "1234")


def test_factory_saves_task_to_db(test_db):
    factory = EntityFactory(test_db)
    task = factory.create_task(
        title="Study MVC",
        desc="Review code",
        status="To Do",
        priority="High",
        due="2026-12-25",
        assignee="Sara Ali",
        tags="Study, Docs, Study",
        due_time="14:00",
        reminder="1 hour before",
    )

    assert task.id is not None
    assert task.tags == ["Study", "Docs"]

    row = test_db.get_one("SELECT * FROM tasks WHERE taskID = %s", (task.id,))
    assert row is not None
    assert row["title"] == "Study MVC"


def test_factory_rejects_bad_task_inputs(test_db):
    factory = EntityFactory(test_db)

    with pytest.raises(ValueError):
        factory.create_task("")
    with pytest.raises(ValueError):
        factory.create_task("Ok", status="Bad")
    with pytest.raises(ValueError):
        factory.create_task("Ok", priority="Bad")
    with pytest.raises(ValueError):
        factory.create_task("Ok", reminder="Bad")
    with pytest.raises(ValueError):
        factory.create_task("Ok", due="25/12/2026")
    with pytest.raises(ValueError):
        factory.create_task("Ok", due="2026-12-25", due_time="25:99")
    with pytest.raises(ValueError):
        factory.create_task("Ok", due=None, reminder="1 hour before")


# --- 3. Task Logic Tests ---
def test_task_class_methods():
    now = datetime(2026, 12, 18, 12, 0)
    t = Task(1, "Old Task", due="2026-12-17", due_time="10:00")

    assert t.is_overdue(now) is True
    assert t.get_deadline_status(now) == "overdue"

    t.toggle_done()
    assert t.completed is True
    assert t.status == "Done"
    assert t.is_overdue(now) is False

    t.toggle_done()
    assert t.completed is False
    assert t.status == "To Do"

    t.change_stage("In Progress")
    assert t.status == "In Progress"
    with pytest.raises(ValueError):
        t.change_stage("WrongStage")

    soon = Task(2, "Soon", due="2026-12-18", due_time="12:30", reminder="1 hour before")
    assert soon.is_due_soon(now) is True
    assert soon.get_deadline_status(now) == "upcoming"

    no_due = Task(3, "No Due")
    assert no_due.get_deadline_status(now) == "none"


# --- 4. Observer Pattern Tests ---
def test_observer_logs_activity(test_db):
    notifier = TaskNotifier()
    obs = ActivityObserver(test_db)
    notifier.add(obs)

    notifier.alert_all("created", Task(1, "Demo"), "Osama")
    assert len(test_db.get_all("SELECT * FROM activity_logs")) == 1

    notifier.remove(obs)
    notifier.alert_all("deleted", Task(1, "Demo"), "Osama")
    assert len(test_db.get_all("SELECT * FROM activity_logs")) == 1


def test_observer_manages_reminders(test_db):
    factory = EntityFactory(test_db)
    task = factory.create_task(
        title="Remind Me",
        due="2026-12-25",
        due_time="10:00",
        reminder="15 minutes before",
    )

    notifier = TaskNotifier()
    notifier.add(ReminderObserver(test_db))

    notifier.alert_all("created", task, "Osama")
    assert len(test_db.get_all("SELECT * FROM reminders WHERE taskID = %s", (task.id,))) == 1

    task.toggle_done()
    notifier.alert_all("completed", task, "Osama")
    assert len(test_db.get_all("SELECT * FROM reminders WHERE taskID = %s", (task.id,))) == 0

    task.toggle_done()
    notifier.alert_all("reopened", task, "Osama")
    assert len(test_db.get_all("SELECT * FROM reminders WHERE taskID = %s", (task.id,))) == 1


# --- 5. Board Model Tests ---
def test_board_operations(test_db):
    board = Board(test_db, seed_demo=True)
    assert len(board.get_all_tasks()) >= 5
    assert len(board.get_reminders()) >= 1

    t = board.add_task(
        "Zebra Task", "Desc", "To Do", "High", "2026-12-20", "Omar Hassan", ["API"], None, "None", "Omar"
    )
    updated = board.update_task(
        t.id, "Alpha Task", "New", "In Progress", "Low", "2026-12-22",
        "Sara Ali", ["API", "Docs"], "15:00", "1 day before", "Sara"
    )
    assert updated.title == "Alpha Task"

    assert len(board.filter_tasks(search="Alpha")) == 1
    assert len(board.filter_tasks(status="In Progress")) >= 1
    assert len(board.filter_tasks(priority="High")) >= 1
    assert len(board.filter_tasks(tag="Docs")) >= 1
    assert len(board.filter_tasks(sort_by="title")) >= 1
    assert len(board.filter_tasks(sort_by="priority")) >= 1

    board.toggle_task(t.id, "Sara")
    assert board.get_task(t.id).completed is True

    board.change_stage(t.id, "To Do", "Sara")
    assert board.get_task(t.id).status == "To Do"

    assert board.delete_task(t.id, "Sara") is True
    assert board.delete_task(99999, "Sara") is False
    assert len(board.get_recent_activity()) > 0
    assert len(board.get_all_tags()) > 0


def test_board_edge_cases(test_db):
    board = Board(test_db, seed_demo=False)
    assert board.get_task(99999) is None
    assert board.toggle_task(99999, "System") is None
    assert board.change_stage(99999, "Done", "System") is None
    assert board.update_task(
        99999, "Title", "Desc", "To Do", "Low", None, None, [], None, "None", "System"
    ) is None

    t = board.add_task("Edge Task", "", "To Do", "Low", None, "System", [])
    with pytest.raises(ValueError):
        board.update_task(t.id, "Edge Task", "", "To Do", "Low", None, "System", [], "99:00", "None")
    with pytest.raises(ValueError):
        board.update_task(t.id, "", "", "To Do", "Low", None, "System", [], None, "None")


# --- 6. Web Routes & Controllers Tests ---
def test_auth_signup_login_logout_routes(client):
    # Ensure test account does not remain from a previous local run
    client.application.db.run_sql("DELETE FROM users WHERE email = %s", ("nour@example.com",))

    # Unauthenticated root redirects to /login
    assert client.get("/", follow_redirects=False).status_code == 302

    # Signup new user
    signup = client.post(
        "/signup",
        data={"name": "Nour", "email": "nour@example.com", "password": "secret"},
    )
    assert signup.status_code == 200
    assert b"Account created" in signup.data

    # Duplicate email rejected
    dup = client.post(
        "/signup",
        data={"name": "Nour2", "email": "nour@example.com", "password": "secret"},
    )
    assert dup.status_code == 400
    assert b"Email already exists" in dup.data

    # Sign in with new account
    logged_in = sign_in(client, "nour@example.com", "secret")
    assert b"Nour" in logged_in.data

    # Authenticated root redirects to /board
    root_res = client.get("/", follow_redirects=False)
    assert root_res.status_code == 302
    assert "/board" in root_res.headers["Location"]

    # Logout clears session
    out = client.get("/logout", follow_redirects=True)
    assert b"signed out" in out.data

    # Clean up created test account
    client.application.db.run_sql("DELETE FROM users WHERE email = %s", ("nour@example.com",))


def test_admin_and_help_routes(client):
    # Not logged in -> redirect
    res = client.get("/board", follow_redirects=False)
    assert res.status_code == 302

    # Wrong password
    bad = sign_in(client, "osama@example.com", "wrong")
    assert b"Wrong email or password" in bad.data

    # Ordinary user blocked from /admin
    sign_in(client, "sara@example.com", "sara123")
    denied = client.get("/admin")
    assert denied.status_code == 403
    assert b"Admins only" in denied.data
    client.get("/logout")

    # Admin allowed on /admin and can toggle settings
    sign_in(client, "osama@example.com", "admin123")
    assert client.get("/admin").status_code == 200
    saved_off = client.post("/admin", data={}, follow_redirects=True)
    assert b"Settings saved" in saved_off.data
    saved_on = client.post("/admin", data={"play_alert_sound": "on"}, follow_redirects=True)
    assert b"Settings saved" in saved_on.data

    # Help page
    assert client.get("/help").status_code == 200


def test_task_crud_routes(client):
    sign_in(client, "sara@example.com", "sara123")

    # Missing task redirects gracefully
    assert client.get("/tasks/99999", follow_redirects=False).status_code == 302

    # Empty title error
    bad = client.post("/tasks/new", data={"title": ""})
    assert b"Title is required." in bad.data

    # Create task
    res = client.post(
        "/tasks/new",
        data={
            "title": "Final Demo",
            "desc": "Show project to TA",
            "due": "2026-12-28",
            "due_time": "14:00",
            "priority": "High",
            "status": "To Do",
            "assignee": "Sara Ali",
            "tags": "Docs",
            "reminder": "1 hour before",
        },
        follow_redirects=True,
    )
    assert b"Final Demo" in res.data

    task_id = next(
        (t.id for t in client.application.board.get_all_tasks() if t.title == "Final Demo"),
        None,
    )
    assert task_id is not None

    # View details
    assert client.get("/tasks/" + str(task_id)).status_code == 200

    # Edit task
    edit = client.post(
        "/tasks/" + str(task_id) + "/edit",
        data={
            "title": "Final Demo Updated",
            "desc": "Ready for TA",
            "due": "2026-12-29",
            "due_time": "15:00",
            "priority": "Medium",
            "status": "In Progress",
            "assignee": "Omar Hassan",
            "tags": "Docs, Final",
            "reminder": "None",
        },
        follow_redirects=True,
    )
    assert b"Final Demo Updated" in edit.data

    # Toggle and change stage
    client.post("/tasks/" + str(task_id) + "/toggle", data={"next": "details"})
    assert client.application.board.get_task(task_id).completed is True

    client.post("/tasks/" + str(task_id) + "/stage", data={"stage": "To Do", "next": "board"})
    assert client.application.board.get_task(task_id).status == "To Do"

    # Delete confirmation then delete
    confirm = client.get("/tasks/" + str(task_id) + "/delete")
    assert b"Delete this task?" in confirm.data

    deleted = client.post("/tasks/" + str(task_id) + "/delete", follow_redirects=True)
    assert b"Task deleted permanently." in deleted.data

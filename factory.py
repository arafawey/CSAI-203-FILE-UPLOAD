"""
EntityFactory (Factory Design Pattern).
Creates a new User or Task, checks the inputs, and IMMEDIATELY saves it to MySQL.
"""

from datetime import datetime
from models.task import Task, VALID_STAGES, VALID_PRIORITIES, VALID_REMINDERS
from models.user import User, hash_password, find_user_by_email


class EntityFactory:
    def __init__(self, db):
        self.db = db

    # Create a new User and save it immediately into MySQL
    def create_user(self, username, email, password, role="user"):
        username = username.strip()
        email = email.strip().lower()

        if username == "":
            raise ValueError("Username is required.")
        if "@" not in email:
            raise ValueError("Valid email is required.")
        if len(password) < 4:
            raise ValueError("Password must be at least 4 characters.")
        if role != "user" and role != "admin":
            raise ValueError("Role must be user or admin.")

        # Make sure email is not already taken
        if find_user_by_email(self.db, email) is not None:
            raise ValueError("Email already exists.")

        hashed = hash_password(password)
        new_id = self.db.run_sql(
            "INSERT INTO users (userName, email, password, role) VALUES (%s, %s, %s, %s)",
            (username, email, hashed, role),
        )
        return User(new_id, username, email, hashed, role)

    # Create a new Task and save it immediately into MySQL
    def create_task(
        self,
        title,
        desc="",
        status="To Do",
        priority="Medium",
        due=None,
        assignee=None,
        tags=None,
        due_time=None,
        reminder="None",
        user_id=None,
    ):
        title = title.strip()
        if title == "":
            raise ValueError("Title is required.")
        if status not in VALID_STAGES:
            raise ValueError("Invalid stage.")
        if priority not in VALID_PRIORITIES:
            raise ValueError("Invalid priority.")
        if reminder not in VALID_REMINDERS:
            raise ValueError("Invalid reminder.")

        # Clean empty date/time strings to None
        if due is not None:
            due = due.strip()
            if due == "":
                due = None
        if due_time is not None:
            due_time = due_time.strip()
            if due_time == "":
                due_time = None

        # Check date format (YYYY-MM-DD)
        if due is not None:
            try:
                datetime.strptime(due, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Due date must be YYYY-MM-DD.")

        if reminder != "None" and due is None:
            raise ValueError("Please set a due date before choosing a reminder.")

        if status == "Done":
            done_flag = 1
        else:
            done_flag = 0

        tag_list = self.split_tags(tags)

        # Save task into MySQL right now
        new_id = self.db.run_sql(
            """
            INSERT INTO tasks
            (title, description, dueDate, dueTime, priority, stage, reminder, isCompleted, assignedUser, userID)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (title, desc.strip(), due, due_time, priority, status, reminder, done_flag, assignee, user_id),
        )

        # Save tags into tags and task_tags tables
        self.save_tags(new_id, tag_list)

        return Task(
            id=new_id,
            title=title,
            desc=desc.strip(),
            status=status,
            priority=priority,
            due=due,
            assignee=assignee,
            tags=tag_list,
            due_time=due_time,
            reminder=reminder,
            completed=(done_flag == 1),
            user_id=user_id,
        )

    # Turn "Docs, Backend" into ["Docs", "Backend"]
    def split_tags(self, tags):
        if not tags:
            return []

        if isinstance(tags, str):
            parts = tags.split(",")
        else:
            parts = tags

        clean_list = []
        for item in parts:
            word = item.strip()
            if word != "" and word not in clean_list:
                clean_list.append(word)
        return clean_list

    # Save tags in MySQL and link them to task_id
    def save_tags(self, task_id, tag_list):
        for tag_name in tag_list:
            row = self.db.get_one(
                "SELECT tagID FROM tags WHERE LOWER(tagName) = LOWER(%s)",
                (tag_name,),
            )
            if row is not None:
                tag_id = row["tagID"]
            else:
                tag_id = self.db.run_sql(
                    "INSERT INTO tags (tagName) VALUES (%s)",
                    (tag_name,),
                )

            link = self.db.get_one(
                "SELECT taskID FROM task_tags WHERE taskID = %s AND tagID = %s",
                (task_id, tag_id),
            )
            if link is None:
                self.db.run_sql(
                    "INSERT INTO task_tags (taskID, tagID) VALUES (%s, %s)",
                    (task_id, tag_id),
                )

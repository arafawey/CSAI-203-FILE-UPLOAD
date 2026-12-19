"""
Task Model.
Represents one task card on the Kanban board.
"""

from datetime import datetime, timedelta

VALID_STAGES = ["To Do", "In Progress", "Done"]
VALID_PRIORITIES = ["High", "Medium", "Low"]
VALID_REMINDERS = ["None", "15 minutes before", "1 hour before", "1 day before"]


class Task:
    def __init__(
        self,
        id,
        title,
        desc="",
        status="To Do",
        priority="Medium",
        due=None,
        assignee=None,
        tags=None,
        due_time=None,
        reminder="None",
        completed=None,
        user_id=None,
    ):
        self.id = id
        self.title = title
        self.desc = desc
        self.status = status
        self.priority = priority
        self.due = due
        self.due_time = due_time
        self.assignee = assignee
        self.user_id = user_id

        if tags is not None:
            self.tags = tags
        else:
            self.tags = []

        if reminder is not None:
            self.reminder = reminder
        else:
            self.reminder = "None"

        if completed is not None:
            self.completed = completed
        else:
            self.completed = (status == "Done")

    # Mark task as Done, or Undo back to To Do
    def toggle_done(self):
        if self.completed:
            self.completed = False
            self.status = "To Do"
        else:
            self.completed = True
            self.status = "Done"

    # Change task column (To Do / In Progress / Done)
    def change_stage(self, new_stage):
        if new_stage not in VALID_STAGES:
            raise ValueError("Invalid stage")
        self.status = new_stage
        if new_stage == "Done":
            self.completed = True
        else:
            self.completed = False

    # Update task details
    def update(self, title, desc, status, priority, due, assignee, tags, due_time, reminder):
        self.title = title
        self.desc = desc
        self.status = status
        self.priority = priority
        self.due = due
        self.due_time = due_time
        self.assignee = assignee
        self.tags = tags
        self.reminder = reminder
        self.completed = (status == "Done")

    # Turn due date + due time text into a datetime object
    def get_due_datetime(self):
        if not self.due:
            return None

        if self.due_time:
            full_text = self.due + " " + self.due_time
        else:
            full_text = self.due + " 23:59"

        try:
            return datetime.strptime(full_text, "%Y-%m-%d %H:%M")
        except ValueError:
            return None

    # Check if the deadline already passed and task is not done
    def is_overdue(self, now=None):
        if self.completed:
            return False
        if not self.due:
            return False

        due_dt = self.get_due_datetime()
        if due_dt is None:
            return False

        if now is None:
            now = datetime.now()

        return due_dt < now

    # Check if we should show the yellow reminder banner on the board
    def is_due_soon(self, now=None):
        if self.completed:
            return False
        if not self.due:
            return False
        if self.reminder == "None":
            return False

        due_dt = self.get_due_datetime()
        if due_dt is None:
            return False

        if self.reminder == "15 minutes before":
            gap = timedelta(minutes=15)
        elif self.reminder == "1 hour before":
            gap = timedelta(hours=1)
        elif self.reminder == "1 day before":
            gap = timedelta(days=1)
        else:
            return False

        if now is None:
            now = datetime.now()

        alert_start = due_dt - gap
        if alert_start <= now and now <= due_dt:
            return True
        return False

    # Return deadline state name for HTML/CSS coloring
    def get_deadline_status(self, now=None):
        if not self.due:
            return "none"
        if self.is_overdue(now):
            return "overdue"
        return "upcoming"

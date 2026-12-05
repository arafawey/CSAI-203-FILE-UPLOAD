from datetime import datetime, timedelta

soon = datetime.now() + timedelta(minutes=30)

tasks = {
    1: {"id": 1, "title": "Write SRS draft", "due_date": soon.strftime("%Y-%m-%d"), "due_time": soon.strftime("%H:%M"), "priority": "High", "tags": ["Docs"], "assigned_to": "Sara", "stage": "To Do", "is_completed": False, "reminder": 60},
    2: {"id": 2, "title": "Design database schema", "due_date": "2026-12-20", "due_time": "12:00", "priority": "Medium", "tags": ["Backend"], "assigned_to": "Omar", "stage": "To Do", "is_completed": False, "reminder": 0},
    3: {"id": 3, "title": "Set up GitHub repo", "due_date": "", "due_time": "", "priority": "Low", "tags": ["Setup"], "assigned_to": "Osama", "stage": "To Do", "is_completed": False, "reminder": 0},
    4: {"id": 4, "title": "Build task board page", "due_date": "2026-11-18", "due_time": "09:00", "priority": "High", "tags": ["Frontend"], "assigned_to": "Osama", "stage": "In Progress", "is_completed": False, "reminder": 0},
    5: {"id": 5, "title": "Add login screen", "due_date": "2026-12-22", "due_time": "15:00", "priority": "Medium", "tags": ["Frontend"], "assigned_to": "Sara", "stage": "In Progress", "is_completed": False, "reminder": 0},
    6: {"id": 6, "title": "Pick project topic", "due_date": "2026-11-10", "due_time": "", "priority": "Low", "tags": ["Setup"], "assigned_to": "Osama", "stage": "Done", "is_completed": True, "reminder": 0},
    7: {"id": 7, "title": "Draw use case diagram", "due_date": "2026-11-14", "due_time": "", "priority": "Medium", "tags": ["Docs"], "assigned_to": "Omar", "stage": "Done", "is_completed": True, "reminder": 0},
}

users = {}

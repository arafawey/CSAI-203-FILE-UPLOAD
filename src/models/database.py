"""
DatabaseConnection (Singleton Design Pattern).
Connects the project to MySQL using simple SQL queries.
"""

import os
import re
import mysql.connector

# Read MySQL connection settings from environment variables (with safe local defaults)
MYSQL_HOST = os.environ.get("DB_HOST", "localhost")
MYSQL_PORT = int(os.environ.get("DB_PORT", "3306"))
MYSQL_USER = os.environ.get("DB_USER", "root")
MYSQL_PASSWORD = os.environ.get("DB_PASSWORD", "")
MYSQL_DATABASE = os.environ.get("DB_NAME", "kanban_db")

SAFE_DB_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


class DatabaseConnection:
    # Holds the single shared instance (Singleton Pattern)
    instance = None

    def __init__(self, db_name=None):
        self.host = MYSQL_HOST
        self.port = MYSQL_PORT
        self.user = MYSQL_USER
        self.password = MYSQL_PASSWORD

        target_db = db_name if db_name is not None else MYSQL_DATABASE
        if not SAFE_DB_NAME_PATTERN.fullmatch(target_db):
            raise ValueError("Database name must contain only letters, numbers, and underscores.")
        self.database = target_db

        self.create_tables()

    @staticmethod
    def get_instance(db_name=None):
        """Return the single DatabaseConnection instance, creating it on first call."""
        if DatabaseConnection.instance is None:
            DatabaseConnection.instance = DatabaseConnection(db_name)
        return DatabaseConnection.instance

    @staticmethod
    def reset_instance():
        """Reset the singleton instance (used by automated tests)."""
        DatabaseConnection.instance = None

    def open_connection(self, with_db=True):
        """Open a connection to MySQL (optionally selecting the target database)."""
        config = {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
        }
        if with_db:
            config["database"] = self.database
        return mysql.connector.connect(**config)

    def create_tables(self):
        """Create the database and all 7 tables from schema.sql."""
        conn = self.open_connection(with_db=False)
        cursor = conn.cursor()
        try:
            cursor.execute("CREATE DATABASE IF NOT EXISTS `" + self.database + "`")
            conn.commit()
        finally:
            cursor.close()
            conn.close()

        src_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        schema_path = os.path.join(src_folder, "schema.sql")

        with open(schema_path, "r", encoding="utf-8") as file:
            sql_text = file.read()

        conn = self.open_connection(with_db=True)
        cursor = conn.cursor()
        try:
            for cmd in sql_text.split(";"):
                cmd = cmd.strip()
                if not cmd:
                    continue
                if cmd.upper().startswith("CREATE DATABASE"):
                    continue
                if cmd.upper().startswith("USE "):
                    continue
                cursor.execute(cmd)
            conn.commit()
        finally:
            cursor.close()
            conn.close()

        # Set default alert sound setting to ON ("1")
        if self.get_setting("play_alert_sound") is None:
            self.save_setting("play_alert_sound", "1")

    def run_sql(self, query, data=()):
        """Execute INSERT, UPDATE, or DELETE and return last inserted row ID."""
        conn = self.open_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, data)
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    def get_all(self, query, data=()):
        """Execute SELECT and return all matching rows as dictionaries."""
        conn = self.open_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, data)
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    def get_one(self, query, data=()):
        """Execute SELECT and return a single row dictionary (or None)."""
        conn = self.open_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, data)
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()

    def get_setting(self, key, default=None):
        """Read a setting value from app_settings."""
        row = self.get_one(
            "SELECT settingValue FROM app_settings WHERE settingKey = %s",
            (key,),
        )
        if row is not None:
            return row["settingValue"]
        return default

    def save_setting(self, key, value):
        """Insert or update a setting value in app_settings."""
        row = self.get_one(
            "SELECT settingKey FROM app_settings WHERE settingKey = %s",
            (key,),
        )
        if row is not None:
            self.run_sql(
                "UPDATE app_settings SET settingValue = %s WHERE settingKey = %s",
                (str(value), key),
            )
        else:
            self.run_sql(
                "INSERT INTO app_settings (settingKey, settingValue) VALUES (%s, %s)",
                (key, str(value)),
            )

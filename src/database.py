"""
database.py
-----------
SQLite storage for activity logs, diet history, and the reduction goal.
"""

import sqlite3
import logging
import os
from src.models import ActivityLogEntry, DietHistoryEntry, ReductionGoal

logger = logging.getLogger("carbon_calculator.database")


class Database:
    def __init__(self, db_path: str):
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                activity_type TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                co2e_kg REAL NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS diet_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                effective_date TEXT NOT NULL UNIQUE,
                diet_type TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reduction_goal (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                target_tonnes_per_year REAL NOT NULL,
                set_date TEXT NOT NULL
            )
        """)
        self.conn.commit()
        logger.debug("Database tables verified/created.")

    # ---------------- Activities ----------------

    def add_activity(self, activity: ActivityLogEntry) -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO activities (date, category, activity_type, quantity, unit, co2e_kg, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (activity.date, activity.category, activity.activity_type,
             activity.quantity, activity.unit, activity.co2e_kg, activity.notes)
        )
        self.conn.commit()
        new_id = cursor.lastrowid
        logger.info("Activity logged: id=%s category=%s co2e_kg=%s", new_id, activity.category, activity.co2e_kg)
        return new_id

    def get_all_activities(self) -> list[ActivityLogEntry]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM activities ORDER BY date DESC, id DESC")
        return [self._row_to_activity(row) for row in cursor.fetchall()]

    def get_activities_in_range(self, start_date: str, end_date: str) -> list[ActivityLogEntry]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM activities WHERE date BETWEEN ? AND ? ORDER BY date",
            (start_date, end_date)
        )
        return [self._row_to_activity(row) for row in cursor.fetchall()]

    def delete_activity(self, activity_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM activities WHERE id = ?", (activity_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # ---------------- Diet history ----------------

    def add_diet_entry(self, entry: DietHistoryEntry) -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO diet_history (effective_date, diet_type) VALUES (?, ?)
               ON CONFLICT(effective_date) DO UPDATE SET diet_type = excluded.diet_type""",
            (entry.effective_date, entry.diet_type)
        )
        self.conn.commit()
        new_id = cursor.lastrowid
        logger.info("Diet history entry: effective_date=%s diet_type=%s", entry.effective_date, entry.diet_type)
        return new_id

    def get_all_diet_history(self) -> list[DietHistoryEntry]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM diet_history ORDER BY effective_date")
        return [
            DietHistoryEntry(id=row["id"], effective_date=row["effective_date"], diet_type=row["diet_type"])
            for row in cursor.fetchall()
        ]

    # ---------------- Reduction goal ----------------

    def set_goal(self, goal: ReductionGoal):
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO reduction_goal (id, target_tonnes_per_year, set_date)
               VALUES (1, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                   target_tonnes_per_year = excluded.target_tonnes_per_year,
                   set_date = excluded.set_date""",
            (goal.target_tonnes_per_year, goal.set_date)
        )
        self.conn.commit()
        logger.info("Reduction goal set: %s tonnes/year", goal.target_tonnes_per_year)

    def get_goal(self) -> ReductionGoal | None:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM reduction_goal WHERE id = 1")
        row = cursor.fetchone()
        if not row:
            return None
        return ReductionGoal(target_tonnes_per_year=row["target_tonnes_per_year"], set_date=row["set_date"])

    # ---------------- Helpers ----------------

    @staticmethod
    def _row_to_activity(row: sqlite3.Row) -> ActivityLogEntry:
        return ActivityLogEntry(
            id=row["id"], date=row["date"], category=row["category"],
            activity_type=row["activity_type"], quantity=row["quantity"],
            unit=row["unit"], co2e_kg=row["co2e_kg"], notes=row["notes"]
        )

    def close(self):
        self.conn.close()
        logger.debug("Database connection closed.")

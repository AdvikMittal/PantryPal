import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseManager:
    def __init__(self, db_path: str = "database/pantry.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ingredients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    quantity TEXT NOT NULL,
                    use_by_date DATE NOT NULL,
                    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
    
    def add_ingredient(self, name: str, quantity: str, use_by_date: str) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO ingredients (name, quantity, use_by_date) VALUES (?, ?, ?)",
                    (name, quantity, use_by_date)
                )
                conn.commit()
            return True
        except Exception as e:
            print(f"Error adding ingredient: {e}")
            return False
    
    def get_all_ingredients(self) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM ingredients ORDER BY use_by_date")
            return [dict(row) for row in cursor.fetchall()]
    
    def update_ingredient(self, id: int, name: str, quantity: str, use_by_date: str) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "UPDATE ingredients SET name=?, quantity=?, use_by_date=? WHERE id=?",
                    (name, quantity, use_by_date, id)
                )
                conn.commit()
            return True
        except Exception as e:
            print(f"Error updating ingredient: {e}")
            return False
    
    def delete_ingredient(self, id: int) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM ingredients WHERE id=?", (id,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting ingredient: {e}")
            return False
    
    def get_expiring_soon(self, days: int = 7) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM ingredients WHERE date(use_by_date) <= date('now', '+' || ? || ' days') ORDER BY use_by_date",
                (days,)
            )
            return [dict(row) for row in cursor.fetchall()]

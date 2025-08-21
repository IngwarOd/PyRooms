import sqlite3
from typing import Optional

class DatabaseManager:
    """
    Class to manage saving and retrieving player records from a SQLite database.
    Each difficulty level has its own table where completion times are stored.
    Also handles exit statistics.
    """

    def __init__(self, table_name: str = 'records_easy', db_name: str = 'backrooms_records.db') -> None:
        self.table_name: str = table_name
        self.conn: sqlite3.Connection = sqlite3.connect(db_name)
        self.cursor: sqlite3.Cursor = self.conn.cursor()
        self.cursor.execute(
            f'''CREATE TABLE IF NOT EXISTS {self.table_name} (
            id INTEGER PRIMARY KEY,
            time FLOAT
        )'''
        )
        # Таблица для выхода
        self.cursor.execute(
            '''CREATE TABLE IF NOT EXISTS exit_count (
                id INTEGER PRIMARY KEY,
                count INTEGER
            )'''
        )
        # Если нет ни одной записи, создать первую (счётчик = 0)
        res = self.cursor.execute('SELECT count FROM exit_count WHERE id=1').fetchone()
        if res is None:
            self.cursor.execute('INSERT INTO exit_count (id, count) VALUES (1, 0)')
            self.conn.commit()

        self.conn.commit()

    def save_record(self, duration: float) -> None:
        self.cursor.execute(f'INSERT INTO {self.table_name} (time) VALUES (?)', (duration,))
        self.conn.commit()

    def get_best_time(self) -> Optional[float]:
        result = self.cursor.execute(f"SELECT MIN(time) FROM {self.table_name}").fetchone()
        return result[0] if result else None

    def increment_exit_count(self) -> None:
        """exit +1"""
        self.cursor.execute('UPDATE exit_count SET count = count + 1 WHERE id=1')
        self.conn.commit()

    def get_exit_count(self) -> int:
        """get exits"""
        result = self.cursor.execute('SELECT count FROM exit_count WHERE id=1').fetchone()
        return result[0] if result else 0

    def close(self) -> None:
        self.conn.close()
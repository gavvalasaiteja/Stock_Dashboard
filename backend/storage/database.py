import sqlite3

class Database:
    def __init__(self, path="trades.db"):
        self.conn = sqlite3.connect(path)
        self.create()

    def create(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                time TEXT,
                symbol TEXT,
                action TEXT,
                confidence REAL
            )
        """)

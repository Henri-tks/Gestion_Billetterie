import sqlite3
from contextlib import contextmanager

class Database:
    def __init__(self, db_name="test.db"):
        self.db_name = db_name

    def connect(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")  # Activation cruciale
        return conn

    @contextmanager
    def transaction(self):
        """Contexte de transaction utilisable avec `with`.

        Exemple:
            with db.transaction() as conn:
                cur = conn.cursor()
                cur.execute(...)
        Le commit est automatique si tout va bien, rollback sinon.
        """
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def execute_action(self, query, params=()):
        """Gère INSERT, UPDATE, DELETE (API simple)."""
        try:
            with self.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Erreur SQL : {e}")
            return None

    def fetch_all(self, query, params=()):
        conn = self.connect()
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            res = cursor.fetchall()
            return res
        finally:
            conn.close()
import sqlite3 as sql
from hash import hashing, match_hash


class DB:
    def __init__(self, db_path: str = "users.db"):
        self.db_path = db_path
        with sql.connect(self.db_path) as conn:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
            """)
            conn.commit()

    def adduser(self, name: str, email: str, password: str) -> bool:
        try:
            with sql.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email.lower().strip(), hashing(password)),
                )
                conn.commit()
            return True
        except sql.IntegrityError:
            return False

    def verifyuser(self, email: str, password: str) -> str:
        with sql.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT id, name, email, password FROM users WHERE email=?",
                (email.lower().strip(),),
            )
            user = cur.fetchone()

        if not user:
            return "User not found"
        if match_hash(password, user[3]):
            return "logged in"
        return "Invalid password"

    def get_user_by_email(self, email: str) -> dict | None:
        with sql.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT id, name, email FROM users WHERE email=?",
                (email.lower().strip(),),
            )
            row = cur.fetchone()
        if not row:
            return None
        return {"id": row[0], "name": row[1], "email": row[2]}

    def reset_pass(self, email: str, current_pass: str, new_pass: str) -> str:
        clean_email = email.lower().strip()
        with sql.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT password FROM users WHERE email=?",
                (clean_email,),
            )
            user = cur.fetchone()

            if not user:
                return "User not found"
            if not match_hash(current_pass, user[0]):
                return "Invalid current password"

            conn.execute(
                "UPDATE users SET password=? WHERE email=?",
                (hashing(new_pass), clean_email),
            )
            conn.commit()
            return "Password reset successful"

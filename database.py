import sqlite3 as sql
from hash import hashing, match_hash


class DB:
    def __init__(self):
        conn = sql.connect("users.db")
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """)

        conn.commit()
        conn.close()

    def adduser(self, name, email, password):
        conn = sql.connect("users.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashing(password))
        )

        conn.commit()
        conn.close()

        return f"Added Name: {name} with Email: {email}"

    def verifyuser(self, email, password):
        conn = sql.connect("users.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cur.fetchone()
        conn.close()

        if user:
            hashed_password = user[3]
            if match_hash(password, hashed_password):
                return "logged in"
            return "Invalid password"

        return "User not found"

    def reset_pass(self,mail,current_pass,new_pass):
        
        conn = sql.connect("users.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cur.fetchone()
        conn.close()
        
        if user:
            hashed_password = user[3]
            if match_hash(password, hashed_password):
                conn = sql.connect("users.db")
                cur = conn.cursor()

                cur.execute(
                    "UPDATE users SET password=? WHERE email=?",
                    (hashing(new_pass), email)
                )

                conn.commit()
                conn.close()

                return "Password reset successful"
        
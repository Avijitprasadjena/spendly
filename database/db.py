"""SQLite helpers for Spendly: connection management, schema, and seed data."""

import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash

# Resolve relative to project root regardless of CWD (database/db.py -> database/ -> root)
DB_PATH = Path(__file__).resolve().parent.parent / "expense_tracker.db"


def get_db():
    """Open a SQLite connection with row access and FK enforcement enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist. Safe to call on every startup."""
    conn = get_db()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def create_user(name, email, password_hash):
    """Insert a new user and return the new row's id. Raises sqlite3.IntegrityError
    on duplicate email — callers must handle it."""
    conn = get_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def seed_db():
    """Insert one demo user and 8 sample expenses, but only on a fresh DB."""
    conn = get_db()
    try:
        existing = conn.execute("SELECT 1 FROM users LIMIT 1").fetchone()
        if existing is not None:
            return

        password_hash = generate_password_hash("demo123")
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", password_hash),
        )
        user_id = cursor.lastrowid

        sample_expenses = [
            (user_id, 45.50, "Food", "2026-07-01", "Groceries"),
            (user_id, 12.00, "Transport", "2026-07-02", "Bus pass top-up"),
            (user_id, 89.99, "Bills", "2026-07-03", "Electricity bill"),
            (user_id, 25.00, "Health", "2026-07-05", "Pharmacy"),
            (user_id, 60.00, "Entertainment", "2026-07-06", "Movie night"),
            (user_id, 150.00, "Shopping", "2026-07-06", "New shoes"),
            (user_id, 15.75, "Other", "2026-07-07", "Miscellaneous"),
            (user_id, 32.20, "Food", "2026-07-08", "Restaurant lunch"),
        ]
        conn.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            sample_expenses,
        )
        conn.commit()
    finally:
        conn.close()

import sqlite3
from pathlib import Path
import logging

log = logging.getLogger("db")

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "planner.db"

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    log.info(f"Using DB at: {DB_PATH}")
    with get_conn() as conn:
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL,
            salt BLOB NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,                -- YYYY-MM-DD
            section TEXT NOT NULL,             -- required/need/should/want
            text TEXT NOT NULL,
            is_done INTEGER DEFAULT 0,
            is_starred INTEGER DEFAULT 0,
            priority INTEGER DEFAULT 0,        -- 0/1/2/3
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT DEFAULT "",
            start_dt TEXT NOT NULL,            -- ISO: YYYY-MM-DD HH:MM
            end_dt TEXT NOT NULL,              -- ISO
            all_day INTEGER DEFAULT 0,
            holiday_flag INTEGER DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            user_id INTEGER PRIMARY KEY,
            show_federal_holidays INTEGER DEFAULT 1,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

        conn.commit()
        log.info("DB initialized.")
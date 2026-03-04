import logging
from datetime import date, datetime, timedelta
from .db import get_conn

log = logging.getLogger("models")

SECTIONS = ["required", "need", "should", "want"]

def fetch_tasks_for_date(user_id: int, day: date):
    day_str = day.isoformat()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, section, text, is_done, is_starred, priority
            FROM tasks
            WHERE user_id=? AND date=?
            ORDER BY section, priority DESC, id ASC
            """,
            (user_id, day_str),
        ).fetchall()
    return rows

def add_task(user_id: int, day: date, section: str, text: str):
    if section not in SECTIONS:
        raise ValueError("Invalid section")
    text = text.strip()
    if not text:
        return None

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks(user_id, date, section, text) VALUES(?,?,?,?)",
            (user_id, day.isoformat(), section, text),
        )
        conn.commit()
        task_id = cur.lastrowid
    log.info(f"Added task {task_id} ({section})")
    return task_id

def set_task_done(task_id: int, is_done: bool):
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET is_done=? WHERE id=?", (1 if is_done else 0, task_id))
        conn.commit()

def set_task_star(task_id: int, is_starred: bool):
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET is_starred=? WHERE id=?", (1 if is_starred else 0, task_id))
        conn.commit()

def set_task_priority(task_id: int, priority: int):
    # priority: 0,1,2,3
    if priority not in (0, 1, 2, 3):
        raise ValueError("Invalid priority")
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET priority=? WHERE id=?", (priority, task_id))
        conn.commit()

def count_prioritized_for_date(user_id: int, day: date) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE user_id=? AND date=? AND priority>0",
            (user_id, day.isoformat()),
        ).fetchone()
    return int(row["c"])

def count_done_for_date(user_id: int, day: date) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE user_id=? AND date=? AND is_done=1",
            (user_id, day.isoformat()),
        ).fetchone()
    return int(row["c"])

def delete_task(task_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()

def add_event(user_id: int, title: str, start_dt: str, end_dt: str, description: str = "", all_day: bool = False, holiday_flag: bool = False):
    """
    start_dt/end_dt: ISO strings like "2026-03-03 13:00"
    """
    title = title.strip()
    if not title:
        return None

    # Basic validation
    s = datetime.strptime(start_dt, "%Y-%m-%d %H:%M")
    e = datetime.strptime(end_dt, "%Y-%m-%d %H:%M")
    if e <= s:
        raise ValueError("End must be after start")

    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO events(user_id, title, description, start_dt, end_dt, all_day, holiday_flag)
            VALUES(?,?,?,?,?,?,?)
            """,
            (user_id, title, description.strip(), start_dt, end_dt, 1 if all_day else 0, 1 if holiday_flag else 0)
        )
        conn.commit()
        return cur.lastrowid

def delete_event(event_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM events WHERE id=?", (event_id,))
        conn.commit()

def fetch_events_for_day(user_id: int, day: date, include_holidays: bool = True):
    """
    Returns events that overlap the given day.
    """
    day_start = f"{day.isoformat()} 00:00"
    day_end = f"{day.isoformat()} 23:59"

    query = """
        SELECT id, title, description, start_dt, end_dt, all_day, holiday_flag
        FROM events
        WHERE user_id=?
          AND NOT (end_dt < ? OR start_dt > ?)
    """
    params = [user_id, day_start, day_end]

    if not include_holidays:
        query += " AND holiday_flag=0"

    query += " ORDER BY start_dt ASC"

    with get_conn() as conn:
        return conn.execute(query, params).fetchall()
    
def fetch_events_in_range(user_id: int, start_dt: str, end_dt: str, include_holidays: bool = True):
    """
    start_dt/end_dt: ISO strings like "2026-03-01 00:00"
    Returns events that overlap the range.
    """
    query = """
        SELECT id, title, description, start_dt, end_dt, all_day, holiday_flag
        FROM events
        WHERE user_id=?
          AND NOT (end_dt < ? OR start_dt > ?)
    """
    params = [user_id, start_dt, end_dt]

    if not include_holidays:
        query += " AND holiday_flag=0"

    query += " ORDER BY start_dt ASC"

    with get_conn() as conn:
        return conn.execute(query, params).fetchall()


def count_tasks_for_date(user_id: int, day: date) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE user_id=? AND date=?",
            (user_id, day.isoformat()),
        ).fetchone()
    return int(row["c"])

def count_tasks_done_for_date(user_id: int, day: date) -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE user_id=? AND date=? AND is_done=1",
            (user_id, day.isoformat()),
        ).fetchone()
    return int(row["c"])

def count_events_in_month(user_id: int, year: int, month: int, include_holidays: bool = True) -> int:
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end = date(year, month + 1, 1) - timedelta(days=1)

    start_dt = f"{start.isoformat()} 00:00"
    end_dt = f"{end.isoformat()} 23:59"

    query = """
        SELECT COUNT(*) AS c
        FROM events
        WHERE user_id=?
          AND NOT (end_dt < ? OR start_dt > ?)
    """
    params = [user_id, start_dt, end_dt]

    if not include_holidays:
        query += " AND holiday_flag=0"

    with get_conn() as conn:
        row = conn.execute(query, params).fetchone()
    return int(row["c"])


def get_holidays_enabled(user_id: int) -> bool:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT show_federal_holidays FROM settings WHERE user_id=?", (user_id,)
        ).fetchone()
    return bool(row["show_federal_holidays"]) if row else False


def set_holidays_enabled(user_id: int, enabled: bool):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO settings(user_id, show_federal_holidays) VALUES(?, ?)
               ON CONFLICT(user_id) DO UPDATE SET show_federal_holidays=excluded.show_federal_holidays""",
            (user_id, 1 if enabled else 0),
        )
        conn.commit()


def add_federal_holidays_for_year(user_id: int, year: int):
    from .holidays import get_federal_holidays
    holidays = get_federal_holidays(year)
    with get_conn() as conn:
        for day, name in holidays:
            existing = conn.execute(
                "SELECT id FROM events WHERE user_id=? AND title=? AND start_dt LIKE ?",
                (user_id, name, f"{day.isoformat()}%"),
            ).fetchone()
            if not existing:
                conn.execute(
                    """INSERT INTO events(user_id, title, description, start_dt, end_dt, all_day, holiday_flag)
                       VALUES(?,?,?,?,?,1,1)""",
                    (user_id, name, "US Federal Holiday",
                     f"{day.isoformat()} 00:00", f"{day.isoformat()} 23:59"),
                )
        conn.commit()


def remove_federal_holidays(user_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM events WHERE user_id=? AND holiday_flag=1", (user_id,))
        conn.commit()


def count_tasks_done_in_month(user_id: int, year: int, month: int) -> int:
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end = date(year, month + 1, 1) - timedelta(days=1)

    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS c
            FROM tasks
            WHERE user_id=?
              AND date >= ? AND date <= ?
              AND is_done=1
            """,
            (user_id, start.isoformat(), end.isoformat()),
        ).fetchone()
    return int(row["c"])
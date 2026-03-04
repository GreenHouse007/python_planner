# Space Planner

A desktop calendar and task planner built with Python and Tkinter for my Python class final project.

---

## How to run it

```bash
python main.py
```

Requires Python 3.10+. No third-party packages — just the standard library. The database gets created automatically in `data/` on first launch.

---

## What it does

Users log in (or create an account), then get a full planner with five tabs:

- **Month** — calendar grid, click any day to jump to it
- **Week** — 7-column view showing events and task counts
- **Day** — main working view: top priorities, events, hourly breakdown, and four task sections (Required / Need / Should / Want)
- **Year** — 12 mini calendars with clickable days
- **Settings** — toggle US Federal Holidays on/off across all views

---

## Project layout

```
python_final/
├── main.py              entry point — inits the DB and launches the app
├── data/
│   └── planner.db       SQLite database (git-ignored, created on first run)
└── app/
    ├── db.py            database connection and schema (CREATE TABLE statements)
    ├── auth.py          account creation and login (password hashed with PBKDF2)
    ├── models.py        all database read/write functions
    ├── holidays.py      computes US federal holiday dates for any year
    ├── ui.py            main app class — login screen, tab setup, refresh_all_views
    └── tabs/
        ├── day.py       Day tab logic
        ├── week.py      Week tab logic
        ├── month.py     Month tab logic
        ├── year.py      Year tab logic
        └── settings.py  Settings tab logic
```

---

## A few things worth pointing out

**Mixin pattern for the UI.** Each tab file defines a plain Python class (a "mixin") with no `__init__`. The main `SpacePlannerApp` class inherits from all five of them plus `tk.Tk`. This means all tab methods share the same `self`, so state like `user_id`, `selected_date`, and the notebook widget are accessible everywhere without passing anything around. It's a clean way to split a big UI class into smaller focused files without restructuring the logic.

**Everything is per-user.** Every DB query filters by `user_id`, so multiple accounts on the same machine stay fully separate.

**The database is local SQLite.** It lives at `data/planner.db` and is created automatically. There's no setup step. The schema is all in `db.py:init_db()` — four tables: `users`, `tasks`, `events`, `settings`.

**Passwords are not stored in plain text.** `auth.py` uses PBKDF2-HMAC-SHA256 with a random salt per user.

**Events use an overlap query, not an exact-date match.** The SQL uses `NOT (end_dt < ? OR start_dt > ?)` so an event that spans midnight will show up on both days. Currently the UI only lets you create single-day events, but the data layer is already set up for multi-day ones.

**Federal holidays are stored as regular events** with `holiday_flag=1`. Toggling them off just deletes those rows. Toggling back on re-inserts them (with a duplicate check). Holidays are pre-loaded for the past year through the next 3 years when enabled.

---

## Known limitations / things to add later

- No way to edit an event after creating it (delete and re-add for now)
- Tasks don't carry over between days automatically (there's a "Copy Yesterday" button per section)
- No recurring events
- The hourly overlap detection is rough — it shows an event in every hour between its start and end hour

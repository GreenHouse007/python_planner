import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from ..models import fetch_events_in_range, count_tasks_for_date


class MonthTabMixin:

    def _build_month_tab(self):
        header = ttk.Frame(self.month_tab, padding=10)
        header.pack(fill="x")

        ttk.Button(header, text="◀", width=3, command=self._prev_month).pack(side="left")
        ttk.Button(header, text="▶", width=3, command=self._next_month).pack(side="left", padx=(4, 0))

        self.month_title_var = tk.StringVar()
        ttk.Label(header, textvariable=self.month_title_var, font=("Segoe UI", 14, "bold")).pack(side="left", padx=12)

        ttk.Button(header, text="Go to Today", command=self._month_go_today).pack(side="right")

        # Day-of-week header
        dow = ttk.Frame(self.month_tab, padding=(10, 0, 10, 6))
        dow.pack(fill="x")
        for name in ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]:
            ttk.Label(dow, text=name, width=16, anchor="center").pack(side="left", expand=True, fill="x")

        # 6×7 cell grid
        self.month_grid = ttk.Frame(self.month_tab, padding=10)
        self.month_grid.pack(fill="both", expand=True)

        self.month_cells = []
        for r in range(6):
            self.month_grid.rowconfigure(r, weight=1)
            for c in range(7):
                self.month_grid.columnconfigure(c, weight=1)

                cell = ttk.Frame(self.month_grid, relief="ridge", padding=6)
                cell.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

                day_btn = ttk.Button(cell, text="1", command=lambda: None)
                day_btn.pack(anchor="nw")

                info = ttk.Label(cell, text="", justify="left", wraplength=140)
                info.pack(anchor="nw", fill="x", expand=True, pady=(4, 0))

                self.month_cells.append((cell, day_btn, info))

        self.refresh_month()

    def _prev_month(self):
        y, m = self.month_cursor.year, self.month_cursor.month - 1
        if m == 0:
            m, y = 12, y - 1
        self.month_cursor = date(y, m, 1)
        self.refresh_month()

    def _next_month(self):
        y, m = self.month_cursor.year, self.month_cursor.month + 1
        if m == 13:
            m, y = 1, y + 1
        self.month_cursor = date(y, m, 1)
        self.refresh_month()

    def _month_go_today(self):
        self.month_cursor = date.today().replace(day=1)
        self.refresh_month()

    def refresh_month(self):
        self.month_title_var.set(self.month_cursor.strftime("%B %Y"))

        first = self.month_cursor
        start_offset = (first.weekday() + 1) % 7  # Sun=0
        grid_start = first - timedelta(days=start_offset)
        grid_days = [grid_start + timedelta(days=i) for i in range(42)]

        events = fetch_events_in_range(
            self.user_id,
            f"{grid_days[0].isoformat()} 00:00",
            f"{grid_days[-1].isoformat()} 23:59",
            include_holidays=True,
        )
        events_by_day = {}
        for ev in events:
            events_by_day.setdefault(ev["start_dt"][:10], []).append(ev)

        for i, day in enumerate(grid_days):
            cell, day_btn, info = self.month_cells[i]
            day_btn.configure(text=str(day.day),
                              command=lambda d=day: self._month_select_day(d))

            tcount = count_tasks_for_date(self.user_id, day)
            evs = events_by_day.get(day.isoformat(), [])

            lines = []
            if tcount > 0:
                lines.append(f"Tasks: {tcount}")
            for ev in evs[:2]:
                title = ("🇺🇸 " if ev["holiday_flag"] else "") + ev["title"]
                lines.append("• " + title)
            if len(evs) > 2:
                lines.append(f"+{len(evs)-2} more")

            info.configure(text="\n".join(lines) if lines else "")

    def _month_select_day(self, day: date):
        self.selected_date = day
        self.notebook.select(self.day_tab)
        self.refresh_all_views()

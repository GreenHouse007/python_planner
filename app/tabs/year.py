import calendar
import tkinter as tk
from tkinter import ttk
from datetime import date
from ..models import count_events_in_month, count_tasks_done_in_month


class YearTabMixin:

    def _build_year_tab(self):
        header = ttk.Frame(self.year_tab, padding=10)
        header.pack(fill="x")

        ttk.Button(header, text="◀", width=3, command=self._prev_year).pack(side="left")
        ttk.Button(header, text="▶", width=3, command=self._next_year).pack(side="left", padx=(4, 0))

        self.year_cursor = date.today().year

        self.year_title_var = tk.StringVar()
        ttk.Label(header, textvariable=self.year_title_var, font=("Segoe UI", 14, "bold")).pack(side="left", padx=12)

        ttk.Button(header, text="This Year", command=self._go_this_year).pack(side="right")

        self.year_grid = ttk.Frame(self.year_tab, padding=10)
        self.year_grid.pack(fill="both", expand=True)

        self.year_cells = []
        for r in range(3):
            self.year_grid.rowconfigure(r, weight=1)
        for c in range(4):
            self.year_grid.columnconfigure(c, weight=1)

        month_names = ["January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October", "November", "December"]

        idx = 0
        for r in range(3):
            for c in range(4):
                idx += 1
                cell = ttk.Frame(self.year_grid, relief="ridge", padding=6)
                cell.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

                ttk.Label(cell, text=month_names[idx - 1], font=("Segoe UI", 10, "bold")).pack(anchor="nw")

                cal_frame = ttk.Frame(cell)
                cal_frame.pack(fill="x", pady=(2, 0))

                # Day-of-week header (Sunday-first)
                for ci, dow_name in enumerate(["S", "M", "T", "W", "T", "F", "S"]):
                    ttk.Label(cal_frame, text=dow_name, width=3, anchor="center",
                              font=("Segoe UI", 7, "bold")).grid(row=0, column=ci)

                # 42 day-number labels (6 rows × 7 cols)
                day_labels = []
                for ri in range(6):
                    for ci in range(7):
                        lbl = ttk.Label(cal_frame, text="", width=3, anchor="center",
                                        font=("Segoe UI", 7), cursor="hand2")
                        lbl.grid(row=ri + 1, column=ci)
                        day_labels.append(lbl)

                # Bottom row: stats + Open Month button
                bottom = ttk.Frame(cell)
                bottom.pack(fill="x", pady=(4, 0))

                stats = ttk.Label(bottom, text="", font=("Segoe UI", 7), justify="left")
                stats.pack(side="left", anchor="w")

                ttk.Button(bottom, text="Month▶",
                           command=lambda m=idx: self._open_month_from_year(m)).pack(side="right")

                self.year_cells.append((idx, stats, day_labels))

        self.refresh_year()

    def _prev_year(self):
        self.year_cursor -= 1
        self.refresh_year()

    def _next_year(self):
        self.year_cursor += 1
        self.refresh_year()

    def _go_this_year(self):
        self.year_cursor = date.today().year
        self.refresh_year()

    def refresh_year(self):
        self.year_title_var.set(f"Year Overview: {self.year_cursor}")

        today = date.today()
        cal = calendar.Calendar(firstweekday=6)  # Sunday-first

        for month_num, stats_lbl, day_labels in self.year_cells:
            ev_count = count_events_in_month(self.user_id, self.year_cursor, month_num, include_holidays=True)
            done_count = count_tasks_done_in_month(self.user_id, self.year_cursor, month_num)
            stats_lbl.configure(text=f"Ev:{ev_count}  ✓{done_count}")

            weeks = cal.monthdayscalendar(self.year_cursor, month_num)
            flat = []
            for week in weeks:
                flat.extend(week)
            while len(flat) < 42:
                flat.append(0)

            for i, lbl in enumerate(day_labels):
                day_num = flat[i]
                if day_num == 0:
                    lbl.configure(text="", foreground="black", font=("Segoe UI", 7))
                    lbl.unbind("<Button-1>")
                else:
                    day_date = date(self.year_cursor, month_num, day_num)
                    lbl.configure(text=str(day_num))
                    if day_date == today:
                        lbl.configure(foreground="#1565C0", font=("Segoe UI", 7, "bold"))
                    else:
                        lbl.configure(foreground="black", font=("Segoe UI", 7))
                    lbl.bind("<Button-1>", lambda e, d=day_date: self._year_select_day(d))

    def _year_select_day(self, day: date):
        self.selected_date = day
        self.notebook.select(self.day_tab)
        self.refresh_all_views()

    def _open_month_from_year(self, month_num: int):
        self.month_cursor = date(self.year_cursor, month_num, 1)
        self.notebook.select(self.month_tab)
        self.refresh_month()

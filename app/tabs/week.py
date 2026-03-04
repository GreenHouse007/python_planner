import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from ..models import fetch_events_in_range, count_tasks_for_date, count_tasks_done_for_date


class WeekTabMixin:

    def _build_week_tab(self):
        header = ttk.Frame(self.week_tab, padding=10)
        header.pack(fill="x")

        ttk.Button(header, text="◀", width=3, command=self._prev_week).pack(side="left")
        ttk.Button(header, text="▶", width=3, command=self._next_week).pack(side="left", padx=(4, 0))

        self.week_title_var = tk.StringVar()
        ttk.Label(header, textvariable=self.week_title_var, font=("Segoe UI", 14, "bold")).pack(side="left", padx=12)

        ttk.Button(header, text="This Week", command=self._go_this_week).pack(side="right")

        self.week_grid = ttk.Frame(self.week_tab, padding=10)
        self.week_grid.pack(fill="both", expand=True)

        self.week_day_frames = []
        for c in range(7):
            self.week_grid.columnconfigure(c, weight=1)

            day_col = ttk.Frame(self.week_grid, relief="ridge", padding=8)
            day_col.grid(row=0, column=c, sticky="nsew", padx=4, pady=4)

            day_btn = ttk.Button(day_col, text="Mon 3/3", command=lambda: None)
            day_btn.pack(anchor="nw", fill="x")

            stats_lbl = ttk.Label(day_col, text="", anchor="w")
            stats_lbl.pack(anchor="nw", fill="x", pady=(4, 6))

            list_frame = ttk.Frame(day_col)
            list_frame.pack(fill="both", expand=True)

            self.week_day_frames.append((day_btn, stats_lbl, list_frame))

        self.week_cursor = self._start_of_week(self.selected_date)
        self.refresh_week()

    def _start_of_week(self, d: date) -> date:
        offset = (d.weekday() + 1) % 7  # weekday() is Mon=0, +1 wraps so Sun=0
        return d - timedelta(days=offset)

    def _prev_week(self):
        self.week_cursor -= timedelta(days=7)
        self.refresh_week()

    def _next_week(self):
        self.week_cursor += timedelta(days=7)
        self.refresh_week()

    def _go_this_week(self):
        self.week_cursor = self._start_of_week(date.today())
        self.refresh_week()

    def refresh_week(self):
        start = self.week_cursor
        days = [start + timedelta(days=i) for i in range(7)]
        end = days[-1]

        self.week_title_var.set(f"Week: {start.strftime('%b %d, %Y')} – {end.strftime('%b %d, %Y')}")

        events = fetch_events_in_range(
            self.user_id,
            f"{start.isoformat()} 00:00",
            f"{end.isoformat()} 23:59",
            include_holidays=True,
        )
        events_by_day = {}
        for ev in events:
            events_by_day.setdefault(ev["start_dt"][:10], []).append(ev)

        for i, day in enumerate(days):
            day_btn, stats_lbl, list_frame = self.week_day_frames[i]

            for child in list_frame.winfo_children():
                child.destroy()

            day_btn.configure(text=day.strftime("%a %m/%d"),
                              command=lambda d=day: self._week_select_day(d))

            total = count_tasks_for_date(self.user_id, day)
            done = count_tasks_done_for_date(self.user_id, day)
            stats_lbl.configure(text=f"Tasks: {done}/{total}" if total > 0 else "Tasks: 0")

            evs = events_by_day.get(day.isoformat(), [])
            if not evs:
                ttk.Label(list_frame, text="(No events)").pack(anchor="nw")
            else:
                for ev in evs[:6]:
                    label = ev["title"]
                    if ev["all_day"]:
                        label = "ALL DAY • " + label
                    else:
                        label = f"{ev['start_dt'][-5:]} • {label}"
                    if ev["holiday_flag"]:
                        label = "🇺🇸 " + label
                    ttk.Label(list_frame, text=label, wraplength=160, justify="left").pack(anchor="nw", pady=1)

                if len(evs) > 6:
                    ttk.Label(list_frame, text=f"+{len(evs)-6} more").pack(anchor="nw")

    def _week_select_day(self, day: date):
        self.selected_date = day
        self.notebook.select(self.day_tab)
        self.refresh_all_views()

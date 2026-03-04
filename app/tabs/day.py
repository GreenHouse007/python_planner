import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, timedelta
from ..models import (
    SECTIONS,
    fetch_tasks_for_date,
    add_task,
    set_task_done,
    set_task_star,
    set_task_priority,
    delete_task,
    count_prioritized_for_date,
    count_done_for_date,
    add_event,
    delete_event,
    fetch_events_for_day,
)


class DayTabMixin:

    def _build_day_tab(self):
        self.day_header = ttk.Frame(self.day_tab, padding=10)
        self.day_header.pack(fill="x")

        self.day_title_var = tk.StringVar()
        self.day_title = ttk.Label(self.day_header, textvariable=self.day_title_var, font=("Segoe UI", 14, "bold"))
        self.day_title.pack(side="left")

        nav = ttk.Frame(self.day_header)
        nav.pack(side="left", padx=12)

        ttk.Button(nav, text="◀ Prev", command=self._prev_day).pack(side="left", padx=2)
        ttk.Button(nav, text="Today", command=self._go_today).pack(side="left", padx=2)
        ttk.Button(nav, text="Next ▶", command=self._next_day).pack(side="left", padx=2)

        self.done_counter_var = tk.StringVar()
        ttk.Label(self.day_header, textvariable=self.done_counter_var).pack(side="right")

        self.day_body = ttk.Frame(self.day_tab, padding=10)
        self.day_body.pack(fill="both", expand=True)

        # Top priorities box
        self.priorities_frame = ttk.LabelFrame(self.day_body, text="🚀 Top Priorities (1–3)", padding=10)
        self.priorities_frame.pack(fill="x", pady=(0, 10))
        self.priorities_list = ttk.Frame(self.priorities_frame)
        self.priorities_list.pack(fill="x")

        # Events box
        self.events_frame = ttk.LabelFrame(self.day_body, text="🛰 Events", padding=10)
        self.events_frame.pack(fill="x", pady=(0, 10))

        top = ttk.Frame(self.events_frame)
        top.pack(fill="x")
        ttk.Button(top, text="＋ Add Event", command=self._ui_add_event_dialog).pack(side="left")

        self.events_list = ttk.Frame(self.events_frame)
        self.events_list.pack(fill="x", pady=(8, 0))

        # Hourly breakdown
        self.hourly_frame = ttk.LabelFrame(self.day_body, text="⏱ Hourly Breakdown", padding=10)
        self.hourly_frame.pack(fill="both", expand=True)

        self.hourly_canvas = tk.Canvas(self.hourly_frame, highlightthickness=0)
        self.hourly_scroll = ttk.Scrollbar(self.hourly_frame, orient="vertical", command=self.hourly_canvas.yview)
        self.hourly_inner = ttk.Frame(self.hourly_canvas)

        self.hourly_inner.bind("<Configure>", lambda e: self.hourly_canvas.configure(scrollregion=self.hourly_canvas.bbox("all")))
        self.hourly_canvas.create_window((0, 0), window=self.hourly_inner, anchor="nw")
        self.hourly_canvas.configure(yscrollcommand=self.hourly_scroll.set)

        self.hourly_canvas.pack(side="left", fill="both", expand=True)
        self.hourly_scroll.pack(side="right", fill="y")

        # Task sections container
        self.sections_frame = ttk.Frame(self.day_body)
        self.sections_frame.pack(fill="both", expand=True)

        self.section_frames = {}
        for i, section in enumerate(SECTIONS):
            lf = ttk.LabelFrame(self.sections_frame, text=section.upper(), padding=10)
            lf.grid(row=0, column=i, sticky="nsew", padx=5)
            self.sections_frame.columnconfigure(i, weight=1)

            btn_row = ttk.Frame(lf)
            btn_row.pack(fill="x", pady=(0, 8))
            ttk.Button(btn_row, text="＋ Add", command=lambda s=section: self._ui_add_task(s)).pack(side="left")
            ttk.Button(btn_row, text="⤵ Copy Yesterday", command=lambda s=section: self._ui_copy_yesterday(s)).pack(side="left", padx=6)

            list_container = ttk.Frame(lf)
            list_container.pack(fill="both", expand=True)

            canvas = tk.Canvas(list_container, highlightthickness=0)
            scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
            inner = ttk.Frame(canvas)

            inner.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
            canvas.create_window((0, 0), window=inner, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.section_frames[section] = inner

        self.refresh_day()

    def refresh_day(self):
        dow = self.selected_date.strftime("%A")
        self.day_title_var.set(f"{dow} • {self.selected_date.isoformat()}")

        done = count_done_for_date(self.user_id, self.selected_date)
        self.done_counter_var.set(f"✅ Completed today: {done}")

        for child in self.priorities_list.winfo_children():
            child.destroy()
        for section in SECTIONS:
            for child in self.section_frames[section].winfo_children():
                child.destroy()
        for child in self.events_list.winfo_children():
            child.destroy()
        for child in self.hourly_inner.winfo_children():
            child.destroy()

        tasks = fetch_tasks_for_date(self.user_id, self.selected_date)
        events = fetch_events_for_day(self.user_id, self.selected_date, include_holidays=True)

        # Hourly breakdown
        for hour in range(24):
            hour_str = f"{hour:02d}:00"
            row = ttk.Frame(self.hourly_inner)
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=hour_str, width=8).pack(side="left")

            bucket = []
            for ev in events:
                if ev["all_day"]:
                    continue
                start_h = int(ev["start_dt"][-5:-3])
                end_h = int(ev["end_dt"][-5:-3])
                if start_h <= hour <= end_h:
                    bucket.append(ev["title"])

            ttk.Label(row, text=" • ".join(bucket)).pack(side="left", padx=8, fill="x", expand=True)
            ttk.Button(row, text="＋", width=3,
                       command=lambda hh=hour_str: self._ui_add_event_dialog(default_start_hhmm=hh)).pack(side="right")

        # Events list
        if not events:
            ttk.Label(self.events_list, text="No events today.").pack(anchor="w")
        else:
            for ev in events:
                row = ttk.Frame(self.events_list)
                row.pack(fill="x", pady=2)

                label = f"{ev['start_dt'][-5:]}–{ev['end_dt'][-5:]}  {ev['title']}"
                if ev["all_day"]:
                    label = f"ALL DAY  {ev['title']}"
                if ev["holiday_flag"]:
                    label = f"🇺🇸 {label}"

                ttk.Label(row, text=label).pack(side="left", anchor="w")
                ttk.Button(row, text="🗑", width=3,
                           command=lambda eid=ev["id"]: self._ui_delete_event(eid)).pack(side="right")

        # Priorities
        prioritized = sorted([t for t in tasks if int(t["priority"]) > 0],
                             key=lambda r: int(r["priority"]))
        if not prioritized:
            ttk.Label(self.priorities_list, text="No priorities selected.").pack(anchor="w")
        else:
            for t in prioritized:
                ttk.Label(self.priorities_list, text=f"P{t['priority']}: {t['text']}").pack(anchor="w")

        for t in tasks:
            self._render_task_row(t)

    def _render_task_row(self, t):
        section = t["section"]
        parent = self.section_frames[section]

        row = ttk.Frame(parent)
        row.pack(fill="x", pady=2)

        done_var = tk.BooleanVar(value=bool(t["is_done"]))
        def on_done():
            set_task_done(t["id"], done_var.get())
            self.refresh_day()
        ttk.Checkbutton(row, variable=done_var, command=on_done).pack(side="left")

        text = ("✔ " + t["text"]) if t["is_done"] else t["text"]
        ttk.Label(row, text=text, wraplength=200).pack(side="left", padx=6, expand=True, fill="x")

        star_var = tk.BooleanVar(value=bool(t["is_starred"]))
        def on_star():
            set_task_star(t["id"], star_var.get())
            self.refresh_day()
        ttk.Checkbutton(row, text="⭐", variable=star_var, command=on_star).pack(side="right")

        pr_var = tk.StringVar(value=str(int(t["priority"])))
        pr = ttk.Combobox(row, width=3, textvariable=pr_var, values=["0", "1", "2", "3"], state="readonly")
        pr.pack(side="right", padx=4)

        def on_priority_change(event=None):
            new_p = int(pr_var.get())
            if new_p > 0:
                current = count_prioritized_for_date(self.user_id, self.selected_date)
                already = int(t["priority"]) > 0
                if current >= 3 and not already:
                    messagebox.showwarning("Priority limit", "Only 3 tasks can have priorities (1–3).")
                    pr_var.set(str(int(t["priority"])))
                    return
            set_task_priority(t["id"], new_p)
            self.refresh_day()

        pr.bind("<<ComboboxSelected>>", on_priority_change)
        ttk.Button(row, text="🗑", width=3,
                   command=lambda: self._ui_delete_task(t["id"])).pack(side="right", padx=4)

    def _ui_add_task(self, section: str):
        text = simpledialog.askstring("Add Task", f"New task for {section.upper()}:")
        if not text:
            return
        add_task(self.user_id, self.selected_date, section, text)
        self.refresh_day()

    def _ui_delete_task(self, task_id: int):
        delete_task(task_id)
        self.refresh_day()

    def _ui_copy_yesterday(self, section: str):
        yesterday = self.selected_date - timedelta(days=1)
        rows = fetch_tasks_for_date(self.user_id, yesterday)
        for r in [r for r in rows if r["section"] == section]:
            add_task(self.user_id, self.selected_date, section, r["text"])
        self.refresh_day()

    def _ui_add_event_dialog(self, default_start_hhmm: str | None = None):
        title = simpledialog.askstring("Add Event", "Title:")
        if not title:
            return

        date_str = self.selected_date.isoformat()
        all_day = messagebox.askyesno("All Day?", "Is this an all-day event?")

        if all_day:
            desc = simpledialog.askstring("Description", "Description (optional):") or ""
            try:
                add_event(self.user_id, title, f"{date_str} 00:00", f"{date_str} 23:59", desc, all_day=True)
            except Exception as e:
                messagebox.showerror("Event error", str(e))
            self.refresh_day()
            return

        start_hhmm = default_start_hhmm or "09:00"
        start_input = simpledialog.askstring("Start Time", f"Start time (HH:MM) [{start_hhmm}]:") or start_hhmm
        end_input = simpledialog.askstring("End Time", "End time (HH:MM) [10:00]:") or "10:00"
        desc = simpledialog.askstring("Description", "Description (optional):") or ""

        try:
            add_event(self.user_id, title, f"{date_str} {start_input}", f"{date_str} {end_input}", desc, all_day=False)
        except Exception as e:
            messagebox.showerror("Event error", str(e))

        self.refresh_day()

    def _ui_delete_event(self, event_id: int):
        delete_event(event_id)
        self.refresh_day()

    def _prev_day(self):
        self.selected_date -= timedelta(days=1)
        self.refresh_all_views()

    def _next_day(self):
        self.selected_date += timedelta(days=1)
        self.refresh_all_views()

    def _go_today(self):
        self.selected_date = date.today()
        self.refresh_all_views()

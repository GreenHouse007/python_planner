import tkinter as tk
from tkinter import ttk, messagebox
import logging
from datetime import date
from .auth import create_user, verify_user
from .tabs import DayTabMixin, WeekTabMixin, MonthTabMixin, YearTabMixin, SettingsTabMixin

log = logging.getLogger("ui")


class SpacePlannerApp(DayTabMixin, WeekTabMixin, MonthTabMixin, YearTabMixin, SettingsTabMixin, tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("🚀 Space Planner")
        self.geometry("1100x700")

        self.user_id = None
        self.selected_date = date.today()
        self.month_cursor = date.today().replace(day=1)

        self._build_login()

    def _build_login(self):
        self.login_frame = ttk.Frame(self, padding=20)
        self.login_frame.pack(fill="both", expand=True)

        ttk.Label(self.login_frame, text="🚀 Space Planner Login",
                  font=("Segoe UI", 18, "bold")).pack(pady=10)

        form = ttk.Frame(self.login_frame)
        form.pack(pady=10)

        ttk.Label(form, text="Username").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        ttk.Label(form, text="Password").grid(row=1, column=0, sticky="e", padx=5, pady=5)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.username_var).grid(row=0, column=1, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.password_var, show="*").grid(row=1, column=1, padx=5, pady=5)

        btns = ttk.Frame(self.login_frame)
        btns.pack(pady=10)
        ttk.Button(btns, text="Login", command=self._login).grid(row=0, column=0, padx=5)
        ttk.Button(btns, text="Create Account", command=self._create_account).grid(row=0, column=1, padx=5)

    def _login(self):
        u = self.username_var.get().strip()
        p = self.password_var.get().strip()
        if not u or not p:
            messagebox.showerror("Missing info", "Enter username and password.")
            return
        uid = verify_user(u, p)
        if uid is None:
            messagebox.showerror("Login failed", "Invalid username or password.")
            return
        self.user_id = uid
        self.login_frame.destroy()
        self._build_main_ui()

    def _create_account(self):
        u = self.username_var.get().strip()
        p = self.password_var.get().strip()
        if not u or not p:
            messagebox.showerror("Missing info", "Enter username and password first.")
            return
        if create_user(u, p):
            messagebox.showinfo("Account created", "Account created! Now click Login.")
        else:
            messagebox.showerror("Create failed", "Username may already exist.")

    def _build_main_ui(self):
        log.info("Building main UI...")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.month_tab = ttk.Frame(self.notebook)
        self.week_tab = ttk.Frame(self.notebook)
        self.day_tab = ttk.Frame(self.notebook)
        self.year_tab = ttk.Frame(self.notebook)
        self.settings_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.month_tab, text="🪐 Month")
        self.notebook.add(self.week_tab, text="📡 Week")
        self.notebook.add(self.day_tab, text="🚀 Day")
        self.notebook.add(self.year_tab, text="✨ Year")
        self.notebook.add(self.settings_tab, text="⚙ Settings")

        self._build_month_tab()
        self._build_week_tab()
        self._build_year_tab()
        self._build_day_tab()
        self._build_settings_tab()

    def refresh_all_views(self):
        self.refresh_day()
        if hasattr(self, "month_cells"):
            self.refresh_month()
        if hasattr(self, "week_day_frames"):
            self.week_cursor = self._start_of_week(self.selected_date)
            self.refresh_week()
        if hasattr(self, "year_cells"):
            self.refresh_year()

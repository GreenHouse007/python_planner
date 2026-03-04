import tkinter as tk
from tkinter import ttk
from datetime import date
from ..models import (
    get_holidays_enabled,
    set_holidays_enabled,
    add_federal_holidays_for_year,
    remove_federal_holidays,
)


class SettingsTabMixin:

    def _build_settings_tab(self):
        frame = ttk.LabelFrame(self.settings_tab, text="Calendar Settings", padding=20)
        frame.pack(fill="x", padx=20, pady=20)

        self.holidays_var = tk.BooleanVar()
        ttk.Checkbutton(
            frame,
            text="Show US Federal Holidays on calendar",
            variable=self.holidays_var,
            command=self._toggle_holidays,
        ).pack(anchor="w")

        enabled = get_holidays_enabled(self.user_id)
        self.holidays_var.set(enabled)
        if enabled:
            self._ensure_holidays_loaded()

    def _toggle_holidays(self):
        enabled = self.holidays_var.get()
        set_holidays_enabled(self.user_id, enabled)
        if enabled:
            self._ensure_holidays_loaded()
        else:
            remove_federal_holidays(self.user_id)
        self.refresh_all_views()

    def _ensure_holidays_loaded(self):
        today = date.today()
        for year in range(today.year - 1, today.year + 4):
            add_federal_holidays_for_year(self.user_id, year)

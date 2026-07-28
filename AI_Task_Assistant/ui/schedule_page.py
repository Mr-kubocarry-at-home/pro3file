"""カレンダー画面（月別に課題の締切を表示）。"""

import calendar
from datetime import datetime

import customtkinter as ctk

WEEKDAYS_JA = ["月", "火", "水", "木", "金", "土", "日"]


class SchedulePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        now = datetime.now()
        self.year = now.year
        self.month = now.month
        self._build_layout()

    def _build_layout(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)

        ctk.CTkButton(header, text="＜", width=40, command=self._prev_month).pack(side="left")
        self.month_label = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=18, weight="bold"))
        self.month_label.pack(side="left", padx=20)
        ctk.CTkButton(header, text="＞", width=40, command=self._next_month).pack(side="left")

        self.grid_frame = ctk.CTkFrame(self)
        self.grid_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        for i in range(7):
            self.grid_frame.grid_columnconfigure(i, weight=1)

    def on_show(self):
        self._render_calendar()

    def _prev_month(self):
        self.month -= 1
        if self.month == 0:
            self.month = 12
            self.year -= 1
        self._render_calendar()

    def _next_month(self):
        self.month += 1
        if self.month == 13:
            self.month = 1
            self.year += 1
        self._render_calendar()

    def _render_calendar(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.month_label.configure(text=f"{self.year}年 {self.month}月")

        for col, day_name in enumerate(WEEKDAYS_JA):
            ctk.CTkLabel(self.grid_frame, text=day_name, font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=col, sticky="nsew", padx=2, pady=2
            )

        calendar_data = self.app.schedule_service.get_calendar_data(self.year, self.month)
        cal = calendar.Calendar(firstweekday=0)  # 月曜始まり
        week_rows = cal.monthdayscalendar(self.year, self.month)

        for row_index, week in enumerate(week_rows, start=1):
            self.grid_frame.grid_rowconfigure(row_index, weight=1)
            for col_index, day in enumerate(week):
                cell = ctk.CTkFrame(self.grid_frame, border_width=1)
                cell.grid(row=row_index, column=col_index, sticky="nsew", padx=2, pady=2)
                if day == 0:
                    continue
                ctk.CTkLabel(cell, text=str(day)).pack(anchor="nw", padx=4, pady=2)
                tasks = calendar_data.get(day, [])
                for task in tasks[:3]:
                    ctk.CTkLabel(
                        cell, text=task.get("title", ""), font=ctk.CTkFont(size=10), text_color="#2980b9"
                    ).pack(anchor="w", padx=4)

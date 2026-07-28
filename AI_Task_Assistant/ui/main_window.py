"""アプリのメインウィンドウ。

基本設計書 6章のモジュール構成に基づき、各サービスを保持し、
ハンバーガーメニューから各画面（課題一覧/課題追加/カレンダー/設定）へ遷移する。
"""

import customtkinter as ctk

from services.ai_service import AIService
from services.notification_service import NotificationService
from services.schedule_service import ScheduleService
from services.subject_service import SubjectService
from services.task_service import TaskService
from ui.add_task_page import AddTaskPage
from ui.schedule_page import SchedulePage
from ui.settings_page import SettingsPage
from ui.task_detail_page import TaskDetailPage
from ui.task_page import TaskPage

DEADLINE_CHECK_INTERVAL_MS = 60 * 1000  # 1分ごとに締切チェック


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("課題アシスタント")
        self.geometry("960x640")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # サービス層の初期化（基本設計書 6章のモジュール構成に対応）
        self.task_service = TaskService()
        self.subject_service = SubjectService()
        self.ai_service = AIService()
        self.notification_service = NotificationService()
        self.schedule_service = ScheduleService(tasks_provider=self.task_service.get_all_tasks)

        self.notifications_enabled = True

        self._build_layout()
        self.show_page("task")
        self._schedule_deadline_check()

    def _build_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ハンバーガーメニュー（サイドバー）
        self.sidebar = ctk.CTkFrame(self, width=160, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")

        ctk.CTkLabel(self.sidebar, text="メニュー", font=ctk.CTkFont(size=18, weight="bold")).pack(
            pady=(20, 10), padx=20
        )
        ctk.CTkButton(self.sidebar, text="課題一覧", command=lambda: self.show_page("task")).pack(
            pady=8, padx=20, fill="x"
        )
        ctk.CTkButton(self.sidebar, text="課題追加", command=lambda: self.show_page("add_task")).pack(
            pady=8, padx=20, fill="x"
        )
        ctk.CTkButton(self.sidebar, text="カレンダー", command=lambda: self.show_page("schedule")).pack(
            pady=8, padx=20, fill="x"
        )
        ctk.CTkButton(self.sidebar, text="設定", command=lambda: self.show_page("settings")).pack(
            pady=8, padx=20, fill="x"
        )

        # コンテンツエリア
        self.container = ctk.CTkFrame(self)
        self.container.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {}
        for name, page_class in (
            ("task", TaskPage),
            ("add_task", AddTaskPage),
            ("schedule", SchedulePage),
            ("settings", SettingsPage),
        ):
            page = page_class(self.container, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

    def show_page(self, name: str):
        page = self.pages.get(name)
        if page is None:
            return
        if hasattr(page, "on_show"):
            page.on_show()
        page.tkraise()

    def show_task_detail(self, task_id: str):
        """課題詳細画面を動的に生成して表示する。"""
        old_page = self.pages.get("task_detail")
        if old_page is not None:
            old_page.destroy()

        detail_page = TaskDetailPage(self.container, self, task_id)
        detail_page.grid(row=0, column=0, sticky="nsew")
        self.pages["task_detail"] = detail_page
        self.show_page("task_detail")

    def _schedule_deadline_check(self):
        self._check_deadlines()
        self.after(DEADLINE_CHECK_INTERVAL_MS, self._schedule_deadline_check)

    def _check_deadlines(self):
        if not self.notifications_enabled:
            return
        tasks = self.task_service.get_all_tasks()
        due_tasks = self.notification_service.check_deadlines(tasks)
        for task in due_tasks:
            self.notification_service.show_notification(
                title=f"提出期限が近づいています: {task.get('title')}",
                message=f"{task.get('subject') or '未設定'} - 締切: {task.get('due_date')}",
            )
            self.task_service.edit_task(task["id"], {"notified": True})

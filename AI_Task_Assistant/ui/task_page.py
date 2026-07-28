"""メイン画面（課題一覧）。"""

import customtkinter as ctk


class TaskPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build_layout()

    def _build_layout(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(top, text="課題一覧", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")

        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(top, textvariable=self.search_var, placeholder_text="検索キーワード")
        search_entry.pack(side="left", padx=10)
        search_entry.bind("<Return>", lambda e: self._refresh_list())

        ctk.CTkButton(top, text="検索", width=70, command=self._refresh_list).pack(side="left")
        ctk.CTkButton(
            top, text="＋ 課題追加", command=lambda: self.app.show_page("add_task")
        ).pack(side="right")

        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def on_show(self):
        self._refresh_list()

    def _refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        keyword = self.search_var.get()
        tasks = self.app.task_service.search_tasks(keyword=keyword)

        if not tasks:
            ctk.CTkLabel(self.list_frame, text="登録されている課題はありません。").pack(pady=20)
            return

        for task in tasks:
            self._add_task_row(task)

    def _add_task_row(self, task: dict):
        row = ctk.CTkFrame(self.list_frame)
        row.pack(fill="x", pady=4, padx=4)

        info = ctk.CTkLabel(
            row,
            text=f"[{task.get('subject') or '未設定'}] {task.get('title')}   締切: {task.get('due_date')}",
            anchor="w",
            justify="left",
        )
        info.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        ctk.CTkButton(
            row, text="詳細", width=70, command=lambda t=task: self.app.show_task_detail(t["id"])
        ).pack(side="right", padx=10)

        ctk.CTkButton(
            row,
            text="削除",
            width=70,
            fg_color="#c0392b",
            hover_color="#922b21",
            command=lambda t=task: self._delete_task(t["id"]),
        ).pack(side="right", padx=(10, 0))

    def _delete_task(self, task_id: str):
        self.app.task_service.delete_task(task_id)
        self._refresh_list()

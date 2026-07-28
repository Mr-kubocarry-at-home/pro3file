"""課題内容画面（教科・追加日・期限・内容・AIによる補助）。"""

import threading

import customtkinter as ctk


class TaskDetailPage(ctk.CTkFrame):
    def __init__(self, parent, app, task_id: str):
        super().__init__(parent)
        self.app = app
        self.task_id = task_id
        self.task = None
        self._build_layout()

    def _build_layout(self):
        task = self.app.task_service.get_task(self.task_id)
        if task is None:
            ctk.CTkButton(
                self, text="← 一覧に戻る", command=lambda: self.app.show_page("task")
            ).pack(anchor="w", padx=20, pady=20)
            ctk.CTkLabel(self, text="課題が見つかりませんでした。").pack(pady=20)
            return

        self.task = task

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        ctk.CTkButton(
            header, text="← 一覧に戻る", width=100, command=lambda: self.app.show_page("task")
        ).pack(side="left")

        ctk.CTkLabel(
            self, text=task.get("title", ""), font=ctk.CTkFont(size=22, weight="bold"), anchor="w"
        ).pack(fill="x", padx=20, pady=(0, 4))

        info_text = (
            f"教科: {task.get('subject') or '未設定'}    "
            f"追加日: {task.get('created_at', '')}    "
            f"締切: {task.get('due_date', '')}"
        )
        ctk.CTkLabel(self, text=info_text, anchor="w").pack(fill="x", padx=20)

        ctk.CTkLabel(self, text="課題内容", font=ctk.CTkFont(size=14, weight="bold")).pack(
            anchor="w", padx=20, pady=(14, 4)
        )
        content_box = ctk.CTkTextbox(self, height=100)
        content_box.pack(fill="x", padx=20)
        content_box.insert("1.0", task.get("content", ""))
        content_box.configure(state="disabled")

        ai_frame = ctk.CTkFrame(self, fg_color="transparent")
        ai_frame.pack(fill="x", padx=20, pady=(16, 6))
        ctk.CTkLabel(ai_frame, text="AIによる支援", font=ctk.CTkFont(size=14, weight="bold")).pack(
            anchor="w"
        )

        button_row = ctk.CTkFrame(ai_frame, fg_color="transparent")
        button_row.pack(fill="x", pady=6)
        ctk.CTkButton(button_row, text="要約", width=90, command=self._show_summary).pack(
            side="left", padx=(0, 6)
        )
        ctk.CTkButton(button_row, text="解答ヒント", width=90, command=self._show_hint).pack(
            side="left", padx=6
        )
        ctk.CTkButton(button_row, text="学習アドバイス", width=110, command=self._show_advice).pack(
            side="left", padx=6
        )

        self.ai_output = ctk.CTkTextbox(self, height=120)
        self.ai_output.pack(fill="both", expand=True, padx=20, pady=(6, 20))
        self.ai_output.configure(state="disabled")

        ctk.CTkButton(
            self,
            text="この課題を削除",
            fg_color="#c0392b",
            hover_color="#922b21",
            command=self._delete_task,
        ).pack(anchor="e", padx=20, pady=(0, 20))

    def _set_ai_output(self, text: str):
        self.ai_output.configure(state="normal")
        self.ai_output.delete("1.0", "end")
        self.ai_output.insert("1.0", text)
        self.ai_output.configure(state="disabled")

    def _run_ai_task(self, func, content: str):
        """AI API呼び出しはブロッキングになりうるため、別スレッドで実行しUIをフリーズさせない。"""
        self._set_ai_output("生成中...")

        def worker():
            result = func(content)
            self.after(0, lambda: self._set_ai_output(result))

        threading.Thread(target=worker, daemon=True).start()

    def _show_summary(self):
        self._run_ai_task(self.app.ai_service.generate_summary, self.task.get("content", ""))

    def _show_hint(self):
        self._run_ai_task(self.app.ai_service.generate_solution_hint, self.task.get("content", ""))

    def _show_advice(self):
        self._run_ai_task(self.app.ai_service.generate_study_advice, self.task.get("content", ""))

    def _delete_task(self):
        self.app.task_service.delete_task(self.task_id)
        self.app.show_page("task")

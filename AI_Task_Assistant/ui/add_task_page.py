"""課題追加画面。"""

import uuid

import customtkinter as ctk


class AddTaskPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build_layout()

    def _build_layout(self):
        ctk.CTkLabel(self, text="課題追加", font=ctk.CTkFont(size=20, weight="bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(fill="x", padx=20)

        ctk.CTkLabel(form, text="課題名").grid(row=0, column=0, sticky="w", pady=6)
        self.title_var = ctk.StringVar()
        ctk.CTkEntry(form, textvariable=self.title_var, width=300).grid(row=0, column=1, sticky="w", pady=6)

        ctk.CTkLabel(form, text="教科").grid(row=1, column=0, sticky="w", pady=6)
        self.subject_var = ctk.StringVar()
        self.subject_combo = ctk.CTkComboBox(form, variable=self.subject_var, width=300, values=[])
        self.subject_combo.grid(row=1, column=1, sticky="w", pady=6)

        ctk.CTkLabel(form, text="提出期限\n(YYYY-MM-DD HH:MM)").grid(row=2, column=0, sticky="w", pady=6)
        self.due_var = ctk.StringVar()
        ctk.CTkEntry(
            form, textvariable=self.due_var, width=300, placeholder_text="2026-08-01 23:59"
        ).grid(row=2, column=1, sticky="w", pady=6)

        ctk.CTkLabel(form, text="課題内容").grid(row=3, column=0, sticky="nw", pady=6)
        self.content_box = ctk.CTkTextbox(form, width=300, height=150)
        self.content_box.grid(row=3, column=1, sticky="w", pady=6)

        self.error_label = ctk.CTkLabel(self, text="", text_color="#c0392b")
        self.error_label.pack(anchor="w", padx=20, pady=(6, 0))

        ctk.CTkButton(self, text="保存", command=self._save_task).pack(anchor="w", padx=20, pady=20)

    def on_show(self):
        subjects = self.app.subject_service.get_all_subjects()
        self.subject_combo.configure(values=subjects)
        self.error_label.configure(text="")

    def _save_task(self):
        title = self.title_var.get().strip()
        subject = self.subject_var.get().strip()
        due_date = self.due_var.get().strip()
        content = self.content_box.get("1.0", "end").strip()

        result = self.app.task_service.add_task(
            title=title, subject=subject, due_date=due_date, content=content
        )

        # add_task は成功時に task_id(UUID文字列)、失敗時はエラーメッセージ文字列を返す。
        try:
            uuid.UUID(result)
            success = True
        except (ValueError, AttributeError, TypeError):
            success = False

        if not success:
            self.error_label.configure(text=result)
            return

        self.title_var.set("")
        self.subject_var.set("")
        self.due_var.set("")
        self.content_box.delete("1.0", "end")
        self.error_label.configure(text="")

        self.app.show_page("task")

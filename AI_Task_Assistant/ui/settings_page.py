"""設定画面（ハンバーガーメニューから遷移: 通知のオンオフ・教科管理）。"""

import customtkinter as ctk


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build_layout()

    def _build_layout(self):
        ctk.CTkLabel(self, text="設定", font=ctk.CTkFont(size=20, weight="bold")).pack(
            anchor="w", padx=20, pady=(20, 10)
        )

        notif_frame = ctk.CTkFrame(self, fg_color="transparent")
        notif_frame.pack(fill="x", padx=20, pady=10)

        self.notif_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            notif_frame, text="通知を有効にする", variable=self.notif_var, command=self._toggle_notifications
        ).pack(anchor="w")

        ctk.CTkLabel(self, text="教科の管理", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=20, pady=(20, 6)
        )

        add_frame = ctk.CTkFrame(self, fg_color="transparent")
        add_frame.pack(fill="x", padx=20)

        self.new_subject_var = ctk.StringVar()
        ctk.CTkEntry(add_frame, textvariable=self.new_subject_var, placeholder_text="新しい教科名").pack(
            side="left", padx=(0, 10)
        )
        ctk.CTkButton(add_frame, text="追加", width=70, command=self._add_subject).pack(side="left")

        self.subject_list_frame = ctk.CTkScrollableFrame(self, height=200)
        self.subject_list_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def on_show(self):
        self.notif_var.set(self.app.notifications_enabled)
        self._refresh_subjects()

    def _toggle_notifications(self):
        self.app.notifications_enabled = self.notif_var.get()

    def _add_subject(self):
        name = self.new_subject_var.get().strip()
        if name:
            self.app.subject_service.add_subject(name)
            self.new_subject_var.set("")
            self._refresh_subjects()

    def _refresh_subjects(self):
        for widget in self.subject_list_frame.winfo_children():
            widget.destroy()

        subjects = self.app.subject_service.get_all_subjects()
        if not subjects:
            ctk.CTkLabel(self.subject_list_frame, text="教科が登録されていません。").pack(pady=10)
            return

        for subject in subjects:
            row = ctk.CTkFrame(self.subject_list_frame)
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=subject).pack(side="left", padx=10, pady=6)
            ctk.CTkButton(
                row,
                text="削除",
                width=60,
                fg_color="#c0392b",
                hover_color="#922b21",
                command=lambda s=subject: self._delete_subject(s),
            ).pack(side="right", padx=10)

    def _delete_subject(self, subject: str):
        self.app.subject_service.delete_subject(subject)
        self._refresh_subjects()

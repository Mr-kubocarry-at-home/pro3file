"""締切通知サービス。

詳細設計書 3.3「締切確認・通知処理フロー」に対応。
"""

from datetime import datetime, timedelta
from typing import Dict, List

DEFAULT_THRESHOLD_HOURS = 24
DATE_FORMAT = "%Y-%m-%d %H:%M"


class NotificationService:
    def __init__(self, threshold_hours: int = DEFAULT_THRESHOLD_HOURS):
        self.threshold_hours = threshold_hours

    def check_deadlines(self, tasks: List[Dict]) -> List[Dict]:
        """現在日時と提出期限を比較し、通知対象（未通知かつ閾値以内）を抽出する。"""
        now = datetime.now()
        due_tasks = []
        for task in tasks:
            if task.get("notified"):
                continue
            due_date_str = task.get("due_date")
            if not due_date_str:
                continue
            try:
                due_date = datetime.strptime(due_date_str, DATE_FORMAT)
            except ValueError:
                continue

            remaining = due_date - now
            if remaining <= timedelta(hours=self.threshold_hours):
                due_tasks.append(task)
        return due_tasks

    def show_notification(self, title: str, message: str) -> None:
        """OSの通知機能を呼び出してポップアップを表示する。

        plyer が利用できる環境ではデスクトップ通知を、
        利用できない場合は tkinter のメッセージボックス、
        それも失敗する場合はコンソール出力にフォールバックする。
        """
        try:
            from plyer import notification as plyer_notification

            plyer_notification.notify(title=title, message=message, timeout=10)
            return
        except Exception:
            pass

        try:
            import tkinter.messagebox as messagebox

            messagebox.showinfo(title, message)
            return
        except Exception:
            pass

        print(f"[通知] {title}: {message}")

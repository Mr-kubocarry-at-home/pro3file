"""課題データモデル。

課題1件分のデータを表すクラスと、辞書(JSON)との相互変換を提供する。
"""

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Task:
    id: str
    title: str
    subject: str
    due_date: str  # "YYYY-MM-DD HH:MM" 形式
    content: str
    created_at: str
    notified: bool = False

    @staticmethod
    def create(title: str, subject: str, due_date: str, content: str) -> "Task":
        """新規課題を作成する（IDと追加日時は自動採番）。"""
        return Task(
            id=str(uuid.uuid4()),
            title=title,
            subject=subject,
            due_date=due_date,
            content=content,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
            notified=False,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "subject": self.subject,
            "due_date": self.due_date,
            "content": self.content,
            "created_at": self.created_at,
            "notified": self.notified,
        }

    @staticmethod
    def from_dict(data: dict) -> "Task":
        return Task(
            id=data.get("id", str(uuid.uuid4())),
            title=data.get("title", ""),
            subject=data.get("subject", ""),
            due_date=data.get("due_date", ""),
            content=data.get("content", ""),
            created_at=data.get("created_at", ""),
            notified=data.get("notified", False),
        )

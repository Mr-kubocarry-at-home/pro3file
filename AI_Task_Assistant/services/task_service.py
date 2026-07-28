"""課題管理サービス。

詳細設計書 3.1「課題追加処理フロー」に対応した実装。
tasks.json は {"tasks": [課題dict, ...]} の形式で保持する。
"""

import re
from typing import Dict, List, Optional

from models.task import Task
from services.json_service import JsonService

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")


class TaskService:
    def __init__(self, data_path: str = "data/tasks.json"):
        self.data_path = data_path

    def _load_tasks(self) -> List[dict]:
        data = JsonService.load_json(self.data_path)
        return data.get("tasks", [])

    def _save_tasks(self, tasks: List[dict]) -> bool:
        return JsonService.save_json(self.data_path, {"tasks": tasks})

    @staticmethod
    def _validate(title: str, due_date: str) -> Optional[str]:
        if not title or not title.strip():
            return "課題名を入力してください。"
        if not due_date or not DATE_PATTERN.match(due_date):
            return "提出期限は YYYY-MM-DD HH:MM の形式で入力してください。"
        return None

    def add_task(self, title: str, subject: str, due_date: str, content: str) -> str:
        """課題を追加する。成功時は task_id、失敗時はエラーメッセージ文字列を返す。"""
        error = self._validate(title, due_date)
        if error:
            return error

        task = Task.create(title=title, subject=subject, due_date=due_date, content=content)
        tasks = self._load_tasks()
        tasks.append(task.to_dict())

        if not self._save_tasks(tasks):
            return "課題の保存に失敗しました。"

        return task.id

    def edit_task(self, task_id: str, updated_data: dict) -> bool:
        """指定IDの課題情報を更新する。締切日を変更した場合は通知済みフラグをリセットする。"""
        tasks = self._load_tasks()
        found = False
        for t in tasks:
            if t.get("id") == task_id:
                if "due_date" in updated_data and updated_data["due_date"] != t.get("due_date"):
                    t["notified"] = False
                t.update(updated_data)
                found = True
                break
        if not found:
            return False
        return self._save_tasks(tasks)

    def delete_task(self, task_id: str) -> bool:
        tasks = self._load_tasks()
        new_tasks = [t for t in tasks if t.get("id") != task_id]
        if len(new_tasks) == len(tasks):
            return False
        return self._save_tasks(new_tasks)

    def get_task(self, task_id: str) -> Optional[Dict]:
        for t in self._load_tasks():
            if t.get("id") == task_id:
                return t
        return None

    def get_all_tasks(self) -> List[dict]:
        return self._load_tasks()

    def search_tasks(self, keyword: str = "", filter_subject: str = "") -> List[dict]:
        """キーワード・教科での絞り込み抽出を行う。締切日の昇順で返す。"""
        tasks = self._load_tasks()
        result = []
        for t in tasks:
            if filter_subject and t.get("subject") != filter_subject:
                continue
            if keyword:
                haystack = f"{t.get('title', '')} {t.get('content', '')}"
                if keyword.lower() not in haystack.lower():
                    continue
            result.append(t)
        result.sort(key=lambda x: x.get("due_date", ""))
        return result

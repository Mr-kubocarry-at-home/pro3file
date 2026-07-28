"""カレンダー表示用データ生成サービス。"""

from datetime import datetime
from typing import Callable, Dict, List, Optional


class ScheduleService:
    def __init__(self, tasks_provider: Optional[Callable[[], List[dict]]] = None):
        """tasks_provider: 課題一覧を返す関数（例: TaskService.get_all_tasks）"""
        self.tasks_provider = tasks_provider

    def get_calendar_data(self, year: int, month: int) -> Dict[int, List[dict]]:
        """指定された年月について、日付(int) -> その日が締切の課題リスト、のマッピングを生成する。"""
        tasks = self.tasks_provider() if self.tasks_provider else []
        calendar_matrix: Dict[int, List[dict]] = {}

        for task in tasks:
            due_date_str = task.get("due_date", "")
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d %H:%M")
            except ValueError:
                continue
            if due_date.year == year and due_date.month == month:
                calendar_matrix.setdefault(due_date.day, []).append(task)

        return calendar_matrix

"""教科管理サービス。

subjects.json は {"subjects": [教科名, ...]} の形式で保持する。
"""

from typing import List

from services.json_service import JsonService


class SubjectService:
    def __init__(self, data_path: str = "data/subjects.json"):
        self.data_path = data_path

    def _load(self) -> List[str]:
        data = JsonService.load_json(self.data_path)
        return data.get("subjects", [])

    def _save(self, subjects: List[str]) -> bool:
        return JsonService.save_json(self.data_path, {"subjects": subjects})

    def add_subject(self, subject_name: str) -> bool:
        if not subject_name or not subject_name.strip():
            return False
        subjects = self._load()
        if subject_name in subjects:
            return False
        subjects.append(subject_name)
        return self._save(subjects)

    def edit_subject(self, old_name: str, new_name: str) -> bool:
        if not new_name or not new_name.strip():
            return False
        subjects = self._load()
        if old_name not in subjects:
            return False
        subjects[subjects.index(old_name)] = new_name
        return self._save(subjects)

    def delete_subject(self, subject_name: str) -> bool:
        subjects = self._load()
        if subject_name not in subjects:
            return False
        subjects.remove(subject_name)
        return self._save(subjects)

    def get_all_subjects(self) -> List[str]:
        return self._load()

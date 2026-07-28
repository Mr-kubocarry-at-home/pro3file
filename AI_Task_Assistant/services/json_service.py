"""JSONファイルの読み込み・書き込みを担当するサービス。

詳細設計書 2章の I/O 定義に対応:
- JsonService.load_json(file_path) -> data: dict
- JsonService.save_json(file_path, data) -> success: bool
"""

import json
import os
from typing import Any, Dict


class JsonService:
    @staticmethod
    def load_json(file_path: str) -> Dict[str, Any]:
        """指定パスのJSONファイルを読み込む。存在しない/壊れている場合は空dictを返す。"""
        if not os.path.exists(file_path):
            return {}
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return {}
                return json.loads(content)
        except (json.JSONDecodeError, OSError):
            return {}

    @staticmethod
    def save_json(file_path: str, data: Dict[str, Any]) -> bool:
        """指定データをJSONファイルに書き込む。書き込み先ディレクトリが無ければ作成する。"""
        try:
            directory = os.path.dirname(file_path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except OSError:
            return False

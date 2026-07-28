"""AI支援サービス。

外部AI API（Anthropic Messages API）を呼び出し、課題内容の要約・解答ヒント・
学習アドバイスを生成する。詳細設計書 3.2「AI支援生成処理フロー」に対応。

APIキーは環境変数 ANTHROPIC_API_KEY から取得する。
非機能要件「AI応答は数秒程度で表示されること」に対応するため、タイムアウトを設定し、
失敗時は代替テキストを返す。
"""

import json
import os
import urllib.error
import urllib.request
from typing import Optional

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"
MODEL = "claude-sonnet-4-6"
TIMEOUT_SECONDS = 8
MAX_TOKENS = 500

FALLBACK_MESSAGE = "AI応答の取得に失敗しました。"


class AIService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")

    def _call_ai(self, prompt: str) -> str:
        if not self.api_key:
            return FALLBACK_MESSAGE
        if not prompt or not prompt.strip():
            return FALLBACK_MESSAGE

        payload = {
            "model": MODEL,
            "max_tokens": MAX_TOKENS,
            "messages": [{"role": "user", "content": prompt}],
        }
        request = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": API_VERSION,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                body = json.loads(response.read().decode("utf-8"))
                parts = [
                    block.get("text", "")
                    for block in body.get("content", [])
                    if block.get("type") == "text"
                ]
                text = "".join(parts).strip()
                return text if text else FALLBACK_MESSAGE
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError):
            return FALLBACK_MESSAGE

    def generate_summary(self, content: str) -> str:
        """課題内容の要約を取得する。"""
        prompt = (
            "以下の課題内容を、日本語で3行以内に要約してください。前置きは不要です。\n\n"
            f"課題内容:\n{content}"
        )
        return self._call_ai(prompt)

    def generate_solution_hint(self, content: str) -> str:
        """参考解答・ヒントを取得する。"""
        prompt = (
            "以下の課題内容について、答えをそのまま与えるのではなく、"
            "取り組み方の参考になるヒントを日本語で簡潔に提示してください。前置きは不要です。\n\n"
            f"課題内容:\n{content}"
        )
        return self._call_ai(prompt)

    def generate_study_advice(self, content: str) -> str:
        """学習アドバイスを取得する。"""
        prompt = (
            "以下の課題内容を踏まえて、効率よく取り組むための学習アドバイスを"
            "日本語で簡潔に提示してください。前置きは不要です。\n\n"
            f"課題内容:\n{content}"
        )
        return self._call_ai(prompt)

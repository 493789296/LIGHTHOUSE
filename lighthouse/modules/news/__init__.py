"""news 领域：LLM 舆情分析 + 每日推荐流水线（DailyStockAnalysis LLM 决策精华）。

LLM 输出仅为研究建议，绝不构成下单指令；下单必须经 trade.MainEngine 硬风控与人工确认。
"""
from __future__ import annotations

import json
import os

import httpx


class LLMAnalyzer:
    """OpenAI 兼容协议，不绑定单一厂商（DeepSeek / Gemini / Ollama 通过配置切换）。"""

    def __init__(self, client: httpx.Client | None = None) -> None:
        self.base_url = os.getenv("LIGHTHOUSE_LLM_BASE_URL", "https://api.deepseek.com/v1")
        self.api_key = os.getenv("LIGHTHOUSE_LLM_API_KEY", "")
        self.model = os.getenv("LIGHTHOUSE_LLM_MODEL", "deepseek-chat")
        self.client = client or httpx.Client(timeout=60)

    def analyze(self, code: str, context: dict) -> dict:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是A股研究助理，只输出JSON，不追高，必须给出止损位。"},
                {"role": "user", "content": json.dumps({"code": code, **context}, ensure_ascii=False)},
            ],
            "response_format": {"type": "json_object"},
        }
        resp = self.client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json=payload,
        )
        resp.raise_for_status()
        return json.loads(resp.json()["choices"][0]["message"]["content"])

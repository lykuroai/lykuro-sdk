"""Lykuro AI Gateway クライアント。

Lykuro は OpenAI/Anthropic 互換ゲートウェイのため、公式 openai / anthropic
SDK の base_url 差し替えでもそのまま使えます。この SDK は
  - プロバイダ別 base URL の解決(プロバイダごとのパス差異を吸収)
  - Chat Completions / Messages 呼び出しと SSE ストリーミング
  - モデル一覧の取得
を提供する薄いラッパーです。
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Iterator, List, Optional

import httpx

DEFAULT_BASE_URL = "https://api.lykuro.ai"

# プロバイダ別のパスプレフィックス(Lykuro の透過プロキシ仕様)
PROVIDER_PATHS: Dict[str, Dict[str, str]] = {
    "deepseek": {"openai": "/deepseek/v1", "anthropic": "/deepseek/anthropic"},
    "alibaba": {
        "openai": "/alibaba/compatible-mode/v1",
        "anthropic": "/alibaba/apps/anthropic",
    },
    "openai": {"openai": "/openai/v1"},
    "anthropic": {"anthropic": "/anthropic"},
    "google": {"openai": "/google/v1beta/openai"},
    "kimi": {"openai": "/kimi/v1", "anthropic": "/kimi/anthropic"},
}


class LykuroError(Exception):
    """Lykuro API がエラーを返したときに送出される。"""

    def __init__(self, status: int, body: str) -> None:
        self.status = status
        self.body = body
        super().__init__(f"Lykuro API error {status}: {body[:300]}")


class Lykuro:
    """Lykuro AI Gateway クライアント。

    使用例::

        from lykuro import Lykuro

        client = Lykuro()  # LYKURO_API_KEY 環境変数を使用
        res = client.chat(
            provider="deepseek",
            model="deepseek-v4-flash",
            messages=[{"role": "user", "content": "こんにちは"}],
        )
        print(res["choices"][0]["message"]["content"])
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 600.0,
    ) -> None:
        key = api_key or os.environ.get("LYKURO_API_KEY")
        if not key:
            raise ValueError(
                "Lykuro API key is required (pass api_key or set LYKURO_API_KEY)"
            )
        self._api_key = key
        self._base_url = base_url.rstrip("/")
        self._http = httpx.Client(timeout=timeout)

    # ── base URL ─────────────────────────────────────────────────────────

    def base_for(self, provider: str, protocol: str = "openai") -> str:
        """公式 openai / anthropic SDK の base_url に渡す URL を返す。"""
        path = PROVIDER_PATHS.get(provider, {}).get(protocol)
        if not path:
            raise ValueError(
                f'provider "{provider}" does not expose a {protocol}-compatible endpoint'
            )
        return self._base_url + path

    # ── OpenAI 互換 Chat Completions ────────────────────────────────────

    def chat(
        self,
        provider: str,
        model: str,
        messages: List[Dict[str, Any]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """非ストリーミングの Chat Completions。レスポンス JSON を返す。"""
        url = f"{self.base_for(provider, 'openai')}/chat/completions"
        body = {"model": model, "messages": messages, **kwargs, "stream": False}
        res = self._post(url, body, {"Authorization": f"Bearer {self._api_key}"})
        return res.json()

    def chat_stream(
        self,
        provider: str,
        model: str,
        messages: List[Dict[str, Any]],
        **kwargs: Any,
    ) -> Iterator[Dict[str, Any]]:
        """ストリーミングの Chat Completions。SSE チャンクを逐次 yield する。"""
        url = f"{self.base_for(provider, 'openai')}/chat/completions"
        body = {"model": model, "messages": messages, **kwargs, "stream": True}
        yield from self._post_stream(
            url, body, {"Authorization": f"Bearer {self._api_key}"}
        )

    # ── Anthropic 互換 Messages ─────────────────────────────────────────

    def message(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        max_tokens: int,
        provider: str = "anthropic",
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """非ストリーミングの Messages。レスポンス JSON を返す。"""
        url = f"{self.base_for(provider, 'anthropic')}/v1/messages"
        body = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            **kwargs,
            "stream": False,
        }
        res = self._post(
            url,
            body,
            {"x-api-key": self._api_key, "anthropic-version": "2023-06-01"},
        )
        return res.json()

    def message_stream(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        max_tokens: int,
        provider: str = "anthropic",
        **kwargs: Any,
    ) -> Iterator[Dict[str, Any]]:
        """ストリーミングの Messages。SSE イベントを逐次 yield する。"""
        url = f"{self.base_for(provider, 'anthropic')}/v1/messages"
        body = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            **kwargs,
            "stream": True,
        }
        yield from self._post_stream(
            url,
            body,
            {"x-api-key": self._api_key, "anthropic-version": "2023-06-01"},
        )

    # ── モデル一覧 ───────────────────────────────────────────────────────

    def models(self) -> Dict[str, Any]:
        """公開モデル一覧(/v1/models、認証不要)。"""
        res = self._http.get(f"{self._base_url}/v1/models")
        if res.status_code != 200:
            raise LykuroError(res.status_code, res.text)
        return res.json()

    # ── 内部 ────────────────────────────────────────────────────────────

    def _post(
        self, url: str, body: Dict[str, Any], headers: Dict[str, str]
    ) -> httpx.Response:
        res = self._http.post(
            url, json=body, headers={"Content-Type": "application/json", **headers}
        )
        if res.status_code != 200:
            raise LykuroError(res.status_code, res.text)
        return res

    def _post_stream(
        self, url: str, body: Dict[str, Any], headers: Dict[str, str]
    ) -> Iterator[Dict[str, Any]]:
        with self._http.stream(
            "POST",
            url,
            json=body,
            headers={"Content-Type": "application/json", **headers},
        ) as res:
            if res.status_code != 200:
                res.read()
                raise LykuroError(res.status_code, res.text)
            for line in res.iter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    return
                if data:
                    yield json.loads(data)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "Lykuro":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

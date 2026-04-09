import json
import time
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlencode

import requests
import websocket


@dataclass
class DeepgramModel:
    canonical_name: str
    display_name: str
    languages: list[str]


class DeepgramStreamingSession:
    def __init__(self, api_key: str, model: str, language: str) -> None:
        self.api_key = api_key
        self.model = model
        self.language = language
        self.ws: Optional[websocket.WebSocket] = None
        self.transcript_parts: list[str] = []

    def connect(self) -> None:
        if not self.api_key:
            raise ValueError("Deepgram API key is empty")

        query = urlencode(
            {
                "encoding": "linear16",
                "sample_rate": "16000",
                "channels": "1",
                "model": self.model,
                "language": self.language,
                "punctuate": "true",
                "interim_results": "true",
            }
        )
        url = f"wss://api.deepgram.com/v1/listen?{query}"
        self.ws = websocket.create_connection(
            url,
            header=[f"Authorization: Token {self.api_key}"],
            timeout=10,
            enable_multithread=True,
        )
        self.ws.settimeout(0.35)

    def send_audio_chunk(self, audio_bytes: bytes) -> None:
        if self.ws is None:
            return
        try:
            self.ws.send_binary(audio_bytes)
        except Exception:
            pass

    def finalize(self, timeout_seconds: float = 3.0) -> str:
        if self.ws is None:
            return ""

        start = time.monotonic()
        try:
            self.ws.send_binary(b"")
        except Exception:
            pass

        while time.monotonic() - start < timeout_seconds:
            try:
                raw = self.ws.recv()
                if not raw:
                    continue
                message = json.loads(raw)
                transcript = (
                    message.get("channel", {})
                    .get("alternatives", [{}])[0]
                    .get("transcript", "")
                    .strip()
                )
                if message.get("is_final") and transcript:
                    self.transcript_parts.append(transcript)

                if message.get("is_final") and message.get("speech_final"):
                    break
            except websocket.WebSocketTimeoutException:
                continue
            except Exception:
                break

        final_text = " ".join(self.transcript_parts).strip()
        self.close()
        return final_text

    def close(self) -> None:
        if self.ws is not None:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None


class DeepgramService:
    MODELS_URL = "https://api.deepgram.com/v1/models"

    @staticmethod
    def fetch_models(api_key: str) -> list[DeepgramModel]:
        if not api_key:
            return []

        headers = {"Authorization": f"Token {api_key}"}
        response = requests.get(DeepgramService.MODELS_URL, headers=headers, timeout=12)
        response.raise_for_status()
        payload = response.json()

        grouped_languages: dict[str, set[str]] = {}
        display_names: dict[str, str] = {}
        streaming_support: dict[str, bool] = {}

        for model in payload.get("stt", []):
            canonical = model.get("canonical_name")
            if not canonical:
                continue
            streaming_support[canonical] = streaming_support.get(canonical, False) or bool(
                model.get("streaming")
            )
            if canonical not in display_names:
                display_names[canonical] = model.get("name", canonical)
            grouped_languages.setdefault(canonical, set()).update(model.get("languages", []))

        models: list[DeepgramModel] = []
        for canonical, supports_streaming in streaming_support.items():
            if not supports_streaming:
                continue
            languages = sorted(grouped_languages.get(canonical, set()))
            if canonical.startswith("nova-2") or canonical.startswith("nova-3"):
                if "multi" not in languages:
                    languages.append("multi")
            models.append(
                DeepgramModel(
                    canonical_name=canonical,
                    display_name=display_names.get(canonical, canonical),
                    languages=languages,
                )
            )

        models.sort(key=lambda m: m.canonical_name)
        return models

    @staticmethod
    def get_balance(api_key: str) -> str:
        if not api_key:
            return "No Deepgram API key"

        headers = {"Authorization": f"Token {api_key}"}

        try:
            response = requests.get(
                "https://api.deepgram.com/v1/manage/balances",
                headers=headers,
                timeout=12,
            )
            if response.ok:
                data = response.json()
                balances = data.get("balances", [])
                if balances:
                    first = balances[0]
                    amount = first.get("amount")
                    currency = str(first.get("currency", "USD")).upper()
                    if amount is not None:
                        return f"{float(amount):.2f} {currency}"
                return "Connected (balance unavailable)"

            if response.status_code == 404:
                return "Balance endpoint not available"
            if response.status_code in (401, 403):
                return "Unauthorized API key"
            return f"Unavailable ({response.status_code})"
        except Exception as exc:
            return f"Unavailable ({exc})"

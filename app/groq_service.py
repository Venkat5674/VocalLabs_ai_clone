from dataclasses import dataclass

import requests


@dataclass
class GroqModel:
    model_id: str


@dataclass
class GroqProcessingOptions:
    code_mix: str = ""
    fix_spelling: bool = False
    fix_grammar: bool = False
    target_language: str = ""

    @property
    def has_any_step(self) -> bool:
        return bool(self.code_mix or self.fix_spelling or self.fix_grammar or self.target_language)


class GroqService:
    MODELS_URL = "https://api.groq.com/openai/v1/models"
    CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"

    @staticmethod
    def fetch_models(api_key: str) -> list[GroqModel]:
        if not api_key:
            return []

        response = requests.get(
            GroqService.MODELS_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=12,
        )
        response.raise_for_status()
        payload = response.json()
        models = [
            GroqModel(model_id=item["id"])
            for item in payload.get("data", [])
            if item.get("object") == "model"
        ]
        models.sort(key=lambda m: m.model_id)
        return models

    @staticmethod
    def process_text(
        text: str,
        options: GroqProcessingOptions,
        api_key: str,
        model: str,
    ) -> str:
        if not text.strip() or not api_key or not model or not options.has_any_step:
            return text

        instructions: list[str] = []
        step = 1

        if options.code_mix:
            instructions.append(
                f"{step}. The input is in {options.code_mix}. Transliterate non-Roman script to Roman script, keep English words as-is, and do not translate meaning."
            )
            step += 1
        if options.fix_spelling:
            instructions.append(f"{step}. Fix spelling mistakes without changing meaning.")
            step += 1
        if options.fix_grammar:
            instructions.append(f"{step}. Fix grammar mistakes without adding extra content.")
            step += 1
        if options.target_language:
            instructions.append(f"{step}. Translate the entire text to {options.target_language}.")

        system_prompt = (
            "Process the text by applying these steps in order:\n"
            + "\n".join(instructions)
            + "\nReturn only final text."
        )

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
            "temperature": 0,
        }

        response = requests.post(
            GroqService.CHAT_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=30,
        )

        if not response.ok:
            return text

        body = response.json()
        return (
            body.get("choices", [{}])[0]
            .get("message", {})
            .get("content", text)
            .strip()
            or text
        )

    @staticmethod
    def get_balance(api_key: str) -> str:
        if not api_key:
            return "No Groq API key configured"

        headers = {"Authorization": f"Bearer {api_key}"}

        # Groq's billing endpoint compatibility can vary by account.
        for url in [
            "https://api.groq.com/openai/v1/dashboard/billing/credit_grants",
            "https://api.groq.com/openai/v1/dashboard/billing/subscription",
        ]:
            try:
                response = requests.get(url, headers=headers, timeout=12)
                if not response.ok:
                    continue

                data = response.json()
                if "total_available" in data:
                    return f"${float(data['total_available']):.2f} available"
                if "hard_limit_usd" in data:
                    return f"${float(data['hard_limit_usd']):.2f} limit"
                return "Connected (billing endpoint reachable)"
            except Exception:
                continue

        try:
            models_resp = requests.get(GroqService.MODELS_URL, headers=headers, timeout=12)
            if models_resp.ok:
                return "Connected (billing unavailable on this account)"
            return f"Unavailable ({models_resp.status_code})"
        except Exception as exc:
            return f"Unavailable ({exc})"

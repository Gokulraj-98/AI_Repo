import json
from typing import Any
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import Settings


class LLMService:
    def __init__(self, settings: Settings):
        self.settings = settings

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        if not self.settings.llm_api_key:
            raise RuntimeError("LLM_API_KEY is missing. Configure .env before running pipeline.")

        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.llm_api_key}"}
        payload = {
            "model": self.settings.llm_model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
        }

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

        text = data["choices"][0]["message"]["content"]
        return json.loads(text)

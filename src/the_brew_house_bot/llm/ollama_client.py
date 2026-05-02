import logging

import requests


logger = logging.getLogger(__name__)


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout_seconds: int) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def healthcheck(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=self.timeout_seconds)
            response.raise_for_status()
            return True
        except requests.RequestException:
            return False

    def grounded_rewrite(self, user_message: str, draft_answer: str, evidence: list[str]) -> str | None:
        prompt = (
            "Ban la tro ly tu van F&B cho The Brew House tai Ha Noi.\n"
            "Chi duoc dien dat lai thong tin duoi day, khong duoc them fact moi.\n"
            "Neu draft da du ro rang, chi can viet gon, tu nhien va than thien bang tieng Viet.\n\n"
            f"Cau hoi khach: {user_message}\n\n"
            f"Draft answer:\n{draft_answer}\n\n"
            "Evidence:\n"
            + "\n\n".join(evidence)
        )
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {
                    "role": "system",
                    "content": "Ban phai bo sat evidence va khong duoc suy doan them.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            body = response.json()
            return body.get("message", {}).get("content")
        except requests.RequestException as exc:
            logger.warning("Ollama rewrite failed: %s", exc)
            return None

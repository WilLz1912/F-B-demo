import json
from pathlib import Path
from typing import Any

from the_brew_house_bot.schemas.models import RetrievalDocument
from the_brew_house_bot.services.router import normalize_text


class LocalRetrievalIndex:
    def __init__(self, docs_path: Path) -> None:
        self.docs_path = docs_path
        self.documents: list[RetrievalDocument] = []
        self._normalized_text: dict[str, str] = {}

    def rebuild(self, documents: list[RetrievalDocument]) -> None:
        self.documents = documents
        self._normalized_text = {doc.id: normalize_text(doc.text) for doc in documents}

    def load(self) -> None:
        payload = json.loads(self.docs_path.read_text(encoding="utf-8"))
        self.documents = [RetrievalDocument.model_validate(item) for item in payload]
        self._normalized_text = {doc.id: normalize_text(doc.text) for doc in self.documents}

    def count(self) -> int:
        return len(self.documents)

    def query(self, text: str, top_k: int) -> list[dict[str, Any]]:
        query = normalize_text(text)
        query_tokens = set(query.split())
        rows: list[dict[str, Any]] = []

        for document in self.documents:
            normalized_document = self._normalized_text.get(document.id, "")
            document_tokens = set(normalized_document.split())
            token_overlap = len(query_tokens & document_tokens)
            substring_bonus = 2 if query and query in normalized_document else 0
            score = token_overlap + substring_bonus
            if score <= 0:
                continue
            rows.append(
                {
                    "id": document.id,
                    "document": document.text,
                    "metadata": document.metadata,
                    "distance": round(1 / (score + 1), 4),
                    "score": score,
                }
            )

        rows.sort(key=lambda item: (-item["score"], item["distance"], item["id"]))
        return rows[:top_k]

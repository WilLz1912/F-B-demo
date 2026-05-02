import json
import hashlib

from the_brew_house_bot.core.config import Settings
from the_brew_house_bot.data.loader import load_store_knowledge
from the_brew_house_bot.ingest.normalize import normalize_knowledge, write_retrieval_documents
from the_brew_house_bot.llm.ollama_client import OllamaClient
from the_brew_house_bot.retrieval.index import LocalRetrievalIndex
from the_brew_house_bot.schemas.models import ChatResponse, StoreKnowledge, TraceStep
from the_brew_house_bot.services.recommender import recommend_items
from the_brew_house_bot.services.router import classify_intent, extract_menu_entities


class ChatbotService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.knowledge: StoreKnowledge | None = None
        self.index: LocalRetrievalIndex | None = None
        self.ollama_client: OllamaClient | None = None
        self.ollama_ready = False

    def bootstrap(self) -> None:
        self._ensure_processed_data()
        self.knowledge = load_store_knowledge(self.settings.processed_data_path)
        self.index = LocalRetrievalIndex(self.settings.retrieval_docs_path)
        self.index.load()
        if self.settings.ollama_enabled:
            self.ollama_client = OllamaClient(
                base_url=self.settings.ollama_base_url,
                model=self.settings.ollama_model,
                timeout_seconds=self.settings.llm_timeout_seconds,
            )
            self.ollama_ready = self.ollama_client.healthcheck()

    def _ensure_processed_data(self) -> None:
        existing_manifest = {}
        if self.settings.manifest_path.exists():
            existing_manifest = json.loads(self.settings.manifest_path.read_text(encoding="utf-8"))
        processed_ok = self.settings.processed_data_path.exists()
        docs_ok = self.settings.retrieval_docs_path.exists()
        raw_text = self.settings.raw_data_path.read_text(encoding="utf-8")
        raw_hash = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()

        knowledge, documents, _ = normalize_knowledge(
            raw_path=self.settings.raw_data_path,
            processed_path=self.settings.processed_data_path,
            manifest_path=self.settings.manifest_path,
        )
        write_retrieval_documents(documents, self.settings.retrieval_docs_path)
        self.index = LocalRetrievalIndex(self.settings.retrieval_docs_path)
        self.index.rebuild(documents)

        if (not existing_manifest) or (not processed_ok) or (not docs_ok):
            return

        if existing_manifest.get("source_hash") != raw_hash:
            return

        if self.index.count() != len(documents):
            return

    def health(self) -> dict[str, object]:
        return {
            "processed_data_ready": self.settings.processed_data_path.exists(),
            "manifest_ready": self.settings.manifest_path.exists(),
            "retrieval_docs_ready": self.settings.retrieval_docs_path.exists(),
            "retrieval_ready": self.index is not None,
            "ollama_enabled": self.settings.ollama_enabled,
            "ollama_ready": self.ollama_ready,
            "ollama_model": self.settings.ollama_model,
        }

    def answer(self, message: str) -> ChatResponse:
        if self.knowledge is None or self.index is None:
            raise RuntimeError("Service is not bootstrapped.")

        intent = classify_intent(message)
        entities = extract_menu_entities(message, self.knowledge)
        trace = [
            TraceStep(key="intent", value=intent),
            TraceStep(key="entities", value=entities),
        ]

        draft_answer, retrieved_ids, evidence = self._build_answer(intent, message, entities)
        trace.append(TraceStep(key="retrieved_doc_ids", value=retrieved_ids))

        mode = "deterministic"
        if self.ollama_ready and self.ollama_client is not None:
            rewritten = self.ollama_client.grounded_rewrite(message, draft_answer, evidence)
            if rewritten:
                draft_answer = rewritten
                mode = "deterministic+ollama"
            else:
                trace.append(TraceStep(key="fallback_reason", value="ollama_rewrite_failed"))
        elif self.settings.ollama_enabled:
            trace.append(TraceStep(key="fallback_reason", value="ollama_unavailable"))

        return ChatResponse(
            answer=draft_answer,
            intent=intent,
            mode=mode,
            trace=trace,
        )

    def _build_answer(self, intent: str, message: str, entities: list[str]) -> tuple[str, list[str], list[str]]:
        if self.knowledge is None or self.index is None:
            raise RuntimeError("Service is not bootstrapped.")

        if intent == "price_lookup":
            if entities:
                item = self._get_item(entities[0])
                return (
                    f"{item.name} hien co gia {item.price_vnd:,} VND. Mon nay thuoc nhom {item.category} va co mo ta: {item.description}",
                    [],
                    [item.model_dump_json()],
                )
            return (
                "Ban muon hoi gia mon nao? Hien tai menu noi bat gom Drip Arabica, Salted Caramel Latte, Cold Brew Orange va Matcha Oat Latte.",
                [],
                [],
            )

        if intent == "menu_lookup":
            summary = []
            for item in self.knowledge.menu_items[:5]:
                summary.append(f"- {item.name}: {item.price_vnd:,} VND")
            return (
                "Menu hien co mot so mon tieu bieu:\n" + "\n".join(summary),
                [],
                [],
            )

        if intent == "bestseller":
            items = [item for item in self.knowledge.menu_items if item.bestseller]
            text = "\n".join(f"- {item.name}: {item.price_vnd:,} VND" for item in items)
            return ("Cac mon ban chay tai The Brew House hien la:\n" + text, [], [])

        if intent == "opening_hours":
            hours = self.knowledge.store.opening_hours
            return (
                f"The Brew House mo cua thuong vao {hours.get('weekdays')} va cuoi tuan vao {hours.get('weekends')}.",
                [],
                [],
            )

        if intent == "workspace":
            wifi = self.knowledge.store.wifi
            notes = " ".join(self.knowledge.store.workspace_notes)
            return (
                f"Quan co wifi mien phi ({wifi.get('network_name')}). {wifi.get('password_note')} {wifi.get('power_outlets')}. {notes}",
                [],
                [],
            )

        if intent in {"reservation", "delivery", "payment", "refund"}:
            policy = self.knowledge.policies[intent]
            details = " ".join(policy.details) if policy.details else ", ".join(policy.methods)
            return (f"{policy.summary} {details}".strip(), [], [policy.model_dump_json()])

        if intent == "recommendation":
            items = recommend_items(message, self.knowledge.menu_items)
            if items:
                text = "\n".join(
                    f"- {item.name}: {item.price_vnd:,} VND. {item.description}" for item in items
                )
                evidence = [item.model_dump_json() for item in items]
                return ("Mình goi y cho ban cac lua chon nay:\n" + text, [], evidence)

        retrieved = self.index.query(message, top_k=self.settings.top_k)
        if retrieved:
            snippets = []
            doc_ids = []
            evidence = []
            for row in retrieved:
                doc_ids.append(row["id"])
                evidence.append(row["document"])
                snippets.append(f"- {row['document']}")
            return (
                "Mình tim thay cac thong tin lien quan nhat:\n" + "\n".join(snippets),
                doc_ids,
                evidence,
            )

        return (
            "Mình chua tim du thong tin trong bo du lieu hien tai. Ban co the hoi ro hon ve menu, gia, gio mo cua, wifi, dat ban, giao hang, thanh toan hoac hoan tien.",
            [],
            [],
        )

    def _get_item(self, item_id: str):
        if self.knowledge is None:
            raise RuntimeError("Knowledge not loaded.")
        for item in self.knowledge.menu_items:
            if item.id == item_id:
                return item
        raise KeyError(item_id)

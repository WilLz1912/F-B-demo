import hashlib
import json
from pathlib import Path

from the_brew_house_bot.schemas.models import IngestManifest, RetrievalDocument, StoreKnowledge


def load_raw_knowledge(path: Path) -> StoreKnowledge:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return StoreKnowledge.model_validate(payload)


def build_retrieval_documents(knowledge: StoreKnowledge) -> list[RetrievalDocument]:
    documents: list[RetrievalDocument] = []

    for faq in knowledge.faqs:
        documents.append(
            RetrievalDocument(
                id=f"faq::{faq.id}",
                text=f"Cau hoi: {faq.question}\nTra loi: {faq.answer}",
                metadata={"kind": "faq", "source_id": faq.id, "question": faq.question},
            )
        )

    for item in knowledge.menu_items:
        documents.append(
            RetrievalDocument(
                id=f"menu::{item.id}",
                text=(
                    f"Mon: {item.name}\n"
                    f"Danh muc: {item.category}\n"
                    f"Gia: {item.price_vnd} VND\n"
                    f"Mo ta: {item.description}\n"
                    f"Tags: {', '.join(item.tags)}\n"
                    f"Phu hop: {', '.join(item.suitable_for)}"
                ),
                metadata={
                    "kind": "menu_item",
                    "source_id": item.id,
                    "name": item.name,
                    "category": item.category,
                    "bestseller": item.bestseller,
                },
            )
        )

    for policy_name, policy in knowledge.policies.items():
        details = " ".join(policy.details)
        methods = ", ".join(policy.methods)
        documents.append(
            RetrievalDocument(
                id=f"policy::{policy_name}",
                text=(
                    f"Chinh sach {policy_name}: {policy.summary}\n"
                    f"Chi tiet: {details}\n"
                    f"Methods: {methods}"
                ).strip(),
                metadata={"kind": "policy", "source_id": policy_name},
            )
        )

    workspace_text = " ".join(knowledge.store.workspace_notes)
    documents.append(
        RetrievalDocument(
            id="store::workspace",
            text=(
                f"Thong tin quan: {knowledge.store.name} tai {knowledge.store.address}\n"
                f"Gio mo cua: thuong {knowledge.store.opening_hours.get('weekdays')} | "
                f"cuoi tuan {knowledge.store.opening_hours.get('weekends')}\n"
                f"Wifi: {knowledge.store.wifi.get('network_name')}\n"
                f"Workspace: {workspace_text}"
            ),
            metadata={"kind": "store_info", "source_id": "workspace"},
        )
    )
    return documents


def build_manifest(raw_text: str, knowledge: StoreKnowledge, documents: list[RetrievalDocument]) -> IngestManifest:
    return IngestManifest(
        source_hash=hashlib.sha256(raw_text.encode("utf-8")).hexdigest(),
        menu_item_count=len(knowledge.menu_items),
        faq_count=len(knowledge.faqs),
        retrieval_doc_count=len(documents),
    )


def normalize_knowledge(raw_path: Path, processed_path: Path, manifest_path: Path) -> tuple[StoreKnowledge, list[RetrievalDocument], IngestManifest]:
    raw_text = raw_path.read_text(encoding="utf-8")
    knowledge = StoreKnowledge.model_validate_json(raw_text)
    documents = build_retrieval_documents(knowledge)
    manifest = build_manifest(raw_text, knowledge, documents)

    processed_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    processed_path.write_text(
        knowledge.model_dump_json(indent=2),
        encoding="utf-8",
    )
    manifest_path.write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )
    return knowledge, documents, manifest


def write_retrieval_documents(documents: list[RetrievalDocument], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps([document.model_dump() for document in documents], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

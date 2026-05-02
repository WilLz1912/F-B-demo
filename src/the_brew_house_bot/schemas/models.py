from typing import Any

from pydantic import BaseModel, Field


class MenuItem(BaseModel):
    id: str
    name: str
    category: str
    price_vnd: int
    description: str
    tags: list[str] = Field(default_factory=list)
    suitable_for: list[str] = Field(default_factory=list)
    bestseller: bool = False


class StoreInfo(BaseModel):
    name: str
    city: str
    address: str
    opening_hours: dict[str, str]
    wifi: dict[str, Any]
    workspace_notes: list[str] = Field(default_factory=list)


class Policy(BaseModel):
    summary: str
    available: bool | None = None
    details: list[str] = Field(default_factory=list)
    methods: list[str] = Field(default_factory=list)


class FAQItem(BaseModel):
    id: str
    question: str
    answer: str


class StoreKnowledge(BaseModel):
    store: StoreInfo
    menu_items: list[MenuItem]
    policies: dict[str, Policy]
    faqs: list[FAQItem]


class RetrievalDocument(BaseModel):
    id: str
    text: str
    metadata: dict[str, Any]


class IngestManifest(BaseModel):
    source_hash: str
    menu_item_count: int
    faq_count: int
    retrieval_doc_count: int


class ChatRequest(BaseModel):
    message: str
    debug: bool = False


class TraceStep(BaseModel):
    key: str
    value: Any


class ChatResponse(BaseModel):
    answer: str
    intent: str
    mode: str
    trace: list[TraceStep] = Field(default_factory=list)

import re
import unicodedata

from the_brew_house_bot.schemas.models import StoreKnowledge


def normalize_text(text: str) -> str:
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


INTENT_KEYWORDS = [
    ("price_lookup", ["gia", "bao nhieu", "cost", "gia tien"]),
    ("opening_hours", ["gio mo cua", "may gio", "dong cua", "mo cua"]),
    ("recommendation", ["goi y", "phu hop", "nen uong", "chon mon", "de xuat"]),
    ("bestseller", ["ban chay", "best seller", "noi bat"]),
    ("workspace", ["wifi", "lam viec", "hoc bai", "o cam", "khong gian"]),
    ("reservation", ["dat ban", "giu ban", "book ban", "reservation"]),
    ("delivery", ["giao hang", "ship", "mang di", "delivery"]),
    ("payment", ["thanh toan", "tra bang", "the", "chuyen khoan", "vi"]),
    ("refund", ["hoan tien", "doi tra", "sai mon", "refund"]),
    ("menu_lookup", ["menu", "co mon gi", "do an", "do uong"]),
]


def classify_intent(message: str) -> str:
    normalized = normalize_text(message)
    scored_intents: list[tuple[int, int, str]] = []
    for priority, (intent, keywords) in enumerate(INTENT_KEYWORDS):
        score = sum(1 for keyword in keywords if keyword in normalized)
        if score > 0:
            scored_intents.append((score, -priority, intent))
    if scored_intents:
        scored_intents.sort(reverse=True)
        return scored_intents[0][2]
    return "faq"


def extract_menu_entities(message: str, knowledge: StoreKnowledge) -> list[str]:
    normalized_message = normalize_text(message)
    entities: list[str] = []
    for item in knowledge.menu_items:
        if normalize_text(item.name) in normalized_message:
            entities.append(item.id)
    return entities

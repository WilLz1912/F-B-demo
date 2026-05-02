import json
from pathlib import Path

from the_brew_house_bot.schemas.models import StoreKnowledge


def load_store_knowledge(path: Path) -> StoreKnowledge:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return StoreKnowledge.model_validate(payload)

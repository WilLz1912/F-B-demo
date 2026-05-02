from the_brew_house_bot.schemas.models import MenuItem
from the_brew_house_bot.services.router import normalize_text


PREFERENCE_MAP = {
    "it ngot": ["it ngot"],
    "khong qua ngot": ["it ngot"],
    "lam viec": ["lam viec"],
    "thanh mat": ["thanh mat", "thanh"],
    "khong coffee": ["khong coffee"],
    "khong ca phe": ["khong coffee"],
    "an sang": ["an nhe", "sang"],
}


def recommend_items(message: str, menu_items: list[MenuItem]) -> list[MenuItem]:
    normalized = normalize_text(message)
    matched_tags: list[str] = []
    for pattern, tags in PREFERENCE_MAP.items():
        if pattern in normalized:
            matched_tags.extend(tags)

    if not matched_tags:
        bestsellers = [item for item in menu_items if item.bestseller]
        return bestsellers[:3]

    scored: list[tuple[int, MenuItem]] = []
    for item in menu_items:
        haystack = " ".join(item.tags + item.suitable_for)
        score = sum(1 for tag in matched_tags if tag in haystack)
        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda pair: (-pair[0], pair[1].price_vnd))
    return [item for _, item in scored[:3]]

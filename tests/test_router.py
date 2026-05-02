from the_brew_house_bot.services.router import classify_intent, normalize_text


def test_normalize_text_removes_accents() -> None:
    assert normalize_text("đặt bàn cuối tuần") == "dat ban cuoi tuan"


def test_classify_intent_for_price() -> None:
    assert classify_intent("Gia Drip Arabica bao nhieu?") == "price_lookup"


def test_classify_intent_for_workspace() -> None:
    assert classify_intent("Quan co wifi va o cam khong?") == "workspace"


def test_classify_intent_prefers_recommendation_when_user_asks_for_suggestion() -> None:
    assert classify_intent("Toi muon goi y mot mon it ngot de ngoi lam viec") == "recommendation"

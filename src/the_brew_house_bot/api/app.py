from contextlib import asynccontextmanager

from fastapi import FastAPI

from the_brew_house_bot.core.config import get_settings
from the_brew_house_bot.core.logging import configure_logging
from the_brew_house_bot.schemas.models import ChatRequest, ChatResponse
from the_brew_house_bot.services.chatbot import ChatbotService


settings = get_settings()
service = ChatbotService(settings)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    service.bootstrap()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, object]:
    return service.health()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    return service.answer(request.message)

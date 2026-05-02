from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="The Brew House Bot", alias="APP_NAME")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    raw_data_path: Path = Field(default=ROOT_DIR / "data" / "raw" / "store.json", alias="RAW_DATA_PATH")
    processed_data_path: Path = Field(
        default=ROOT_DIR / "data" / "processed" / "store.normalized.json",
        alias="PROCESSED_DATA_PATH",
    )
    manifest_path: Path = Field(
        default=ROOT_DIR / "data" / "processed" / "ingest_manifest.json",
        alias="MANIFEST_PATH",
    )
    retrieval_docs_path: Path = Field(
        default=ROOT_DIR / "data" / "processed" / "retrieval_documents.json",
        alias="RETRIEVAL_DOCS_PATH",
    )
    top_k: int = Field(default=3, alias="TOP_K")
    ollama_enabled: bool = Field(default=False, alias="OLLAMA_ENABLED")
    ollama_base_url: str = Field(default="http://127.0.0.1:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="qwen3:4b", alias="OLLAMA_MODEL")
    llm_timeout_seconds: int = Field(default=20, alias="LLM_TIMEOUT_SECONDS")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.raw_data_path = Path(settings.raw_data_path)
    settings.processed_data_path = Path(settings.processed_data_path)
    settings.manifest_path = Path(settings.manifest_path)
    settings.retrieval_docs_path = Path(settings.retrieval_docs_path)
    return settings

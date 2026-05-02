from the_brew_house_bot.core.config import get_settings
from the_brew_house_bot.ingest.normalize import normalize_knowledge, write_retrieval_documents


def main() -> None:
    settings = get_settings()
    knowledge, documents, manifest = normalize_knowledge(
        raw_path=settings.raw_data_path,
        processed_path=settings.processed_data_path,
        manifest_path=settings.manifest_path,
    )
    write_retrieval_documents(documents, settings.retrieval_docs_path)
    print(
        {
            "menu_items": len(knowledge.menu_items),
            "faqs": len(knowledge.faqs),
            "retrieval_documents": len(documents),
            "source_hash": manifest.source_hash,
        }
    )


if __name__ == "__main__":
    main()

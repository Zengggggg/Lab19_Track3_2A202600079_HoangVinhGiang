import filecmp
import os
import shutil
from pathlib import Path
from dotenv import load_dotenv

from NodeRAG import NodeConfig, NodeRag
from neo4j_writer import Neo4jWriter

load_dotenv()

MAIN_FOLDER = Path("graph_data")
INPUT_FOLDER = MAIN_FOLDER / "input"
CORPUS_DIR = Path("corpus")


def ensure_folders():
    INPUT_FOLDER.mkdir(parents=True, exist_ok=True)


def copy_corpus():
    txt_files = list(CORPUS_DIR.glob("*.txt"))
    for f in txt_files:
        target = INPUT_FOLDER / f.name
        if not target.exists():
            shutil.copy2(f, target)


def build_config():
    return NodeConfig(config = {
        "main_folder": str(MAIN_FOLDER),
        "language": "English",
        "chunk_size": 1048,
        "web_ui": True, # Bật flag UI trong config
        "model_config": {
            "service_provider": "openai",
            "api_keys": os.getenv("OPENAI_API_KEY"),
            "model_name": "gpt-4o-mini",
            "temperature": 0.0,
            "max_tokens": 10000,
            "rate_limit": 50,
        },
        "embedding_config": {
            "service_provider": "openai_embedding",
            "api_keys": os.getenv("OPENAI_API_KEY"),
            "embedding_model_name": "text-embedding-3-small",
            "rate_limit": 50,
        },
        "database_config": {
            "uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            "username": os.getenv("NEO4J_USERNAME", "neo4j"),
            "password": os.getenv("NEO4J_PASSWORD", "password"),
        },
    })


# 🔥 FAKE ENTITY EXTRACTOR (simple nhưng chạy được)
def extract_entities(text):
    words = text.split()
    return list(set([w for w in words if w.istitle()]))


def export_to_neo4j():
    writer = Neo4jWriter()

    # ⚠️ clear DB để test
    writer.clear_db()

    txt_files = list(INPUT_FOLDER.glob("*.txt"))

    for file in txt_files:
        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        chunks = content.split("\n\n")

        for i, chunk in enumerate(chunks):
            entities = extract_entities(chunk)

            writer.insert_chunk_with_entities(
                doc_name=file.name,
                chunk_id=f"{file.name}_{i}",
                text=chunk,
                entities=entities
            )

    writer.close()


def main():
    ensure_folders()
    copy_corpus()

    config = build_config()
    rag = NodeRag(config=config)

    print("Running NodeRAG...")
    rag.run()

    print("Exporting to Neo4j...")
    export_to_neo4j()

    print("DONE ✅ Check Neo4j Browser")


if __name__ == "__main__":
    main()
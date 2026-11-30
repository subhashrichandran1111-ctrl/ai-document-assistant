import json

from config import VECTORSTORE_FILE, BATCH_SIZE
from chunking import load_all_pdfs
from ollama_client import embed_texts, check_ollama


def create_vector_store():
    print("Checking Ollama and required models...")
    check_ollama()

    chunks = load_all_pdfs()
    if not chunks:
        raise ValueError("No readable text chunks were extracted from the PDFs.")

    records = []
    print("\nGenerating embeddings...")

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        embeddings = embed_texts([item["content"] for item in batch])

        for item, embedding in zip(batch, embeddings):
            records.append({
                "content": item["content"],
                "metadata": item["metadata"],
                "embedding": embedding,
            })

        print(f"Embedded {len(records)} / {len(chunks)} chunks")

    with open(VECTORSTORE_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False)

    print("\nVector store created successfully.")
    print(f"Total records: {len(records)}")
    print(f"Saved to: {VECTORSTORE_FILE}")


if __name__ == "__main__":
    create_vector_store()

from retrieval import retrieve_documents
from ollama_client import generate_answer


def is_abstract_question(question):
    words = question.lower().replace("?", " ").split()
    return any(word in {"abstract", "synopsis"} for word in words)


def answer_question(question, source_filter=None):
    print("\nSearching your documents...")

    results = retrieve_documents(
        question,
        top_k=6,
        source_filter=source_filter,
    )

    if not results:
        print("\nI could not find sufficiently relevant information in the indexed documents.")
        return

    # For an explicitly requested abstract, return the extracted abstract
    # chunks directly. This avoids a small LLM rewriting or inventing it.
    if is_abstract_question(question):
        abstract_chunks = [
            item for item in results
            if item["metadata"].get("section") == "abstract"
        ]
        if abstract_chunks:
            abstract_chunks.sort(
                key=lambda item: (
                    item["metadata"]["source"],
                    item["metadata"]["page"],
                    item["metadata"]["chunk"],
                )
            )
            print("\n===== EXTRACTED ABSTRACT =====\n")
            for item in abstract_chunks:
                print(item["content"].strip())
            print("\n===== SOURCE REFERENCES =====")
            seen = set()
            for item in abstract_chunks:
                meta = item["metadata"]
                seen.add((meta["source"], meta["page"]))
            for filename, page in sorted(seen):
                print(f"{filename} - Page {page}")
            return

    context_parts = []
    for index, item in enumerate(results, start=1):
        meta = item["metadata"]
        context_parts.append(
            f"[Excerpt {index}]\n"
            f"File: {meta['source']}\n"
            f"Page: {meta['page']}\n"
            f"Section: {meta.get('section', 'general')}\n"
            f"Text:\n{item['content']}"
        )

    context = "\n\n".join(context_parts)

    print("\nGenerating answer using Ollama...")
    answer = generate_answer(question, context)

    print("\n===== AI DOCUMENT ASSISTANT =====\n")
    print(answer)

    print("\n===== SOURCE REFERENCES =====")
    seen = set()
    for item in results:
        meta = item["metadata"]
        seen.add((meta["source"], meta["page"], meta.get("section", "general")))
    for filename, page, section in sorted(seen):
        print(f"{filename} - Page {page} - Section: {section}")


if __name__ == "__main__":
    print("\n===== AI DOCUMENT ASSISTANT =====")
    question = input("\nAsk a question about your PDFs: ").strip()
    if question:
        answer_question(question)
    else:
        print("Please enter a question.")

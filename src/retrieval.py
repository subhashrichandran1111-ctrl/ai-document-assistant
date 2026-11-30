import json
import math
import re

from config import VECTORSTORE_FILE, TOP_K, MIN_RELEVANCE_SCORE
from ollama_client import embed_query


SECTION_HINTS = {
    "abstract": {"abstract"},
    "objective": {"objective", "abstract", "introduction", "problem_statement"},
    "aim": {"objective", "abstract", "introduction"},
    "methodology": {"methodology", "system_architecture", "proposed_system", "algorithms", "implementation"},
    "method": {"methodology", "system_architecture", "proposed_system", "algorithms", "implementation"},
    "results": {"results", "results_discussion", "experiments", "discussion"},
    "experiment": {"experiments", "results", "results_discussion"},
    "conclusion": {"conclusion", "future_work", "limitations"},
    "limitation": {"limitations", "discussion", "conclusion"},
    "future": {"future_work", "conclusion"},
    "introduction": {"introduction", "background"},
    "related": {"related_work", "literature_review"},
}


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def tokenize(text):
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def keyword_score(query, content):
    query_words = tokenize(query)
    content_words = tokenize(content)
    if not query_words:
        return 0.0
    # Ignore common question words so they do not dilute content matching.
    stop_words = {
        "what", "which", "who", "when", "where", "why", "how",
        "is", "are", "was", "were", "the", "a", "an", "of", "in",
        "on", "for", "to", "this", "that", "does", "do", "did",
        "used", "paper", "document", "research", "explain", "describe",
        "tell", "me", "about", "please",
    }
    query_words -= stop_words
    if not query_words:
        return 0.0
    return len(query_words & content_words) / len(query_words)


def section_hints(query):
    words = tokenize(query)
    hints = set()
    for term, sections in SECTION_HINTS.items():
        if term in words:
            hints.update(sections)
    return hints


def load_records():
    if not VECTORSTORE_FILE.exists():
        raise FileNotFoundError(
            "Vector store not found. Run: python src/vector_store.py"
        )
    with open(VECTORSTORE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def retrieve_documents(query, top_k=TOP_K, source_filter=None):
    records = load_records()

    if source_filter:
        records = [
            item for item in records
            if item["metadata"]["source"].lower() == source_filter.lower()
        ]

    if not records:
        return []

    print("Generating question embedding...")
    query_vector = embed_query(query)
    hints = section_hints(query)

    results = []
    for record in records:
        semantic = cosine_similarity(query_vector, record["embedding"])
        lexical = keyword_score(query, record["content"])
        section = record["metadata"].get("section", "general")

        # Section-aware ranking: relevant named sections receive a modest boost.
        section_boost = 0.12 if hints and section in hints else 0.0
        score = (0.72 * semantic) + (0.28 * lexical) + section_boost

        results.append({
            "content": record["content"],
            "metadata": record["metadata"],
            "semantic_score": semantic,
            "keyword_score": lexical,
            "score": score,
        })

    results.sort(key=lambda item: item["score"], reverse=True)

    # If the question clearly names a section, prefer matching section chunks.
    if hints:
        hinted = [item for item in results if item["metadata"].get("section") in hints]
        other = [item for item in results if item["metadata"].get("section") not in hints]
        results = hinted + other

    results = results[:top_k]
    if results and results[0]["score"] < MIN_RELEVANCE_SCORE:
        return []
    return results


if __name__ == "__main__":
    question = input("Enter your question: ").strip()
    matches = retrieve_documents(question)

    print("\nRetrieved documents:")
    if not matches:
        print("No sufficiently relevant content was found.")
    for item in matches:
        meta = item["metadata"]
        print(
            f'{meta["source"]} | Page {meta["page"]} | '
            f'Section {meta.get("section", "general")} | '
            f'Score {item["score"]:.3f}'
        )
        print(item["content"][:350])
        print("-" * 60)

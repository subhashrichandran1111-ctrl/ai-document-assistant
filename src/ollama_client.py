import requests

from config import (
    OLLAMA_URL,
    EMBEDDING_MODEL,
    LLM_MODEL,
    REQUEST_TIMEOUT,
)


def check_ollama():
    response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=30)
    response.raise_for_status()
    installed = [
        model.get("name", "")
        for model in response.json().get("models", [])
    ]

    for required in (EMBEDDING_MODEL, LLM_MODEL):
        if not any(name == required or name.startswith(required + ":") for name in installed):
            raise RuntimeError(
                f"Required Ollama model '{required}' is not installed. "
                f"Installed models: {installed}"
            )
    return installed


def embed_texts(texts):
    if not texts:
        return []

    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBEDDING_MODEL, "input": texts},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    embeddings = response.json().get("embeddings", [])

    if len(embeddings) != len(texts):
        raise ValueError("Ollama returned an unexpected number of embeddings.")

    return embeddings


def embed_query(query):
    result = embed_texts([query])
    return result[0]


def generate_answer(question, context):
    system_prompt = """
You are a careful document question-answering assistant.
Answer only from the supplied document excerpts.
Do not use outside knowledge, assumptions, or typical research-paper structure.
Never invent experiments, methods, results, authors, models, or conclusions.
If the excerpts do not contain enough evidence, say:
"The provided document excerpts do not contain enough information to answer this."
If excerpts conflict, clearly explain the conflict and identify the relevant sections.
Cite supporting page numbers in your answer, such as (sample.pdf, page 2).
Be concise and distinguish explicit facts from uncertainty.
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": LLM_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"DOCUMENT EXCERPTS:\n{context}\n\n"
                        f"QUESTION:\n{question}\n\n"
                        "Answer strictly from the excerpts."
                    ),
                },
            ],
            "stream": False,
            "options": {
                "temperature": 0,
                "top_p": 0.1,
                "num_predict": 450,
            },
        },
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()

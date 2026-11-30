# AI Document Assistant – RAG

A local Retrieval-Augmented Generation (RAG) project that lets users add PDF documents and ask questions about their contents.

The application extracts text from PDFs, divides the text into chunks, creates embeddings with Ollama, retrieves relevant passages, and uses a local language model to draft answers grounded in those passages.

## Features

- Process multiple PDF files placed in the `data/` folder.
- Extract text and page information using PyPDF.
- Split extracted text into overlapping chunks.
- Detect common academic sections, including Abstract, Introduction, Objective, Methodology, Results, and Conclusion.
- Generate text embeddings locally with Ollama's `nomic-embed-text` model.
- Store chunks, metadata, and embeddings in a JSON file.
- Retrieve relevant passages using cosine similarity, keyword overlap, and section-aware ranking.
- Generate answers locally with Ollama's `llama3.2:1b` model.
- Return extracted Abstract text directly when an Abstract section is detected.
- Display source PDF names, page numbers, and detected section names.

## Technology Stack

- Python
- Ollama
- `nomic-embed-text` – embedding model
- `llama3.2:1b` – language model
- PyPDF – PDF text extraction
- Requests – communication with Ollama's local API
- JSON – local vector-store persistence
- Cosine similarity – semantic retrieval

## Project Structure

```text
ai-document-assistant/
│
├── data/
│   └── sample.pdf                 # Add your PDF files here
│
├── src/
│   ├── config.py                  # Project paths and model settings
│   ├── chunking.py                # PDF extraction and text chunking
│   ├── ollama_client.py           # Ollama API functions
│   ├── vector_store.py            # Embedding generation and JSON storage
│   ├── retrieval.py               # Similarity search and section-aware ranking
│   └── rag_pipeline.py             # Question-answering pipeline
│
├── vectorstore/
│   └── documents.json             # Generated vector-store data
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Prerequisites

1. Windows, macOS, or Linux.
2. Python 3.10 or newer.
3. Ollama installed and running.
4. The following Ollama models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2:1b
```

Check installed models with:

```bash
ollama list
```

## Installation

Open a terminal in the project root folder.

### 1. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install Python dependencies

```powershell
pip install -r requirements.txt
```

The `requirements.txt` file contains:

```text
pypdf
requests
```

### 3. Add PDF documents

Copy one or more PDF files into the `data/` folder.

For example:

```text
data/
├── research_paper_1.pdf
└── research_paper_2.pdf
```

## Running the Application

Run all commands from the project root directory, with the virtual environment activated.

### 1. Build or rebuild the vector store

```powershell
python src/vector_store.py
```

This command:

- Reads every PDF in `data/`.
- Extracts and chunks the text.
- Generates embeddings using Ollama.
- Saves the content, metadata, and embeddings to `vectorstore/documents.json`.

Run this command again whenever you add, remove, or change PDF files.

### 2. Ask questions about the PDFs

```powershell
python src/rag_pipeline.py
```

Example questions:

```text
What is the actual abstract of this document?
What is the main objective of this research?
Explain the methodology used in this research.
What are the results?
What are the conclusions of this paper?
```

The current command-line interface asks one question each time it is run. Run the command again to ask another question.

## How the RAG Pipeline Works

1. **PDF extraction:** PyPDF extracts text from each PDF page.
2. **Chunking:** The extracted text is split into smaller, overlapping text chunks.
3. **Metadata creation:** Each chunk is stored with its source filename, page number, chunk number, and detected section.
4. **Embedding generation:** Ollama converts each text chunk into a numerical embedding using `nomic-embed-text`.
5. **Vector storage:** The text, metadata, and embedding are saved in `vectorstore/documents.json`.
6. **Question embedding:** When a user asks a question, the question is converted into an embedding.
7. **Retrieval:** The application ranks document chunks using cosine similarity, keyword overlap, and section hints.
8. **Answer generation:** The retrieved excerpts are passed to `llama3.2:1b`, which generates an answer using the supplied context.
9. **Source display:** The application prints the source filename, page, and detected section for the retrieved excerpts.

## Configuration

Model names, Ollama URL, chunk size, overlap, retrieval count, and request timeout are configured in:

```text
src/config.py
```

Default local models:

```python
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.2:1b"
```

If you change the embedding model, rebuild the vector store so all stored document embeddings use the same model as the question embeddings.

## Current Limitations

- **Scanned PDFs:** PDFs containing only page images need OCR. OCR is not included in this version.
- **PDF layout:** Multi-column pages, tables, equations, headers, footers, and unusual formatting may be extracted in the wrong order or incompletely.
- **Section detection:** The parser recognises common academic headings and numbering formats, but it may misclassify headings in unusual documents. Always inspect the retrieved section and page.
- **Retrieval quality:** Similarity ranking may return related but insufficient passages. The quality depends on the PDF text, chunking, query wording, and embedding model.
- **LLM reliability:** The local language model may still generate unsupported details or contradict the retrieved passages. Check its answer against the displayed source pages. Do not rely on the output for legal, medical, financial, or other high-stakes decisions.
- **Abstract extraction:** The application can print chunks tagged as Abstract, but the extracted text may include formatting artefacts or incorrectly tagged text if the PDF heading layout is unusual.
- **Vector-store updates:** The current implementation rebuilds the JSON vector store from all PDFs. Run `python src/vector_store.py` after changing the documents in `data/`.

## GitHub Notes

Before pushing the project:

- Keep `.venv/` out of Git.
- Keep Python cache files such as `__pycache__/` out of Git.
- Do not commit `.env` files or API keys.
- The generated `vectorstore/documents.json` is excluded by `.gitignore` because it can be recreated from the PDFs.
- Include PDF documents only when you have permission to share them. If a PDF is copyrighted or private, do not upload it to a public repository.

## Future Improvements

Possible future extensions include:

- OCR support for scanned PDFs.
- Better layout-aware PDF extraction.
- Improved section boundary detection and document-specific retrieval.
- Evaluation datasets and retrieval/answer quality metrics.
- Support for tables and structured data extraction.
- A Streamlit user interface.
- Conversation history and document selection.
- Incremental indexing instead of rebuilding the complete vector store.

## Author

Subhashri C

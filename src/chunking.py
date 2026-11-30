import re
from pathlib import Path

from pypdf import PdfReader

from config import DATA_DIR, CHUNK_SIZE, CHUNK_OVERLAP


# Only recognised headings are promoted to section metadata. The parser
# accepts common IEEE/academic formats such as "I. INTRODUCTION",
# "IV. PROPOSED METHODOLOGY", "2. METHODS", and "A. OBJECTIVE".
SECTION_ALIASES = {
    "abstract": "abstract",
    "introduction": "introduction",
    "background": "background",
    "related work": "related_work",
    "literature review": "literature_review",
    "literature survey": "literature_review",
    "objective": "objective",
    "objectives": "objective",
    "aim": "objective",
    "aims": "objective",
    "problem statement": "problem_statement",
    "research gap": "research_gap",
    "proposed methodology": "methodology",
    "methodology": "methodology",
    "methods": "methodology",
    "method": "methodology",
    "materials and methods": "methodology",
    "system architecture": "system_architecture",
    "proposed system": "proposed_system",
    "implementation": "implementation",
    "algorithms": "algorithms",
    "experimental setup": "experiments",
    "experiments": "experiments",
    "results": "results",
    "results and discussion": "results_discussion",
    "discussion": "discussion",
    "conclusion": "conclusion",
    "conclusions": "conclusion",
    "future work": "future_work",
    "future scope": "future_work",
    "limitations": "limitations",
    "references": "references",
    "bibliography": "references",
    "acknowledgment": "acknowledgments",
    "acknowledgements": "acknowledgments",
    "keywords": "keywords",
}


def clean_line(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def detect_section_heading(line: str):
    """
    Return (canonical_section, text_after_heading) when line begins with a
    known section heading. Otherwise return (None, None).
    """
    candidate = clean_line(line)
    if not candidate:
        return None, None

    # Remove common section numbering: I., IV., 1., 2.1, A., B), etc.
    candidate = re.sub(
        r"^(?:(?:[IVXLCDM]+|\d+(?:\.\d+)*)\s*[.)]\s*|[A-Z]\s*[.)]\s*)",
        "",
        candidate,
        flags=re.IGNORECASE,
    ).strip()

    # A heading may share a line with its first sentence, e.g. "Abstract: ..."
    for alias, canonical in sorted(
        SECTION_ALIASES.items(), key=lambda item: len(item[0]), reverse=True
    ):
        match = re.match(
            rf"^{re.escape(alias)}\b\s*:?\s*(.*)$",
            candidate,
            flags=re.IGNORECASE,
        )
        if match:
            remainder = match.group(1).strip()
            # Do not treat a sentence that merely starts with a heading word
            # as a heading unless it is short, uppercase-style, or has ":".
            # The PDF extractor often removes formatting, so known headings
            # with a short remainder are still accepted.
            if not remainder or line.strip().endswith(":") or len(alias.split()) <= 3:
                return canonical, remainder

    return None, None


def split_text(text: str):
    """Split text into overlapping character chunks without cutting words."""
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + 100:
                end = boundary

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= len(text):
            break

        start = max(start + 1, end - CHUNK_OVERLAP)

    return chunks


def create_chunks(pdf_path: Path):
    reader = PdfReader(str(pdf_path))
    chunks = []
    current_section = "general"
    chunk_number = 0

    for page_number, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        if not raw_text.strip():
            continue

        # Build paragraph records while allowing section headings to update
        # the current section across page boundaries (common in PDFs).
        paragraphs = []
        current_lines = []

        def flush_paragraph():
            if current_lines:
                paragraph = " ".join(current_lines).strip()
                if paragraph:
                    paragraphs.append((current_section, paragraph))
                current_lines.clear()

        for raw_line in raw_text.splitlines():
            line = clean_line(raw_line)

            if not line:
                flush_paragraph()
                continue

            section, remainder = detect_section_heading(line)
            if section:
                flush_paragraph()
                current_section = section
                if remainder:
                    paragraphs.append((current_section, remainder))
                continue

            current_lines.append(line)

        flush_paragraph()

        # Merge adjacent paragraphs from the same section into sensible chunks.
        buffer = ""
        buffer_section = None

        def emit_buffer(section_name, content):
            nonlocal chunk_number
            for part in split_text(content):
                chunk_number += 1
                chunks.append({
                    "content": part,
                    "metadata": {
                        "source": pdf_path.name,
                        "page": page_number,
                        "chunk": chunk_number,
                        "section": section_name or "general",
                    },
                })

        for section_name, paragraph in paragraphs:
            if buffer and section_name != buffer_section:
                emit_buffer(buffer_section, buffer)
                buffer = ""

            buffer_section = section_name

            if not buffer:
                buffer = paragraph
            elif len(buffer) + len(paragraph) + 2 <= CHUNK_SIZE:
                buffer += "\n\n" + paragraph
            else:
                emit_buffer(buffer_section, buffer)
                # Keep overlap only within the same section.
                overlap = buffer[-CHUNK_OVERLAP:]
                buffer = overlap + "\n\n" + paragraph

        if buffer.strip():
            emit_buffer(buffer_section, buffer)

    return chunks


def load_all_pdfs():
    pdf_files = sorted(DATA_DIR.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found. Put one or more PDFs in: {DATA_DIR}"
        )

    all_chunks = []
    for pdf_path in pdf_files:
        print(f"\nProcessing: {pdf_path.name}")
        reader = PdfReader(str(pdf_path))
        document_chunks = create_chunks(pdf_path)
        all_chunks.extend(document_chunks)
        print(f"Pages: {len(reader.pages)} | Chunks: {len(document_chunks)}")

    print("\nPDF processing completed.")
    print(f"Total PDFs: {len(pdf_files)}")
    print(f"Total chunks: {len(all_chunks)}")
    return all_chunks


if __name__ == "__main__":
    load_all_pdfs()

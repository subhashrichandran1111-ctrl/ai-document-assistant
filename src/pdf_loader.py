
from pathlib import Path
from pypdf import PdfReader

# Find project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# PDF location
PDF_PATH = BASE_DIR / "data" / "sample.pdf"

# Check PDF exists
if not PDF_PATH.exists():
    raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

# Load PDF
reader = PdfReader(str(PDF_PATH))

print("PDF loaded successfully!")
print("Total pages:", len(reader.pages))

# Extract text
all_text = ""

for page_number, page in enumerate(reader.pages, start=1):
    page_text = page.extract_text() or ""
    all_text += page_text + "\n"

    print(f"Page {page_number}: {len(page_text)} characters")

# Display extracted text
print("\nExtracted PDF Text:")
print(all_text[:2000])

# Save extracted text
output_path = BASE_DIR / "data" / "extracted_text.txt"

output_path.write_text(all_text, encoding="utf-8")

print("\nText extraction completed!")
print("Saved at:", output_path)
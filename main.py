import fitz
import os
from dotenv import load_dotenv

load_dotenv()
PDF_PASSWORD = os.getenv("PDF_PASSWORD")
KEYWORD = os.getenv("KEYWORD")

folder_path = 'pdf_downloads'

pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]

merged_pdf = fitz.open()

for pdf_file in pdf_files:
    pdf_path = os.path.join(folder_path, pdf_file)

    doc = fitz.open(pdf_path)

    if doc.needs_pass:
        if not doc.authenticate(PDF_PASSWORD):
            print(f"Could not open {pdf_file} with the provided password.")
            continue

    for page_number in range(len(doc)):
        page = doc[page_number]
        if KEYWORD.lower() in page.get_text().lower():
            print(f"Keyword found on page {page_number} of {pdf_file}")

    doc.close()

import fitz
import os
from dotenv import load_dotenv
import re

load_dotenv()
PDF_PASSWORD = os.getenv("PDF_PASSWORD")
KEYWORD = os.getenv("KEYWORD")

folder_path = 'pdf_downloads'

pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]

records = []

for pdf_file in pdf_files:
    pdf_path = os.path.join(folder_path, pdf_file)

    doc = fitz.open(pdf_path)

    if doc.needs_pass:
        if not doc.authenticate(PDF_PASSWORD):
            print(f"Could not open {pdf_file} with the provided password.")
            continue

    for page in doc:
        page_text = page.get_text()

        if KEYWORD.lower() in page_text.lower():
            match = re.search(r"Name\s*(.*?)\s*MRN", page_text, re.DOTALL | re.IGNORECASE)
            name = match.group(1).strip() if match else ""

            match = re.search(r"Address:\s*(.*?)\s*Phone", page_text, re.DOTALL | re.IGNORECASE)
            address = match.group(1).strip() if match else ""
            address = re.sub(r'\s+', ' ', address)

            records.append({
                "name": name,
                "address": address
            })

    doc.close()

for record in records:
    print(record)

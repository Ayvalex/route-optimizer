import fitz
import os
from dotenv import load_dotenv
import re

load_dotenv()
PDF_PASSWORD = os.getenv("PDF_PASSWORD")
KEYWORD = os.getenv("KEYWORD")

folder_path = 'pdf_downloads'

def extract_draw_time(text):
    match = re.search(r'Draw time:\s*(\d{1,2}):(\d{2})', text, re.IGNORECASE)
    if match:
        hour, minute = map(int, match.groups())

        return f"{hour:02}:{minute:02}"

    match = re.search(r'\b(\d{1,2})(?::(\d{2}))?\s*(?:NOON|AM|PM)?\s*DRAW\b', text, re.IGNORECASE)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2)) if match.group(2) else 0
        
        return f"{hour:02}:{minute:02}"

    return None

def safe_search(pattern, text):
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""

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
            name = safe_search(r"Name\s*(.*?)\s*MRN", page_text)
            address = safe_search(r"Address:\s*(.*?)\s*Phone", page_text)
            address = re.sub(r'\s+', ' ', address).strip()

            draw_time_section = safe_search(r"(?:Service Notes:|Tests Ordered:)\s*(.*?)\s*Authorized", page_text)
            draw_time = extract_draw_time(draw_time_section)

            records.append({
                "name": name,
                "address": address,
                "draw_time": draw_time
            })

    doc.close()

for record in records:
    print(record)

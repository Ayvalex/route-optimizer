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

def keyword_present(text, keyword):

    return keyword.lower() in text.lower()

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
            location_section = safe_search(r"Draw Location:\s*(.*?)\s*Address", page_text)

            draw_time = extract_draw_time(draw_time_section)
            has_draw_time = bool(draw_time)
            has_home = keyword_present(location_section, "home")
            has_amcah = keyword_present(page_text, "amcah")

            # No draw time, no amcah, no home - LTC
            # Draw time, no amcah, no home - LTCT
            # No draw time, no amcah, home - HH
            # Draw time, no amcah, home - HHT
            # No draw time, amcah, home - HHM
            # Draw time, amcah, home - HHMT

            type_lookup = {
                (False, False, False): "LTC",
                (True,  False, False): "LTCT",
                (False, False, True):  "HH",
                (True,  False, True):  "HHT",
                (False, True,  True):  "HHM",
                (True, True, True):    "HHMT"
            }

            key = (has_draw_time, has_amcah, has_home)
            type = type_lookup[key]

            records.append({
                "name": name,
                "address": address,
                "type": type,
                "draw_time": draw_time,
                "service_time": 6 if type in ("LTC", "LTCT") else 15
            })

    doc.close()

for record in records:
    print(record)

NAME = os.getenv("NAME")
HOME_ADDRESS = os.getenv("HOME_ADDRESS")

records.append({
                "name": NAME,
                "address": HOME_ADDRESS,
                "type": "HOME",
                "draw_time": None,
                "service_time": 0
            })

DROPOFF_NAME = os.getenv("DROPOFF_NAME")
DROPOFF_ADDRESS = os.getenv("DROPOFF_ADDRESS")

records.append({
                "name": DROPOFF_NAME,
                "address": DROPOFF_ADDRESS,
                "type": "DROPOFF",
                "draw_time": None,
                "service_time": 30
            })
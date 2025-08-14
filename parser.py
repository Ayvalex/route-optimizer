import fitz
import os
import re
from config import PDF_PASSWORD, KEYWORD

type_priority = {
    "HH": 1, "HHT": 2, "HHM": 3, "HHMT": 4,
    "LTC": 1, "LTCT": 2
}

def get_pdfs(folder):
    return [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.pdf')]

def open_pdf(path, password):
    try:
        doc = fitz.open(path)
        if doc.needs_pass and not doc.authenticate(password):
            print(f"Could not open {os.path.basename(path)} with the provided password.")
            return None
        return doc
    except Exception as e:
        print(f"Failed to open {os.path.basename(path)}: {e}")
        return None

def extract_draw_time(text):
    match = re.search(r'Draw time:\s*(\d{1,2}):(\d{2})', text, re.IGNORECASE)
    if match:
        hour, minute = map(int, match.groups())
        return f"{hour:02}:{minute:02}:00"

    match = re.search(r'\b(\d{1,2})(?::(\d{2}))?\s*(?:NOON|AM|PM)?\s*DRAW\b', text, re.IGNORECASE)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2)) if match.group(2) else 0
        return f"{hour:02}:{minute:02}:00"

    return None

def extract_search_pattern(pattern, text, default=""):
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else default

def determine_type(has_draw_time, has_amcah, has_home):
    type_lookup = {
        (False, False, False): "LTC",
        (True,  False, False): "LTCT",
        (False, False, True):  "HH",
        (True,  False, True):  "HHT",
        (False, True,  True):  "HHM",
        (True, True, True):    "HHMT"
    }
    return type_lookup[(has_draw_time, has_amcah, has_home)]

def parse_page(page_text, pdf_filename, keyword=KEYWORD):
    if keyword.lower() not in page_text.lower():
        return None

    name = extract_search_pattern(r"Name\s*(.*?)\s*MRN", page_text)
    address = extract_search_pattern(r"Address:\s*(.*?)\s*Phone", page_text).replace("\n", " ").strip()
    draw_time_section = extract_search_pattern(r"(?:Service Notes:|Tests Ordered:)\s*(.*?)\s*Authorized", page_text)
    draw_time = extract_draw_time(draw_time_section)

    has_draw_time = bool(draw_time)
    has_home = "hh" in os.path.basename(pdf_filename).lower()
    has_amcah = "amcah" in page_text.lower()

    visit_type = determine_type(has_draw_time, has_amcah, has_home)
    service_time = 6 if visit_type in ("LTC", "LTCT") else 15

    return {
        "name": name,
        "address": address,
        "type": visit_type,
        "draw_time": draw_time,
        "service_time": service_time
    }

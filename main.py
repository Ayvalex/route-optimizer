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

NAME = os.getenv("NAME")
HOME_ADDRESS = os.getenv("HOME_ADDRESS")

records.append({
                "name": NAME,
                "address": HOME_ADDRESS,
                "type": "HOME",
                "draw_time": None,
                "service_time": 0
            })

for i, pdf_file in enumerate(pdf_files):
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
            if i == 0:
                has_home = True
            else:
                has_home = False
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

DROPOFF_NAME = os.getenv("DROPOFF_NAME")
DROPOFF_ADDRESS = os.getenv("DROPOFF_ADDRESS")

records.append({
                "name": DROPOFF_NAME,
                "address": DROPOFF_ADDRESS,
                "type": "DROPOFF",
                "draw_time": None,
                "service_time": 30
            })

print()

from collections import defaultdict

type_priority = {
    "HH": 1,
    "HHT": 2,
    "HHM": 3,
    "HHMT": 4,
    "LTC": 1,
    "LTCT": 2
}

grouped = defaultdict(list)
deduplicated_records = []

for record in records:
    key = (record["name"], record["address"])
    grouped[key].append(record)

for key, recs in grouped.items():
    types = set(r["type"] for r in recs)

    is_group_a = any(t in {"HH", "HHT", "HHM", "HHMT"} for t in types)
    is_group_b = any(t in {"LTC", "LTCT"} for t in types)

    if is_group_a and is_group_b:
        print(f"Warning: Mixed type groups for {key}.")
        deduplicated_records.extend(recs)
        continue

    if len(types) == 1:
        deduplicated_records.append(recs[0])
    else:
        best_record = max(recs, key=lambda r: type_priority.get(r["type"], 0))
        deduplicated_records.append(best_record)

for record in deduplicated_records:
    print(record)

for row in deduplicated_records:    
    if row["type"] == "HOME":
        row["time_window"] = ("06:00", "06:00")
    if row["type"] == "DROPOFF":
        row["time_window"] = ("07:00", "22:00")
    elif row["type"] == "LTC":
        row["time_window"] = ("04:00", "07:00")
    elif row["type"] == "HH":
        row["time_window"] = ("07:00", "22:00")
    elif row["type"] == "HHM":
        row["time_window"] = ("07:00", "12:00")
    elif row["type"] in ("LTCT", "HHT", "HHMT"):
        row["time_window"] = (row["draw_time"], row["draw_time"])

print()

import json, os
import requests

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
CACHE_FILE = 'geocode_cache.json'

if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, 'r') as f:
        geocode_cache = json.load(f)
else:
    geocode_cache = {}

def geocode_address(address):
    if address in geocode_cache:
        return geocode_cache[address]

    print("NOT IN CACHE")
    
    url = f"https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address, "key": GOOGLE_API_KEY }
    response = requests.get(url, params=params).json()

    if response['status'] == 'OK':
        location = response['results'][0]['geometry']['location']
        geocode_cache[address] = location

        with open(CACHE_FILE, 'w') as f:
            json.dump(geocode_cache, f, indent=2)

        return location
    else:
        print("Error:", response['status'])
        return None

for record in deduplicated_records:
    coords = geocode_address(record["address"])
    record["coords"] = coords
    """ if coords:
        print(f"{record['address']} → {coords}") """

#print()

for record in deduplicated_records:
    print(record)

import requests
import json

VALHALLA_URL = "http://localhost:8002/route"

matrix_request = {
    "sources": [{"lat": record["coords"]["lat"], "lon": record["coords"]["lng"]} for record in deduplicated_records],
    "targets": [{"lat": record["coords"]["lat"], "lon": record["coords"]["lng"]} for record in deduplicated_records],
    "costing": "auto"
}

response = requests.post(
    "http://localhost:8002/sources_to_targets",
    headers={"Content-Type": "application/json"},
    data=json.dumps(matrix_request)
)

time_matrix = []

if response.ok:
    result = response.json()
    for r in result["sources_to_targets"]:
        row = []
        for c in r:
            row.append(c["time"])
            
        time_matrix.append(row) 
else:
    print("Error:", response.status_code, response.text)

print()

for row in time_matrix:
    print(row)

def hhmm_to_seconds(hhmm):
    h, m = map(int, hhmm.split(':'))
    return h * 3600 + m * 60

for record in deduplicated_records:
    record["time_window_sec"] = (hhmm_to_seconds(record["time_window"][0]), hhmm_to_seconds(record["time_window"][1]))
    print(record)

time_windows_sec = [(r['time_window_sec'][0], r['time_window_sec'][1]) for r in deduplicated_records]
service_times_sec = [r['service_time'] * 60 for r in deduplicated_records]

print(time_windows_sec)
print(service_times_sec)

""" with open("time_matrix.json", "w") as f:
    json.dump(time_matrix, f)  """

import os
import json

solver_resource_path = os.path.join("vehicle-routing", "src", "main", "resources", "time_matrix.json")

os.makedirs(os.path.dirname(solver_resource_path), exist_ok=True)

with open(solver_resource_path, "w") as f:
    json.dump(time_matrix, f)


from datetime import datetime
import time
import json

lats = [r["coords"]["lat"] for r in deduplicated_records]
lngs = [r["coords"]["lng"] for r in deduplicated_records]

for r in deduplicated_records:
    if "coords" not in r or r["coords"] is None:
        print(f"Missing coordinates for: {r['name']} → {r['address']}")

south_west = [min(lats), min(lngs)]
north_east = [max(lats), max(lngs)]

print(south_west)
print(north_east)

start_time = "2025-07-31T05:00:00"
end_time = "2025-07-31T22:00:00"

visits = []
for i, r in enumerate(deduplicated_records[1:], start=1):
    visits.append({
        "id": f"visit{i}",
        "name": f"{r["name"]} -- {r["type"]} -- {r["time_window"]}",
        "type": f"{r["type"]}",
        "location": [r["coords"]["lat"], r["coords"]["lng"]],
        "demand": 1,
        "minStartTime": f"2025-07-31T{r['time_window'][0]}:00",
        "maxEndTime": f"2025-07-31T{r['time_window'][1]}:00",
        "serviceDuration": f"PT{r['service_time']}M"
    })

depot = deduplicated_records[0]
vehicle = {
    "id": "VehicleOne",
    "capacity": 999,
    "homeLocation": [depot["coords"]["lat"], depot["coords"]["lng"]],
    "departureTime": start_time,
    "visits": []
}

route_plan = {
    "name": "MyRoutePlan",
    "southWestCorner": south_west,
    "northEastCorner": north_east,
    "startDateTime": start_time,
    "endDateTime": end_time,
    "vehicles": [vehicle],
    "visits": visits
}

#print("Final payload:")
#print(json.dumps(route_plan, indent=2))

response = requests.post("http://localhost:8080/route-plans", headers={"Content-Type": "application/json"}, json=route_plan)
if not response.ok:
    print("Failed to post:", response.status_code, response.text)
    exit(1)
else:
    print(response.status_code)
    print("works")

job_id = response.text.strip()

print("Solver Job ID:", job_id)

while True:
    solution = requests.get(f"http://localhost:8080/route-plans/{job_id}").json()
    if solution.get("solverStatus") == "NOT_SOLVING":
        print("Solving complete.\n")
        break
    print("Still solving...")
    time.sleep(2)

# print(json.dumps(solution["vehicles"], indent=2))

# print(json.dumps(solution.get("visits", []), indent=2))

visit_lookup = {v["id"]: v for v in solution["visits"]}

for vehicle in solution["vehicles"]:
    print(f"\n{vehicle['id']} route:")
    for visit_id in vehicle["visits"]:
        visit = visit_lookup.get(visit_id)
        if visit:
            print(f"→ {visit['name']}")
            print(f"   Arrival:   {visit['arrivalTime']}")
            print(f"   Departure: {visit['departureTime']}")
        else:
            print(f"→ Visit ID {visit_id} not found!")


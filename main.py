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

DROPOFF_NAME = os.getenv("DROPOFF_NAME")
DROPOFF_ADDRESS = os.getenv("DROPOFF_ADDRESS")

""" records.append({
                "name": DROPOFF_NAME,
                "address": DROPOFF_ADDRESS,
                "type": "DROPOFF",
                "draw_time": None,
                "service_time": 30
            }) """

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
        row["time_window"] = ("04:00", "04:00")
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

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model():
    data = {}
    data["time_matrix"] = time_matrix
    data["num_locations"] = len(time_matrix)
    data["time_windows"] = time_windows_sec 
    data["service_times"] = service_times_sec 
    data["num_vehicles"] = 1
    data["depot"] = 0
    return data

def print_solution(data, manager, routing, solution):
    time_dimension = routing.GetDimensionOrDie("Time")
    total_time = 0
    for vehicle_id in range(data["num_vehicles"]):
        if not routing.IsVehicleUsed(solution, vehicle_id):
            continue
        index = routing.Start(vehicle_id)
        plan_output = f"\nRoute for vehicle {vehicle_id}:\n"
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            time_var = time_dimension.CumulVar(index)
            arrival = solution.Value(time_var)
            slack_var = time_dimension.SlackVar(index)
            waiting_time = solution.Value(slack_var)
            plan_output += (
                f" -> Node {node_index} "
                f"Arrival({arrival}) "
                f"Waiting({waiting_time}) "
                f"Window({data['time_windows'][node_index][0]}, {data['time_windows'][node_index][1]})\n"
            )
            index = solution.Value(routing.NextVar(index))
        node_index = manager.IndexToNode(index)
        time_var = time_dimension.CumulVar(index)
        arrival = solution.Value(time_var)
        plan_output += f" -> Node {node_index} Arrival({arrival})\n"
        total_time += arrival
        print(plan_output)
    print(f"Total time of all routes: {total_time} seconds")

def main():
    data = create_data_model()

    print("Depot index:", data["depot"])
    for i in range(len(data["time_windows"])):
        travel = data["time_matrix"][data["depot"]][i]
        earliest, latest = data["time_windows"][i]
        print(f"To node {i}: travel={travel}, window=({earliest},{latest})")

    manager = pywrapcp.RoutingIndexManager(
        data["num_locations"], data["num_vehicles"], data["depot"]
    )
    routing = pywrapcp.RoutingModel(manager)

    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data["time_matrix"][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    routing.AddDimension(
        transit_callback_index,
        30 * 60,
        24 * 3600,
        False,
        "Time"
    )
    time_dimension = routing.GetDimensionOrDie("Time")

    DRAW_TYPES = {"LTCT", "HHMT", "HHT"}

    for location_idx in range(data["num_locations"]):
        index = manager.NodeToIndex(location_idx)
        start, end = data["time_windows"][location_idx]
        patient_type = deduplicated_records[location_idx]["type"]

        if patient_type in DRAW_TYPES:
            buffer = 600
            time_dimension.CumulVar(index).SetRange(start - buffer, start + buffer)
        else:
            time_dimension.CumulVar(index).SetRange(start, end)

        routing.AddToAssignment(time_dimension.SlackVar(index))
        time_dimension.SlackVar(index).SetValue(data["service_times"][location_idx])

    depot_index = manager.NodeToIndex(data["depot"])
    depot_start, depot_end = data["time_windows"][data["depot"]]
    for vehicle_id in range(data["num_vehicles"]):
        index = routing.Start(vehicle_id)
        time_dimension.CumulVar(index).SetRange(depot_start, depot_end)

    for i in range(data["num_vehicles"]):
        routing.AddVariableMinimizedByFinalizer(time_dimension.CumulVar(routing.Start(i)))
        routing.AddVariableMinimizedByFinalizer(time_dimension.CumulVar(routing.End(i)))

    search_params = pywrapcp.DefaultRoutingSearchParameters()
    search_params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_params.time_limit.FromSeconds(20)
    search_params.log_search = True

    solution = routing.SolveWithParameters(search_params)
    status = routing.status()
    print("Solver status code:", status)

    if solution:
        print_solution(data, manager, routing, solution)
    else:
        print("No solution found.")

if __name__ == "__main__":
    main()


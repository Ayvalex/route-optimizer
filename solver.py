import requests
import time


def get_bounds(visits):
    lats = [v["coords"]["lat"] for v in visits if v.get("coords")]
    lngs = [v["coords"]["lng"] for v in visits if v.get("coords")]
    return [min(lats), min(lngs)], [max(lats), max(lngs)]


def check_missing_coords(visits):
    for v in visits:
        if not v.get("coords"):
            print(f"Missing coordinates for: {v['name']} → {v['address']}")


def build_visits_payload(visits, start_time):
    visit_payloads = []
    date_str = start_time.split("T")[0]

    for i, v in enumerate(visits[1:], start=1):
        visit_payloads.append({
            "id": f"visit{i}",
            "name": f"{v['name']} - {v["time_window"]}",
            "type": v["type"],
            "address": v["address"],
            "location": [v["coords"]["lat"], v["coords"]["lng"]],
            "demand": 1,
            "minStartTime": f"{date_str}T{v['time_window'][0]}",
            "maxEndTime": f"{date_str}T{v['time_window'][1]}",
            "serviceDuration": f"PT{v['service_time']}M"
        })

    return visit_payloads


def build_vehicle_payload(depot, start_time):
    return {
        "id": "VehicleOne",
        "capacity": 999,
        "homeLocation": [depot["coords"]["lat"], depot["coords"]["lng"]],
        "departureTime": start_time,
        "visits": []
    }


def build_route_plan(visits, start_time, end_time):
    check_missing_coords(visits)
    south_west, north_east = get_bounds(visits)
    visit_payloads = build_visits_payload(visits, start_time)
    depot = visits[0]
    vehicle_payload = build_vehicle_payload(depot, start_time)

    return {
        "name": "MyRoutePlan",
        "southWestCorner": south_west,
        "northEastCorner": north_east,
        "startDateTime": start_time,
        "endDateTime": end_time,
        "vehicles": [vehicle_payload],
        "visits": visit_payloads
    }


def post_route_plan(payload):
    response = requests.post(
        "http://localhost:8080/route-plans",
        headers={"Content-Type": "application/json"},
        json=payload
    )

    if not response.ok:
        print("Failed to post:", response.status_code, response.text)
        return None

    print("Route plan posted successfully.")
    return response.text.strip()  


def poll_for_solution(job_id):
    while True:
        solution = requests.get(f"http://localhost:8080/route-plans/{job_id}").json()
        if solution.get("solverStatus") == "NOT_SOLVING":
            print("Solving complete.\n")
            return solution
        print("Still solving...")
        time.sleep(2)


def print_solution(solution):
    visit_lookup = {v["id"]: v for v in solution.get("visits", [])}

    for vehicle in solution.get("vehicles", []):
        print(f"\n{vehicle['id']} route:")
        for index, visit_id in enumerate(vehicle.get("visits", [])):
            visit = visit_lookup.get(visit_id)
            if visit:
                print(f"{index + 1} {visit['name']}")
                print(f"   Arrival:   {visit['arrivalTime']}")
                print(f"   Departure: {visit['departureTime']}")
            else:
                print(f"→ Visit ID {visit_id} not found!")

import requests
import json
import os

VALHALLA_URL = "http://localhost:8002"

def get_time_matrix(visits):
    matrix_request = {
        "sources": [{"lat": v["coords"]["lat"], "lon": v["coords"]["lng"]} for v in visits],
        "targets": [{"lat": v["coords"]["lat"], "lon": v["coords"]["lng"]} for v in visits],
        "costing": "auto"
    }

    try:
        response = requests.post(
            f"{VALHALLA_URL}/sources_to_targets",
            headers={"Content-Type": "application/json"},
            data=json.dumps(matrix_request)
        )
    except requests.RequestException as e:
        print("Error connecting to Valhalla:", e)
        return []

    if not response.ok:
        print("Error from Valhalla:", response.status_code, response.text)
        return []

    result = response.json()
    time_matrix = [
        [cell["time"] for cell in row]
        for row in result.get("sources_to_targets", [])
    ]

    return time_matrix

def save_time_matrix(time_matrix, path="vehicle-routing/src/main/resources/time_matrix.json"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(time_matrix, f)
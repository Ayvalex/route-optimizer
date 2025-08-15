from collections import defaultdict
from datetime import datetime, timedelta

SHIFT_RULES = {
    "LTC": -3, "LTCT": -3,
    "HH": -7.5, "HHT": -7.5, "HHM": -7.5, "HHMT": -7.5
}

def group_visits(visits):
    grouped = defaultdict(list)
    for visit in visits:
        key = (visit["name"], visit["address"])
        grouped[key].append(visit)
    return grouped

def select_best_visit(group):
    return [group[0]]  

def deduplicate_visits(visits):
    grouped = group_visits(visits)
    deduped = []
    for group in grouped.values():
        deduped.extend(select_best_visit(group))
    return deduped

def assign_time_window(visit):
    t = visit["type"]

    match t:
        case "DROPOFF":
            return ("07:00", "22:00")

        case "LTC":
            return ("04:00", "07:00")

        case "HH":
            return ("07:00", "22:00")

        case "HHM":
            return ("07:00", "12:00")

        case "LTCT" | "HHT" | "HHMT":
            if not visit.get("draw_time"):
                return (None, None)

            dt = datetime.strptime(visit["draw_time"], "%H:%M:%S")
            shift_minutes = SHIFT_RULES.get(t, 0)
            dt_shifted = dt + timedelta(minutes=shift_minutes)
            shifted_str = dt_shifted.strftime("%H:%M:%S")

            return (shifted_str, shifted_str)

        case _:
            return (None, None)

from config import NAME, HOME_ADDRESS, DROPOFF_NAME, DROPOFF_ADDRESS, GOOGLE_API_KEY
from geocoding import geocode_address
from valhalla import get_time_matrix, save_time_matrix
from solver import build_route_plan, post_route_plan, poll_for_solution, print_solution
from parser import get_pdfs, open_pdf, parse_page
from visit import deduplicate_visits, assign_time_window
from map import plot_solution_map
from datetime import datetime, timedelta
import webbrowser

def main():
    folder_path = 'pdf_downloads'

    pdf_files = get_pdfs(folder_path)

    visits = [
        {"name": NAME, "address": HOME_ADDRESS, "type": "HOME", "draw_time": None, "service_time": 0},
        {"name": DROPOFF_NAME, "address": DROPOFF_ADDRESS, "type": "DROPOFF", "draw_time": None, "service_time": 30}
    ]

    pdf_password = input("Enter pdf password: ").strip()
    
    for pdf_path in pdf_files:
        doc = open_pdf(pdf_path, pdf_password)
        
        if doc is None:
            continue

        for page in doc:
            page_text = page.get_text()
            try:
                visit = parse_page(page_text, pdf_path)
            except:
                continue
            if visit:
                visits.append(visit)

        doc.close()

    visits = deduplicate_visits(visits)

    for visit in visits:
        visit["time_window"] = assign_time_window(visit)
        visit["coords"] = geocode_address(visit["address"], GOOGLE_API_KEY)

    time_matrix = get_time_matrix(visits)
    save_time_matrix(time_matrix)

    date_str = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    user_start_time = input("Enter route start time HH:MM:SS: ").strip()

    start_time = f"{date_str}T{user_start_time}"
    end_time = f"{date_str}T20:00:00"

    payload = build_route_plan(visits, start_time, end_time)
    job_id = post_route_plan(payload)

    if job_id:
        solution = poll_for_solution(job_id)
        print_solution(solution)
        map = plot_solution_map(solution)
        webbrowser.open(map)


if __name__ == "__main__":
    main()


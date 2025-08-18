import folium
from folium.features import DivIcon
from folium import Element
import math

def create_map(lat, lng, zoom_start=11):
    return folium.Map(location=[lat, lng], zoom_start=zoom_start)

def add_home_marker(m, lat, lng):
    folium.Marker(
        location=(lat, lng),
        icon=DivIcon(
            icon_size=(36, 36),
            icon_anchor=(18, 18),
            html="""
            <div style="
                background-color: #97BC62;
                color: white;
                border-radius: 50%;
                border: 2px solid #2C5F2D;
                text-align: center;
                font-size: 11pt;
                font-weight: bold;
                line-height: 34px;
                width: 34px;
                height: 34px;
                box-shadow: 0 0 5px rgba(0,0,0,0.4);
            ">S</div>
            """
        )
    ).add_to(m)

def add_visit_markers(m, visits, ordered_ids):
    visit_lookup = {v["id"]: v for v in visits}

    location_counts = {}
    for v in visits:
        loc = tuple(v["location"])
        location_counts[loc] = location_counts.get(loc, 0) + 1

    for idx, visit_id in enumerate(ordered_ids, start=1):
        visit = visit_lookup[visit_id]
        lat, lng = visit["location"]
        visit_type = visit.get("type", "")

        if visit_type in ["LTC", "LTCT"]:
            inner_color = "#73605B"
        elif visit_type == "DROPOFF":
            inner_color = "#962E2A"
        else:
            inner_color = "#408EC6"

        border_color = "#330000" if location_counts[(lat, lng)] > 1 else "#1E2761"

        folium.Marker(
            location=(lat, lng),
            icon=DivIcon(
                icon_size=(36, 36),
                icon_anchor=(18, 18),
                html=f"""
                <div style="
                    background-color: {inner_color};
                    color: white;
                    border-radius: 50%;
                    border: 2px solid {border_color};
                    text-align: center;
                    font-size: 11pt;
                    font-weight: bold;
                    line-height: 34px;
                    width: 34px;
                    height: 34px;
                    box-shadow: 0 0 5px rgba(0,0,0,0.4);
                ">{idx}</div>
                """
            )
        ).add_to(m)


def add_sidebars(m, visits, ordered_ids):
    visit_lookup = {v["id"]: v for v in visits}
    total_stops = len(ordered_ids)
    half = math.ceil(total_stops / 2)
    left_stops = ordered_ids[:half]
    right_stops = ordered_ids[half:]

    left_html = "<div style='position: fixed; top:25px; left:10px; width:250px; height:90%; overflow-y:auto; background-color:white; padding:10px; box-shadow:0 0 10px rgba(0,0,0,0.3); z-index:9999; font-size:10pt; font-family:Arial, sans-serif;'><h4>Stops</h4><ol>"
    for vid in left_stops:
        left_html += f"<li>{visit_lookup[vid]['address']}</li>"
    left_html += "</ol></div>"

    right_html = "<div style='position: fixed; top:25px; right:10px; width:250px; height:90%; overflow-y:auto; background-color:white; padding:10px; box-shadow:0 0 10px rgba(0,0,0,0.3); z-index:9999; font-size:10pt; font-family:Arial, sans-serif;'><h4>&nbsp;</h4><ol start='{start}'>".format(start=len(left_stops)+1)
    for vid in right_stops:
        right_html += f"<li>{visit_lookup[vid]['address']}</li>"
    right_html += "</ol></div>"

    m.get_root().html.add_child(Element(left_html))
    m.get_root().html.add_child(Element(right_html))

def add_finer_zoom(m):
    smooth_zoom_js = """
    <script>
    document.addEventListener("DOMContentLoaded", function() {
        var map_id = document.getElementsByClassName('folium-map')[0].id;
        var leaflet_map = window[map_id];
        leaflet_map.whenReady(function() {
            leaflet_map.options.wheelPxPerZoomLevel = 120;
            leaflet_map.options.zoomSnap = 0.25;
            leaflet_map.options.zoomDelta = 0.25;
        });
    });
    </script>
    """
    m.get_root().html.add_child(Element(smooth_zoom_js))

def plot_solution_map(solution, output_file="route_map.html"):
    vehicle = solution["vehicles"][0]
    m = create_map(*vehicle["homeLocation"])
    add_home_marker(m, *vehicle["homeLocation"])
    add_visit_markers(m, solution["visits"], vehicle["visits"])
    add_sidebars(m, solution["visits"], vehicle["visits"])
    add_finer_zoom(m)
    m.save(output_file)
    return output_file 


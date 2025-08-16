import folium
from folium.features import DivIcon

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

def plot_solution_map(solution, output_file="route_map.html"):
    vehicle = solution["vehicles"][0]
    m = create_map(*vehicle["homeLocation"])
    add_home_marker(m, *vehicle["homeLocation"])
    m.save(output_file)
    return output_file 

# Route Optimizer

A route optimization tool built to streamline a specialized workflow where 25–50+ daily visits need to be planned efficiently. The program automatically retrieves visit data from PDFs, extracts addresses and scheduling attributes, calculates realistic travel times, and generates an optimized route displayed on an interactive map.

## Problem

Manually planning dozens of daily visits is a **combinatorial optimization** problem that grows exponentially in complexity as more visits are added. Even with advanced tools, generating efficient routes is a challenge. This project addresses the need to:

* Extract visit details from standardized PDFs
* Classify visits and assign appropriate time windows
* Generate optimized routes that factor in visit types, time windows, travel times, and service durations

## Features

### Automated Data Collection
* Logs in and downloads PDFs with **Selenium** (tailored to the portal)
* Extracts addresses and key visit attributes using **regex** (PDF-specific extraction logic)

### Accurate Geocoding
* Converts extracted addresses into exact coordinates with the **Google Geocoding API**

### Routing Engine Integration
* **Self-hosted Valhalla** (containerized with **Docker**)
* Produces a realistic **travel time matrix**

### Solver Integration
* Built on **Timefold.ai's Vehicle Routing Quickstart**
* Modified to use a travel time matrix instead of the default haversine formula
* Added custom solver constraints for more practical routes

### Interactive Visualization
* Creates interactive maps with **Folium**
* Custom sidebar lists all stops in route order
* Numbered markers make navigation clear and intuitive

## Workflow

1. Retrieve PDFs using **Selenium** (portal-specific)
2. Extract visit details and attributes using **regex** (tailored to the PDF format)
3. Classify visits and assign time windows based on extracted attributes
4. Convert addresses to coordinates via the **Google Geocoding API**
5. Generate a travel time matrix with **Valhalla**
6. Submit coordinates, time windows, and service durations to the **Timefold solver** via POST request
7. Receive the optimized route from the solver
8. Render a **Folium** map with ordered stops and sidebar summary

## Example Output

This map represents the optimized route, factoring in time windows, travel times, and service durations with a custom sidebar listing stops in route order, synchronized with numbered markers on the map.

![Route Optimization Map](example_map.png)

## Credits

This project was made possible thanks to the following open-source tools and APIs:

* **Valhalla** – Open-source routing engine
* **Timefold.ai** – Vehicle routing optimization solver
* **Google Maps Platform** – Geocoding API

This project includes code from the **Timefold.ai Vehicle Routing Quickstart**, which is licensed under the **Apache License 2.0**. The original license text has been retained in LICENSE-Timefold.txt.
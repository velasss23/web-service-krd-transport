import csv
from pathlib import Path
from bot.stops import STOPS_PATH

CSV_PATH = Path(__file__).resolve().parent.parent / "csv"

ROUTES_PATH = CSV_PATH / "routes.csv"
ROUTE_STOPS_PATH = CSV_PATH / "route_stops.csv"


def get_route_ids_by_stop(stop_id):
    route_ids = set()

    with ROUTE_STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["stop_id"] == str(stop_id):
                route_ids.add(row["route_id"])

    return route_ids


def get_routes_by_stop(stop_id):
    route_ids = get_route_ids_by_stop(stop_id)
    routes = []

    with ROUTES_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["route_id"] in route_ids:
                routes.append(row)

    return routes


def get_stop_timings(stop_id):
    timings = []

    with ROUTE_STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["stop_id"] == str(stop_id):
                timings.append(row)

    return timings


def get_route_destinations():
    last_stops = {}

    with ROUTE_STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            key = (row["route_id"], row["direction"])
            sequence = int(row["stop_sequence"])

            if key not in last_stops or sequence > last_stops[key]["sequence"]:
                last_stops[key] = {"sequence": sequence, "stop_id": row["stop_id"]}

    stop_names = {}

    with STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            stop_names[row["stop_id"]] = row["stop_name"]

    destinations = {}

    for key, stop in last_stops.items():
        destinations[key] = stop_names.get(stop["stop_id"], "Неизвестно")

    return destinations

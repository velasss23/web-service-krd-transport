import csv
from pathlib import Path

STOPS_PATH = Path(__file__).resolve().parent.parent / "csv" / "stops.csv"


def get_stops_name(limit=5):
    stops_name = []

    with STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            stops_name.append(row["stop_name"])
            if len(stops_name) == limit:
                break

    return stops_name


def search_stops(query, limit=5):
    stops_found = []
    query = query.strip().lower()

    if not query:
        return []

    with STOPS_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if query in row["stop_name"].lower():
                stops_found.append(row)

            if len(stops_found) >= limit:
                break

    return stops_found

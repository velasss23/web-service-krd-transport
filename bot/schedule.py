from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from bot.routes import get_stop_timings, get_routes_by_stop, get_route_destinations

TIMEZONE = ZoneInfo("Europe/Moscow")


def get_interval(route, departure):
    hour = departure.hour

    if 7 <= hour < 10 or 17 <= hour < 20:
        return int(route["interval_peak_min"])

    return int(route["interval_offpeak_min"])


def get_next_arrival(route, minutes_from_start, now):
    """рассчитывает одно ближайшее прибытие"""
    first = datetime.strptime(route["first_departure"], "%H:%M")
    last = datetime.strptime(route["last_departure"], "%H:%M")

    travel_time = timedelta(minutes=int(minutes_from_start))

    for day in (-1, 0, 1):
        date = now.date() + timedelta(days=day)

        departure = datetime.combine(date, first.time(), tzinfo=TIMEZONE)
        last_departure = datetime.combine(date, last.time(), tzinfo=TIMEZONE)

        while departure <= last_departure:
            arrival = departure + travel_time

            if arrival > now:
                return arrival

            interval = get_interval(route, departure)

            if interval <= 0:
                break

            departure += timedelta(minutes=interval)

    return None


def get_next_arrivals(stop_id, min_minutes=0):
    """собирает список ближайших прибытий"""
    routes = get_routes_by_stop(stop_id)
    timings = get_stop_timings(stop_id)
    destinations = get_route_destinations()
    now = datetime.now(TIMEZONE) + timedelta(minutes=min_minutes)

    arrivals = []

    for route in routes:
        for timing in timings:
            if route["route_id"] == timing["route_id"]:
                arrival = get_next_arrival(route, timing["minutes_from_start"], now)

                if arrival:
                    key = (route["route_id"], timing["direction"])

                    arrivals.append(
                        {
                            "number": route["route_number"],
                            "type": route["transport_type"],
                            "direction": timing["direction"],
                            "destination": destinations.get(key, "Неизвестно"),
                            "arrival": arrival,
                        }
                    )

    arrivals.sort(key=lambda item: item["arrival"])

    return arrivals

from datetime import datetime
from math import ceil
from bot.schedule import TIMEZONE


def format_availability(value):
    if value == "True":
        return "Есть ✅"

    if value == "False":
        return "Нет ❌"

    return "Нет данных"


def format_stop_card(stop):
    return (
        f"📍 {stop['stop_name']}\n\n"
        f"🏙 Район: {stop['district_approx']}\n"
        f"🏠 Навес: {format_availability(stop['has_shelter'])}\n"
        f"📋 Бумажное расписание: {format_availability(stop['has_paper_schedule'])}\n"
        f"📺 Электронное расписание: {format_availability(stop['has_e_display'])}\n"
        f"📌 Координаты: {stop['lat']}, {stop['lon']}\n"
        f"👥 Суточный пассажиропоток: ~{stop['daily_passengers_est']} чел."
    )


def format_routes(stop, routes):
    buses = []
    trams = []
    trolleybuses = []

    for route in routes:
        transport_type = route["transport_type"]
        number = route["route_number"]

        if transport_type == "автобус":
            buses.append(number)
        elif transport_type == "троллейбус":
            trolleybuses.append(number)
        elif transport_type == "трамвай":
            trams.append(number)

    lines = [f"📍 {stop['stop_name']}"]

    if buses:
        lines.append("🚌 Автобусы: " + ", ".join(buses))

    if trams:
        lines.append("🚋 Трамваи: " + ", ".join(trams))

    if trolleybuses:
        lines.append("🚎 Троллейбусы: " + ", ".join(trolleybuses))

    return "\n\n".join(lines)


def format_arrivals(arrivals):
    now = datetime.now(TIMEZONE)

    transport_icons = {"автобус": "🚌", "трамвай": "🚋", "троллейбус": "🚎"}

    lines = ["🕐 Ближайшие прибытия:"]

    for item in arrivals:
        icon = transport_icons.get(item["type"], "🚍")
        number = item["number"]
        arrival = item["arrival"]
        destination = item["destination"]

        time = arrival.strftime("%H:%M")
        minutes = max(0, ceil((arrival - now).total_seconds() / 60))

        if arrival.date() > now.date():
            time = f"завтра в {time}"

        waiting_time = format_waiting_time(minutes)

        lines.append(f"\n{icon} №{number} → {destination}\n" f"⏰ {time} ({waiting_time})")

    lines.append("\nℹ️ Время прибытия рассчитано приблизительно.")

    return "\n".join(lines)


def format_waiting_time(minutes):
    if minutes == 0:
        return "сейчас"

    if minutes < 60:
        return f"через {minutes} мин."

    hours = minutes // 60
    remaining_minutes = minutes % 60

    if remaining_minutes == 0:
        return f"через {hours} ч."

    return f"через {hours} ч. {remaining_minutes} мин."


def format_notification(notification):
    arrival = datetime.fromtimestamp(notification["arrival_time"], TIMEZONE)

    return (
        f"🔔 Напоминание о прибытии!\n\n"
        f"📍 {notification['stop_name']}\n"
        f"🚏 {notification['transport_type'].capitalize()} "
        f"№{notification['route_number']}\n"
        f"➡️ {notification['destination']}\n"
        f"🕐 Ожидаемое прибытие: {arrival.strftime('%H:%M')}\n\n"
        f"ℹ️ Время прибытия приблизительное."
    )

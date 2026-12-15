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

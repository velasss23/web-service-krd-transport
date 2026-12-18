from vk_api.utils import get_random_id
from bot.keyboards import create_main_keyboard, create_stop_keyboard
from bot.stops import search_stops, get_stops_by_ids
from bot.states import user_states, user_stop_results, user_selected_stops, user_notification_results
from bot.formatters import format_stop_card, format_routes, format_arrivals
from bot.maps import get_stop_map
from bot.database import add_favorite, get_favorites, remove_favorite, is_favorite, add_notification
from bot.routes import get_routes_by_stop
from bot.schedule import get_next_arrivals, TIMEZONE
from datetime import datetime, timedelta


def handle_message(text, user_id):
    command = text.strip().lower()

    if command == "начать":
        return "Привет! Я бот по транспорту Краснодара. Выбери пункт меню.", None

    if command == "остановки":
        user_states[user_id] = "waiting_stops_name"
        return "Введите название остановки:", None

    if command == "помощь":
        return "Выбери кнопку «Остановки», чтобы перейти к остановкам, или «О проекте», чтобы узнать о боте.", None

    if command == "о проекте":
        return "Этот бот помогает получать информацию об остановках транспорта Краснодара.", None

    if command == "🔙 назад":
        user_states.pop(user_id, None)
        user_stop_results.pop(user_id, None)
        user_selected_stops.pop(user_id, None)
        user_notification_results.pop(user_id, None)

        return "Вы вернулись в главное меню.", None

    if user_states.get(user_id) == "waiting_stops_name":
        return handle_search_stops(text, user_id), None

    if user_states.get(user_id) == "waiting_stop_number":
        return handle_select_stop(text, user_id), None

    if command == "🗺 показать на карте":
        return handle_stop_map(user_id)

    if command == "⭐ в избранное":
        """добавление в избранное"""
        return handle_add_favorite(user_id), None

    if command == "❌ удалить из избранного":
        return handle_remove_favorite(user_id), None

    if command == "⭐ избранное":
        """просмотреть избранное"""
        return handle_favorites(user_id), None

    if command == "🕐 расписание":
        return handle_schedule(user_id), None

    if command == "🔔 напомнить":
        return handle_notification_menu(user_id), None

    if user_states.get(user_id) == "waiting_notification_number":
        return handle_select_notification(text, user_id), None

    return "Пожалуйста, воспользуйся кнопками меню.", None


def handle_send_message(peer_id, text, vk, user_id, attachment=None):
    params = {"peer_id": peer_id, "message": text, "random_id": get_random_id(), "keyboard": get_user_keyboard(user_id)}

    if attachment:
        params["attachment"] = attachment

    vk.messages.send(**params)


def handle_search_stops(text, user_id):
    stops = search_stops(text)

    if not stops:
        return "Остановки не найдены. Введите название ещё раз."

    lines = []
    for number, stop in enumerate(stops, start=1):
        lines.append(f"{number}, {stop["stop_name"]}")

    user_stop_results[user_id] = stops
    user_states[user_id] = "waiting_stop_number"

    return "Найденные остановки:\n" + "\n".join(lines) + "\n\nВведи номер остановки."


def handle_select_stop(text, user_id):
    stops = user_stop_results.get(user_id, [])

    if not stops:
        return "Нажми «Остановки», чтобы начать поиск заново."

    try:
        number = int(text.strip())
    except ValueError:
        return "Введи номер остановки из списка."

    if not 1 <= number <= len(stops):
        return f"Введи номер от 1 до {len(stops)}."

    stop = stops[number - 1]

    user_selected_stops[user_id] = stop
    user_states[user_id] = "stop_selected"

    user_stop_results.pop(user_id, None)

    return format_stop_card(stop)


def get_user_keyboard(user_id):
    if user_states.get(user_id) in ("stop_selected", "waiting_notification_number"):
        stop = user_selected_stops.get(user_id)

        if stop:
            in_favorites = is_favorite(user_id, stop["stop_id"])
            return create_stop_keyboard(in_favorites)

    return create_main_keyboard()


def handle_stop_map(user_id):
    "получение изображение остановки"
    stop = user_selected_stops.get(user_id)

    if not stop:
        return "Сначала выберите остановку.", None

    image = get_stop_map(stop["lat"], stop["lon"])

    if not image:
        return "Не удалось получить карту. Попробуйте позже.", None

    return f"📍 {stop['stop_name']}", image


def handle_add_favorite(user_id):
    """добавление в избранное"""
    stop = user_selected_stops.get(user_id)

    if not stop:
        return "Сначала выберите остановку."

    stop_id = stop["stop_id"]
    stop_name = stop["stop_name"]

    is_added = add_favorite(user_id, stop_id)

    if is_added:
        return f"⭐ Остановка {stop_name} добавлена в избранное."

    return f"ℹ️ Остановка {stop_name} уже находится в избранном."


def handle_favorites(user_id):
    """получение избранных остановок пользователя."""
    stop_ids = get_favorites(user_id)

    if not stop_ids:
        return "⭐ У вас пока нет избранных остановок."

    stops = get_stops_by_ids(stop_ids)

    if not stops:
        return "Не удалось найти избранные остановки."

    lines = []

    for number, stop in enumerate(stops, start=1):
        lines.append(f"{number}. {stop['stop_name']} — {stop['district_approx']}")

    user_stop_results[user_id] = stops
    user_states[user_id] = "waiting_stop_number"

    return "⭐ Ваши избранные остановки:\n\n" + "\n".join(lines) + "\n\nВведи номер остановки."


def handle_remove_favorite(user_id):
    """удаление избранных остановок"""
    stop = user_selected_stops.get(user_id)

    if not stop:
        return "Сначала выберите остановку."

    stop_id = stop["stop_id"]
    stop_name = stop["stop_name"]

    is_removed = remove_favorite(user_id, stop_id)

    if is_removed:
        return f"❌ Остановка «{stop_name}» удалена из избранного."

    return "Остановки уже нет в избранном."


def handle_schedule(user_id):
    """получение маршрутов выбранной остановки."""
    stop = user_selected_stops.get(user_id)

    if not stop:
        return "Сначала выберите остановку."

    stop_id = stop["stop_id"]

    routes = get_routes_by_stop(stop_id)

    if not routes:
        return "Маршруты не найдены."

    routes_text = format_routes(stop, routes)
    arrivals = get_next_arrivals(stop_id)

    if not arrivals:
        return routes_text + "\n\nРасписание недоступно."

    arrivals_text = format_arrivals(arrivals)

    return routes_text + "\n\n" + arrivals_text


def handle_notification_menu(user_id):
    stop = user_selected_stops.get(user_id)

    if not stop:
        return "Сначала выберите остановку."

    arrivals = get_next_arrivals(stop["stop_id"], min_minutes=10)

    if not arrivals:
        return "Нет доступных рейсов для напоминания."

    lines = ["🔔 Выберите рейс для напоминания:\n"]

    for number, item in enumerate(arrivals, start=1):
        arrival_time = item["arrival"].strftime("%d.%m %H:%M")

        lines.append(
            f"{number}. {item['type'].capitalize()} №{item['number']}\n"
            f"➡️ {item['destination']}\n"
            f"🕐 {arrival_time}\n"
        )

    user_notification_results[user_id] = arrivals
    user_states[user_id] = "waiting_notification_number"

    lines.append("Введите номер из списка.")

    return "\n".join(lines)


def handle_select_notification(text, user_id):
    arrivals = user_notification_results.get(user_id, [])
    stop = user_selected_stops.get(user_id)

    if not arrivals or not stop:
        user_notification_results.pop(user_id, None)
        user_states.pop(user_id, None)
        return "Выберите остановку заново."

    try:
        number = int(text.strip())
    except ValueError:
        return "Введите номер рейса из списка."

    if not 1 <= number <= len(arrivals):
        return f"Введите номер от 1 до {len(arrivals)}."

    item = arrivals[number - 1]

    arrival = item["arrival"]
    notify_time = arrival - timedelta(minutes=10)

    if notify_time <= datetime.now(TIMEZONE):
        return "Для этого рейса уже поздно ставить напоминание. Выберите другой номер."

    is_added = add_notification(user_id, stop, item)

    user_notification_results.pop(user_id, None)
    user_states[user_id] = "stop_selected"

    if not is_added:
        return "ℹ️ Напоминание уже установлено."

    return (
        f"✅ Напоминание установлено!\n\n"
        f"📍 {stop['stop_name']}\n"
        f"🚏 {item['type'].capitalize()} №{item['number']}\n"
        f"➡️ {item['destination']}\n"
        f"🕐 Прибытие: {arrival.strftime('%d.%m %H:%M')}\n"
        f"🔔 Напомню: {notify_time.strftime('%d.%m %H:%M')}"
    )

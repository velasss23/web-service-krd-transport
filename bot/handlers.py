from vk_api.utils import get_random_id
from bot.keyboards import create_main_keyboard, create_stop_keyboard
from bot.stops import get_stops_name, search_stops
from bot.states import user_states, user_stop_results, user_selected_stops
from bot.formatters import format_stop_card
from bot.maps import get_stop_map
from bot.uploads import upload_photo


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

        return "Вы вернулись в главное меню.", None

    if user_states.get(user_id) == "waiting_stops_name":
        return handle_search_stops(text, user_id), None

    if user_states.get(user_id) == "waiting_stop_number":
        return handle_select_stop(text, user_id), None

    if command == "🗺 показать на карте":
        return handle_stop_map(user_id)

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
    if user_states.get(user_id) == "stop_selected":
        return create_stop_keyboard()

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

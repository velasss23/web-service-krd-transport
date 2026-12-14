from vk_api.utils import get_random_id
from bot.keyboards import create_main_keyboard
from bot.stops import get_stops_name, search_stops
from bot.states import user_states, user_stop_results


def handle_message(text, user_id):
    command = text.strip().lower()

    if command == "начать":
        return "Привет! Я бот по транспорту Краснодара. Выбери пункт меню."

    if command == "остановки":
        user_states[user_id] = "waiting_stops_name"
        return "Введите название остановки:"

    if command == "помощь":
        return "Выбери кнопку «Остановки», чтобы перейти к остановкам, или «О проекте», чтобы узнать о боте."

    if command == "о проекте":
        return "Этот бот помогает получать информацию об остановках транспорта Краснодара."

    if user_states.get(user_id) == "waiting_stops_name":
        return handle_search_stops(text, user_id)

    if user_states.get(user_id) == "waiting_stop_number":
        return handle_select_stop(text, user_id)

    return "Пожалуйста, воспользуйся кнопками меню."


def handle_send_message(peer_id, text, vk):
    params = {"peer_id": peer_id, "message": text, "random_id": get_random_id(), "keyboard": create_main_keyboard()}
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
    user_states.pop(user_id, None)

    return f"Выбрана остановка: {stop['stop_name']}\n" f"Координаты: {stop['lat']}, {stop['lon']}"

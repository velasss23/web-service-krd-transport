from vk_api.utils import get_random_id
from bot.keyboards import create_main_keyboard
from bot.stops import get_stops_name


def handle_start_message(text):
    command = text.strip().lower()

    if command == "начать":
        return "Привет! Я бот по транспорту Краснодара. Выбери пункт меню."

    if command == "остановки":
        stops = get_stops_name()
        stops_text = "\n".join(stops)

        if not stops:
            return "Список остановок пуст."

        return f"Первые остановки:\n {stops_text}"

    if command == "помощь":
        return "Выбери кнопку «Остановки», чтобы перейти к остановкам, или «О проекте», чтобы узнать о боте."

    if command == "о проекте":
        return "Этот бот помогает получать информацию об остановках транспорта Краснодара."

    return "Пожалуйста, воспользуйся кнопками меню."


def handle_send_message(peer_id, text, vk):
    params = {"peer_id": peer_id, "message": text, "random_id": get_random_id(), "keyboard": create_main_keyboard()}
    vk.messages.send(**params)

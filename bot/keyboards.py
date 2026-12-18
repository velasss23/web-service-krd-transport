from vk_api.utils import get_random_id
from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def create_main_keyboard():
    "делаем кнопки"
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("Остановки", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("⭐ Избранное", color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button("Помощь", color=VkKeyboardColor.SECONDARY)
    keyboard.add_button("О проекте", color=VkKeyboardColor.SECONDARY)

    return keyboard.get_keyboard()


def create_stop_keyboard(in_favorites=False):
    "кнопка выбора остановок(избранное и тп)"
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("🗺 Показать на карте", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("🕐 Расписание", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button("🔔 Напомнить", color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    if in_favorites:
        keyboard.add_button("❌ Удалить из избранного", color=VkKeyboardColor.NEGATIVE)
    else:
        keyboard.add_button("⭐ В избранное", color=VkKeyboardColor.POSITIVE)
    keyboard.add_button("🔙 Назад", color=VkKeyboardColor.SECONDARY)
    return keyboard.get_keyboard()

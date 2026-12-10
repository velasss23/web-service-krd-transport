from vk_api.utils import get_random_id
from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def create_main_keyboard(one_time=False):
    "делаем кнопки"
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button("Остановки", color=VkKeyboardColor.PRIMARY)
    keyboard.add_button("Помощь", color=VkKeyboardColor.SECONDARY)
    keyboard.add_button("О проекте", color=VkKeyboardColor.SECONDARY)

    return keyboard.get_keyboard()

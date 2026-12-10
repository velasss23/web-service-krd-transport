from PERSONAL_DATA import VK_API_KEY, YANDEX_API_KEY, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from bot.handlers import handle_start_message, handle_send_message

# from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def main():

    vk_session = vk_api.VkApi(token=VK_API_KEY)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    print("work")

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.obj.message
            text = message["text"]
            answer = handle_start_message(text)
            handle_send_message(message["peer_id"], answer, vk)


if __name__ == "__main__":
    main()

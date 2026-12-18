from PERSONAL_DATA import VK_API_KEY, YANDEX_API_KEY, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from bot.handlers import handle_message, handle_send_message
from bot.uploads import upload_photo
from bot.database import init_db
from threading import Thread
from bot.notifications import notification_worker


def main():
    init_db()

    vk_session = vk_api.VkApi(token=VK_API_KEY)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)
    notification_thread = Thread(target=notification_worker, args=(vk,), daemon=True)

    notification_thread.start()

    print("work")

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.obj.message
            text = message["text"]
            user_id = message["from_id"]
            peer_id = message["peer_id"]
            answer, image = handle_message(text, user_id)
            attachment = None

            if image:
                attachment = upload_photo(vk, image, peer_id)

                if not attachment:
                    answer = "⚠️ Не удалось отправить карту. Попробуйте позже."

            handle_send_message(message["peer_id"], answer, vk, user_id, attachment)


if __name__ == "__main__":
    main()

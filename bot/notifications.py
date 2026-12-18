import time
import sqlite3
from requests.exceptions import RequestException
from vk_api.exceptions import ApiError
from bot.database import get_due_notifications, delete_notification, delete_expired_notifications
from bot.handlers import handle_send_message
from bot.formatters import format_notification


def notification_worker(vk):
    while True:
        try:
            current_time = int(time.time())
            delete_expired_notifications(current_time)
            notifications = get_due_notifications(current_time)

            for notification in notifications:
                user_id = notification["user_id"]
                text = format_notification(notification)

                try:
                    handle_send_message(user_id, text, vk, user_id)
                    delete_notification(notification["id"])

                except (ApiError, RequestException) as error:
                    print("Ошибка отправки уведомления:", type(error).__name__)

        except sqlite3.Error as error:
            print("Ошибка базы данных:", error)

        time.sleep(15)

import requests
from vk_api.exceptions import ApiError


def upload_photo(vk, image, peer_id):
    try:
        server = vk.photos.getMessagesUploadServer(peer_id=peer_id)

        response = requests.post(server["upload_url"], files={"file1": ("map.png", image, "image/png")}, timeout=15)

        response.raise_for_status()
        data = response.json()

        if not isinstance(data, dict) or not data.get("photo"):
            return None

        photos = vk.photos.saveMessagesPhoto(photo=data["photo"], server=data["server"], hash=data["hash"])

        if not photos:
            return None

        photo = photos[0]

        return f"photo{photo['owner_id']}_{photo['id']}"

    except requests.exceptions.JSONDecodeError:
        print("VK вернул некорректный JSON.")
        return None

    except requests.exceptions.RequestException:
        print("Ошибка HTTP-запроса при загрузке фотографии.")
        return None

    except ApiError as error:
        print("Ошибка VK API:", error.code)
        return None

    except KeyError as error:
        print("Отсутствует поле в ответе VK:", error)
        return None

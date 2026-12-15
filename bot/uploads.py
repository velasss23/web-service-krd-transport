import requests


def upload_photo(vk, image, peer_id):
    server = vk.photos.getMessagesUploadServer(peer_id=peer_id)

    response = requests.post(server["upload_url"], files={"file1": ("map.png", image, "image/png")}, timeout=15)

    data = response.json()

    if not data.get("photo"):
        return None

    photos = vk.photos.saveMessagesPhoto(photo=data["photo"], server=data["server"], hash=data["hash"])

    photo = photos[0]

    return f"photo{photo['owner_id']}_{photo['id']}"

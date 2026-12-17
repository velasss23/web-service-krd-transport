import requests
from PERSONAL_DATA import YANDEX_API_KEY

MAP_URL = "https://static-maps.yandex.ru/v1"


def get_stop_map(lat, lon):
    params = {"apikey": YANDEX_API_KEY, "ll": f"{lon},{lat}", "z": 16, "size": "600,400", "pt": f"{lon},{lat},pm2rdm"}
    try:
        response = requests.get(MAP_URL, params=params, timeout=10)

    except requests.exceptions.RequestException:
        return None

    if response.status_code == 200:
        return response.content

    print(f"Ошибка Яндекс API: {response.status_code}")
    return None

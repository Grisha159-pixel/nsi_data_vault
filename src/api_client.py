import requests

# Выполняет GET-запрос к API и возвращает JSON
def fetch_json(url: str, params: dict | None = None, timeout: int = 60, retries: int = 0):

    last_response = None

    for attempt in range(retries + 1):
        response = requests.get(url, params=params, timeout=timeout)
        last_response = response

        if response.status_code >= 500 and attempt < retries:
            continue

        response.raise_for_status()
        return response.json()

    last_response.raise_for_status()
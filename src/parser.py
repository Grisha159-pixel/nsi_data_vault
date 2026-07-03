import time
import requests
import pandas as pd
import urllib3
import os

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

api_url = "https://nsi.rosminzdrav.ru:443/port/rest/data"

dictionary_id = "1.2.643.5.1.13.13.11.1461"



#Преобразует одну строку из ответа API НСИ в обычный словарь
def unpack_row(row):
    result = {}

    for field in row:
        name = field.get("column")
        value = field.get("value")

        if name:
            result[name] = value

    return result

def get_user_key() -> str:
    user_key = os.getenv("NSI_USER_KEY")

    if not user_key:
        raise RuntimeError("Не задана переменная окружения NSI_USER_KEY")

    return user_key

#Загружает справочник медицинских организаций из API НСИ
def fetch_nsi_dataframe():
    page = 1
    user_key = get_user_key()
    page_size = 20000
    max_retries = 5
    records = []

    while True:
        params = {
            "userKey": user_key,
            "identifier": dictionary_id,
            "page": page,
            "size": page_size,
        }

        payload = None

        for attempt in range(1, max_retries + 1):
            try:
                response = requests.get(
                    api_url,
                    params=params,
                    verify=False,
                    timeout=(30, 300),
                )

                response.raise_for_status()
                payload = response.json()

                break

            except requests.exceptions.RequestException as error:
                print(f"Страница {page}: ошибка запроса, попытка {attempt}/{max_retries}")
                print(error)

                if attempt == max_retries:
                    raise

                time.sleep(5 * attempt)

        if payload.get("result") != "OK":
            raise RuntimeError(
                f"Ошибка API: {payload.get('resultCode')} — {payload.get('resultText')}"
            )

        total = int(payload.get("total") or 0)
        page_data = payload.get("list", [])

        if not page_data:
            print(f"Страница {page}: данных нет")
            break

        batch = [unpack_row(row) for row in page_data]
        records.extend(batch)

        print(f"Страница {page}: {len(batch)} строк, всего {len(records)} из {total}")

        if len(records) >= total:
            break

        page += 1
        time.sleep(0.5)

    df = pd.DataFrame(records)

    return df


if __name__ == "__main__":
    df = fetch_nsi_dataframe()
    print(df.head())
    print(f"Строк: {len(df)}")
    print(f"Колонок: {len(df.columns)}")
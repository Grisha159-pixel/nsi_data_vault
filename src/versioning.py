from datetime import date, timedelta

# Если версия уже загружена, пайплайн должен завершиться без изменений
def should_skip_version(is_loaded: bool) -> bool:
    return is_loaded

#Если версия ещё не загружена, пайплайн должен выполнить загрузку
def should_run_load(is_loaded: bool) -> bool:
   
    return not is_loaded


def make_open_record(
    hub_org_hash_key: str,
    attribute_name: str,
    attribute_value: str | None,
    valid_from: date,
) -> dict:
    return {
        "hub_org_hash_key": hub_org_hash_key,
        "attribute_name": attribute_name,
        "attribute_value": attribute_value,
        "valid_from": valid_from,
        "valid_to": None,
    }

#  Новая версия атрибута создаётся только если значение изменилось
def should_create_new_attribute_version(
    old_value: str | None,
    new_value: str | None,
) -> bool:
    return old_value != new_value

#Закрывает старую открытую запись.
# valid_to = valid_from новой версии - 1 день.
def close_old_record(old_record: dict, new_valid_from: date) -> dict:

    closed_record = old_record.copy()
    closed_record["valid_to"] = new_valid_from - timedelta(days=1)
    return closed_record
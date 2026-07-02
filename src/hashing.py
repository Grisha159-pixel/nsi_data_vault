import hashlib

#Приводит значение к единому виду перед хешированием
def clean(value) -> str:
    if value is None:
        return ""
    return str(value).strip().lower()


#Формирует стабильный hash key по одному или нескольким бизнес-ключам
def make_hash(*values) -> str:
    cleaned_values = []

    for value in values:
        cleaned_value = clean(value)
        cleaned_values.append(cleaned_value)

    text = "||".join(cleaned_values)

    hash_value = hashlib.sha256(text.encode("utf-8")).hexdigest()

    return hash_value

#Формирует hashdiff по набору атрибутов
def make_hashdiff(attrs: dict) -> str:
    parts = []

    for key in sorted(attrs):
        value = attrs[key]
        cleaned_value = clean(value)

        part = f"{key}={cleaned_value}"
        parts.append(part)

    text = "||".join(parts)

    hash_value = hashlib.sha256(text.encode("utf-8")).hexdigest()

    return hash_value
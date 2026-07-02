# Загрузка справочника медицинских организаций НСИ в PostgreSQL

Проект загружает справочник медицинских организаций из API НСИ, сохраняет исходные данные в raw-слой PostgreSQL и раскладывает их в модель Data Vault.

## Что делает пайплайн

1. Получает данные из API НСИ постранично.
2. Преобразует ответ API в DataFrame.
3. Загружает данные в raw-таблицу `nsi.raw_medical_organizations`.
4. Формирует Data Vault-слой:
   - `nsi.hub_organization`
   - `nsi.sat_organization_attrs`
   - `nsi.sat_organization_changes`
5. Проверяет, была ли версия уже загружена.
6. Если версия уже есть в `nsi.load_versions`, повторная загрузка не выполняется.

## Структура проекта

nsi_data_vault/
│
├── data/
├── sql/
│   ├── ddl.sql
│   └── load_data_vault.sql
│
├── src/
│   ├── __init__.py
│   ├── api_client.py
│   ├── db.py
│   ├── hashing.py
│   ├── loader.py
│   ├── parser.py
│   └── versioning.py
│
├── tests/
│   ├── test_api_client.py
│   ├── test_hashing.py
│   ├── test_loader_logic.py
│   └── test_versioning.py
│
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── README.md

## Перед запуском нужно указать API-ключ НСИ:

```powershell
$env:NSI_USER_KEY="ваш_ключ"
```

## Запуск PostgreSQL

docker compose up -d

Проверить контейнер:

```docker ps```

Подключиться к PostgreSQL:

```docker exec -it nsi_bd psql -U admin -d nsi```


## Установка зависимостей

```pip install -r requirements.txt```


## Запуск загрузки

Пример запуска:

```python -m src.loader --source-version 6.2043 --version-date 2026-07-01```


После успешной загрузки в консоли выводится:

Готово. Загружено строк в raw: 125518

## Проверка результата в БД

```sql
SELECT count(*)
FROM nsi.raw_medical_organizations
WHERE source_version = '6.2043';


SELECT count(*)
FROM nsi.hub_organization;

SELECT count(*)
FROM nsi.sat_organization_attrs;

SELECT count(*)
FROM nsi.sat_organization_changes;

SELECT *
FROM nsi.load_versions
ORDER BY loaded_at DESC;
```

По результатам проверки:

raw_medical_organizations = 125518
hub_organization = 125518
sat_organization_attrs = 125518
sat_organization_changes = 1129662

Повторный запуск той же версии не выполняет загрузку заново:

Версия 6.2043 уже загружена. Пропускаю.

## Тесты

Тесты запускаются командой:

```pytest -v```


Результат:

12 passed

Проверяются:

доступность API и обработка ошибок;
retry при 500-й ошибке;
стабильность hash key;
изменение hashdiff при изменении данных;
пропуск уже загруженной версии;
логика valid_from / valid_to для истории изменений.
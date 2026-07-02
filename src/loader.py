import argparse
import pandas as pd
from sqlalchemy import create_engine, text

from src.parser import fetch_nsi_dataframe
from src.hashing import make_hash, make_hashdiff
import json
from pathlib import Path


DB_URL = "postgresql+psycopg2://admin:1234@localhost:5432/nsi"

# В НСИ даты приходят строками в формате дд.мм.гггг
# Некорректные значения превращаем в None, чтобы в PostgreSQL они загрузились как NULL
def parse_date_column(series):
    if series is None:
        return None

    parsed = pd.to_datetime(series, format="%d.%m.%Y", errors="coerce").dt.date

    return parsed.where(pd.notnull(parsed), None)

# Приводим пустые значения к None

def clean_value(value):
    if value is None:
        return None

    try:
        if pd.isna(value):
            return None
    except TypeError:
        pass

    if isinstance(value, str):
        value = value.strip()

        if value == "" or value.lower() in ("nan", "none", "nat"):
            return None

        return value

    return value

def build_address_text(row):
    parts = [
        row.get("addrRegionName"),
        row.get("prefixArea"),
        row.get("areaName"),
        row.get("prefixStreet"),
        row.get("streetName"),
        row.get("house"),
        row.get("building"),
        row.get("struct"),
    ]

    clean_parts = []

    for value in parts:
        value = clean_value(value)

        if value is not None:
            clean_parts.append(str(value))

    if not clean_parts:
        return None

    return ", ".join(clean_parts)
def prepare_raw_dataframe(df: pd.DataFrame, source_version: str,  version_date: str) -> pd.DataFrame:
    # Готовим DataFrame к загрузке в raw-слой
    # чистим значения, добавляем hash key, hashdiff 
    df = df.copy()

    # переводим в object, чтобы NaN нормально заменились на None
    df = df.astype(object).where(pd.notnull(df), None)

    if "id" not in df.columns:
        raise ValueError("В DataFrame нет колонки id")

    if "oid" not in df.columns:
        raise ValueError("В DataFrame нет колонки oid")

    raw_payload = df.apply(
        lambda row: {key: clean_value(value) for key, value in row.to_dict().items()},
        axis=1,
    )

    result = pd.DataFrame()

    result["raw_hash_key"] = df.apply(
        lambda row: make_hash(row["id"], source_version),
        axis=1,
    )

    result["hub_org_hash_key"] = df["oid"].apply(make_hash)

    result["hashdiff"] = raw_payload.apply(make_hashdiff)

    result["nsi_id"] = df["id"]
    result["org_id"] = df["oid"]
    result["old_oid"] = df.get("oldOid")

    result["full_name"] = df.get("nameFull")
    result["short_name"] = df.get("nameShort")
    result["inn"] = df.get("inn")
    result["kpp"] = df.get("kpp")
    result["ogrn"] = df.get("ogrn")

    result["region_id"] = df.get("regionId")
    result["region_name"] = df.get("regionName")
    result["organization_type"] = df.get("organizationType")

    result["mo_dept_id"] = df.get("moDeptId")
    result["mo_dept_name"] = df.get("moDeptName")

    result["create_date"] = parse_date_column(df.get("createDate"))
    result["modify_date"] = parse_date_column(df.get("modifyDate"))
    result["delete_date"] = parse_date_column(df.get("deleteDate"))

    result["address_text"] = df.apply(build_address_text, axis=1)

    result["source_version"] = source_version
    result["version_date"] = pd.to_datetime(version_date).date()
    result["record_source"] = "nsi.rosminzdrav.ru"
    result["loaded_at"] = pd.Timestamp.utcnow()

    result["raw_payload"] = raw_payload.apply(
        lambda value: json.dumps(value, ensure_ascii=False, allow_nan=False)
    )
    return result

def version_already_loaded(engine, source_version: str) -> bool:
    # Проверяем, загружалась ли уже эта версия справочника
    sql = text("""
        SELECT 1
        FROM nsi.load_versions
        WHERE source_version = :source_version
          AND status = 'loaded'
    """)

    with engine.begin() as conn:
        result = conn.execute(sql, {"source_version": source_version}).fetchone()

    return result is not None


def mark_version_loaded(engine, source_version: str, version_date: str) -> None:
     # Фиксируем успешную загрузку версии
    sql = text("""
        INSERT INTO nsi.load_versions(source_version, version_date, status)
        VALUES (:source_version, :version_date, 'loaded')
        ON CONFLICT (source_version)
        DO UPDATE SET
            version_date = excluded.version_date,
            loaded_at = now(),
            status = excluded.status
    """)

    with engine.begin() as conn:
        conn.execute(
            sql,
            {
                "source_version": source_version,
                "version_date": version_date,
            },
        )
def load_data_vault(engine, source_version: str, version_date: str) -> None:
    base_dir = Path(__file__).resolve().parent.parent
    sql_path = base_dir / "sql" / "load_data_vault.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        sql = text(file.read())

    with engine.begin() as conn:
        conn.execute(
            sql,
            {
                "source_version": source_version,
                "version_date": version_date,
            },
        )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-version", required=True)
    parser.add_argument("--version-date", required=True)
    args = parser.parse_args()

    engine = create_engine(DB_URL)
    # Если версия уже успешно загружена, повторно пайплайн не запускаем
    if version_already_loaded(engine, args.source_version):
        print(f"Версия {args.source_version} уже загружена. Пропускаю.")
        return

    print("Получаю данные из парсера...")
    df = fetch_nsi_dataframe()

    print(f"Парсер вернул строк: {len(df)}")
    print(f"Колонок: {len(df.columns)}")

    if "id" not in df.columns:
        raise ValueError("В DataFrame нет колонки id")

    if "oid" not in df.columns:
        raise ValueError("В DataFrame нет колонки oid")

    print("Подготавливаю DataFrame для raw...")
    raw_df = prepare_raw_dataframe(
        df=df,
        source_version=args.source_version,
        version_date=args.version_date,
    )

    print("Загружаю данные в PostgreSQL raw...")
    raw_df.to_sql(
        name="raw_medical_organizations",
        con=engine,
        schema="nsi",
        if_exists="append",
        index=False,
        chunksize=300,
    )

    print("Раскладываю raw в Data Vault...")
    load_data_vault(
        engine=engine,
        source_version=args.source_version,
        version_date=args.version_date,
    )

    mark_version_loaded(
        engine=engine,
        source_version=args.source_version,
        version_date=args.version_date,
    )

    print(f"Готово. Загружено строк в raw: {len(raw_df)}")


if __name__ == "__main__":
    main()
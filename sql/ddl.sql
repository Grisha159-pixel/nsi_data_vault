-- Создаём отдельную схему для объектов пайплайна
CREATE SCHEMA IF NOT EXISTS nsi;

-- Таблица контроля загруженных версий.
-- Нужна, чтобы повторно не загружать одну и ту же версию справочника
CREATE TABLE IF NOT EXISTS nsi.load_versions (
    source_version VARCHAR PRIMARY KEY,
    version_date DATE NOT NULL,
    record_source VARCHAR NOT NULL DEFAULT 'nsi.rosminzdrav.ru',
    loaded_at TIMESTAMPTZ DEFAULT now(),
    status VARCHAR NOT NULL
);

-- Raw-слой хранит данные в том виде, в котором они пришли из источника,
-- плюс технические поля загрузки и hash-ключи для дальнейшей раскладки в Data Vault
CREATE TABLE IF NOT EXISTS nsi.raw_medical_organizations (
    raw_hash_key VARCHAR(64) PRIMARY KEY,
    hub_org_hash_key VARCHAR(64) NOT NULL,
    hashdiff VARCHAR(64) NOT NULL,

    nsi_id VARCHAR,
    org_id VARCHAR NOT NULL,
    old_oid VARCHAR,

    full_name TEXT,
    short_name TEXT,
    inn VARCHAR,
    kpp VARCHAR,
    ogrn VARCHAR,

    region_id VARCHAR,
    region_name TEXT,
    organization_type TEXT,

    mo_dept_id VARCHAR,
    mo_dept_name TEXT,

    create_date DATE,
    modify_date DATE,
    delete_date DATE,

    address_text TEXT,

    source_version VARCHAR NOT NULL,
    version_date DATE NOT NULL,
    record_source VARCHAR NOT NULL DEFAULT 'nsi.rosminzdrav.ru',
    loaded_at TIMESTAMPTZ DEFAULT now(),

    raw_payload JSONB NOT NULL
);
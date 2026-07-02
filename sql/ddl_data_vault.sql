CREATE SCHEMA IF NOT EXISTS nsi;



-- 1 Таблица контроля версий

CREATE TABLE IF NOT EXISTS nsi.load_versions (
    source_version TEXT PRIMARY KEY,
    version_date DATE,
    status TEXT NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);




--  Добавляем техполя в raw, если их ещё нет


ALTER TABLE nsi.raw_medical_organizations
    ADD COLUMN IF NOT EXISTS version_date DATE;

ALTER TABLE nsi.raw_medical_organizations
    ADD COLUMN IF NOT EXISTS record_source TEXT;

ALTER TABLE nsi.raw_medical_organizations
    ADD COLUMN IF NOT EXISTS loaded_at TIMESTAMPTZ DEFAULT now();



--  Hub организаций


CREATE TABLE IF NOT EXISTS nsi.hub_organization (
    hub_org_hash_key VARCHAR(64) PRIMARY KEY,
    org_id VARCHAR NOT NULL,
    load_date TIMESTAMPTZ NOT NULL DEFAULT now(),
    record_source VARCHAR NOT NULL,

    CONSTRAINT uq_hub_organization_org_id UNIQUE (org_id)
);


-- Satellite основных атрибутов

CREATE TABLE IF NOT EXISTS nsi.sat_organization_attrs (
    hub_org_hash_key VARCHAR(64) NOT NULL,
    hashdiff VARCHAR(64) NOT NULL,
    load_date TIMESTAMPTZ NOT NULL DEFAULT now(),

    nsi_id VARCHAR,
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

    source_version TEXT,
    record_source VARCHAR NOT NULL,

    CONSTRAINT fk_sat_organization_attrs_hub
        FOREIGN KEY (hub_org_hash_key)
        REFERENCES nsi.hub_organization (hub_org_hash_key),

    CONSTRAINT uq_sat_organization_attrs_hashdiff
        UNIQUE (hub_org_hash_key, hashdiff)
);



-- Satellite отслеживания изменений по атрибутам


CREATE TABLE IF NOT EXISTS nsi.sat_organization_changes (
    change_id SERIAL PRIMARY KEY,
    hub_org_hash_key VARCHAR(64) NOT NULL,
    attribute_name VARCHAR NOT NULL,
    attribute_value TEXT,
    valid_from DATE NOT NULL,
    valid_to DATE,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT fk_sat_organization_changes_hub
        FOREIGN KEY (hub_org_hash_key)
        REFERENCES nsi.hub_organization (hub_org_hash_key),

    CONSTRAINT uq_sat_organization_changes_period
        UNIQUE (hub_org_hash_key, attribute_name, valid_from)
);
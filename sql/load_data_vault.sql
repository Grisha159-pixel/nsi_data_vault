
--  Загружаем Hub организаций
-- source_version используется для выбора нужного raw-среза,
-- version_date — как дата начала действия новых значений.

WITH params AS (
    SELECT
        CAST(:source_version AS text) AS source_version,
        CAST(:version_date AS date) AS version_date,
        'nsi.rosminzdrav.ru'::text AS record_source
),
src AS (
    SELECT DISTINCT
        r.hub_org_hash_key,
        r.org_id,
        p.record_source
    FROM nsi.raw_medical_organizations r
    CROSS JOIN params p
    WHERE r.source_version = p.source_version
      AND r.org_id IS NOT NULL
)

INSERT INTO nsi.hub_organization (
    hub_org_hash_key,
    org_id,
    load_date,
    record_source
)
SELECT
    hub_org_hash_key,
    org_id,
    now(),
    record_source
FROM src
ON CONFLICT (hub_org_hash_key) DO NOTHING;



--  Загружаем Satellite основных атрибутов


WITH params AS (
    SELECT
        CAST(:source_version AS text) AS source_version,
        CAST(:version_date AS date) AS version_date,
        'nsi.rosminzdrav.ru'::text AS record_source
),
src AS (
    SELECT DISTINCT
        r.hub_org_hash_key,
        r.hashdiff,

        r.nsi_id,
        r.old_oid,

        r.full_name,
        r.short_name,
        r.inn,
        r.kpp,
        r.ogrn,

        r.region_id,
        r.region_name,
        r.organization_type,

        r.mo_dept_id,
        r.mo_dept_name,

        r.create_date,
        r.modify_date,
        r.delete_date,

        r.address_text,

        r.source_version,
        p.record_source
    FROM nsi.raw_medical_organizations r
    CROSS JOIN params p
    WHERE r.source_version = p.source_version
      AND r.org_id IS NOT NULL
)
INSERT INTO nsi.sat_organization_attrs (
    hub_org_hash_key,
    hashdiff,
    load_date,

    nsi_id,
    old_oid,

    full_name,
    short_name,
    inn,
    kpp,
    ogrn,

    region_id,
    region_name,
    organization_type,

    mo_dept_id,
    mo_dept_name,

    create_date,
    modify_date,
    delete_date,

    address_text,

    source_version,
    record_source
)
SELECT
    hub_org_hash_key,
    hashdiff,
    now(),

    nsi_id,
    old_oid,

    full_name,
    short_name,
    inn,
    kpp,
    ogrn,

    region_id,
    region_name,
    organization_type,

    mo_dept_id,
    mo_dept_name,

    create_date,
    modify_date,
    delete_date,

    address_text,

    source_version,
    record_source
FROM src
ON CONFLICT (hub_org_hash_key, hashdiff) DO NOTHING;



--  Закрываем старые значения в sat_organization_changes


WITH params AS (
    SELECT
        CAST(:source_version AS text) AS source_version,
        CAST(:version_date AS date) AS version_date
),
src AS (
    SELECT DISTINCT
        r.hub_org_hash_key,

        r.full_name,
        r.short_name,
        r.inn,
        r.kpp,
        r.ogrn,
        r.region_name,
        r.organization_type,
        r.mo_dept_name,
        r.address_text
    FROM nsi.raw_medical_organizations r
    CROSS JOIN params p
    WHERE r.source_version = p.source_version
      AND r.org_id IS NOT NULL
),
new_attrs AS (
    SELECT hub_org_hash_key, 'full_name' AS attribute_name, full_name::text AS attribute_value
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'short_name', short_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'inn', inn::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'kpp', kpp::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'ogrn', ogrn::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'region_name', region_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'organization_type', organization_type::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'mo_dept_name', mo_dept_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'address_text', address_text::text
    FROM src
),
changed AS (
    SELECT
        c.change_id,
        p.version_date
    FROM nsi.sat_organization_changes c
    JOIN new_attrs n
      ON n.hub_org_hash_key = c.hub_org_hash_key
     AND n.attribute_name = c.attribute_name
    CROSS JOIN params p
    WHERE c.valid_to IS NULL
      AND c.attribute_value IS DISTINCT FROM n.attribute_value
)
UPDATE nsi.sat_organization_changes c
SET
    valid_to = changed.version_date - 1,
    loaded_at = now()
FROM changed
WHERE c.change_id = changed.change_id;



-- Вставляем новые открытые значения в sat_organization_changes


WITH params AS (
    SELECT
        CAST(:source_version AS text) AS source_version,
        CAST(:version_date AS date) AS version_date
),
src AS (
    SELECT DISTINCT
        r.hub_org_hash_key,

        r.full_name,
        r.short_name,
        r.inn,
        r.kpp,
        r.ogrn,
        r.region_name,
        r.organization_type,
        r.mo_dept_name,
        r.address_text
    FROM nsi.raw_medical_organizations r
    CROSS JOIN params p
    WHERE r.source_version = p.source_version
      AND r.org_id IS NOT NULL
),
new_attrs AS (
    SELECT hub_org_hash_key, 'full_name' AS attribute_name, full_name::text AS attribute_value
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'short_name', short_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'inn', inn::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'kpp', kpp::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'ogrn', ogrn::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'region_name', region_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'organization_type', organization_type::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'mo_dept_name', mo_dept_name::text
    FROM src

    UNION ALL

    SELECT hub_org_hash_key, 'address_text', address_text::text
    FROM src
)
INSERT INTO nsi.sat_organization_changes (
    hub_org_hash_key,
    attribute_name,
    attribute_value,
    valid_from,
    valid_to,
    loaded_at
)
SELECT
    n.hub_org_hash_key,
    n.attribute_name,
    n.attribute_value,
    p.version_date,
    NULL,
    now()
FROM new_attrs n
CROSS JOIN params p
LEFT JOIN nsi.sat_organization_changes c
  ON c.hub_org_hash_key = n.hub_org_hash_key
 AND c.attribute_name = n.attribute_name
 AND c.valid_to IS NULL
WHERE c.change_id IS NULL
   OR c.attribute_value IS DISTINCT FROM n.attribute_value
ON CONFLICT (hub_org_hash_key, attribute_name, valid_from) DO NOTHING;
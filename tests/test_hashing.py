from src.hashing import make_hash, make_hashdiff


def test_hub_key_deterministic():
    org_id = "1.2.643.5.1.13.13.12.2.78.141413"

    hash_1 = make_hash(org_id)
    hash_2 = make_hash(org_id)

    assert hash_1 == hash_2


def test_hashdiff_changes_on_attribute_change():
    attrs_1 = {
        "full_name": "ООО Медика",
        "inn": "7701000000",
        "ved_affiliation_id": "N",
    }

    attrs_2 = {
        "full_name": "ООО Медика",
        "inn": "7701000000",
        "ved_affiliation_id": "K",
    }

    hashdiff_1 = make_hashdiff(attrs_1)
    hashdiff_2 = make_hashdiff(attrs_2)

    assert hashdiff_1 != hashdiff_2


def test_hashdiff_stable_on_same_data():
    attrs_1 = {
        "full_name": "ООО Медика",
        "inn": "7701000000",
        "ved_affiliation_id": "N",
    }

    attrs_2 = {
        "full_name": "ООО Медика",
        "inn": "7701000000",
        "ved_affiliation_id": "N",
    }

    hashdiff_1 = make_hashdiff(attrs_1)
    hashdiff_2 = make_hashdiff(attrs_2)

    assert hashdiff_1 == hashdiff_2
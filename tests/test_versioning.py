from datetime import date

from src.versioning import (
    close_old_record,
    make_open_record,
    should_create_new_attribute_version,
)


def test_first_load_creates_open_ended_record():
    record = make_open_record(
        hub_org_hash_key="hash_123",
        attribute_name="ved_affiliation_id",
        attribute_value="N",
        valid_from=date(2025, 1, 10),
    )

    assert record["valid_from"] == date(2025, 1, 10)
    assert record["valid_to"] is None


def test_second_load_closes_old_record():
    old_record = {
        "hub_org_hash_key": "hash_123",
        "attribute_name": "ved_affiliation_id",
        "attribute_value": "N",
        "valid_from": date(2025, 1, 10),
        "valid_to": None,
    }

    closed_record = close_old_record(
        old_record=old_record,
        new_valid_from=date(2025, 1, 15),
    )

    assert closed_record["valid_to"] == date(2025, 1, 14)


def test_unchanged_attribute_no_new_version():
    old_value = "N"
    new_value = "N"

    result = should_create_new_attribute_version(old_value, new_value)

    assert result is False


def test_valid_to_one_day_before_new_valid_from():
    old_record = {
        "hub_org_hash_key": "hash_123",
        "attribute_name": "ved_affiliation_id",
        "attribute_value": "N",
        "valid_from": date(2025, 1, 10),
        "valid_to": None,
    }

    new_valid_from = date(2025, 1, 15)
    closed_record = close_old_record(old_record, new_valid_from)

    assert closed_record["valid_to"] == date(2025, 1, 14)
from src.versioning import should_run_load, should_skip_version


def test_same_version_skipped():
    is_loaded = True

    assert should_skip_version(is_loaded) is True
    assert should_run_load(is_loaded) is False


def test_new_version_triggers_load():
    is_loaded = False

    assert should_skip_version(is_loaded) is False
    assert should_run_load(is_loaded) is True
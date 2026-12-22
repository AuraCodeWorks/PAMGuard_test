"""Marks each test by its folder (headless, ui, hardware).

Run one branch with:  pytest -m headless
Hardware tests are skipped unless you pass:  pytest --hardware
"""
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).parent
BRANCHES = ("headless", "ui", "hardware")


def pytest_addoption(parser):
    parser.addoption("--hardware", action="store_true", help="also run tests that need dedicated hardware")


def pytest_configure(config):
    for name in BRANCHES:
        config.addinivalue_line("markers", f"{name}: {name} test branch")


def pytest_collection_modifyitems(config, items):
    skip_hw = pytest.mark.skip(reason="needs dedicated hardware: run with --hardware")
    for item in items:
        branch = Path(item.fspath).relative_to(TESTS_DIR).parts[0]
        if branch in BRANCHES:
            item.add_marker(getattr(pytest.mark, branch))
        if branch == "hardware" and not config.getoption("--hardware"):
            item.add_marker(skip_hw)

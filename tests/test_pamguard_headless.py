"""Placeholder: run PAMGuard headless on the synthetic data.

Filled in once PAMGuard builds and starts with
  -nogui -nosplash -batch -nolog -autostart -autoexit
Note: a successful run seems to exit with code 6, not 0. Confirm before relying on it.
"""
import pytest

from pamguard_test.config import PAMGUARD_HOME


@pytest.mark.skip(reason="PAMGuard headless run not wired up yet")
def test_click_detector_finds_known_clicks():
    assert PAMGUARD_HOME.exists()

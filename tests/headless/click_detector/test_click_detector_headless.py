"""Placeholder (future): run the Click Detector headless on the synthetic clicks."""
import pytest

from pamguard_test.config import PAMGUARD_HOME


@pytest.mark.skip(reason="Click Detector is a future implementation")
def test_click_detector_finds_known_clicks():
    assert PAMGUARD_HOME.exists()

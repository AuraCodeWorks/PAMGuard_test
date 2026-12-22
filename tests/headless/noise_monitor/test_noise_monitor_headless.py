"""Placeholder: run the Noise Monitor headless on the tone signal.

Waits for PAMGuard to be built and for configs/noise_monitor_basic.psfx to be
saved from the PAMGuard GUI (see configs/README.md). The test will then:
  1. generate tones.wav with signals.generate_tones
  2. run PAMGuard with runner.build_command and check it exits with PAM_COMPLETE
  3. read the band levels PAMGuard wrote
  4. compare them with expected.noise.band_level_db, within +/-0.5 dB
"""
import pytest

from pamguard_test.config import PAMGUARD_HOME


@pytest.mark.skip(reason="needs a PAMGuard build and configs/noise_monitor_basic.psfx")
def test_noise_monitor_band_levels():
    assert PAMGUARD_HOME.exists()

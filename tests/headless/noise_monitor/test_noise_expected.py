"""Checks the expected-level maths and the tone signal, before PAMGuard is involved."""
import json

import numpy as np
import pytest

from pamguard_test.calibration import Calibration
from pamguard_test.expected.noise import band_level_db, band_power
from pamguard_test.signals import Tone, ToneSpec, generate_tones, make_tone_signal

CAL = Calibration()


def test_calibration_round_trip():
    for db in (80.0, 120.0, 160.0):
        assert CAL.raw_to_db(CAL.db_to_raw(db)) == pytest.approx(db)


def test_full_scale_level():
    # raw 1.0 with Vpp 2 V is 1 V; with -170 dB re 1 V/uPa that is 170 dB re 1 uPa
    assert CAL.raw_to_db(1.0) == pytest.approx(170.0)


def test_gain_lowers_the_level():
    assert Calibration(preamp_gain_db=20).raw_to_db(1.0) == pytest.approx(150.0)


def test_tone_band_level():
    spec = ToneSpec(tones=(Tone(1_000, 0.1),))
    # RMS of a 0.1 sine is 0.1/sqrt(2): 170 + 20*log10(0.0707) = 147.0 dB
    assert band_level_db(spec, 500, 2_000, CAL) == pytest.approx(170 + 20 * np.log10(0.1 / np.sqrt(2)))


def test_tone_outside_band_is_not_counted():
    spec = ToneSpec(tones=(Tone(1_000, 0.1),))
    assert band_level_db(spec, 2_000, 4_000, CAL) == -np.inf


def test_band_power_matches_the_signal():
    """The expected power in a band agrees with an FFT of the generated signal."""
    spec = ToneSpec(duration_s=4.0, noise_rms=0.01)
    samples = make_tone_signal(spec)
    spectrum = np.abs(np.fft.rfft(samples)) ** 2
    freqs = np.fft.rfftfreq(len(samples), 1 / spec.sample_rate)
    # Parseval: mean square = (sum of one-sided power, doubled except DC/Nyquist) / N^2
    scale = 2 / len(samples) ** 2
    for f_low, f_high in [(500, 2_000), (4_000, 12_000), (12_000, 20_000)]:
        in_band = (freqs >= f_low) & (freqs < f_high)
        measured = spectrum[in_band].sum() * scale
        expected = band_power(spec.tones, spec.noise_rms, f_low, f_high, spec.sample_rate)
        assert 10 * np.log10(measured / expected) == pytest.approx(0, abs=0.2)


def test_generate_tones_writes_truth(tmp_path):
    wav, truth = generate_tones(tmp_path)
    assert wav.stat().st_size > 0
    data = json.loads(truth.read_text())
    assert data["sample_rate"] == ToneSpec().sample_rate
    assert len(data["tones"]) == len(ToneSpec().tones)

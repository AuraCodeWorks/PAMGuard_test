"""Expected Noise Monitor band levels for a known signal.

The level in a band is the RMS of everything in that band, in dB re 1 uPa:
each tone inside the band contributes amplitude**2 / 2 of power, and white
noise contributes noise_rms**2 times the fraction of 0..Nyquist that the band
covers.

Still to confirm against real PAMGuard output: that the Noise Monitor's mean
band level is this RMS level, and how it treats a tone sitting on a band edge
(the tests keep tones well inside their bands).
"""
import math
from collections.abc import Iterable

from pamguard_test.calibration import Calibration
from pamguard_test.signals import Tone, ToneSpec


def band_power(tones: Iterable[Tone], noise_rms: float, f_low: float, f_high: float, sample_rate: float) -> float:
    """Mean-square amplitude (raw -1..1 scale) in the band f_low <= f < f_high."""
    if not 0 <= f_low < f_high <= sample_rate / 2:
        raise ValueError(f"band {f_low}-{f_high} Hz is not inside 0-{sample_rate / 2} Hz")
    power = sum(t.amplitude ** 2 / 2 for t in tones if f_low <= t.freq_hz < f_high)
    power += noise_rms ** 2 * (f_high - f_low) / (sample_rate / 2)
    return power


def band_level_db(spec: ToneSpec, f_low: float, f_high: float, cal: Calibration) -> float:
    """Expected band level in dB re 1 uPa for a ToneSpec signal."""
    power = band_power(spec.tones, spec.noise_rms, f_low, f_high, spec.sample_rate)
    if power == 0:
        return -math.inf
    return cal.raw_to_db(math.sqrt(power))

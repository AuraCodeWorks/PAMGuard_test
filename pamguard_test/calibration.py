"""PAMGuard's amplitude calibration, mirrored in Python.

Matches Acquisition/AcquisitionProcess.java in PAMGuard:

    dB re 1 uPa = 20 * log10(raw * Vpp / 2) - (hydrophone sensitivity + gains)

where raw is a sample value on PAMGuard's -1..+1 scale. The constant term is
the hydrophone sensitivity (dB re 1 V/uPa, including the hydrophone's own gain)
plus the preamp gain plus any DAQ channel gain (getAmplitudeConstantTerm).

The values used here must be the same as those saved in the test's .psfx config.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Calibration:
    volts_peak_to_peak: float = 2.0
    hydrophone_sensitivity_db: float = -170.0  # dB re 1 V/uPa
    preamp_gain_db: float = 0.0
    daq_gain_db: float = 0.0

    @property
    def constant_term_db(self) -> float:
        return self.hydrophone_sensitivity_db + self.preamp_gain_db + self.daq_gain_db

    def raw_to_db(self, raw: float) -> float:
        """Raw amplitude (-1..1 scale) to dB re 1 uPa, as rawAmplitude2dB does."""
        return 20 * math.log10(raw * self.volts_peak_to_peak / 2) - self.constant_term_db

    def db_to_raw(self, db: float) -> float:
        """dB re 1 uPa to raw amplitude, as dbMicropascalToSignal does."""
        volts = 10 ** ((db + self.constant_term_db) / 20)
        return volts / (self.volts_peak_to_peak / 2)

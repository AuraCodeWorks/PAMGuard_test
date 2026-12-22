# PAMGuard configurations for the tests

Each `.psfx` here is an ordinary PAMGuard configuration, made in the PAMGuard GUI
and saved with **File → Save Configuration**. Tests load them with `-psf`.

A `.psfx` can't be read in a git diff, so each one is listed below with the
settings that matter. When you change a config, update its entry here in the
same commit.

## noise_monitor_basic.psfx (not made yet)

Used by `tests/headless/noise_monitor/`.

| Module | Setting | Value |
|---|---|---|
| Sound Acquisition | Source | Audio file folder (set by `-wavfilefolder`) |
| | Peak-to-peak voltage | 2 V |
| Hydrophone array | Sensitivity | -170 dB re 1 V/µPa, hydrophone gain 0 dB |
| | Preamp gain | 0 dB |
| Noise Monitor | Bands | to be decided, each holding at most one test tone well inside it |
| | Measurement interval | short (e.g. 5 s) so tests run fast |
| Binary store | Folder | set by `-binaryfolder` |

These calibration values must match `Calibration()` in `pamguard_test/calibration.py`.

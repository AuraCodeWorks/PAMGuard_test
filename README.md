# PAMGuard_test

A test framework for PAMGuard: end-to-end regression tests for
[PAMGuard](https://github.com/PAMGuard/PAMGuard), written in Python with pytest.

The tests run PAMGuard the way users do: with an ordinary saved configuration
(`.psfx`) and real audio files. They need no changes to PAMGuard itself.

Expects a PAMGuard checkout beside this one (`../PAMGuard`), or set `PAMGUARD_HOME`.

## Layout

```
pamguard_test/          shared tools
  signals.py            synthetic audio with known content: tones, clicks
  calibration.py        PAMGuard's sample-to-dB conversion, mirrored in Python
  expected/noise.py     expected Noise Monitor band levels
  runner.py             start PAMGuard headless and check its exit code
configs/                PAMGuard configurations used by the tests (see its README)
tests/
  headless/             numerical accuracy, PAMGuard run without a display
    noise_monitor/      first implementation
    click_detector/     future
  ui/                   GUI automation (not started)
  hardware/             dedicated systems (skipped unless --hardware)
```

## Set up

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Make synthetic test data

```bash
python -m pamguard_test.signals tones output/    # tones.wav + tones_truth.json
python -m pamguard_test.signals clicks output/   # clicks.wav + clicks_truth.csv
```

## Run the tests

```bash
pytest                 # everything except hardware
pytest -m headless     # one branch only
pytest --hardware      # include hardware tests
```

## Status

- [x] Synthetic signals with known content (tones, clicks)
- [x] Expected Noise Monitor band levels, using PAMGuard's own calibration formula
- [ ] Build PAMGuard (Java 21) and launch it headless
- [ ] Save `configs/noise_monitor_basic.psfx` from the PAMGuard GUI
- [ ] Read PAMGuard's band levels and compare with the expected ones
- [ ] Check the test fails when a tone level changes

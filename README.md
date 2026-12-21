# PAMGuard_test

A test framework for PAMGuard: end-to-end regression tests for
[PAMGuard](https://github.com/PAMGuard/PAMGuard), run headless from Python.

Expects a PAMGuard checkout beside this one (`../PAMGuard`), or set `PAMGUARD_HOME`.

## Set up

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Make synthetic test data

```bash
python -m pamguard_test.synth output/
```

This writes `clicks.wav` (10 s, 96 kHz, 20 clicks at 20 kHz) and
`clicks_truth.csv` with the exact click times.

## Run the tests

```bash
pytest
```

## Status

- [x] Synthetic click generator with known times
- [ ] Build PAMGuard (Java 21) and launch it headless
- [ ] Minimal config: Sound Acquisition → Click Detector → binary store + database
- [ ] Compare detected clicks with the truth file
- [ ] Check the test fails when the detection threshold changes

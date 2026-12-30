# PAMGuard_test

A test framework for PAMGuard: end-to-end regression tests for
[PAMGuard](https://github.com/PAMGuard/PAMGuard), written in Python with pytest.

The tests run PAMGuard the way users do: with an ordinary saved configuration
(`.psfx`) and real audio files. They need no changes to PAMGuard itself.

Expects a PAMGuard checkout beside this one (`../PAMGuard`), or set `PAMGUARD_HOME`.

## Architecture

```mermaid
flowchart TD
    F["<b>PAMGuard Test Framework</b><br/>Python / pytest"]
    H["<b>Headless</b><br/>Numerical accuracy"]
    U["<b>UI</b><br/>GUI automation"]
    W["<b>Hardware</b><br/>Dedicated systems"]
    N["<b>Noise Monitor</b><br/>First implementation"]
    C["<b>Click Detector</b><br/>Future implementation"]
    F --- H & U & W
    H --- N & C
    classDef scope stroke:#3fa34d,stroke-width:3px
    classDef future stroke-dasharray:5 5
    class H,N scope
    class C future
```

Green: initial development scope. Dashed: future.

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
- [x] Build PAMGuard (Java 21) and launch it headless
- [ ] Save `configs/noise_monitor_basic.psfx` from the PAMGuard GUI
- [ ] Read PAMGuard's band levels and compare with the expected ones
- [ ] Check the test fails when a tone level changes

## Planned Noise Monitor tests

Add these once the middle-of-band test passes, as extra cases of the same test
(`@pytest.mark.parametrize`), each with its own expected levels.

**Band edges (frequency).** The Noise Monitor counts part of a bin at each band
edge (`NoiseProcess.makeMeasurement`), and the Hann window spreads a tone over a
few bins. With FFT 1024 at 48 kHz, put a tone near the top of the 500–2000 Hz band:

| Tone | Where | What to check |
|---|---|---|
| 1950 Hz | just inside the edge | close to the full level (a Python copy of PAMGuard's method gives about −1 dB) |
| 2000 Hz | on the edge | the two bands either side add up to the full level |
| 2050 Hz | just outside | mostly excluded from the band |

To confirm on a real run: the Python copy suggests PAMGuard's bands stop about
half a bin (~23 Hz) below the edge you set, because FFT bin *k* is centred on
*k × bin width* but the band sum treats it as starting there. If real output
shows this, raise it with the maintainers before deciding what the test expects.

**Window position (time).** The Noise Monitor sums energy, which follows the
window squared. With hop 512 (50% overlap) a short click's measured energy
depends on where it lands in the windows, by up to about 3 dB; with hop 256
(75% overlap) it does not. Steady tones are unaffected. Test with one click at
a window peak and one between two peaks:

| Hop | Expect |
|---|---|
| 256 | same level for both clicks |
| 512 | about 3 dB apart, unless PAMGuard corrects for it |

**Other inputs** (later): white noise instead of tones, very loud and very quiet
signals, and sample rates used in real deployments (e.g. 96 kHz and above).

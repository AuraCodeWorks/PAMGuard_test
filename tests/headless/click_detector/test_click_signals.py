"""Checks that the synthetic click data is what we say it is."""
import csv
import wave

import numpy as np

from pamguard_test.signals import ClickSpec, generate_clicks, make_click_signal


def test_same_seed_gives_identical_file(tmp_path):
    a, _ = generate_clicks(tmp_path / "a")
    b, _ = generate_clicks(tmp_path / "b")
    assert a.read_bytes() == b.read_bytes()


def test_wav_format(tmp_path):
    spec = ClickSpec()
    wav_path, _ = generate_clicks(tmp_path, spec)
    with wave.open(str(wav_path)) as w:
        assert w.getnchannels() == 1
        assert w.getsampwidth() == 2
        assert w.getframerate() == spec.sample_rate
        assert w.getnframes() == int(spec.duration_s * spec.sample_rate)


def test_truth_csv_matches_click_count_and_spacing(tmp_path):
    spec = ClickSpec()
    _, csv_path = generate_clicks(tmp_path, spec)
    with open(csv_path) as f:
        times = [float(r["time_s"]) for r in csv.DictReader(f)]
    assert len(times) == spec.n_clicks
    assert np.all(np.diff(times) >= spec.min_gap_s)
    assert 0 < times[0] and times[-1] < spec.duration_s


def test_clicks_are_where_the_truth_says():
    """A crude energy detector should find each click within 0.5 ms of truth."""
    spec = ClickSpec()
    samples, times = make_click_signal(spec)
    above = np.abs(samples) > 10 * spec.noise_rms
    for tc in times:
        centre = int(round(tc * spec.sample_rate))
        window = slice(centre - 48, centre + 49)  # +/- 0.5 ms at 96 kHz
        assert above[window].any(), f"no energy near click at {tc:.4f}s"
    # and nothing loud far from any click
    hits = np.flatnonzero(above) / spec.sample_rate
    nearest = np.min(np.abs(hits[:, None] - times[None, :]), axis=1)
    assert np.all(nearest < 0.002)

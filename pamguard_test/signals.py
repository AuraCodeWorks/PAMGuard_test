"""Synthetic test signals with exactly known properties.

Each generator writes a WAV file plus a "truth" file describing what is in it,
so tests can compare PAMGuard's output against known values.

Usage:
    python -m pamguard_test.signals clicks out_dir
    python -m pamguard_test.signals tones out_dir
"""
import argparse
import csv
import json
import wave
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np


# ---------------------------------------------------------------- shared

def write_wav(path: Path, samples: np.ndarray, sample_rate: int) -> None:
    """Write mono 16-bit PCM. Samples are floats in [-1, 1], PAMGuard's own scaling."""
    pcm = np.round(np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- tones (Noise Monitor)

@dataclass(frozen=True)
class Tone:
    freq_hz: float
    amplitude: float  # peak, as a fraction of full scale


@dataclass(frozen=True)
class ToneSpec:
    sample_rate: int = 48_000
    duration_s: float = 30.0
    tones: tuple[Tone, ...] = field(default_factory=lambda: (Tone(1_000, 0.1), Tone(8_000, 0.01)))
    noise_rms: float = 0.0  # white noise, fraction of full scale
    seed: int = 1


def make_tone_signal(spec: ToneSpec) -> np.ndarray:
    """Steady tones (plus optional white noise) for the whole file."""
    n = int(round(spec.duration_s * spec.sample_rate))
    t = np.arange(n) / spec.sample_rate
    signal = np.zeros(n)
    for tone in spec.tones:
        signal += tone.amplitude * np.sin(2 * np.pi * tone.freq_hz * t)
    if spec.noise_rms > 0:
        signal += np.random.default_rng(spec.seed).normal(0.0, spec.noise_rms, n)
    return signal


def generate_tones(out_dir: Path, spec: ToneSpec = ToneSpec(), name: str = "tones") -> tuple[Path, Path]:
    """Write <name>.wav and <name>_truth.json into out_dir. Returns both paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_path = out_dir / f"{name}.wav"
    json_path = out_dir / f"{name}_truth.json"
    write_wav(wav_path, make_tone_signal(spec), spec.sample_rate)
    json_path.write_text(json.dumps(asdict(spec), indent=2) + "\n")
    return wav_path, json_path


# ---------------------------------------------------------------- clicks (Click Detector, future)

@dataclass(frozen=True)
class ClickSpec:
    sample_rate: int = 96_000      # Hz
    duration_s: float = 10.0       # length of the file
    n_clicks: int = 20
    click_freq_hz: float = 20_000  # centre frequency of each click
    click_width_s: float = 0.0002  # Gaussian envelope sigma
    click_amplitude: float = 0.5   # peak, as fraction of full scale
    noise_rms: float = 0.005       # background noise, fraction of full scale
    min_gap_s: float = 0.2         # minimum spacing between clicks
    seed: int = 1


def click_times(spec: ClickSpec) -> np.ndarray:
    """Evenly spaced click times with a little seeded jitter, kept inside the file."""
    rng = np.random.default_rng(spec.seed)
    margin = 0.5
    base = np.linspace(margin, spec.duration_s - margin, spec.n_clicks)
    max_jitter = max(0.0, (base[1] - base[0] - spec.min_gap_s) / 2) if spec.n_clicks > 1 else 0.0
    jitter = rng.uniform(-max_jitter, max_jitter, spec.n_clicks)
    return np.sort(base + jitter)


def make_click_signal(spec: ClickSpec) -> tuple[np.ndarray, np.ndarray]:
    """Return (samples as float in [-1, 1], click times in seconds)."""
    rng = np.random.default_rng(spec.seed + 1)
    n = int(round(spec.duration_s * spec.sample_rate))
    signal = rng.normal(0.0, spec.noise_rms, n)

    times = click_times(spec)
    half = int(6 * spec.click_width_s * spec.sample_rate)
    t = np.arange(-half, half + 1) / spec.sample_rate
    pulse = spec.click_amplitude * np.exp(-0.5 * (t / spec.click_width_s) ** 2) * np.sin(
        2 * np.pi * spec.click_freq_hz * t
    )
    for tc in times:
        centre = int(round(tc * spec.sample_rate))
        signal[centre - half : centre + half + 1] += pulse

    return np.clip(signal, -1.0, 1.0), times


def generate_clicks(out_dir: Path, spec: ClickSpec = ClickSpec(), name: str = "clicks") -> tuple[Path, Path]:
    """Write <name>.wav and <name>_truth.csv into out_dir. Returns both paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    samples, times = make_click_signal(spec)
    wav_path = out_dir / f"{name}.wav"
    csv_path = out_dir / f"{name}_truth.csv"
    write_wav(wav_path, samples, spec.sample_rate)
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["click_index", "time_s", "sample"])
        for i, tc in enumerate(times):
            writer.writerow([i, f"{tc:.6f}", int(round(tc * spec.sample_rate))])
    return wav_path, csv_path


# ---------------------------------------------------------------- command line

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kind", choices=["tones", "clicks"])
    parser.add_argument("out_dir", type=Path)
    args = parser.parse_args()
    make = generate_tones if args.kind == "tones" else generate_clicks
    for path in make(args.out_dir):
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()

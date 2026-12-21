"""Make a synthetic WAV file with clicks at known times.

The click times are written to a CSV beside the WAV, so tests can compare
what PAMGuard detects against the truth.

Usage:
    python -m pamguard_test.synth out_dir
"""
import argparse
import csv
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np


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


def make_signal(spec: ClickSpec) -> tuple[np.ndarray, np.ndarray]:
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


def write_wav(path: Path, samples: np.ndarray, sample_rate: int) -> None:
    pcm = (samples * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())


def generate(out_dir: Path, spec: ClickSpec = ClickSpec(), name: str = "clicks") -> tuple[Path, Path]:
    """Write <name>.wav and <name>_truth.csv into out_dir. Returns both paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    samples, times = make_signal(spec)
    wav_path = out_dir / f"{name}.wav"
    csv_path = out_dir / f"{name}_truth.csv"
    write_wav(wav_path, samples, spec.sample_rate)
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["click_index", "time_s", "sample"])
        for i, tc in enumerate(times):
            writer.writerow([i, f"{tc:.6f}", int(round(tc * spec.sample_rate))])
    return wav_path, csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--seed", type=int, default=ClickSpec.seed)
    parser.add_argument("--n-clicks", type=int, default=ClickSpec.n_clicks)
    args = parser.parse_args()
    wav, csv_path = generate(args.out_dir, ClickSpec(seed=args.seed, n_clicks=args.n_clicks))
    print(f"Wrote {wav}\nWrote {csv_path}")


if __name__ == "__main__":
    main()

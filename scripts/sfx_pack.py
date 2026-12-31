#!/usr/bin/env python3
"""Generate clean, click-free 48 kHz stereo studio SFX assets for documentary/news/motivational edits."""
import argparse
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, filtfilt

SR = 48000


def write_wav(path: Path, stereo: np.ndarray, peak_db: float = -6.0) -> None:
    arr = stereo.astype(np.float64)
    arr -= np.mean(arr, axis=0, keepdims=True)
    peak = float(np.max(np.abs(arr)))
    if peak > 1e-9:
        target = 10.0 ** (peak_db / 20.0)
        arr = arr * (target / peak)
    pcm = np.clip(np.round(arr * 32767.0), -32767, 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def envelope_fade(n: int, attack_s: float = 0.01, release_s: float = 0.02) -> np.ndarray:
    env = np.ones(n, dtype=np.float64)
    a = min(int(attack_s * SR), n // 2)
    r = min(int(release_s * SR), n // 2)
    if a > 0:
        env[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r > 0:
        env[-r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return env


def pink_noise(n: int, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n)
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
    a = np.array([1.0, -2.494956002, 2.017265875, -0.522189400])
    from scipy.signal import lfilter
    return lfilter(b, a, white)


def make_whoosh(dur: float, f_low: float, f_high: float, seed: int = 7) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.sin(np.pi * (t / dur)) ** 1.7 * envelope_fade(n, 0.012, 0.018)
    left = pink_noise(n, seed)
    right = pink_noise(n, seed + 1)
    # Time-varying warm sweep blend between low and mid/high bands
    b1, a1 = butter(3, [f_low / (SR / 2), min(f_high, 18000) / (SR / 2)], btype="band")
    b2, a2 = butter(2, [min(f_low * 1.8, 4000) / (SR / 2), min(f_high * 1.4, 18000) / (SR / 2)], btype="band")
    mix_pos = np.sin(np.pi * (t / dur)) ** 2
    sig_l = filtfilt(b1, a1, left) * (1.0 - 0.65 * mix_pos) + filtfilt(b2, a2, left) * (0.85 * mix_pos)
    sig_r = filtfilt(b1, a1, right) * (1.0 - 0.65 * mix_pos) + filtfilt(b2, a2, right) * (0.85 * mix_pos)
    return np.column_stack([sig_l * env, sig_r * env])


def make_sub_impact(dur: float = 1.1) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 36.0 + 62.0 * np.exp(-t / 0.09)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t / 0.36)
    harm = 0.28 * np.sin(2.0 * phase) * np.exp(-t / 0.16)
    click = 0.22 * make_whoosh(0.08, 180, 900, seed=19)[:min(n, int(0.08 * SR)), 0]
    mono = sub + harm
    mono[:len(click)] += click
    mono *= envelope_fade(n, 0.004, 0.05)
    return np.column_stack([mono, mono])


def make_riser(dur: float = 4.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    prog = t / dur
    freq = 95.0 * (4.0 ** (prog ** 1.4))
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    tone = 0.55 * np.sin(phase) + 0.22 * np.sin(1.5 * phase)
    noise = pink_noise(n, 99)
    b_lo, a_lo = butter(2, [220 / (SR / 2), 900 / (SR / 2)], btype="band")
    b_hi, a_hi = butter(2, [700 / (SR / 2), 5200 / (SR / 2)], btype="band")
    air = filtfilt(b_lo, a_lo, noise) * (1.0 - prog) + filtfilt(b_hi, a_hi, noise) * (prog ** 1.5)
    rise_env = (prog ** 2.2) * envelope_fade(n, 0.05, 0.015)
    l = (tone + 0.45 * air) * rise_env
    r = (tone + 0.45 * np.roll(air, 60)) * rise_env
    return np.column_stack([l, r])


def make_pop_tick() -> np.ndarray:
    dur = 0.11
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 440.0 + 540.0 * np.exp(-t / 0.012)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    mono = np.sin(phase) * np.exp(-t / 0.018) * envelope_fade(n, 0.002, 0.01)
    return np.column_stack([mono, mono])


def make_paper_flick() -> np.ndarray:
    dur = 0.30
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(31)
    raw = rng.standard_normal(n)
    b, a = butter(3, [1400 / (SR / 2), 6200 / (SR / 2)], btype="band")
    filtered = filtfilt(b, a, raw)
    # Two micro transients like a quick card/paper flick
    env = (
        np.exp(-((t - 0.03) / 0.018) ** 2)
        + 0.75 * np.exp(-((t - 0.11) / 0.032) ** 2)
    ) * envelope_fade(n, 0.003, 0.025)
    l = filtered * env
    r = np.roll(filtered, 25) * env
    return np.column_stack([l, r])


def make_type_click() -> np.ndarray:
    dur = 0.06
    n = int(dur * SR)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(11)
    raw = rng.standard_normal(n)
    b, a = butter(2, [1900 / (SR / 2), 5500 / (SR / 2)], btype="band")
    clack = filtfilt(b, a, raw) * np.exp(-t / 0.007)
    body = 0.5 * np.sin(2.0 * np.pi * 320.0 * t) * np.exp(-t / 0.009)
    mono = (clack + body) * envelope_fade(n, 0.001, 0.008)
    return np.column_stack([mono, mono])


def generate_pack(out_dir: Path) -> list[Path]:
    specs = [
        ("whoosh_soft.wav", make_whoosh(0.45, 220, 1600, seed=7), -12.0),
        ("whoosh_fast.wav", make_whoosh(0.25, 360, 2600, seed=13), -10.0),
        ("sub_impact.wav", make_sub_impact(1.10), -5.0),
        ("riser_4s.wav", make_riser(4.00), -9.0),
        ("pop_tick.wav", make_pop_tick(), -10.0),
        ("paper_flick.wav", make_paper_flick(), -11.0),
        ("type_click.wav", make_type_click(), -12.0),
    ]
    paths = []
    for name, stereo, peak_db in specs:
        p = out_dir / name
        write_wav(p, stereo, peak_db=peak_db)
        paths.append(p)
        print(f"Generated {p} ({len(stereo)/SR:.2f}s, peak {peak_db:.1f} dBFS)")
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate royalty-free 48 kHz studio SFX pack.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory to write WAV SFX files")
    args = parser.parse_args()
    generate_pack(args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

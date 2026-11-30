#!/usr/bin/env python3
"""Synthesizes the original sounds of the Nightfall Horror Pack.

Every sound here is generated from scratch (sine waves, filtered noise and simple physical
models); none is a recording. Output is mono 44.1 kHz Ogg Vorbis, so the game can place each
sound in the world. The CC0 recordings listed in CREDITS.md are kept as they are. Run from the
repository root:

    python3 scripts/build_sounds.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/nightfall/sounds"
SR = 44100
RNG = np.random.default_rng(20261130)


def t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * SR)) / SR


def noise(seconds: float) -> np.ndarray:
    return RNG.standard_normal(int(seconds * SR))


def fft_filter(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Band-pass by zeroing FFT bins, with soft edges."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = np.clip((f - lo * 0.7) / (lo * 0.3 + 1e-9), 0, 1) * np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(spec * gain, len(x))


def env(n: int, attack: float, decay: float) -> np.ndarray:
    """Quick attack then exponential decay, times in seconds."""
    x = np.arange(n) / SR
    a = np.clip(x / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(x - attack, 0) / decay)


def reverb(x: np.ndarray, seconds: float, wet: float, bright: float = 3000) -> np.ndarray:
    ir = noise(seconds) * np.exp(-np.arange(int(seconds * SR)) / SR / (seconds / 5))
    ir = fft_filter(ir, 80, bright)
    ir /= np.max(np.abs(ir)) + 1e-9
    tail = np.fft.irfft(np.fft.rfft(x, len(x) + len(ir)) * np.fft.rfft(ir, len(x) + len(ir)))
    tail /= np.max(np.abs(tail)) + 1e-9
    out = np.zeros(len(tail))
    out[:len(x)] += x / (np.max(np.abs(x)) + 1e-9)
    return (1 - wet) * out + wet * tail


def place(total: float, *parts: tuple[float, np.ndarray]) -> np.ndarray:
    out = np.zeros(int(total * SR))
    for at, part in parts:
        i = int(at * SR)
        j = min(len(out), i + len(part))
        out[i:j] += part[: j - i]
    return out


def write(name: str, x: np.ndarray, peak: float = 0.89, fade: float = 0.02) -> None:
    n = int(fade * SR)
    if n:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    path = OUT / f"{name}.ogg"
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, x.astype(np.float32), SR, format="OGG", subtype="VORBIS")
    print(f"{path.relative_to(ROOT)}  {len(x) / SR:.2f}s")


# ------------------------------------------------------------------ sounds

def drone() -> np.ndarray:
    """A low, uneasy bed: detuned sub tones beating slowly, a rumble, a thin high whine."""
    s = 12.0
    x = t(s)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * x)
    tones = (np.sin(2 * np.pi * 41.2 * x) + 0.8 * np.sin(2 * np.pi * 41.9 * x)
             + 0.5 * np.sin(2 * np.pi * 61.7 * x + 0.3 * np.sin(2 * np.pi * 0.2 * x))
             + 0.25 * np.sin(2 * np.pi * 87.3 * x))
    rumble = fft_filter(noise(s), 30, 180) * 3
    whine = 0.05 * np.sin(2 * np.pi * 1244 * x + 4 * np.sin(2 * np.pi * 0.3 * x)) \
        * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * x))
    out = (tones * lfo + rumble * (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * x)) + whine)
    edge = np.minimum(1, np.minimum(x / 2.0, (s - x) / 2.0))
    return out * edge


def step(weight: float) -> np.ndarray:
    """One heavy step on old boards: a low thump, a scuff and a small creak."""
    n = int(0.5 * SR)
    x = np.arange(n) / SR
    freq = 95 - 35 * np.minimum(x / 0.08, 1)
    thump = np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(n, 0.004, 0.07)
    scuff = fft_filter(noise(0.5), 300, 2200) * env(n, 0.002, 0.03) * 0.6
    creak_f = 410 + 60 * np.sin(2 * np.pi * 7 * x)
    creak = np.sign(np.sin(2 * np.pi * np.cumsum(creak_f) / SR)) * 0.05 \
        * env(n, 0.05, 0.12) * (x > 0.06)
    return (thump * 1.2 + scuff + fft_filter(creak, 300, 1500)) * weight


def footsteps() -> np.ndarray:
    """Slow, deliberate steps somewhere behind you, then they stop."""
    parts = [(0.0, step(0.8)), (0.72, step(1.0)), (1.46, step(0.9)), (2.25, step(1.0))]
    return reverb(place(3.4, *parts), 1.1, 0.35, 2500)


def door_slam() -> np.ndarray:
    """A heavy door slammed: impact, frame rattle, the house ringing after."""
    n = int(0.6 * SR)
    x = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (70 - 25 * np.minimum(x / 0.2, 1)) * x) * env(n, 0.002, 0.12)
    crack = fft_filter(noise(0.6), 200, 5000) * env(n, 0.001, 0.04)
    rattle = sum(fft_filter(noise(0.6), 900, 4000) * env(n, 0.001, 0.015)
                 * np.roll(np.ones(n), int(d * SR)) * (x > d) for d in (0.07, 0.12, 0.2))
    hit = boom * 1.4 + crack + 0.4 * rattle
    return reverb(place(2.4, (0.0, hit)), 1.8, 0.45, 2000)


MELODY = [  # an original, slow tune in A minor: (semitones from A4, beats)
    (7, 1), (3, 1), (0, 1), (2, 1), (3, 2), (-2, 1), (0, 1), (-5, 2), (-4, 1), (-1, 3),
]


def tine(freq: float, seconds: float, detune: float) -> np.ndarray:
    x = t(seconds)
    f = freq * (1 + detune)
    tone = (np.sin(2 * np.pi * f * x) * np.exp(-x / 0.9)
            + 0.35 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x / 0.25)
            + 0.12 * np.sin(2 * np.pi * f * 5.40 * x) * np.exp(-x / 0.08))
    click = fft_filter(noise(seconds), 2000, 8000) * np.exp(-x / 0.004) * 0.2
    return (tone + click) * np.minimum(1, x / 0.002)


def musicbox() -> np.ndarray:
    """A child's music box playing an original tune, slowing and sagging as it winds down."""
    parts = []
    at = 0.0
    beat = 0.27
    for i, (semi, beats) in enumerate(MELODY):
        slow = 1 + (i / len(MELODY)) ** 2 * 0.8
        sag = -0.004 * i
        freq = 440 * 2 ** (semi / 12)
        parts.append((at, tine(freq, 1.2, sag + RNG.normal(0, 0.002)) * (1 - i * 0.025)))
        if beats >= 2:
            parts.append((at, tine(freq / 2, 1.2, sag) * 0.4))
        at += beat * beats * slow
    return reverb(place(at + 1.2, *parts), 1.0, 0.3, 6000)


def breath() -> np.ndarray:
    """Slow, wet breathing right beside you: a rasping in-breath, a long shaky out-breath."""
    def one(length: float, lo: float, hi: float, rise: bool) -> np.ndarray:
        n = int(length * SR)
        x = np.linspace(0, 1, n)
        shape = np.sin(np.pi * x) ** 1.5 * (0.6 + 0.4 * (x if rise else 1 - x))
        flutter = 1 + 0.35 * np.sin(2 * np.pi * 23 * x * length) * (x > 0.3)
        rasp = fft_filter(noise(length), lo, hi) * shape * flutter
        fry = fft_filter(np.sign(np.sin(2 * np.pi * 68 * np.arange(n) / SR)) * shape, 80, 900)
        return rasp + 0.08 * fry
    parts = [(0.0, one(0.9, 900, 3500, True)), (1.0, one(1.5, 250, 1400, False) * 1.2),
             (2.9, one(0.8, 900, 3500, True) * 0.9), (3.8, one(1.6, 250, 1300, False))]
    return reverb(place(5.6, *parts), 0.4, 0.12, 4000)


def whisper() -> np.ndarray:
    """Unintelligible whispering: breathy vowels and hissed consonants, no real words."""
    parts = []
    at = 0.05
    formants = [(700, 1200), (400, 2200), (300, 900), (550, 1800), (450, 1000)]
    for i in range(11):
        length = RNG.uniform(0.09, 0.22)
        lo, hi = formants[RNG.integers(0, len(formants))]
        n = int(length * SR)
        shape = np.sin(np.linspace(0, np.pi, n)) ** 2
        vowel = (fft_filter(noise(length), lo * 0.8, lo * 1.2)
                 + 0.7 * fft_filter(noise(length), hi * 0.85, hi * 1.15)) * shape
        parts.append((at, vowel))
        if RNG.random() < 0.45:
            hiss = fft_filter(noise(0.08), 4500, 9000) * np.sin(np.linspace(0, np.pi,
                                                                                int(0.08 * SR)))
            parts.append((at + length, hiss * 0.8))
            at += 0.08
        at += length + RNG.uniform(0.0, 0.06)
    return reverb(place(at + 0.5, *parts), 0.6, 0.25, 6000)


def knock() -> np.ndarray:
    """Three slow knocks on a heavy door, the last one harder."""
    def one(force: float) -> np.ndarray:
        n = int(0.4 * SR)
        x = np.arange(n) / SR
        body = (np.sin(2 * np.pi * 160 * x) + 0.6 * np.sin(2 * np.pi * 330 * x)
                + 0.3 * np.sin(2 * np.pi * 510 * x)) * env(n, 0.001, 0.05)
        click = fft_filter(noise(0.4), 800, 5000) * env(n, 0.0005, 0.008)
        return (body + click) * force
    parts = [(0.0, one(0.7)), (0.55, one(0.8)), (1.15, one(1.2))]
    return reverb(place(2.4, *parts), 1.3, 0.35, 2500)


def vent_bang() -> np.ndarray:
    """Something heavy moving through a metal duct: a hit, a drag, a smaller hit."""
    def hit(force: float) -> np.ndarray:
        n = int(1.2 * SR)
        x = np.arange(n) / SR
        modes = [(231, 0.5), (587, 0.35), (1133, 0.25), (1873, 0.15), (2511, 0.1)]
        ring = sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x / (0.25 * 300 / f + 0.05))
                   for f, a in modes)
        thud = np.sin(2 * np.pi * 60 * x) * env(n, 0.002, 0.08)
        return (ring + thud + fft_filter(noise(1.2), 400, 6000) * env(n, 0.001, 0.02)) * force
    drag = fft_filter(noise(0.7), 150, 900) * np.sin(np.linspace(0, np.pi, int(0.7 * SR))) * 0.3
    return reverb(place(2.8, (0.0, hit(1.0)), (0.35, drag), (1.1, hit(0.6))), 1.6, 0.4, 4000)


def giggle() -> np.ndarray:
    """A toy's voice box laughing, slowing and dropping as its battery dies."""
    parts = []
    at = 0.0
    for i in range(6):
        length = 0.13 + i * 0.03
        n = int(length * SR)
        x = np.arange(n) / SR
        f0 = (420 - i * 38) * (1 - 0.25 * x / length)
        pulses = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * 0.5 + 0.5
        voice = fft_filter(pulses, 600, 1400) + 0.6 * fft_filter(pulses, 2200, 3200)
        shape = np.sin(np.linspace(0, np.pi, n)) ** 0.7
        crushed = np.round(voice * shape * 10) / 10
        parts.append((at, crushed))
        at += length + 0.05 + i * 0.02
    return reverb(place(at + 0.6, *parts), 0.9, 0.35, 5000)


def sting() -> np.ndarray:
    """The jumpscare hit: a dissonant brass-like cluster, a noise blast and a sub drop."""
    s = 1.8
    n = int(s * SR)
    x = np.arange(n) / SR
    cluster = sum(np.sign(np.sin(2 * np.pi * f * x)) * 0.35 + np.sin(2 * np.pi * f * 2 * x) * 0.2
                  for f in (65.4, 69.3, 98.0, 103.8, 138.6, 146.8))
    shriek = sum(np.sin(2 * np.pi * f * x + 3 * np.sin(2 * np.pi * 9 * x))
                 for f in (1046.5, 1108.7, 1174.7)) * 0.3
    sub = np.sin(2 * np.pi * (55 - 25 * np.minimum(x / 0.6, 1)) * x) * 1.4
    blast = fft_filter(noise(s), 200, 9000) * 0.8
    out = (cluster * env(n, 0.004, 0.55) + shriek * env(n, 0.01, 0.35)
           + sub * env(n, 0.002, 0.5) + blast * env(n, 0.001, 0.12))
    return np.tanh(out * 1.6)


def chase() -> np.ndarray:
    """It has seen you: a rising shriek over pounding low hits."""
    s = 2.4
    x = t(s)
    rise = 300 * 2 ** (x * 1.4)
    shriek = (np.sign(np.sin(2 * np.pi * np.cumsum(rise) / SR)) * 0.25
              + np.sin(2 * np.pi * np.cumsum(rise * 1.5) / SR) * 0.2) \
        * (1 + 0.5 * np.sin(2 * np.pi * 14 * x)) * np.minimum(1, x / 0.3) * np.exp(-x / 1.6)
    hits = place(s, *[(at, np.sin(2 * np.pi * 50 * t(0.3)) * env(int(0.3 * SR), 0.002, 0.08) * 1.6)
                      for at in (0.0, 0.42, 0.84, 1.2, 1.5, 1.75, 1.95)])
    return np.tanh(reverb(shriek + hits, 0.8, 0.3, 6000)[: int(s * SR)] * 1.4)


def main() -> None:
    write("ambient/drone", drone(), peak=0.7, fade=0.5)
    write("ambient/footsteps", footsteps())
    write("ambient/door_slam", door_slam())
    write("factory/musicbox", musicbox(), peak=0.8)
    write("ambient/breath", breath(), peak=0.85)
    write("ambient/whisper", whisper(), peak=0.8)
    write("ambient/knock", knock())
    write("factory/vent_bang", vent_bang())
    write("factory/giggle", giggle(), peak=0.75)
    write("scare/sting", sting(), peak=0.8, fade=0.005)
    write("scare/chase", chase(), peak=0.82)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Synthesize the bundled "Flamenco" sound theme into data/sounds/flamenco.

The theme is low, muted plucks and soft taps, so the shell has event sounds even
when no other sound theme is installed. Re-run after tweaking a sound:

    python3 tools/gen-sounds.py
"""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 22050
OUT = Path(__file__).resolve().parent.parent / "data/sounds/flamenco"


def note(freq, dur, start=0.0, vol=0.5, decay=6.0):
    """Rounded attack with overtones that fade faster than the fundamental."""
    def sample(t):
        attack = min(1.0, t / min(0.016, dur / 8))
        envelope = vol * math.sin(attack * math.pi / 2) ** 2 * math.exp(-decay * t)
        # A small pitch drop and short, off-harmonic resonance give the
        # attack some wood-like texture without a sustained electronic ring.
        phase = math.tau * freq * (t + 0.002 * (1 - math.exp(-40 * t)))
        body = math.sin(phase)
        knock = 0.18 * math.exp(-22 * t) * math.sin(2.13 * phase)
        return envelope * (body + knock)
    return start, dur, sample


def noise(dur, start=0.0, vol=0.4, decay=40.0):
    """Damped shutter noise with two low-pass stages."""
    rnd = random.Random(7)
    low = soft = 0.0

    def sample(t):
        nonlocal low, soft
        low += 0.09 * (rnd.uniform(-1, 1) - low)
        soft += 0.09 * (low - soft)
        return vol * min(1.0, t / 0.003) * math.exp(-decay * t) * soft
    return start, dur, sample


def render(name, parts, tail=0.05):
    length = max(s + d for s, d, _ in parts) + tail
    buf = [0.0] * int(length * RATE)
    for start, dur, fn in parts:
        s = int(start * RATE)
        for i in range(int(dur * RATE)):
            t = i / RATE
            # short fade-out so nothing clicks at the end
            fade = min(1.0, (dur - t) / 0.02)
            buf[s + i] += fn(t) * fade
    peak = max(1e-9, max(abs(x) for x in buf))
    gain = min(1.0, 0.7 / peak)
    path = OUT / "stereo" / f"{name}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * gain)) * 32767)) for x in buf))


# Keep the body of every cue between 110 and 196 Hz.
A2, C3, D3, E3, G3 = 110.0, 130.81, 146.83, 164.81, 196.0
SHUTTER = [noise(0.06, decay=50), note(D3, 0.075, vol=0.22, decay=42),
           noise(0.08, 0.07), note(A2, 0.11, 0.07, vol=0.2, decay=32)]

SOUNDS = {
    # Use rhythm for urgency, keeping ordinary notifications to one soft hit.
    "message-new-instant": [note(D3, 0.38, vol=0.42, decay=11)],
    "message": [note(C3, 0.36, vol=0.4, decay=12)],
    "dialog-information": [note(E3, 0.42, decay=10)],
    "dialog-warning": [note(E3, 0.16, decay=18), note(C3, 0.4, 0.15, decay=10)],
    "dialog-error": [note(C3, 0.2, decay=14), note(A2, 0.55, 0.16, decay=8)],
    "complete": [note(E3, 0.32, decay=12), note(A2, 0.48, 0.08, decay=8)],
    "bell": [note(C3, 0.65, decay=7)],
    # feedback ticks
    "audio-volume-change": [note(C3, 0.085, vol=0.33, decay=36)],
    "brightness-change": [note(E3, 0.08, vol=0.3, decay=40)],
    "button-pressed": [note(A2, 0.055, vol=0.28, decay=54)],
    # screenshots
    "screen-capture": SHUTTER,
    "camera-shutter": SHUTTER,
    # hardware
    "device-added": [note(D3, 0.25, 0.0, decay=12), note(E3, 0.35, 0.08, decay=10)],
    "device-removed": [note(E3, 0.25, 0.0, decay=12), note(D3, 0.35, 0.08, decay=10)],
    "power-plug": [note(C3, 0.25, 0.0, decay=12), note(G3, 0.35, 0.08, decay=10)],
    "power-unplug": [note(G3, 0.25, 0.0, decay=12), note(C3, 0.35, 0.08, decay=10)],
    "battery-low": [note(G3, 0.25, 0.0, decay=10), note(G3, 0.35, 0.18, decay=9)],
    # session
    "service-login": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((A2, C3, E3))],
    "service-logout": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((E3, C3, A2))],
    "desktop-login": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((A2, C3, E3))],
    "desktop-logout": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((E3, C3, A2))],
}

INDEX = """[Sound Theme]
Name=Flamenco
Comment=Low wooden knocks and muted taps for Flamenco Shell
Inherits=freedesktop
Directories=stereo

[stereo]
OutputProfile=stereo
"""

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.theme").write_text(INDEX)
    for name, parts in SOUNDS.items():
        render(name, parts)
    print(f"wrote {len(SOUNDS)} sounds to {OUT}")

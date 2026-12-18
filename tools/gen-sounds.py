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


def note(freq, dur, start=0.0, vol=0.5, decay=6.0, partials=((1, 1.0), (2, 0.12), (3, 0.035))):
    """Rounded attack with overtones that fade faster than the fundamental."""
    def sample(t):
        attack = min(1.0, t / min(0.012, dur / 10))
        envelope = vol * math.sin(attack * math.pi / 2) ** 2 * math.exp(-decay * t)
        return envelope * sum(a * math.exp(-(m - 1) * 5 * t) * math.sin(2 * math.pi * freq * m * t)
                              for m, a in partials)
    return start, dur, sample


def noise(dur, start=0.0, vol=0.4, decay=40.0):
    """Damped shutter noise with two low-pass stages."""
    rnd = random.Random(7)
    low = soft = 0.0

    def sample(t):
        nonlocal low, soft
        low += 0.24 * (rnd.uniform(-1, 1) - low)
        soft += 0.24 * (low - soft)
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


# A minor, voiced for small laptop speakers as well as headphones.
A3, C4, D4, E4, G4 = 220.0, 261.63, 293.66, 329.63, 392.0
A4, C5 = 440.0, 523.25
BELL = ((1, 1.0), (2, 0.15), (3.01, 0.065), (4.02, 0.02))

SOUNDS = {
    # notifications
    "message-new-instant": [note(G4, 0.35, 0.0, decay=9), note(C5, 0.45, 0.09, decay=8)],
    "message": [note(E4, 0.35, 0.0, decay=9), note(A4, 0.45, 0.09, decay=8)],
    "dialog-information": [note(E4, 0.5, decay=7)],
    "dialog-warning": [note(C5, 0.3, 0.0, decay=10), note(G4, 0.5, 0.12, decay=7)],
    "dialog-error": [note(C4, 0.3, 0.0, decay=9), note(A3, 0.6, 0.13, decay=6)],
    "complete": [note(E4, 0.3, 0.0, decay=10), note(G4, 0.3, 0.08, decay=10), note(A4, 0.5, 0.16, decay=7)],
    "bell": [note(E4, 0.9, decay=4.5, partials=BELL)],
    # feedback ticks
    "audio-volume-change": [note(C4, 0.085, vol=0.33, decay=36)],
    "brightness-change": [note(E4, 0.08, vol=0.3, decay=40)],
    "button-pressed": [note(A3, 0.055, vol=0.28, decay=54)],
    # screenshots
    "screen-capture": [noise(0.05, 0.0, decay=60), noise(0.07, 0.07, decay=45)],
    "camera-shutter": [noise(0.05, 0.0, decay=60), noise(0.07, 0.07, decay=45)],
    # hardware
    "device-added": [note(D4, 0.25, 0.0, decay=12), note(E4, 0.35, 0.08, decay=10)],
    "device-removed": [note(E4, 0.25, 0.0, decay=12), note(D4, 0.35, 0.08, decay=10)],
    "power-plug": [note(C4, 0.25, 0.0, decay=12), note(G4, 0.35, 0.08, decay=10)],
    "power-unplug": [note(G4, 0.25, 0.0, decay=12), note(C4, 0.35, 0.08, decay=10)],
    "battery-low": [note(G4, 0.25, 0.0, decay=10), note(G4, 0.35, 0.18, decay=9)],
    # session
    "service-login": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((A3, E4, G4, C5))],
    "service-logout": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((C5, G4, E4, A3))],
    "desktop-login": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((A3, E4, G4, C5))],
    "desktop-logout": [note(f, 0.7, i * 0.07, vol=0.35, decay=4) for i, f in enumerate((C5, G4, E4, A3))],
}

INDEX = """[Sound Theme]
Name=Flamenco
Comment=Warm low chimes and muted taps for Flamenco Shell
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

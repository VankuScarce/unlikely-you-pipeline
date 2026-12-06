#!/usr/bin/env python3
"""Make a Gemini TTS take (24 kHz) sound like a studio narration (48 kHz).

The owner picked this on 3 Dec 2026 (sample 3 "chain + air fill"; see docs/14).
Two steps, both free and instant (needs only ffmpeg and numpy):
 1. Vocal chain (ffmpeg): high-pass 70 Hz, +1.5 dB warmth at 120 Hz, +5 dB air shelf
    from 9.5 kHz, gentle 2.5:1 compression (evens out Gemini's loudness swings),
    light de-essing. Resampled to 48 kHz with soxr.
 2. Air fill: Gemini has no sound above 12 kHz. A copy of the 6-12 kHz band is shifted
    up to 12-20 kHz, rolled off, and mixed in at -18 dB (about Eric's level up there).

Usage: python studio_voice.py IN.wav OUT.wav [air_db=-18]
Run it on each raw Gemini take BEFORE splitting / normvo.py / cap_pauses.py.
"""
import subprocess, sys
import numpy as np
from numpy.fft import rfft, irfft

SR = 48000
CHAIN = ("aresample=48000:resampler=soxr,highpass=f=70:p=2,lowshelf=f=120:g=1.5,"
         "highshelf=f=9500:g=5,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=150:"
         "makeup=3dB:knee=4,deesser=i=0.25:m=0.5:f=0.55")


def run_chain(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-af", CHAIN,
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).astype(np.float64)


def band(x, lo, hi):
    X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo) / 300 + 0.5, 0, 1) * np.clip((hi - f) / 300 + 0.5, 0, 1)
    return irfft(X * m, len(x))


def air_fill(x, air_db):
    t = np.arange(len(x)) / SR
    up = band(band(x, 6000, 11800) * np.cos(2 * np.pi * 6000 * t) * 2, 12000, 20000)
    X = rfft(up); f = np.fft.rfftfreq(len(up), 1 / SR)
    X *= np.where(f > 12000, (12000 / np.maximum(f, 1)) ** 1.5, 0)
    return x + 10 ** (air_db / 20) * irfft(X, len(up))


def main():
    inp, out = sys.argv[1], sys.argv[2]
    air_db = float(sys.argv[3]) if len(sys.argv) > 3 else -18.0
    y = air_fill(run_chain(inp), air_db)
    pk = np.abs(y).max()
    if pk > 0.97:
        y = y / pk * 0.97
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", out], input=y.astype(np.float32).tobytes(), check=True)
    print("ok", out)


if __name__ == "__main__":
    main()

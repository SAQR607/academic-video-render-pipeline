#!/usr/bin/env python3
"""Original synthesized score + EV-driven SFX for the silent Phase-1 cut.
No samples, no downloads. Reads events.json exported by the page.
Runs with the library venv python (numpy + soundfile)."""
import json, math, os, pathlib, sys
import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
SR = 48000
DUR = float(os.environ.get('FILM_DUR','150'))
PLAN = json.loads(pathlib.Path(os.environ.get('SYNC_PLAN','sync_plan.json')).read_text(encoding='utf-8')) if os.environ.get('SYNC_PLAN') and pathlib.Path(os.environ.get('SYNC_PLAN')).exists() else None
def unwarp(tn):
    if not PLAN: return tn
    for sc in PLAN['scenes']:
        if sc['new_start'] <= tn < sc['new_start']+sc['new_dur']:
            return sc['orig_start'] + (tn-sc['new_start'])*(sc['orig_dur']/sc['new_dur'])
    return tn*(150.0/DUR) if DUR else tn
N = int(SR * DUR)
rng = np.random.default_rng(20261225)

L = np.zeros(N); R = np.zeros(N)
def add(buf, at, sig, gain=1.0, pan=0.0):
    i0 = int(at * SR); n = len(sig)
    if i0 >= N: return
    n = min(n, N - i0)
    gl = gain * math.cos((pan + 1) * math.pi / 4)
    gr = gain * math.sin((pan + 1) * math.pi / 4)
    buf[0, i0:i0+n] += sig[:n] * gl
    buf[1, i0:i0+n] += sig[:n] * gr
BUF = np.zeros((2, N))

def tone(freq, dur, gain=0.2, decay=3.0, harm=(1.0, 0.35, 0.12)):
    t = np.arange(int(dur*SR)) / SR
    env = np.exp(-decay * t) * (1 - np.exp(-t * 60))
    s = np.zeros_like(t)
    for k, a in enumerate(harm, 1):
        s += a * np.sin(2*np.pi*freq*k*t)
    return gain * env * s

def pluck(freq, dur=0.9, gain=0.16):
    return tone(freq, dur, gain=gain, decay=4.5, harm=(1.0, 0.5, 0.22, 0.08))

def pad_chord(freqs, at, dur, gain=0.05):
    t = np.arange(int(dur*SR)) / SR
    env = np.minimum(1, t/1.2) * np.minimum(1, np.maximum(0,(dur-t))/1.2)
    s = np.zeros_like(t)
    for f in freqs:
        for k, a in ((1,1.0),(2,0.4),(3,0.15)):
            s += a * np.sin(2*np.pi*f*k*t + 0.3*k)
    add(BUF, at, gain*env*s, gain=1.0, pan=0.0)

def noise_burst(dur, gain=0.2, sweep=(400, 4000), decay=6.0):
    n = int(dur*SR); t = np.arange(n)/SR
    white = rng.standard_normal(n)
    # one-pole lowpass tracking a rising sweep
    out = np.zeros(n); y = 0.0
    for i in range(n):
        f = sweep[0] + (sweep[1]-sweep[0]) * (i/n)
        a = min(1.0, 2*np.pi*f/SR)
        y += a * (white[i]-y); out[i] = y
    env = np.exp(-decay*t) * np.sin(np.pi*np.minimum(1, t/dur))**0.7
    return gain*env*out

# ---- music grid: 72 BPM, bar = 3.333s; progression Dm Bb F C (per 4 bars)
BPM = 72; BAR = 60/BPM*4
CHORDS = [  # (root_midi, [third, fifth] offsets)
    (50, [53, 57]),   # Dm
    (46, [50, 53]),   # Bb
    (53, [57, 60]),   # F
    (48, [52, 55]),   # C
]
def mf(m): return 440.0 * 2**((m-69)/12)

def intensity(t):
    pts = [(0,0.45),(8,0.7),(22,1.0),(43,0.95),(57,0.85),(74,0.8),(90,0.7),(113,0.9),(130,0.55),(137,0.6),(146,0.35),(150,0.25)]
    for (t0,g0),(t1,g1) in zip(pts, pts[1:]):
        if t0 <= t < t1:
            f = (t-t0)/(t1-t0); f = f*f*(3-2*f)
            return g0+(g1-g0)*f
    return pts[-1][1]

# near-silence dips (treatment)
def duck(t):
    d = 1.0
    for c in (110.0, 146.0):
        if abs(t-c) < 0.9: d = min(d, 0.12 + 0.88*abs(t-c)/0.9)
    return d

t = 0.0; bar_i = 0
while t < DUR - BAR:
    root, tones = CHORDS[(bar_i//1) % 4] if False else CHORDS[bar_i % 4]
    chord_freqs = [mf(root), mf(tones[0]), mf(tones[1]), mf(root+12)]
    to_ = unwarp(t); g = intensity(to_) * duck(to_)
    pad_chord([f/2 for f in chord_freqs[1:]], t, BAR+0.4, gain=0.045*g)
    # bass pulse beats 1 & 3
    for bt in (0, 2):
        add(BUF, t+bt*60/BPM, tone(mf(root-12), 0.9, gain=0.20*g, decay=3.0, harm=(1.0,0.25)), gain=1.0)
    # plucked arpeggio, eighth notes, pattern over chord tones + octave
    notes = [mf(tones[0]+12), mf(tones[1]+12), mf(root+24), mf(tones[1]+12)]
    for e in range(8):
        et = t + e*(60/BPM/2)
        eo = unwarp(et); eg = intensity(eo) * duck(eo)
        if eg < 0.05: continue
        f = notes[[0,1,2,1,0,2,1,2][e]]
        add(BUF, et, pluck(f, gain=0.10*eg), gain=1.0, pan=((e%4)-1.5)*0.18)
    t += BAR; bar_i += 1

# ---- SFX from events.json
EVP = pathlib.Path(os.environ.get('EVENTS_JSON', str(HERE / 'events.json')))
events = json.loads(EVP.read_text(encoding="utf-8")).get("ev", []) if EVP.exists() else []
for ev in events:
    et = float(ev.get("t", 0)); ty = ev.get("type", "tick"); g = float(ev.get("gain", 0.5)); pan = float(ev.get("pan", 0))
    if ty == "whoosh":
        add(BUF, et, noise_burst(0.55, gain=0.16*g+0.05, sweep=(500,5000)), gain=1.0, pan=pan)
    elif ty == "ding":
        add(BUF, et, tone(1318.5, 1.1, gain=0.16*g, decay=4.0, harm=(1.0,0.4,0.15)), gain=1.0, pan=pan)
        add(BUF, et, tone(2637.0, 0.5, gain=0.06*g, decay=6.0), gain=1.0, pan=pan)
    elif ty == "tick":
        add(BUF, et, tone(2093.0, 0.16, gain=0.13*g, decay=18.0, harm=(1.0,0.3)), gain=1.0, pan=pan)
    elif ty == "lock":
        add(BUF, et, tone(196.0, 0.5, gain=0.30*g, decay=7.0, harm=(1.0,0.3,0.1)), gain=1.0, pan=pan)
        add(BUF, et, tone(1568.0, 0.7, gain=0.14*g, decay=5.0), gain=1.0, pan=pan)
    elif ty == "shimmer":
        for k, f in enumerate([2093, 2637, 3136]):
            add(BUF, et+k*0.09, pluck(f, dur=0.7, gain=0.10*g), gain=1.0, pan=pan)

# gentle limiter + fade tails
peak = np.max(np.abs(BUF))
if peak > 0.89: BUF *= 0.89/peak
fade = int(2.0*SR)
BUOKUP = BUF.copy()
BUOKUP[:, -fade:] *= np.linspace(1, 0, fade)[None, :]
out = HERE / "out" / "mix.wav"
out.parent.mkdir(exist_ok=True)
sf.write(str(out), BUOKUP.T, SR, subtype="PCM_16")
print("wrote", out, "peak", round(float(peak),3), "events", len(events))

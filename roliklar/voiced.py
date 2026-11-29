"""Build the voiced version of a video: timing (time-warp for the HTML scenes) + music + voice mix.

usage: python3 voiced.py <video_dir>
<video_dir>/ovoz/config.json:
{
  "segments": [ {"design":[0,3], "clip":"l1.wav", "min":4.5}, ... ],   # design = scene time range in the HTML
  "music": {"sections":[{"from":0,"style":"hopeful"}, ...], "bell_at_segment": 8}
}
Produces <video_dir>/ovoz/timing.js (window.WARP) and <video_dir>/ovoz/mix.wav
"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 44100
LEAD, TAIL = 0.6, 0.9

def load_clip(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float64) / 32768

def m(n): return 440 * 2 ** ((n - 69) / 12)

def piano(f, d, amp):
    t = np.arange(int(d * SR)) / SR
    w = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in [(1, 1), (2, .35), (3, .12), (4, .05)])
    return amp * w * np.minimum(t / 0.008, 1) * np.exp(-t * 2.2)

def strings(f, d, amp, att=1.0):
    t = np.arange(int(d * SR)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))) / SR
    w = sum(np.sin(k * ph) / k for k in range(1, 7))
    return amp * w * np.minimum(t / att, 1) * np.minimum((d - t) / att, 1)

def pluck(f, d, amp):  # soft guitar-like
    t = np.arange(int(d * SR)) / SR
    w = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 2 * k)) for k, a in [(1, 1), (2, .5), (3, .3), (4, .15)])
    return amp * w * np.minimum(t / 0.003, 1)

def bell(f, amp):
    t = np.arange(int(3 * SR)) / SR
    return amp * sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk)
                     for r, a, dk in [(1, 1, 1.6), (2.76, .4, 2.5), (5.4, .2, 4), (8.9, .08, 6)])

def pulse(d, amp, bpm):  # soft heartbeat-like low pulse for tension
    out = np.zeros(int(d * SR)); beat = 60 / bpm
    t = np.arange(int(0.35 * SR)) / SR
    thump = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 14)
    k = 0.0
    while k < d - 0.4:
        for off, a in [(0, 1), (0.22, 0.6)]:
            i = int((k + off) * SR); j = min(len(out), i + len(thump)); out[i:j] += amp * a * thump[:j - i]
        k += beat * 2
    return out

STYLES = {
    # name: (bpm, progression [(bass, chord)], instrument mix)
    "hopeful": (74, [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [57, 60, 64, 69]), (41, [57, 60, 65, 69])], "piano"),
    "uplift":  (80, [(41, [57, 60, 65, 69]), (43, [59, 62, 67, 71]), (48, [60, 64, 67, 72]), (45, [57, 60, 64, 69])], "piano+strings"),
    "tense":   (62, [(45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62]), (40, [56, 59, 64])], "strings+pulse"),
    "reflect": (66, [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])], "pluck"),
    "warm":    (70, [(48, [60, 64, 67, 72]), (47, [59, 62, 67, 71]), (45, [57, 60, 64, 69]), (41, [57, 60, 65, 69])], "piano+strings"),
}

def render_section(style, dur):
    bpm, prog, inst = STYLES[style]
    bar = 60 / bpm * 4; beat = bar / 4
    out = np.zeros(int(dur * SR) + SR * 4)
    def add(sig, t0):
        i = int(t0 * SR); j = min(len(out), i + len(sig)); out[i:j] += sig[:j - i]
    t, i = 0.0, 0
    while t < dur:
        b, ch = prog[i % len(prog)]
        if "strings" in inst:
            add(strings(m(b), bar + .6, .16), t)
            for n in ch[:3]: add(strings(m(n), bar + .6, .035), t)
        if "piano" in inst:
            add(piano(m(b), 4, .2), t)
            pat = [0, 1, 2, 3, 2, 1, 2, 1] if len(ch) == 4 else [0, 1, 2, 1, 2, 1, 2, 1]
            for k in range(8): add(piano(m(ch[pat[k]]), 1.6, .065), t + k * beat / 2)
        if "pluck" in inst:
            add(pluck(m(b), 3, .25), t)
            for k, idx in enumerate([0, 1, 2, 3, 2, 1] if len(ch) == 4 else [0, 1, 2, 1, 2, 1]):
                add(pluck(m(ch[idx]), 2, .09), t + k * bar / 6)
        if "pulse" in inst and t + bar <= dur + bar:
            add(pulse(bar, .35, bpm), t)
        t += bar; i += 1
    return out[:int(dur * SR)]

def reverb(x, seed=1):
    rng = np.random.default_rng(seed); L = int(2.2 * SR)
    ir = rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 3.0); ir[0] = 1
    nf = 1 << int(np.ceil(np.log2(len(x) + L)))
    wet = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return 0.65 * x / (np.abs(x).max() + 1e-9) + 0.35 * wet / (np.abs(wet).max() + 1e-9)

def main(vdir):
    od = os.path.join(vdir, "ovoz"); cfg = json.load(open(os.path.join(od, "config.json")))
    segs = cfg["segments"]; D, A = [], []; t = 0.0; clips = []
    for s in segs:
        a, b = s["design"]
        clip = load_clip(os.path.join(od, s["clip"])) if s.get("clip") else np.zeros(0)
        L = max(b - a, s.get("min", 0), (LEAD + len(clip) / SR + TAIL) if len(clip) else 0)
        D.append(a); A.append(t); clips.append((t + s.get("lead", LEAD), clip)); t += L
    D.append(segs[-1]["design"][1]); A.append(t); total = t
    open(os.path.join(od, "timing.js"), "w").write(f"window.WARP={{D:{json.dumps(D)},A:{json.dumps([round(x,3) for x in A])}}};\n")
    # voice track
    N = int(total * SR); voice = np.zeros(N)
    for t0, c in clips:
        i = int(t0 * SR); j = min(N, i + len(c)); voice[i:j] += c[:j - i]
    voice = voice / (np.abs(voice).max() + 1e-9) * 0.92
    # music by sections (times in ACTUAL seconds, given as segment index)
    music = np.zeros(N); secs = cfg["music"]["sections"]
    for k, sec in enumerate(secs):
        st = A[sec["seg"]]; en = A[secs[k + 1]["seg"]] if k + 1 < len(secs) else total
        part = render_section(sec["style"], en - st + 1.5)
        fade = np.ones(len(part)); fl = int(1.5 * SR)
        fade[:fl] = np.linspace(0, 1, fl); fade[-fl:] = np.linspace(1, 0, fl)
        i = int(max(0, st - 0.75) * SR); j = min(N, i + len(part)); music[i:j] += (part * fade)[:j - i]
    if "bell_seg" in cfg["music"]:
        b = bell(m(84), .5) + np.pad(bell(m(91), .28), (int(.02 * SR), 0))[:int(3 * SR)]
        i = int((A[cfg["music"]["bell_seg"]] + 0.15) * SR); j = min(N, i + len(b)); music[i:j] += b[:j - i]
    music = reverb(music)
    tt = np.arange(N) / SR
    music *= np.minimum(tt / 1.5, 1) * np.clip((total - tt) / 2.5, 0, 1)
    music = music / (np.abs(music).max() + 1e-9)
    # ducking: music 0.30 when voice speaks, 0.55 otherwise
    env = np.abs(voice); win = int(0.3 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same"); active = (env > 0.01).astype(float)
    sm = int(0.4 * SR); active = np.convolve(active, np.ones(sm) / sm, mode="same")
    gain = 0.55 - 0.33 * active
    mix = voice + music * gain
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
    st = np.stack([mix, mix], 1)
    with wave.open(os.path.join(od, "mix.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
    print(f"total {total:.2f}s; segments actual starts: {[round(x,2) for x in A]}")

if __name__ == "__main__":
    main(sys.argv[1])

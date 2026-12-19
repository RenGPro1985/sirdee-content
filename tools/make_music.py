"""Generate original, royalty-free lo-fi background beds for Sir Dee reels (numpy only).
Usage: python3 make_music.py OUT.wav SEED [SECONDS]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter, butter

SR = 44100
PROGS = [  # chord progressions as MIDI notes (soft, warm jazz-ish voicings)
    [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]],   # Fmaj7 Em7 Dm7 Cmaj7
    [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]],   # Am7 Fmaj7 Cmaj7 G7
    [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [57, 60, 64, 67]],   # Dm7 G7 Cmaj7 Am7
    [[52, 55, 59, 62], [57, 60, 64, 67], [50, 53, 57, 60], [55, 59, 62, 65]],   # Em7 Am7 Dm7 G7
]

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def keys(f, n, vel=0.18):
    t = np.arange(n) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 80))
    tone = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*3) + 0.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*5)
    trem = 1 + 0.08*np.sin(2*np.pi*4.5*t)
    return vel * env * tone * trem

def kick(n):
    t = np.arange(n) / SR
    f = 50 + 70*np.exp(-t*30)
    return 0.55*np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*9)

def hat(n, rng):
    t = np.arange(n) / SR
    b, a = butter(2, 7000/(SR/2), 'high')
    return 0.06*lfilter(b, a, rng.standard_normal(n)) * np.exp(-t*60)

def snare(n, rng):
    t = np.arange(n) / SR
    b, a = butter(2, [1500/(SR/2), 6000/(SR/2)], 'band')
    return 0.16*lfilter(b, a, rng.standard_normal(n)) * np.exp(-t*22) + 0.1*np.sin(2*np.pi*190*t)*np.exp(-t*30)

def make(seed, secs):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    shift = [0, -2, 2, -1, 1][seed % 5]
    bpm = [72, 76, 80, 84][(seed // 4) % 4]
    beat = 60 / bpm
    N = int(secs * SR) + SR
    L = np.zeros(N); R = np.zeros(N)
    def add(buf, sig, start):
        s = int(start*SR)
        if s >= N: return
        e = min(N, s+len(sig)); buf[s:e] += sig[:e-s]
    bar = 4*beat; t0 = 0.0; i = 0
    while t0 < secs:
        ch = [m + shift for m in prog[i % 4]]
        for j, m in enumerate(ch):  # slightly strummed chord, panned
            sig = keys(hz(m), int(bar*SR*1.3), 0.11)
            pan = 0.35 + 0.1*j
            add(L, sig*(1-pan), t0 + j*0.025); add(R, sig*pan, t0 + j*0.025)
        bass = keys(hz(ch[0]-12), int(bar*SR), 0.22)
        add(L, bass, t0); add(R, bass, t0)
        for k in range(4):  # simple melody note on a random chord tone, octave up
            if rng.random() < 0.6:
                m = ch[rng.integers(0, 4)] + 12
                mel = keys(hz(m), int(beat*SR*1.5), 0.07)
                add(L, mel*0.4, t0 + k*beat + 0.5*beat*rng.integers(0, 2)); add(R, mel*0.6, t0 + k*beat)
        for k in range(8):  # drums with lazy swing
            tt = t0 + k*beat/2 + (0.04 if k % 2 else 0)
            h = hat(int(0.1*SR), rng); add(L, h*0.8, tt); add(R, h, tt)
        for k in (0, 2.5):
            kk = kick(int(0.4*SR)); add(L, kk, t0 + k*beat); add(R, kk, t0 + k*beat)
        for k in (1, 3):
            sn = snare(int(0.3*SR), rng); add(L, sn, t0 + k*beat); add(R, sn, t0 + k*beat)
        t0 += bar; i += 1
    # warm low-pass "lo-fi" tone + vinyl crackle
    b, a = butter(2, 4500/(SR/2), 'low')
    L = lfilter(b, a, L); R = lfilter(b, a, R)
    crack = (rng.random(N) < 0.0006) * rng.standard_normal(N) * 0.08 + rng.standard_normal(N)*0.004
    L += crack; R += crack
    out = np.stack([L, R], 1)[:int(secs*SR)]
    n = len(out); fi, fo = int(0.6*SR), int(1.2*SR)
    env = np.ones(n); env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    out *= env[:, None]
    out /= np.max(np.abs(out)) + 1e-9
    return (out * 0.7 * 32767).astype(np.int16)

if __name__ == "__main__":
    out, seed = sys.argv[1], int(sys.argv[2])
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 10.6
    wavfile.write(out, SR, make(seed, secs))

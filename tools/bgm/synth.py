# IDEA BOX のBGMを作る小さなシンセ（すべてオリジナル曲）
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100
rng = np.random.default_rng(11)


def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(d):
    return np.arange(int(d * SR)) / SR


def adsr(n, a=.005, d=.2, s=.6, r=.15, hold=None):
    """hold: seconds the key is held (sustain phase ends then release)."""
    t = np.arange(n) / SR
    hold = hold if hold is not None else n / SR - r
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((t - hold) / max(r, 1e-4), 0, 1)
    return e * (1 - rel)


def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR * .45) / (SR / 2))
    return lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), 'high')
    return lfilter(b, a, x)


def bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR * .45) / (SR / 2)], 'band')
    return lfilter(b, a, x)


# ---------- 楽器 ----------
def epiano(f, dur, vel=1.):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    idx = 1.6 * np.exp(-t * 6) + .25
    tine = .25 * np.exp(-t * 30) * np.sin(2 * np.pi * f * 14 * t)
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t) + tine)
    env = np.exp(-t * 1.1) * np.clip(t / .004, 0, 1) * np.clip(1 - (t - dur) / .25, 0, 1)
    trem = 1 + .06 * np.sin(2 * np.pi * 4.5 * t)
    return y * env * trem * vel * .5


def bass(f, dur, vel=1.):
    n = int((dur + .2) * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)
    return y * adsr(n, .006, .35, .55, .08, dur) * vel * .55


def fmbass(f, dur, vel=1.):
    n = int((dur + .12) * SR); t = np.arange(n) / SR
    idx = 3.2 * np.exp(-t * 22) + .5
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    return lp(y, 2400) * adsr(n, .002, .18, .45, .05, dur) * vel * .5


def fmlead(f, dur, vel=1., bright=1.):
    n = int((dur + .25) * SR); t = np.arange(n) / SR
    vib = 1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .18) / .2, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    idx = bright * (1.4 + .9 * np.clip(t / .06, 0, 1) * np.exp(-t * 2))
    y = np.sin(ph + idx * np.sin(ph) + .5 * np.sin(2 * ph))
    return lp(y, 5200) * adsr(n, .01, .25, .7, .09, dur) * vel * .32


def chip(f, dur, vel=1., duty=.25):
    n = int((dur + .1) * SR); t = np.arange(n) / SR
    vib = 1 + .005 * np.sin(2 * np.pi * 6 * t) * np.clip((t - .2) / .2, 0, 1)
    ph = (f * np.cumsum(vib) / SR) % 1
    y = np.where(ph < duty, 1., -1.) - (2 * duty - 1)
    return lp(y, 3800) * adsr(n, .004, .3, .75, .06, dur) * vel * .14


def marimba(f, dur, vel=1.):
    n = int(.9 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 28) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return y * np.clip(t / .002, 0, 1) * vel * .45


def celesta(f, dur, vel=1.):
    n = int(2.6 * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.8) + .45 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
         + .22 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 9) + .1 * np.sin(2 * np.pi * f * 8.1 * t) * np.exp(-t * 16))
    return y * np.clip(t / .0015, 0, 1) * vel * .32


def vibes(f, dur, vel=1.):
    n = int((dur + 1.4) * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9)
    env = np.exp(-t * 1.6) * np.clip(t / .003, 0, 1) * np.clip(1 - (t - dur - .4) / .6, 0, 1)
    return y * env * (1 + .25 * np.sin(2 * np.pi * 5.2 * t)) * vel * .34


def pad(f, dur, vel=1., cut=1800):
    n = int((dur + .8) * SR); t = np.arange(n) / SR
    y = sum(((f * d * t) % 1 * 2 - 1) for d in (1, 1.004, .996)) / 3
    y = lp(y, cut, 2)
    return y * adsr(n, .5, .6, .85, .7, dur) * vel * .16


def pluck(f, dur, vel=1., bright=1.):
    n = int(min(dur + .25, 1.2) * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (3 + 2.6 * k / bright)) for k in range(1, 16))
    y *= np.clip(1 - (t - dur) / .06, 0, 1)
    return y * np.clip(t / .002, 0, 1) * vel * .3


def stab(f, dur, vel=1.):
    n = int((dur + .1) * SR); t = np.arange(n) / SR
    y = sum(((f * d * t) % 1 * 2 - 1) for d in (1, 1.006, .994, 2.001))
    y = lp(y, 3000) * .25
    return y * adsr(n, .003, .12, .5, .05, dur) * vel * .3


# ---------- 打楽器 ----------
def kick(vel=1., soft=False):
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 46 + (120 if not soft else 70) * np.exp(-t * 28)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (7 if not soft else 10))
    y += .3 * np.exp(-t * 300) * rng.standard_normal(n) * (0 if soft else 1)
    return y * vel * .9


def snare(vel=1., gated=False):
    n = int(.4 * SR); t = np.arange(n) / SR
    nz = bp(rng.standard_normal(n), 1200, 9000) * np.exp(-t * (9 if not gated else 5))
    if gated: nz *= (t < .22)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    return (nz * .55 + tone * .5) * vel * .7


def rim(vel=1.):
    n = int(.08 * SR); t = np.arange(n) / SR
    y = bp(rng.standard_normal(n), 1200, 3500) * np.exp(-t * 60) + np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 70) * .4
    return y * vel * .5


def hat(vel=1., open_=False):
    n = int((.3 if open_ else .06) * SR); t = np.arange(n) / SR
    y = hp(rng.standard_normal(n), 7000) * np.exp(-t * (12 if open_ else 70))
    return y * vel * .25


def shaker(vel=1.):
    n = int(.09 * SR); t = np.arange(n) / SR
    y = hp(rng.standard_normal(n), 5000) * np.sin(np.pi * np.clip(t / .09, 0, 1)) ** 2
    return y * vel * .12


def wood(f=900, vel=1.):
    n = int(.12 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 45) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 80)
    return y * vel * .35


def clap(vel=1.):
    n = int(.3 * SR); t = np.arange(n) / SR
    env = sum(np.exp(-np.clip(t - o, 0, None) * 120) * (t >= o) for o in (0, .011, .022)) + .6 * np.exp(-np.clip(t - .03, 0, None) * 18) * (t >= .03)
    return bp(rng.standard_normal(n), 900, 6000) * env * vel * .35


class Mix:
    def __init__(self, bpm, bars, beats_per_bar=4):
        self.bpm = bpm; self.spb = 60 / bpm; self.bars = bars
        self.L = int(round(bars * beats_per_bar * self.spb * SR))
        self.bus = {}

    def add(self, bus, beat, y, pan=0., gain=1.):
        if bus not in self.bus: self.bus[bus] = np.zeros((2, self.L))
        s = int(round(beat * self.spb * SR)) % self.L
        y = y * gain
        l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
        B = self.bus[bus]; pos = 0
        while pos < len(y):
            st = (s + pos) % self.L; m = min(len(y) - pos, self.L - st)
            B[0, st:st + m] += y[pos:pos + m] * l * 1.414; B[1, st:st + m] += y[pos:pos + m] * r * 1.414
            pos += m

    def note(self, bus, inst, beat, dur_beats, midi, vel=1., pan=0., gain=1., **kw):
        self.add(bus, beat, inst(mf(midi), dur_beats * self.spb, vel, **kw), pan, gain)

    def render(self, sends, rt=1.6, wet=.25, master_lp=None, gains=None):
        gains = gains or {}
        L = self.L; dry = np.zeros((2, L)); send = np.zeros((2, L))
        for k, b in self.bus.items():
            b = b * gains.get(k, 1.); dry += b; send += b * sends.get(k, 0)
        n = int(rt * SR * 1.2); t = np.arange(n) / SR
        ir = np.stack([lp(rng.standard_normal(n), 6000) * np.exp(-t * 6.9 / rt) for _ in range(2)])
        ir[:, :int(.012 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
        w = np.stack([fftconvolve(np.tile(send[c], 2), ir[c])[L:2 * L] for c in range(2)])
        out = dry + w * wet * 3
        if master_lp: out = np.stack([lp(np.tile(out[c], 2), master_lp)[L:] for c in range(2)])
        # やわらかいリミッター
        out = out / (np.abs(out).max() + 1e-9)
        out = np.tanh(out * 1.4) / np.tanh(1.4) * .89
        return out


def fmbrass(f, dur, vel=1.):
    n = int((dur + .2) * SR); t = np.arange(n) / SR
    vib = 1 + .007 * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - .15) / .2, 0, 1)
    out = 0
    for det, pn in ((1., 0), (1.004, 1.3)):
        ph = 2 * np.pi * f * det * np.cumsum(vib) / SR + pn
        idx = 2.6 * np.clip(t / .04, 0, 1) * (.65 + .35 * np.exp(-t * 3))
        out = out + np.sin(ph + idx * np.sin(ph) + .35 * np.sin(2 * ph + .6 * np.sin(ph)))
    return lp(out, 6000) * adsr(n, .012, .2, .78, .08, dur) * vel * .2


def orchhit(freqs, vel=1.):
    n = int(.7 * SR); t = np.arange(n) / SR
    y = sum(((f * d * t) % 1 * 2 - 1) for f in freqs for d in (1, 1.008, .5)) / len(freqs)
    y = lp(y, 4200) + bp(rng.standard_normal(n), 600, 5000) * .6
    return y * np.exp(-t * 7) * np.clip(t / .002, 0, 1) * vel * .28


def tom(f=110, vel=1.):
    n = int(.4 * SR); t = np.arange(n) / SR
    fr = f * (1 + .6 * np.exp(-t * 25))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9) * vel * .6


def crash(vel=1.):
    n = int(1.8 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 4500) * np.exp(-t * 2.2) * vel * .18


def coin(vel=1.):
    n = int(.5 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * fq * t) * np.exp(-t * d) for fq, a, d in ((3150, 1, 9), (4710, .7, 12), (6990, .4, 16), (2240, .5, 14)))
    return y * np.clip(t / .001, 0, 1) * vel * .12


def mbox(f, dur, vel=1.):
    """音程がにごらないオルゴール（倍音だけ）"""
    n = int(2.2 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + .28 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4) + .08 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 7)
    return y * np.clip(t / .002, 0, 1) * vel * .34


def jingle(vel=1.):
    """そりの鈴"""
    n = int(.22 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for b in range(5):
        o = int(rng.uniform(0, .012) * SR); fq = rng.uniform(4800, 8800); tt = t[:n - o]
        y[o:] += np.sin(2 * np.pi * fq * tt) * np.exp(-tt * rng.uniform(25, 45)) * rng.uniform(.5, 1)
    y += hp(rng.standard_normal(n), 6000) * np.exp(-t * 40) * .5
    return y * vel * .09


def strings(f, dur, vel=1.):
    n = int((dur + 1.) * SR); t = np.arange(n) / SR
    vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * t)
    y = sum(((f * d * np.cumsum(vib) / SR) % 1 * 2 - 1) for d in (1, 1.003, .997, 2.0))
    return lp(lp(y, 2600), 2600) * adsr(n, .35, .5, .85, .8, dur) * vel * .07

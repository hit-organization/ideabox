# IDEA BOX のBGM（作曲：Claude。すべてオリジナル）
import numpy as np, sys, subprocess
from synth import *


def swing(b, amt=.16):
    """8分音符の裏を少し遅らせる"""
    f = b % 1
    return b + (amt if abs(f - .5) < 1e-6 else 0)


def melody(m, bus, inst, bars_mel, start_bar, bpb=4, vel=1., pan=0., gain=1., transpose=0, sw=0., **kw):
    for bi, notes in enumerate(bars_mel):
        for (bt, d, n) in notes:
            m.note(bus, inst, (start_bar + bi) * bpb + swing(bt, sw), d, n + transpose, vel, pan, gain, **kw)


# ============ 1. ホーム「夜の自販機」 lo-fi 80BPM ============
def home():
    m = Mix(80, 16)
    P = [[(41, [57, 60, 64, 67], 4)], [(40, [55, 59, 62, 64], 2), (45, [55, 61, 64, 69], 2)], [(38, [53, 57, 60, 64], 4)],
         [(36, [55, 58, 63], 2), (41, [57, 60, 63, 65], 2)], [(46, [57, 60, 62, 65], 4)], [(45, [55, 60, 64, 67], 4)],
         [(43, [53, 58, 62, 65], 4)], [(48, [55, 58, 60, 65], 4)]]
    for rep in range(2):
        for bi, chs in enumerate(P):
            bar = rep * 8 + bi; b0 = bar * 4; pos = 0
            for (root, ch, ln) in chs:
                hits = [(0, 2.3, .8), (2.5, 1.4, .5)] if ln == 4 else [(0, 1.8, .75)]
                for (o, d, v) in hits:
                    for k, n in enumerate(ch):
                        m.note('keys', epiano, b0 + pos + swing(o, .14) + k * .012, d, n, v * (.9 if k else 1), pan=-.15 + k * .1)
                m.note('bass', bass, b0 + pos, ln * .45, root, .9)
                if ln == 4:
                    m.note('bass', bass, b0 + pos + swing(2.5, .14), .8, root + 7, .7)
                    m.note('bass', bass, b0 + pos + swing(3.5, .14), .4, root + (2 if bi % 2 else -1), .55)
                pos += ln
            # ドラム（ブラシ風）
            for b in (0, 2.5): m.add('drm', b0 + swing(b, .14), kick(.7, soft=True))
            for b in (1, 3): m.add('drm', b0 + b, rim(.55), pan=.1)
            for e in range(8): m.add('drm', b0 + swing(e * .5, .14), shaker(.6 if e % 2 else .9), pan=.3)
    mel = [[(.5, 1, 72), (1.5, .5, 69), (2, 1.5, 67)], [(0, .5, 64), (.5, 1, 67), (2, 1, 69), (3, 1, 73)], [(0, 2, 74), (2.5, .5, 72), (3, 1, 69)],
           [(0, 1, 70), (1, 1, 67), (2, 1, 69), (3, 1, 72)], [(0, 1.5, 69), (1.5, .5, 72), (2, 2, 74)], [(0, 1, 76), (1, 1, 72), (2, 2, 67)],
           [(0, 1, 65), (1, 1, 67), (2, 1, 70), (3, 1, 74)], [(0, 3, 72), (3, 1, 70)]]
    melody(m, 'mel', vibes, mel, 8, vel=.9, pan=.2, sw=.14)
    # レコードのノイズ
    L = m.L; cr = np.zeros(L); pops = rng.integers(0, L, 260); cr[pops] = rng.uniform(.2, 1, 260) * rng.choice([-1, 1], 260)
    cr = lp(np.tile(cr, 2), 5000)[L:] * .25 + lp(np.tile(rng.standard_normal(L), 2), 3000)[L:] * .012
    m.bus['noise'] = np.stack([cr, np.roll(cr, 300)])
    return m.render({'keys': .35, 'mel': .45, 'drm': .12, 'bass': .05}, rt=1.8, wet=.28, master_lp=12000, gains={'bass': .6, 'keys': .8, 'drm': 1.5, 'mel': 1.3})


# ============ 2. 工房「からくり工房」 104BPM ============
def lab():
    m = Mix(104, 16)
    C = [(38, [62, 69, 77, 69, 74, 69, 77, 69]), (38, [62, 69, 77, 69, 74, 69, 76, 69]), (34, [62, 65, 74, 65, 70, 65, 74, 65]), (36, [64, 67, 76, 67, 72, 67, 76, 67]),
         (38, [62, 69, 77, 69, 74, 69, 77, 69]), (38, [62, 69, 77, 69, 74, 69, 79, 69]), (43, [62, 67, 74, 67, 70, 67, 74, 67]), (45, [61, 64, 73, 64, 69, 64, 76, 64])]
    for rep in range(2):
        for bi, (root, arp) in enumerate(C):
            b0 = (rep * 8 + bi) * 4
            for i, n in enumerate(arp):
                m.note('mar', marimba, b0 + i * .5, .5, n, .85 if i % 2 == 0 else .6, pan=-.3 + .6 * (i % 2))
                if rep == 1 and i % 4 == 3: m.note('mar', marimba, b0 + i * .5 + .25, .25, n + 12, .35, pan=.4)
            for q, iv in enumerate([0, 0, 7, 12]):
                m.note('bass', pluck, b0 + q, .6, root + iv, .9, pan=0, bright=.6)
            for e in range(8):
                m.add('clk', b0 + e * .5, wood(1250 if e % 2 == 0 else 880, .7 if e % 2 == 0 else .45), pan=.5 if e % 2 else -.5)
            m.add('drm', b0, kick(.6, soft=True)); m.add('drm', b0 + 2, kick(.5, soft=True))
            for s16 in range(16): m.add('drm', b0 + s16 * .25, shaker(.35 if s16 % 2 else .6), pan=.2)
            if bi in (3, 7):
                for r in range(6): m.add('clk', b0 + 3 + r / 6, wood(2200, .35), pan=.3)
    bell = [[(0, 2, 74), (2, 1, 77), (3, 1, 76)], [(0, 3, 74), (3, 1, 69)], [(0, 1, 70), (1, 1, 74), (2, 2, 77)], [(0, 2, 76), (2, 2, 72)],
            [(0, 2, 81), (2, 1, 79), (3, 1, 77)], [(0, 3, 76), (3, 1, 74)], [(0, 1, 74), (1, 1, 77), (2, 2, 79)], [(0, 2, 76), (2, 1, 73), (3, 1, 76)]]
    melody(m, 'bell', celesta, bell, 8, vel=.9, pan=.15)
    for bi in range(16):
        root = C[bi % 8][0]
        if bi % 2 == 0: m.note('pad', pad, bi * 4, 7.6, root + 24, .7, pan=0, cut=1400)
    return m.render({'mar': .25, 'bell': .5, 'clk': .15, 'pad': .5, 'bass': .05}, rt=1.4, wet=.22)


# ============ 3. ゲーム広場「平成ゲーセン」 150BPM ============
def arcade():
    m = Mix(150, 24)
    A = ['Em', 'C', 'D', 'B7', 'Em', 'C', 'Am', 'B7']
    B = ['C', 'D', 'Bm', 'Em', 'Am', 'D', 'G', 'B7']
    CH = {'Em': (40, [64, 67, 71]), 'C': (36, [64, 67, 72]), 'D': (38, [66, 69, 74]), 'B7': (35, [63, 66, 69, 71]), 'Am': (45, [64, 69, 72]),
          'Bm': (47, [66, 71, 74]), 'G': (43, [67, 71, 74])}
    prog = A + A + B
    for bi, c in enumerate(prog):
        b0 = bi * 4; root, ch = CH[c]
        for e in range(8):
            n = root + (12 if e % 2 else 0)
            if e == 7: n = root + 10 if c not in ('B7',) else root + 12
            m.note('bass', fmbass, b0 + e * .5, .42, n, 1 if e % 2 == 0 else .8)
        for o in (1.5, 3):
            for k, n in enumerate(ch): m.note('stab', stab, b0 + o, .35, n, .8, pan=-.3 + .2 * k)
        for b in (0, 1.5, 2, 2.75): m.add('drm', b0 + b, kick(.95))
        for b in (1, 3): m.add('drm', b0 + b, snare(.9, gated=True)); m.add('drm', b0 + b, clap(.5), pan=.1)
        step = .25 if bi >= 16 else .5
        for h in np.arange(0, 4, step): m.add('drm', b0 + h, hat(.8 if (h * 2) % 2 == 0 else .55), pan=.35)
        if bi % 8 == 7: m.add('drm', b0 + 3.5, hat(.7, open_=True), pan=.35)
    melA = [[(0, 1, 76), (1, .5, 79), (1.5, .5, 78), (2, 1, 76), (3, .5, 74), (3.5, .5, 71)], [(0, 1.5, 72), (1.5, .5, 74), (2, 1, 76), (3, 1, 79)],
            [(0, 1, 78), (1, .5, 76), (1.5, .5, 74), (2, 2, 74)], [(0, 1, 75), (1, 1, 78), (2, 1, 81), (3, 1, 83)],
            [(0, 1, 83), (1, .5, 81), (1.5, .5, 79), (2, 1, 78), (3, 1, 76)], [(0, 1, 79), (1, 1, 76), (2, 1, 72), (3, 1, 76)],
            [(0, 1, 81), (1, .5, 79), (1.5, .5, 76), (2, 1, 72), (3, 1, 71)], [(0, 1, 78), (1, 1, 75), (2, 2, 71)]]
    melB = [[(0, 1, 79), (1, 1, 81), (2, 1.5, 83), (3.5, .5, 81)], [(0, 1, 78), (1, 1, 81), (2, 2, 86)], [(0, 1, 83), (1, 1, 81), (2, 1, 78), (3, 1, 74)],
            [(0, 1.5, 76), (1.5, .5, 79), (2, 2, 83)], [(0, 1, 84), (1, 1, 83), (2, 1, 81), (3, 1, 76)], [(0, 1, 78), (1, 1, 81), (2, 1, 86), (3, 1, 84)],
            [(0, 2, 83), (2, 1, 79), (3, 1, 81)], [(0, 1, 78), (1, 1, 75), (2, 1, 78), (3, 1, 83)]]
    melody(m, 'lead', fmlead, melA, 0, vel=.95, pan=.05)
    melody(m, 'lead', fmlead, melA, 8, vel=.95, pan=.05)
    melody(m, 'lead2', chip, melA, 8, vel=.8, pan=-.35, transpose=-12)
    melody(m, 'lead', fmlead, melB, 16, vel=1., pan=.05, bright=1.25)
    melody(m, 'lead2', chip, melB, 16, vel=.7, pan=.35, transpose=12, duty=.125)
    return m.render({'lead': .3, 'lead2': .25, 'stab': .3, 'drm': .18, 'bass': 0}, rt=1.1, wet=.2, gains={'bass': .55, 'drm': .8, 'lead': 1.25, 'lead2': 1.2})


# ============ 4. 保管庫「書庫のオルゴール」 66BPM ============
def vault():
    m = Mix(66, 12)
    P = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62]), (45, [57, 60, 64]), (41, [57, 60, 65]),
         (38, [57, 62, 65]), (40, [56, 59, 64]), (41, [57, 60, 65]), (43, [55, 59, 62]), (48, [55, 60, 64]), (40, [56, 59, 62, 64])]
    for bi, (root, ch) in enumerate(P):
        b0 = bi * 4
        for n in ch: m.note('pad', pad, b0, 3.9, n, .8, pan=-.2 + (n % 3) * .2, cut=1100)
        m.note('low', epiano, b0, 3.5, root, .7); m.note('low', epiano, b0 + 2, 1.5, root + 7, .45)
        for e, n in enumerate([ch[0], ch[1], ch[2], ch[1]]): m.note('arp', celesta, b0 + e + .5, .5, n + 12, .28, pan=.4)
    mel = [[(0, 1, 76), (1, 1, 72), (2, 1, 69), (3, 1, 72)], [(0, 1.5, 77), (1.5, .5, 76), (2, 2, 72)], [(0, 1, 79), (1, 1, 76), (2, 1, 72), (3, 1, 76)],
           [(0, 2, 74), (2, 1, 71), (3, 1, 74)], [(0, 1, 72), (1, 1, 76), (2, 1, 81), (3, 1, 79)], [(0, 1, 77), (1, 1, 76), (2, 2, 72)],
           [(0, 1, 74), (1, 1, 77), (2, 1, 81), (3, 1, 77)], [(0, 2, 76), (2, 1, 80), (3, 1, 83)], [(0, 1, 81), (1, 1, 77), (2, 1, 72), (3, 1, 77)],
           [(0, 1, 79), (1, 1, 74), (2, 2, 71)], [(0, 1, 76), (1, 1, 79), (2, 1, 84), (3, 1, 79)], [(0, 2, 80), (2, 1, 76), (3, 1, 74)]]
    melody(m, 'box', celesta, mel, 0, vel=1., pan=-.05)
    L = m.L; hiss = lp(np.tile(rng.standard_normal(L), 2), 4500)[L:] * .01
    m.bus['noise'] = np.stack([hiss, np.roll(hiss, 900)])
    return m.render({'box': .55, 'arp': .6, 'pad': .5, 'low': .3}, rt=2.6, wet=.3)


# ============ 5. 部室「路地裏の掲示板」 シティポップ 92BPM ============
def club():
    m = Mix(92, 16)
    P = [(44, [60, 63, 67, 70]), (43, [59, 62, 65, 69]), (48, [58, 62, 63, 67]), [(46, [56, 61, 65]), (51, [55, 61, 65])],
         (44, [60, 63, 67, 70]), (44, [58, 62, 65]), (43, [58, 62, 65]), (48, [58, 64, 67]),
         (41, [56, 60, 63, 67]), (46, [56, 62, 65]), (51, [58, 62, 67]), (48, [58, 63, 67]),
         (41, [56, 60, 63]), (43, [58, 62, 65]), (44, [60, 63, 67, 70]), (46, [56, 63, 65])]
    for bi, item in enumerate(P):
        b0 = bi * 4
        parts = item if isinstance(item, list) else [item]
        ln = 4 / len(parts)
        for pi, (root, ch) in enumerate(parts):
            o = pi * ln
            hits = [(0, .9, .8), (1.75, .6, .6), (3, .9, .7)] if ln == 4 else [(0, .9, .8), (1.5, .4, .55)]
            for (h, d, v) in hits:
                for k, n in enumerate(ch): m.note('keys', epiano, b0 + o + h + k * .01, d, n, v, pan=-.2 + k * .1)
            bl = [(0, .7, root), (.75, .25, root + 12), (1.5, .5, root), (2.5, .4, root + 7), (3.25, .5, root + 10)] if ln == 4 else [(0, .7, root), (1, .4, root + 12), (1.5, .4, root + 7)]
            for (h, d, n) in bl: m.note('bass', fmbass, b0 + o + h, d, n, .9)
            for h in ((1, 3) if ln == 4 else (1,)):
                for k, n in enumerate(ch[:3]): m.note('gtr', pluck, b0 + o + h, .18, n + 12, .7, pan=.45, bright=1.6)
        for b in (0, 1.75, 2.5): m.add('drm', b0 + b, kick(.8))
        for b in (1, 3): m.add('drm', b0 + b, snare(.75)); m.add('drm', b0 + b, clap(.25))
        for s16 in range(16): m.add('drm', b0 + s16 * .25, hat(.7 if s16 % 4 == 2 else (.5 if s16 % 2 == 0 else .3)), pan=.3)
    mel = [[(.5, .5, 72), (1, 1, 75), (2, 1.5, 79), (3.5, .5, 77)], [(0, 1, 75), (1, 1, 74), (2, 2, 72)], [(0, 1, 74), (1, .5, 75), (1.5, .5, 79), (2, 2, 82)],
           [(0, 1, 79), (1, 1, 77), (2, 1, 75), (3, 1, 74)], [(0, 1.5, 72), (1.5, .5, 75), (2, 1, 77), (3, 1, 79)], [(0, 1, 82), (1, 1, 79), (2, 2, 77)],
           [(0, 1, 79), (1, 1, 75), (2, 1, 72), (3, 1, 70)], [(0, 3, 75), (3, 1, 77)]]
    melody(m, 'mel', vibes, mel, 8, vel=.95, pan=-.1)
    melody(m, 'mel2', fmlead, mel, 8, vel=.35, pan=.25, transpose=12, bright=.5)
    return m.render({'keys': .3, 'mel': .4, 'mel2': .4, 'gtr': .2, 'drm': .1}, rt=1.5, wet=.22, gains={'keys': .7, 'bass': .7, 'mel': 1.3, 'gtr': 1.3})


SONGS = {'home': home, 'lab': lab, 'arcade': arcade, 'vault': vault, 'club': club}
if __name__ == '__main__':
    import soundfile  # noqa

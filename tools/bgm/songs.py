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


# ============ 3. ゲーム広場「平成ゲーセン」 FM音源・160BPM＋店内のざわめき ============
def arcade():
    m = Mix(160, 24)
    CH = {'Am': (45, [64, 69, 72]), 'F': (41, [65, 69, 72]), 'G': (43, [67, 71, 74]), 'Em': (40, [64, 67, 71]), 'E': (40, [64, 68, 71]),
          'E7': (40, [62, 64, 68, 71]), 'Dm': (38, [65, 69, 74])}
    A = ['Am', 'F', 'G', 'Em', 'Am', 'F', 'G', 'E']
    B = ['F', 'G', 'E', 'Am', 'F', 'G', 'Am', 'E7']
    prog = A + A + B
    for bi, c in enumerate(prog):
        b0 = bi * 4; root, ch = CH[c]
        # スラップ風FMベース（16分のオクターブ）
        pat = [0, 12, 0, 12, 0, 0, 12, 0, 12, 0, 0, 12, 0, 10, 12, 7]
        for i16, iv in enumerate(pat):
            if i16 in (5, 10): continue
            m.note('bass', fmbass, b0 + i16 * .25, .2, root - 12 + 12 + iv, 1 if i16 % 4 == 0 else .75)
        # 16分のアルペジオ（矩形波）
        arp = (ch + [ch[0] + 12])
        for i16 in range(16):
            m.note('arp', chip, b0 + i16 * .25, .2, arp[i16 % len(arp)] + 12, .55 if i16 % 2 else .7, pan=-.45 if (i16 // 4) % 2 else .45, duty=.125)
        # ブラスのコード打ち
        for o in (0, 1.5, 2.5) if bi >= 16 else (0, 2.5):
            for k2, n in enumerate(ch): m.note('brs', fmbrass, b0 + o, .35, n, .6, pan=-.2 + .2 * k2)
        # ドラム
        for b in (0, 1.5, 2, 2.75, 3.5) if bi >= 16 else (0, 1.5, 2, 2.75):
            m.add('drm', b0 + b, kick(1.))
        for b in (1, 3): m.add('drm', b0 + b, snare(1., gated=True)); m.add('drm', b0 + b, clap(.6), pan=.1)
        for h in np.arange(0, 4, .25): m.add('drm', b0 + h, hat(.85 if (h * 4) % 2 == 0 else .45, open_=(h * 4) % 8 == 6), pan=.3)
        if bi % 8 == 7:
            for q, ft in enumerate([196, 165, 147, 123, 110, 98]): m.add('drm', b0 + 2.5 + q * .25, tom(ft, .9), pan=.4 - q * .16)
        if bi % 8 == 0: m.add('drm', b0, crash(1.))
        if bi in (16, 20): m.add('hit', b0, orchhit([mf(n) for n in ch] + [mf(root)], 1.))
    melA = [[(0, .5, 76), (.5, .5, 81), (1, .5, 83), (1.5, .5, 84), (2, 1, 83), (3, .5, 81), (3.5, .5, 79)], [(0, 1.5, 81), (1.5, .5, 77), (2, 1, 72), (3, 1, 77)],
            [(0, .5, 79), (.5, .5, 83), (1, .5, 86), (1.5, .5, 83), (2, 1, 86), (3, 1, 88)], [(0, 2, 83), (2, .5, 79), (2.5, .5, 83), (3, 1, 76)],
            [(0, .5, 76), (.5, .5, 81), (1, .5, 83), (1.5, .5, 84), (2, 1, 83), (3, .5, 81), (3.5, .5, 79)], [(0, 1, 84), (1, 1, 81), (2, .5, 77), (2.5, .5, 81), (3, 1, 84)],
            [(0, 1, 86), (1, .5, 84), (1.5, .5, 83), (2, 1, 79), (3, 1, 83)], [(0, 2, 80), (2, 1, 83), (3, 1, 86)]]
    melB = [[(0, 1, 81), (1, 1, 84), (2, 2, 89)], [(0, 1, 86), (1, 1, 83), (2, 2, 79)], [(0, 1, 80), (1, 1, 83), (2, 1, 88), (3, 1, 86)], [(0, 3, 84), (3, 1, 81)],
            [(0, .5, 77), (.5, .5, 81), (1, .5, 84), (1.5, .5, 89), (2, 2, 88)], [(0, .5, 79), (.5, .5, 83), (1, .5, 86), (1.5, .5, 91), (2, 2, 89)],
            [(0, 1, 88), (1, 1, 84), (2, 1, 81), (3, 1, 84)], [(0, 1, 83), (1, 1, 80), (2, 1, 76), (3, 1, 74)]]
    melody(m, 'lead', fmbrass, melA, 0, vel=1., pan=.05)
    melody(m, 'lead', fmbrass, melA, 8, vel=1., pan=.05)
    melody(m, 'lead2', fmlead, melA, 8, vel=.55, pan=-.3, transpose=-5, bright=.8)
    melody(m, 'lead', fmbrass, melB, 16, vel=1.05, pan=.05)
    melody(m, 'lead2', chip, melB, 16, vel=.6, pan=.35, transpose=12, duty=.25)
    # 店内のざわめき：ほかの台の音、メダル、人の声
    L = m.L; tot = L / SR
    murmur = bp(np.tile(rng.standard_normal(L), 2), 250, 1400)[L:]
    am = lp(np.tile(rng.standard_normal(L), 2), 3)[L:]; am = .6 + .4 * am / (np.abs(am).max() + 1e-9)
    mur = murmur * am * .05
    m.bus['amb'] = np.stack([mur, np.roll(mur, 7000)])
    sc = [69, 72, 74, 76, 79, 81, 84, 86, 88]
    tcur = .7
    while tcur < tot - 1:
        beat = tcur / m.spb; pan = rng.choice([-.85, -.6, .6, .85]); key = int(rng.choice([0, 5, -3, 7]))
        kind = rng.integers(0, 3)
        if kind == 0:   # どこかの台のファンファーレ
            for q in range(int(rng.integers(4, 8))):
                m.note('far', chip, beat + q * .25, .22, int(rng.choice(sc)) + key, .6, pan=pan, duty=.25)
        elif kind == 1:  # クレーンゲームの上がっていく音
            for q in range(10): m.note('far', chip, beat + q * .125, .12, 72 + key + q * 2, .45, pan=pan, duty=.5)
        else:           # メダルがじゃらじゃら
            for q in range(int(rng.integers(3, 9))): m.add('far', beat + q * rng.uniform(.08, .2), coin(rng.uniform(.5, 1)), pan=pan)
        tcur += rng.uniform(2.2, 4.2)
    m.bus['far'] = np.stack([lp(np.tile(m.bus['far'][c], 2), 2600)[L:] for c in range(2)])
    return m.render({'lead': .25, 'lead2': .25, 'arp': .2, 'brs': .25, 'drm': .16, 'hit': .4, 'far': 1.2, 'amb': .3, 'bass': 0}, rt=1.3, wet=.22,
                    gains={'bass': .6, 'drm': .85, 'lead': 1.5, 'lead2': 1.1, 'arp': .7, 'brs': .9, 'far': .45, 'amb': 1.})


# ============ 4. 保管庫「ホーリーナイト・ステージ」 144BPM（平成ゲームのクリスマスステージ風） ============
def vault():
    m = Mix(144, 24)
    CH = {'D': (38, [62, 66, 69]), 'G': (43, [62, 67, 71]), 'Em': (40, [64, 67, 71]), 'A': (45, [61, 64, 69]), 'Bm': (47, [62, 66, 71]),
          'F#m': (42, [61, 66, 69]), 'A7': (45, [61, 64, 67])}
    A = ['D', 'G', 'Em', 'A', 'D', 'G', 'A', 'D']; B = ['G', 'A', 'F#m', 'Bm', 'Em', 'A', 'D', 'A7']
    prog = A + A + B
    for bi, c in enumerate(prog):
        b0 = bi * 4; root, ch = CH[c]
        for e in range(8): m.note('bass', fmbass, b0 + e * .5, .4, root + (12 if e in (3, 7) else 0), 1 if e % 2 == 0 else .75)
        for o in (.5, 1.5, 2.5, 3.5):
            for k2, n in enumerate(ch): m.note('brs', fmbrass, b0 + o, .22, n + 12, .5, pan=-.25 + k2 * .25)
        for n in ch: m.note('str', strings, b0, 3.9, n + 12, .9)
        for b in (0, 2, 2.5) if bi < 16 else (0, 1.5, 2, 2.5): m.add('drm', b0 + b, kick(.95))
        for b in (1, 3): m.add('drm', b0 + b, snare(.85)); m.add('drm', b0 + b, clap(.4), pan=.1)
        for h in np.arange(0, 4, .5): m.add('drm', b0 + h, hat(.7 if (h * 2) % 2 == 0 else .45), pan=.3)
        st = .25 if bi >= 16 else .5
        for j in np.arange(0, 4, st): m.add('bell', b0 + j, jingle(1. if (j * 2) % 2 == 1 else .6), pan=-.35)
        if bi % 8 == 0: m.add('drm', b0, crash(.8))
        if bi % 8 == 7:
            for q, ft in enumerate([180, 150, 125, 105]): m.add('drm', b0 + 3 + q * .25, tom(ft, .8), pan=.3 - q * .2)
    melA = [[(0, .5, 78), (.5, .5, 81), (1, .5, 86), (1.5, .5, 85), (2, 1, 86), (3, 1, 81)], [(0, .5, 83), (.5, .5, 81), (1, 1, 79), (2, 1, 83), (3, 1, 86)],
            [(0, 1, 88), (1, .5, 86), (1.5, .5, 83), (2, 1, 79), (3, 1, 83)], [(0, 2, 81), (2, .5, 85), (2.5, .5, 88), (3, 1, 85)],
            [(0, .5, 86), (.5, .5, 85), (1, .5, 83), (1.5, .5, 81), (2, 1, 78), (3, 1, 81)], [(0, 1, 83), (1, 1, 86), (2, 1, 91), (3, 1, 88)],
            [(0, 1, 88), (1, 1, 85), (2, 1, 81), (3, 1, 83)], [(0, 3, 86), (3, 1, 81)]]
    melB = [[(0, 1, 83), (1, 1, 86), (2, 1.5, 91), (3.5, .5, 90)], [(0, 1, 88), (1, 1, 85), (2, 2, 81)], [(0, 1, 85), (1, 1, 88), (2, 1, 90), (3, 1, 88)],
            [(0, 2, 86), (2, 1, 83), (3, 1, 86)], [(0, 1, 88), (1, .5, 86), (1.5, .5, 88), (2, 1, 91), (3, 1, 88)], [(0, 1, 85), (1, 1, 88), (2, 2, 88)],
            [(0, 1, 90), (1, 1, 86), (2, 1, 81), (3, 1, 86)], [(0, 1, 85), (1, 1, 83), (2, 1, 81), (3, 1, 79)]]
    melody(m, 'glk', mbox, melA, 0, vel=1., pan=-.05)
    melody(m, 'glk', mbox, melA, 8, vel=1., pan=-.05)
    melody(m, 'lead', fmbrass, melA, 8, vel=.7, pan=.2, transpose=-12)
    melody(m, 'glk', mbox, melB, 16, vel=1.05, pan=-.05)
    melody(m, 'lead', fmbrass, melB, 16, vel=.8, pan=.2, transpose=-12)
    melody(m, 'arp', chip, [[(q * .25, .2, n + 24) for q, n in enumerate((CH[c][1] + [CH[c][1][0] + 12]) * 4)] for c in B], 16, vel=.35, pan=.45, duty=.125)
    return m.render({'glk': .35, 'lead': .25, 'brs': .2, 'str': .45, 'bell': .2, 'arp': .25, 'drm': .14, 'bass': 0}, rt=1.5, wet=.22,
                    gains={'glk': 1.5, 'lead': 1.1, 'brs': .7, 'str': 1., 'bell': 1.1, 'arp': .6, 'bass': .6, 'drm': .85})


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

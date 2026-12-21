#!/usr/bin/env python3
"""試玩版配樂第二版（CHANGELOG 0.27.0）：取代 synth_audio.py 裡隨機走音的六首曲子。

方向：唐代的優雅、陰鬱但有溫度（對標《逸劍風雲決》那種慢、留白、殘響長的古風配樂）。
- 樂器全部用程式合成：古琴（加法合成，泛音各自衰減，帶「吟猱」的顫音和滑音、泛音點）、
  簫（正弦加弱泛音、氣聲、慢起音、延遲顫音、起音時往上滑一點）、琵琶（撥弦加「輪指」）、
  低音弦墊、框鼓、鑼、木魚。
- 旋律是寫好的樂句（不是隨機走），起承轉合四句一段；調式都是五聲：白天 D 宮、黃昏 B 羽、標題 A 羽。
- 立體聲：樂器左右分開，兩聲道各一組殘響（衰減的雜訊脈衝，加一點預延遲），尾巴繞回開頭，循環接得起來。
- 本專案以 CC0 釋出（見 assets/audio/CREDITS.md）。
用法（repo 根目錄）：python3 tools/audio/synth_music.py [輸出資料夾，預設 assets/audio]
環境音、音效仍由 synth_audio.py 產生。
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


# ---------------------------------------------------------------- 樂器

def _phase(freq_curve):
    return 2 * np.pi * np.cumsum(freq_curve) / SR


def guqin(m, dur, amp=1.0, vib=0.12, slide_from=None, harmonic=False, seed=0):
    """古琴：低泛音飽滿、高泛音很快消失，木頭共鳴感；吟（延遲出現的慢顫音）與滑音（從前一個音滑進來）。
    harmonic=True 是泛音（輕點弦）：只有乾淨的高泛音、像鐘。"""
    rng = np.random.default_rng(seed)
    n = int((dur + 2.5) * SR)
    t = np.arange(n) / SR
    f0 = hz(m)
    bend = np.zeros(n)
    if slide_from is not None:
        k = np.clip(t / 0.18, 0, 1)
        bend += (slide_from - m) * (1 - k) ** 2
    vib_env = np.clip((t - 0.35) / 0.6, 0, 1)
    bend += vib * vib_env * np.sin(2 * np.pi * 4.6 * t)
    freq = f0 * 2 ** (bend / 12.0)
    ph = _phase(freq)
    y = np.zeros(n)
    if harmonic:
        for k, a in ((2, 1.0), (4, 0.35), (6, 0.12)):
            y += a * np.sin(k * ph) * np.exp(-t / (1.8 / k ** 0.3))
        y *= 0.6
    else:
        for k in range(1, 11):
            a = 1.0 / k ** 1.25
            tau = 2.6 / k ** 0.85
            inh = 1 + 0.0004 * k * k
            y += a * np.sin(k * inh * ph + rng.random() * 0.3) * np.exp(-t / tau)
        # 撥弦的一下：很短的帶通雜訊（指甲與弦）
        tick = rng.standard_normal(int(0.02 * SR)) * np.exp(-np.arange(int(0.02 * SR)) / (0.003 * SR)) * 0.25
        y[: tick.size] += tick
    att = np.clip(t / 0.006, 0, 1)
    rel = np.clip((dur + 2.0 - t) / 0.5, 0, 1)
    return y * att * rel * amp * 0.35


def xiao(m, dur, amp=1.0, seed=0, scoop=True):
    """簫：柔和的基音、很弱的泛音、明顯的氣聲；慢起音，顫音晚一點才出來，起音時從低一點滑上來。"""
    rng = np.random.default_rng(seed)
    n = int((dur + 0.4) * SR)
    t = np.arange(n) / SR
    bend = np.zeros(n)
    if scoop:
        bend += -0.5 * np.exp(-t / 0.07)
    vib_env = np.clip((t - 0.45) / 0.8, 0, 1)
    bend += 0.18 * vib_env * np.sin(2 * np.pi * 5.2 * t + rng.random())
    freq = hz(m) * 2 ** (bend / 12.0)
    ph = _phase(freq)
    tone = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    # 氣聲：繞著音高的帶通雜訊
    breath = _bandpass(rng.standard_normal(n), hz(m) * 0.8, hz(m) * 3.0) * 0.12
    env = np.clip(t / 0.14, 0, 1) * np.clip((dur + 0.25 - t) / 0.35, 0, 1)
    swell = 0.85 + 0.15 * np.sin(np.pi * np.clip(t / max(dur, 0.1), 0, 1))
    return (tone + breath) * env * swell * amp * 0.3


def pipa(m, dur, amp=1.0, tremolo=False, seed=0):
    """琵琶：亮一點的撥弦；tremolo（輪指）時同一個音每秒撥十三下，力道起伏。"""
    rng = np.random.default_rng(seed)
    if not tremolo:
        return _ks(hz(m), dur + 1.2, decay=0.9965, bright=0.55, rng=rng) * amp * 0.5
    n = int((dur + 0.8) * SR)
    y = np.zeros(n)
    step = 1.0 / 13.0
    k = 0
    while k * step < dur:
        a = 0.55 + 0.25 * np.sin(k * 0.9) + 0.1 * rng.random()
        s = _ks(hz(m), 0.5, decay=0.994, bright=0.55, rng=rng) * a
        i = int(k * step * SR)
        end = min(n, i + s.size)
        y[i:end] += s[: end - i]
        k += 1
    return y * amp * 0.35


def _ks(f, seconds, decay=0.996, bright=0.5, rng=None):
    rng = rng or np.random.default_rng(0)
    n = int(seconds * SR)
    period = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, period)
    # 起始的雜訊先磨圓一點（像用指肉而不是指甲撥），聲音才不會刺
    for _ in range(3):
        buf = (buf + np.roll(buf, 1) + np.roll(buf, -1)) / 3.0
    out = np.zeros(n)
    i = 0
    while i < n:
        take = min(period, n - i)
        out[i:i + take] = buf[:take]
        nb = np.empty_like(buf)
        nb[:-1] = (buf[:-1] * bright + buf[1:] * (1 - bright))
        nb[-1] = buf[-1] * bright + buf[0] * (1 - bright)
        buf = nb * decay
        i += take
    return out * np.clip(np.arange(n) / (0.002 * SR), 0, 1)


def pad(m, dur, amp=1.0):
    """低音弦墊：三個略微走音的正弦慢慢鼓起來又退下去，墊在和聲底下。"""
    n = int((dur + 1.0) * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for det, a in ((1.0, 1.0), (1.003, 0.6), (0.997, 0.6), (2.0, 0.25)):
        y += a * np.sin(2 * np.pi * hz(m) * det * t)
    env = np.sin(np.pi * np.clip(t / (dur + 1.0), 0, 1)) ** 1.5
    return y * env * amp * 0.12


def frame_drum(amp=1.0, f0=80.0, dur=0.9, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    body = np.sin(_phase(f)) * np.exp(-t / 0.25)
    skin = _bandpass(rng.standard_normal(n), 200, 2500) * np.exp(-t / 0.03) * 0.35
    return (body + skin) * amp * 0.6


def gong(amp=1.0, dur=4.0, seed=0):
    """鑼：不和諧的泛音，慢慢湧起再散掉。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, a, tau in ((1.0, 1.0, 2.5), (1.52, 0.7, 1.8), (2.24, 0.5, 1.2), (2.91, 0.35, 0.9), (4.1, 0.2, 0.6)):
        y += a * np.sin(2 * np.pi * 110 * ratio * t) * np.exp(-t / tau)
    swell = np.clip(t / 0.25, 0, 1)
    return y * swell * amp * 0.18


def woodblock(amp=1.0):
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 900 * t) + 0.5 * np.sin(2 * np.pi * 1720 * t)) * np.exp(-t / 0.012) * amp * 0.3


def _bandpass(x, low, high):
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(x.size, 1 / SR)
    spec[(f < low) | (f > high)] = 0
    return np.fft.irfft(spec, x.size)


# ---------------------------------------------------------------- 混音

class Mix:
    """立體聲混音：每個聲音照 pan（-1 左、1 右）放進去；結尾 wrap 回開頭，循環播放接得起來。"""

    def __init__(self, seconds):
        self.n = int(seconds * SR)
        self.l = np.zeros(self.n)
        self.r = np.zeros(self.n)

    def add(self, sound, at, pan=0.0):
        i = int(at * SR) % self.n
        gl = np.cos((pan + 1) * np.pi / 4)
        gr = np.sin((pan + 1) * np.pi / 4)
        pos = 0
        while pos < sound.size:
            take = min(sound.size - pos, self.n - i)
            self.l[i:i + take] += sound[pos:pos + take] * gl
            self.r[i:i + take] += sound[pos:pos + take] * gr
            pos += take
            i = 0

    def render(self, room=2.8, mix=0.35, predelay=0.03, peak=0.7, seed=5):
        rng = np.random.default_rng(seed)
        out = []
        ir_n = int(room * SR)
        t = np.arange(ir_n) / SR
        common = rng.standard_normal(ir_n)
        for ch in (self.l, self.r):
            # 兩邊的殘響一半共用、一半各自：有空間感，又不會左右相反、合成單聲道時互相抵銷
            ir = (0.7 * common + 0.5 * rng.standard_normal(ir_n)) * np.exp(-t / (room / 6.0))
            ir = _soften(ir)
            ir = np.concatenate([np.zeros(int(predelay * SR)), ir])
            ir /= np.sqrt(np.sum(ir ** 2))
            size = ch.size
            wet = np.fft.irfft(np.fft.rfft(ch, size) * np.fft.rfft(ir, size), size)  # 循環卷積：尾巴繞回開頭
            out.append(ch * (1 - mix) + wet * mix * 1.6)
        l, r = out
        top = max(np.max(np.abs(l)), np.max(np.abs(r)), 1e-9)
        return l / top * peak, r / top * peak


def _soften(ir):
    """殘響越後面越暗：高頻比低頻先消失。"""
    spec = np.fft.rfft(ir)
    f = np.fft.rfftfreq(ir.size, 1 / SR)
    spec *= 1 / (1 + (f / 4500.0) ** 2)
    return np.fft.irfft(spec, ir.size)


# ---------------------------------------------------------------- 曲子

def play_line(mix, instrument, notes, t0, beat, pan=0.0, amp=1.0, legato=1.0, seed=0, **kw):
    """notes：[(音高或 None 休止, 拍數)]；回傳結束的時間。"""
    t = t0
    prev = None
    for k, (m, beats) in enumerate(notes):
        dur = beats * beat
        if m is not None:
            if instrument is guqin:
                slide = prev if (prev is not None and abs(prev - m) <= 3 and k % 3 == 2) else None
                s = guqin(m, dur * legato, amp=amp, slide_from=slide, seed=seed + k, **kw)
            else:
                s = instrument(m, dur * legato, amp=amp, seed=seed + k, **kw)
            mix.add(s, t, pan)
            prev = m
        t += dur
    return t


def title(seconds_hint=0):
    """標題：A 羽，52 拍。古琴分解和弦打底，簫唱四句（起承轉合），第三句古琴泛音點綴。"""
    bpm = 52
    beat = 60 / bpm
    bars = 16
    seconds = bars * 4 * beat
    mix = Mix(seconds)
    roots = [45, 45, 50, 45, 48, 43, 45, 45, 48, 50, 45, 43, 50, 52, 45, 45]  # A2 … 每小節的根音
    for b, root in enumerate(roots):
        t0 = b * 4 * beat
        mix.add(pad(root, 4 * beat * 1.05, amp=0.8), t0, -0.1)
        arp = [root, root + 7, root + 12, root + 15 if (root % 12) in (9, 4, 2) else root + 16, root + 12, root + 7]
        arp = [a if (a % 12) in (9, 0, 2, 4, 7) else a - 1 for a in arp]
        for k, m in enumerate(arp):
            mix.add(guqin(m, beat * 1.4, amp=0.42 if k else 0.55, vib=0.05, seed=b * 10 + k), t0 + k * beat * 0.66, -0.35)
    E5, D5, C5, A4, G4, G5, E4 = 76, 74, 72, 69, 67, 79, 64
    phrase = [
        [(E5, 2), (D5, 1), (C5, 1), (A4, 3), (G4, 1), (A4, 2), (C5, 1), (D5, 1), (E5, 4)],
        [(G5, 2), (E5, 1), (D5, 1), (C5, 2), (D5, 1), (E5, 1), (D5, 1.5), (C5, 0.5), (A4, 2), (A4, 4)],
        [(C5, 2), (D5, 2), (E5, 1), (G5, 1), (E5, 2), (D5, 2), (C5, 1), (A4, 1), (G4, 4)],
        [(A4, 1), (C5, 1), (D5, 2), (E5, 2), (D5, 1), (C5, 1), (A4, 1.5), (G4, 0.5), (E4, 2), (A4, 4)],
    ]
    t = 0.0
    for p, line in enumerate(phrase):
        t = play_line(mix, xiao, line, t, beat, pan=0.25, amp=0.95, legato=0.97, seed=100 + p * 20)
    # 第三句（轉）上面點幾個古琴泛音
    for k, m in enumerate([81, 88, 84, 81]):
        mix.add(guqin(m, 2.0, amp=0.5, harmonic=True, seed=300 + k), (8 + k) * 4 * beat + 2 * beat, 0.5)
    return mix.render(room=3.4, mix=0.42), seconds


def village_day():
    """白天的村子：D 宮，72 拍。琵琶唱旋律，古琴撥低音和五度，第三句簫接手，琵琶退成分解和弦。"""
    bpm = 72
    beat = 60 / bpm
    bars = 16
    seconds = bars * 4 * beat
    mix = Mix(seconds)
    D4, E4, Fs4, A4, B4, D5, E5 = 62, 64, 66, 69, 71, 74, 76
    phrases = [
        [(Fs4, 1), (A4, 1), (B4, 1), (A4, 1), (Fs4, 2), (E4, 1), (D4, 1), (E4, 1), (Fs4, 1), (A4, 1), (Fs4, 1), (E4, 4)],
        [(Fs4, 1), (A4, 1), (B4, 1), (D5, 1), (B4, 2), (A4, 1), (Fs4, 1), (E4, 1), (Fs4, 1), (E4, 1), (D4, 1), (D4, 4)],
        [(A4, 1), (B4, 1), (D5, 1), (E5, 1), (D5, 2), (B4, 1), (A4, 1), (B4, 1), (A4, 1), (Fs4, 1), (E4, 1), (Fs4, 4)],
        [(Fs4, 1), (A4, 1), (B4, 1), (A4, 1), (Fs4, 2), (E4, 1), (Fs4, 1), (A4, 1), (B4, 1), (A4, 1), (Fs4, 1), (D4, 4)],
    ]
    roots = [50, 47, 50, 45, 50, 47, 45, 50, 47, 52, 47, 45, 50, 47, 45, 50]
    for b, root in enumerate(roots):
        t0 = b * 4 * beat
        mix.add(guqin(root, 3.5 * beat, amp=0.6, vib=0.06, seed=b), t0, -0.3)
        mix.add(guqin(root + 7, 1.6 * beat, amp=0.38, vib=0.04, seed=50 + b), t0 + 2 * beat, -0.3)
        mix.add(pad(root, 4 * beat, amp=0.55), t0, 0.0)
        if 8 <= b < 12:
            for k in range(4):
                m = [root + 12, root + 19, root + 24, root + 19][k]
                mix.add(pipa(m, 0.6 * beat, amp=0.35, seed=200 + b * 4 + k), t0 + k * beat, 0.35)
    t = 0.0
    for p, line in enumerate(phrases):
        if p == 2:
            t = play_line(mix, xiao, line, t, beat, pan=0.2, amp=0.9, legato=0.98, seed=400)
        else:
            t = play_line(mix, pipa, line, t, beat, pan=0.3, amp=0.85, seed=500 + p * 20)
    return mix.render(room=2.6, mix=0.32), seconds


def village_dusk():
    """黃昏：B 羽，58 拍，比白天空。簫唱主旋律，古琴長音墊底、偶爾泛音，琵琶在最後一句輕輕輪指。"""
    bpm = 58
    beat = 60 / bpm
    bars = 16
    seconds = bars * 4 * beat
    mix = Mix(seconds)
    A3, B3, D4, E4, Fs4, A4, B4 = 57, 59, 62, 64, 66, 69, 71
    phrases = [
        [(Fs4, 2), (E4, 1), (D4, 1), (B3, 3), (D4, 1), (E4, 2), (Fs4, 1), (A4, 1), (Fs4, 4)],
        [(A4, 2), (B4, 1), (A4, 1), (Fs4, 2), (E4, 1), (D4, 1), (E4, 1), (D4, 1), (B3, 1), (A3, 1), (B3, 4)],
        [(D4, 2), (E4, 2), (Fs4, 1), (A4, 1), (B4, 1), (A4, 1), (Fs4, 2), (E4, 2), (D4, 4)],
        [(E4, 1), (Fs4, 1), (A4, 2), (Fs4, 1), (E4, 1), (D4, 1), (B3, 1), (D4, 1.5), (E4, 0.5), (D4, 1), (B3, 1), (B3, 4)],
    ]
    roots = [47, 52, 45, 47, 50, 47, 52, 47, 50, 45, 47, 50, 45, 52, 54, 47]
    for b, root in enumerate(roots):
        t0 = b * 4 * beat
        mix.add(guqin(root, 4 * beat, amp=0.55, vib=0.1, seed=b), t0, -0.35)
        mix.add(pad(root, 4 * beat, amp=0.7), t0, 0.0)
        if b % 4 == 3:
            mix.add(guqin(root + 31 if root + 31 < 90 else root + 19, 2.0, amp=0.45, harmonic=True, seed=60 + b), t0 + 2 * beat, 0.45)
    t = 0.0
    for p, line in enumerate(phrases):
        t = play_line(mix, xiao, line, t, beat, pan=0.15, amp=0.95, legato=0.98, seed=700 + p * 20)
    for k, (m, beats) in enumerate([(Fs4, 2), (E4, 2), (D4, 4)]):
        mix.add(pipa(m + 12, beats * beat * 0.9, amp=0.28, tremolo=True, seed=900 + k), (12 * 4 + 4 + k * 2) * beat, 0.45)
    return mix.render(room=3.2, mix=0.4), seconds


def dawn_tension():
    """第二天清晨，燭司進村：低音弦墊兩個相鄰的音慢慢磨，古琴在低音區撥單音，簫偶爾一聲長音，像心跳的框鼓。"""
    bpm = 50
    beat = 60 / bpm
    bars = 12
    seconds = bars * 4 * beat
    mix = Mix(seconds)
    for b in range(bars):
        t0 = b * 4 * beat
        mix.add(pad(35, 4 * beat, amp=1.0), t0, -0.2)
        mix.add(pad(42 if b % 2 == 0 else 40, 4 * beat, amp=0.6), t0, 0.2)
        mix.add(frame_drum(0.55, 62, seed=b), t0, 0.0)
        mix.add(frame_drum(0.35, 62, seed=40 + b), t0 + 0.42 * beat, 0.0)
        line = [(47, 1.5), (None, 0.5), (50, 1), (46, 1)] if b % 4 < 2 else [(47, 2), (52, 1), (50, 1)]
        play_line(mix, guqin, line, t0, beat, pan=-0.35, amp=0.6, seed=100 + b * 5, vib=0.18)
    for k, (bar, m, beats) in enumerate([(2, 71, 6), (5, 69, 5), (8, 74, 6), (10, 71, 7)]):
        mix.add(xiao(m, beats * beat, amp=0.8, seed=300 + k), bar * 4 * beat, 0.3)
    mix.add(gong(0.7, 5.0, seed=1), 0.0, 0.0)
    return mix.render(room=3.6, mix=0.45, peak=0.62), seconds


def drums_piece(bpm, bars, intensity, lead, seed):
    beat = 60 / bpm
    seconds = bars * 4 * beat
    mix = Mix(seconds)
    rng = np.random.default_rng(seed)
    low = [47, 47, 50, 52, 47, 54, 52, 50]
    for b in range(bars):
        t0 = b * 4 * beat
        for pos, a, f in ((0, 1.0, 70), (1.5, 0.55, 90), (2, 0.85, 70), (3.5, 0.5 if intensity > 0.9 else 0.0, 110)):
            if a > 0:
                mix.add(frame_drum(a * intensity, f, seed=b * 10 + int(pos * 2)), t0 + pos * beat, -0.1 if f < 100 else 0.2)
        for k in range(8):
            if k % 2 == 1 and rng.random() < 0.85:
                mix.add(woodblock(0.6 * intensity), t0 + k * 0.5 * beat, 0.4)
        for k in range(8):
            m = low[k] if b % 4 < 2 else low[(k + 3) % 8]
            mix.add(guqin(m, 0.45 * beat, amp=0.5, vib=0.0, seed=b * 8 + k), t0 + k * 0.5 * beat, -0.35)
        if b % 8 == 0:
            mix.add(gong(0.6 * intensity, 4.0, seed=b), t0, 0.0)
    if lead:
        B4, D5, E5, Fs5, A5, B5 = 71, 74, 76, 78, 81, 83
        riff_a = [(B4, 0.5), (D5, 0.5), (E5, 1), (Fs5, 0.5), (E5, 0.5), (D5, 1), (B4, 2), (None, 2)]
        riff_b = [(E5, 0.5), (Fs5, 0.5), (A5, 1), (B5, 1), (A5, 0.5), (Fs5, 0.5), (E5, 2), (D5, 1), (B4, 1)]
        t = 4 * 4 * beat
        while t < seconds - 8 * beat:
            for riff in (riff_a, riff_b):
                for m, beats in riff:
                    if m is not None:
                        trem = beats >= 2
                        mix.add(pipa(m, beats * beat * 0.92, amp=0.75, tremolo=trem, seed=int(t * 10)), t, 0.3)
                    t += beats * beat
            t += 8 * beat
    return mix, seconds


def night_raid():
    """夜襲：96 拍，框鼓和木魚推著走，古琴低音反覆，每八小節一聲鑼；沒有主旋律，緊張但不吵。"""
    mix, seconds = drums_piece(96, 16, 0.85, False, 41)
    beat = 60 / 96
    for k, bar in enumerate([4, 12]):
        mix.add(xiao(78, 6 * beat, amp=0.7, seed=600 + k), bar * 4 * beat, 0.35)
    return mix.render(room=2.2, mix=0.28, peak=0.75), seconds


def battle():
    """戰鬥：116 拍，鼓組加琵琶主題（長音用輪指）。"""
    mix, seconds = drums_piece(116, 24, 1.0, True, 51)
    return mix.render(room=1.8, mix=0.24, peak=0.78), seconds


# ---------------------------------------------------------------- 輸出

def write_ogg(path, lr, quality=5):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    l, r = lr
    tmp = path + ".tmp.wav"
    data = np.stack([l, r], axis=1)
    data = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", str(quality), path], check=True)
    os.remove(tmp)


PIECES = {
    "title": title,
    "village_day": village_day,
    "village_dusk": village_dusk,
    "dawn_tension": dawn_tension,
    "night_raid": night_raid,
    "battle": battle,
}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/audio"
    only = sys.argv[2:] or list(PIECES)
    for name in only:
        lr, seconds = PIECES[name]() if name != "title" else PIECES[name]()
        write_ogg(os.path.join(out, "music", name + ".ogg"), lr)
        print("wrote music/%s.ogg  %.1f 秒" % (name, seconds))


if __name__ == "__main__":
    main()

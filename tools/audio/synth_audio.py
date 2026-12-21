#!/usr/bin/env python3
"""《燈下歸》試玩版的聲音：全部用程式合成（撥弦用 Karplus–Strong，鼓和海浪用濾過的雜訊），
不取用任何外部錄音，所以沒有授權問題；本專案把這些檔案以 CC0 釋出。
之後換成正式錄音時，把 data/audio/audio.json 指到新檔案就好。

用法：python3 tools/audio/synth_audio.py <輸出資料夾>（預設 assets/audio）
需要 numpy 和 ffmpeg（把 wav 轉成 ogg）。同一個種子每次產生一樣的檔案。
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
RNG = np.random.default_rng(1221)

# 五聲音階（宮商角徵羽）。以 D 為宮：D E F# A B
def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12.0)

GONG_D = [62, 64, 66, 69, 71]          # D4 E4 F#4 A4 B4
def scale(base_list, octave_shift=0):
    return [m + 12 * octave_shift for m in base_list]


# ---------------------------------------------------------------- 基本音色

def pluck(freq, seconds, decay=0.996, bright=0.5, amp=1.0):
    """撥弦（古箏、琵琶的感覺）：Karplus–Strong，一個週期一個週期向量化地算。"""
    n = int(seconds * SR)
    period = max(2, int(SR / freq))
    out = np.zeros(n + period + 1)
    burst = RNG.uniform(-1, 1, period)
    # 撥弦位置：用短的低通讓起音不要太刺
    burst = np.convolve(burst, np.ones(3) / 3, mode="same")
    out[:period] = burst
    i = period
    while i < n + period:
        j = min(i + period, n + period)
        prev = out[i - period:j - period]
        prev2 = out[i - period - 1:j - period - 1] if i - period - 1 >= 0 else np.concatenate(([0.0], out[:j - period - 1]))
        out[i:j] = decay * (bright * prev + (1 - bright) * prev2)
        i = j
    y = out[:n]
    # 起音的「指甲」聲
    click = RNG.uniform(-1, 1, int(0.004 * SR)) * np.linspace(1, 0, int(0.004 * SR)) * 0.3
    y[:click.size] += click
    env = np.minimum(1.0, np.linspace(0, 40, n))  # 很快的起音
    return y * env * amp


def sine(freq, seconds, amp=1.0, vibrato=0.0, vib_rate=5.0):
    t = np.arange(int(seconds * SR)) / SR
    phase = 2 * np.pi * freq * t + vibrato * np.sin(2 * np.pi * vib_rate * t) * freq / vib_rate * 0.01
    return np.sin(phase) * amp


def flute(freq, seconds, amp=1.0):
    """笛子：正弦加一點二倍音、慢慢加深的顫音和氣聲。"""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.6)
    phase = 2 * np.pi * freq * np.cumsum(vib) / SR
    y = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.05 * np.sin(3 * phase)
    breath = shaped_noise(n, low=freq * 0.8, high=freq * 4) * 0.12
    env = np.minimum(1, t / 0.12) * np.minimum(1, (seconds - t) / 0.25).clip(0, 1)
    return (y + breath) * env * amp


def drum(seconds=0.6, f0=110.0, f1=48.0, amp=1.0, noise=0.25):
    """低音鼓：頻率往下滑的正弦加一點雜訊的鼓皮聲。"""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    freq = f1 + (f0 - f1) * np.exp(-t / 0.05)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t / 0.18)
    skin = shaped_noise(n, 200, 3000) * np.exp(-t / 0.02) * noise
    return (body + skin) * amp


def shaped_noise(n, low=20.0, high=20000.0, tilt=0.0):
    """用 FFT 做的帶通雜訊；tilt > 0 讓低頻多一點（越大越像海浪的轟聲）。"""
    spec = np.fft.rfft(RNG.normal(0, 1, n))
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = ((f >= low) & (f <= high)).astype(float)
    # 邊緣做平滑，避免振鈴
    mask = np.convolve(mask, np.hanning(31) / np.hanning(31).sum(), mode="same")
    if tilt:
        mask = mask / np.maximum(f, 20) ** tilt
    y = np.fft.irfft(spec * mask, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def reverb(y, seconds=1.6, mix=0.25, wrap=False):
    """FFT 卷積的簡單殘響：衰減的雜訊當脈衝響應。wrap=True 時把尾巴繞回開頭，循環播放時接得起來。"""
    ir_n = int(seconds * SR)
    t = np.arange(ir_n) / SR
    ir = RNG.normal(0, 1, ir_n) * np.exp(-t / (seconds / 5))
    ir = np.convolve(ir, np.ones(8) / 8, mode="same")  # 稍微暗一點
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(y.size + ir_n)))
    wet = np.fft.irfft(np.fft.rfft(y, size) * np.fft.rfft(ir, size), size)[: y.size + ir_n]
    if wrap:
        tail = wet[y.size:]
        wet = wet[: y.size].copy()
        wet[: tail.size] += tail[: y.size]
    else:
        wet = wet[: y.size]
    return y * (1 - mix) + wet * mix * 3


def place(buf, sound, at_seconds, wrap=True):
    i = int(at_seconds * SR)
    if wrap:
        idx = (np.arange(sound.size) + i) % buf.size
        np.add.at(buf, idx, sound)
    else:
        if i >= buf.size:
            return
        end = min(buf.size, i + sound.size)
        buf[i:end] += sound[: end - i]


def normalize(y, peak=0.8):
    return y / (np.max(np.abs(y)) + 1e-9) * peak


def fade(y, fin=0.005, fout=0.02):
    n_in, n_out = int(fin * SR), int(fout * SR)
    y = y.copy()
    if n_in:
        y[:n_in] *= np.linspace(0, 1, n_in)
    if n_out:
        y[-n_out:] *= np.linspace(1, 0, n_out)
    return y


# ---------------------------------------------------------------- 曲子

def phrase_notes(rng, scale_notes, length, start=2):
    """在五聲音階上隨機走一段旋律：大多走一步，偶爾跳兩步，結尾回到宮或徵。"""
    idx = start
    out = []
    for k in range(length):
        step = rng.choice([-1, 1, -1, 1, 2, -2, 0])
        idx = int(np.clip(idx + step, 0, len(scale_notes) - 1))
        out.append(scale_notes[idx])
    out[-1] = scale_notes[0] if rng.random() < 0.5 else scale_notes[3 % len(scale_notes)]
    return out


def music_village(seconds, bpm, seed, mode_shift=0, sparse=0.0, dusk=False):
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    buf = np.zeros(int(seconds * SR))
    mel_scale = scale(GONG_D, 0) + scale(GONG_D, 1)[:3]
    if dusk:
        # 羽調：以 B 為主（B D E F# A），聽起來比較安靜、有一點愁
        mel_scale = [59, 62, 64, 66, 69, 71, 74, 76]
    bars = int(seconds / (beat * 4))
    for bar in range(bars):
        t0 = bar * beat * 4
        root = mel_scale[0] - 12
        # 低音：每小節第一拍撥一聲，第三拍撥五度
        place(buf, pluck(hz(root), 3.0, decay=0.998, bright=0.3, amp=0.55), t0)
        place(buf, pluck(hz(root + 7), 2.0, decay=0.997, bright=0.3, amp=0.35), t0 + beat * 2)
        # 旋律：一小節四到六個音，有時休息
        if rng.random() < sparse:
            continue
        notes = phrase_notes(rng, mel_scale, rng.integers(3, 6), start=rng.integers(1, 5))
        times = sorted(rng.choice(np.arange(8) * 0.5, size=len(notes), replace=False))
        for m, tb in zip(notes, times):
            amp = 0.5 + 0.2 * rng.random()
            place(buf, pluck(hz(m), 2.5, decay=0.9965, bright=0.55, amp=amp), t0 + tb * beat)
            # 古箏的「按音」：偶爾在後面輕輕補一個高一度的回音
            if rng.random() < 0.2:
                place(buf, pluck(hz(m + 12), 1.2, decay=0.993, amp=amp * 0.25), t0 + tb * beat + beat * 0.25)
    y = reverb(buf, 2.2, 0.32, wrap=True)
    return normalize(y, 0.7)


def music_title(seconds, seed):
    rng = np.random.default_rng(seed)
    bpm = 58
    beat = 60.0 / bpm
    buf = np.zeros(int(seconds * SR))
    arp = [50, 57, 62, 66, 69, 66, 62, 57]  # D3 A3 D4 F#4 A4 ...
    bars = int(seconds / (beat * 4))
    for bar in range(bars):
        t0 = bar * beat * 4
        chord = arp if bar % 4 != 2 else [47, 54, 59, 62, 66, 62, 59, 54]  # 第三小節換到 B
        for k, m in enumerate(chord):
            place(buf, pluck(hz(m), 2.5, decay=0.997, bright=0.45, amp=0.28), t0 + k * beat * 0.5)
    # 笛子旋律：兩句，每句四小節
    flute_scale = [74, 76, 78, 81, 83, 86]
    t = beat * 4 * 2
    while t < seconds - beat * 6:
        notes = phrase_notes(rng, flute_scale, 5, start=2)
        durs = rng.choice([1.0, 1.5, 2.0, 1.0, 3.0], size=len(notes))
        for m, d in zip(notes, durs):
            place(buf, flute(hz(m), d * beat * 0.95, amp=0.22), t)
            t += d * beat
        t += beat * rng.choice([4, 6, 8])
    y = reverb(buf, 2.8, 0.38, wrap=True)
    return normalize(y, 0.65)


def music_drums(seconds, bpm, seed, intensity=1.0, melody=True, lead=False):
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    buf = np.zeros(int(seconds * SR))
    bars = int(seconds / (beat * 4))
    low = [47, 50, 52, 54, 57]  # B2 D3 E3 F#3 A3（羽調）
    for bar in range(bars):
        t0 = bar * beat * 4
        # 大鼓：一、三拍；強度高時加切分
        for b in (0, 2):
            place(buf, drum(0.7, 95, 45, amp=0.9 * intensity), t0 + b * beat)
        if intensity > 0.9:
            place(buf, drum(0.5, 120, 60, amp=0.5), t0 + 3.5 * beat)
        if bar % 2 == 1:
            place(buf, drum(0.4, 180, 90, amp=0.45, noise=0.5), t0 + 1.5 * beat)
        # 小鼓邊（木魚般的喀）：反拍
        for k in range(8):
            if k % 2 == 1 and rng.random() < 0.8:
                tick = shaped_noise(int(0.05 * SR), 1500, 5000) * np.exp(-np.arange(int(0.05 * SR)) / (0.008 * SR)) * 0.18 * intensity
                place(buf, tick, t0 + k * beat * 0.5)
        if melody:
            # 低音弦的反覆音型
            pattern = [low[0], low[0], low[2], low[1]] if bar % 4 < 2 else [low[0], low[3], low[2], low[4]]
            for k, m in enumerate(pattern):
                place(buf, pluck(hz(m), 1.2, decay=0.994, bright=0.35, amp=0.5), t0 + k * beat)
        if lead and bar % 2 == 0:
            notes = phrase_notes(rng, [71, 74, 76, 78, 81, 83], 6, start=2)
            for k, m in enumerate(notes):
                place(buf, pluck(hz(m), 1.0, decay=0.993, bright=0.6, amp=0.32), t0 + k * beat * 0.5 + beat * 4)
    y = reverb(buf, 1.4, 0.2, wrap=True)
    return normalize(y, 0.75)


def music_tension(seconds, seed):
    rng = np.random.default_rng(seed)
    buf = np.zeros(int(seconds * SR))
    n = buf.size
    t = np.arange(n) / SR
    # 低沉的持續音：兩個差一點點的音，慢慢起伏
    drone = (np.sin(2 * np.pi * hz(38) * t) + 0.6 * np.sin(2 * np.pi * hz(45) * 1.003 * t)) * (0.5 + 0.3 * np.sin(2 * np.pi * t / seconds * 2))
    buf += drone * 0.35
    beat = 60.0 / 52
    k = 0.0
    while k < seconds - 1:
        m = rng.choice([47, 50, 52, 46])
        place(buf, pluck(hz(m), 3.0, decay=0.997, bright=0.3, amp=0.5), k)
        if rng.random() < 0.4:
            place(buf, drum(0.8, 70, 40, amp=0.4, noise=0.1), k + beat)
        k += beat * rng.choice([2, 3, 4])
    y = reverb(buf, 3.0, 0.4, wrap=True)
    return normalize(y, 0.6)


# ---------------------------------------------------------------- 環境音

def waves(seconds, seed, strength=1.0):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    base = shaped_noise(n, 40, 3000, tilt=0.6) * 0.45
    out = base.copy()
    t = 0.0
    while t < seconds:
        length = rng.uniform(5.0, 8.0)
        m = int(length * SR)
        x = np.linspace(0, 1, m)
        env = np.sin(np.pi * x) ** 2 * (x < 0.55) + (np.sin(np.pi * x) ** 2) * np.exp(-(x - 0.55) * 4) * (x >= 0.55)
        surf = shaped_noise(m, 150, 9000, tilt=0.35) * env * rng.uniform(0.6, 1.0)
        place(out, surf, t)
        t += rng.uniform(3.5, 6.0)
    return out * strength


def gull(rng):
    """遠處的海鷗：一聲往下滑的「咿呀」，有一點粗糙的泛音。"""
    d = rng.uniform(0.25, 0.4)
    n = int(d * SR)
    x = np.linspace(0, 1, n)
    f = 1500 + 900 * np.sin(np.pi * x * 0.9) - 500 * x
    phase = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(phase) + 0.5 * np.sin(2 * phase) + 0.25 * np.sin(3 * phase)
    y *= (1 + 0.4 * np.sin(2 * np.pi * 38 * x * d))  # 喉音的粗糙
    env = np.minimum(1, x / 0.08) * np.exp(-x * 2.5)
    return y * env


def amb_harbor_day(seconds, seed):
    rng = np.random.default_rng(seed)
    y = waves(seconds, seed)
    gulls = np.zeros_like(y)
    t = rng.uniform(1, 4)
    while t < seconds - 2:
        for k in range(rng.integers(1, 4)):
            place(gulls, gull(rng) * rng.uniform(0.05, 0.11), t + k * rng.uniform(0.35, 0.6))
        t += rng.uniform(6, 14)
    y = y + reverb(gulls, 1.8, 0.5, wrap=True)
    return normalize(y, 0.55)


def amb_harbor_night(seconds, seed):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    y = waves(seconds, seed + 1, 0.7)
    wind = shaped_noise(n, 200, 1200, tilt=0.4) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0 + 1)) * 0.25
    crickets = np.zeros(n)
    k = 0.0
    while k < seconds - 1:
        f = rng.uniform(4200, 4800)
        for p in range(3):
            m = int(0.03 * SR)
            x = np.arange(m) / SR
            chirp = np.sin(2 * np.pi * f * x) * np.sin(np.pi * x / 0.03)
            place(crickets, chirp * 0.03, k + p * 0.06)
        k += rng.uniform(0.6, 1.6)
    return normalize(y + wind + crickets, 0.5)


def amb_indoor(seconds, seed):
    n = int(seconds * SR)
    room = shaped_noise(n, 60, 500, tilt=0.5) * 0.25
    outside = waves(seconds, seed, 0.35)
    # 牆擋住高頻：外面的浪再過一次低通
    outside = np.fft.irfft(np.fft.rfft(outside) * (np.fft.rfftfreq(n, 1 / SR) < 600), n)
    return normalize(room + outside, 0.35)


# ---------------------------------------------------------------- 音效

def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def sfx_all():
    rng = np.random.default_rng(7)
    out = {}
    n = int(0.06 * SR)
    out["ui_move"] = fade(shaped_noise(n, 900, 3000) * env_exp(n, 0.01) * 0.5 + sine(1250, 0.06, 0.25) * env_exp(n, 0.015))
    out["ui_confirm"] = fade(np.concatenate([pluck(hz(74), 0.12, amp=0.6), pluck(hz(81), 0.45, decay=0.995, amp=0.6)]), fout=0.1)
    out["ui_cancel"] = fade(pluck(hz(62), 0.35, decay=0.993, bright=0.4, amp=0.6), fout=0.1)
    n = int(0.035 * SR)
    out["type"] = fade(shaped_noise(n, 1200, 4000) * env_exp(n, 0.006) * 0.35)
    n = int(0.08 * SR)
    out["step"] = fade(shaped_noise(n, 80, 900, tilt=0.3) * env_exp(n, 0.02) * 0.6)
    # 揮刀：往上掃的帶通雜訊
    n = int(0.28 * SR)
    x = np.linspace(0, 1, n)
    swoosh = np.zeros(n)
    for k in range(6):
        seg = slice(int(k * n / 6), int((k + 1) * n / 6))
        lo = 600 + k * 500
        swoosh[seg] = shaped_noise(n, lo, lo * 3)[seg]
    out["swing"] = fade(swoosh * np.sin(np.pi * x) ** 1.5 * 0.7)
    out["miss"] = fade(swoosh[::-1] * np.sin(np.pi * x) ** 2 * 0.4)
    # 命中：低的悶響加短促的雜訊
    hit = drum(0.25, 160, 70, amp=0.8, noise=0.6)
    n = int(0.25 * SR)
    hit += shaped_noise(n, 800, 5000) * env_exp(n, 0.015) * 0.5
    out["hit"] = fade(hit)
    # 暴擊：命中加金屬的嗡鳴
    n = int(0.6 * SR)
    ring = sum(np.sin(2 * np.pi * f * np.arange(n) / SR) * a for f, a in [(1320, 0.5), (2170, 0.3), (3550, 0.2)]) * env_exp(n, 0.12)
    crit = np.zeros(n)
    crit[: hit.size] += hit * 1.1
    out["crit"] = fade(crit + ring * 0.35)
    # 格擋：刀碰刀，短促的不和諧泛音
    n = int(0.35 * SR)
    clang = sum(np.sin(2 * np.pi * f * np.arange(n) / SR) * a for f, a in [(980, 0.5), (1610, 0.4), (2790, 0.3), (4100, 0.2)]) * env_exp(n, 0.06)
    clang += shaped_noise(n, 2000, 8000) * env_exp(n, 0.008) * 0.6
    out["block"] = fade(clang * 0.6)
    # 倒地：身體落地的悶聲加一點塵土
    thud = drum(0.5, 90, 40, amp=0.9, noise=0.3)
    n = thud.size
    thud += shaped_noise(n, 300, 2500, tilt=0.2) * env_exp(n, 0.08) * 0.25
    out["fall"] = fade(thud)
    # 金創藥：往上的五聲音階小鈴
    chime = np.zeros(int(0.9 * SR))
    for k, m in enumerate([74, 78, 81, 86]):
        place(chime, sine(hz(m), 0.6, 0.25) * env_exp(int(0.6 * SR), 0.2), k * 0.08, wrap=False)
    out["heal"] = fade(chime, fout=0.1)
    # 竹哨：短促、帶氣聲的兩聲
    whistle = np.zeros(int(1.0 * SR))
    for k in range(2):
        w = flute(2350, 0.32, amp=0.5)
        place(whistle, w, k * 0.45, wrap=False)
    out["whistle"] = fade(whistle)
    # 附身：低沉往上滑的嗡聲加閃爍的高音
    n = int(1.1 * SR)
    x = np.linspace(0, 1, n)
    f = 110 + 220 * x ** 2
    hum = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x)
    shimmer = shaped_noise(n, 4000, 9000) * (np.sin(2 * np.pi * 9 * x * 1.1) > 0.6) * 0.15 * x
    out["possess"] = fade(hum * 0.5 + shimmer)
    n = int(0.5 * SR)
    out["door"] = fade(shaped_noise(n, 100, 700, tilt=0.3) * env_exp(n, 0.1) * 0.5 + drum(0.3, 120, 80, amp=0.3)[:n] if n <= drum(0.3).size else shaped_noise(n, 100, 700, tilt=0.3) * env_exp(n, 0.1) * 0.5)
    out.update(story_sfx())
    return {k: normalize(v, 0.7) for k, v in out.items()}


def story_sfx():
    """劇本演出用的音效（data/events 裡 direct: sound 的 id）。"""
    rng = np.random.default_rng(17)
    out = {}
    # 刀出鞘：往上刮的金屬摩擦，最後一聲輕響
    n = int(0.55 * SR)
    x = np.linspace(0, 1, n)
    scrape = np.zeros(n)
    for k in range(8):
        seg = slice(int(k * n / 8), int((k + 1) * n / 8))
        lo = 1800 + k * 500
        scrape[seg] = shaped_noise(n, lo, lo * 2.2)[seg]
    scrape *= np.minimum(1, x / 0.1) * (1 - x) ** 0.5 * 0.6
    m = int(0.5 * SR)
    ring = sum(np.sin(2 * np.pi * f * np.arange(m) / SR) * a for f, a in [(2600, 0.4), (4150, 0.25)]) * env_exp(m, 0.12) * 0.4
    blade = np.zeros(n + m)
    blade[:n] += scrape
    blade[int(0.42 * SR):int(0.42 * SR) + m] += ring
    out["blade_draw"] = fade(blade)
    # 貓叫：音高先升後降，帶鼻音的泛音
    n = int(0.7 * SR)
    x = np.linspace(0, 1, n)
    f = 520 + 330 * np.sin(np.pi * np.minimum(1, x * 1.25)) - 120 * x
    phase = 2 * np.pi * np.cumsum(f) / SR
    meow = np.sin(phase) + 0.6 * np.sin(2 * phase) + 0.35 * np.sin(3 * phase) + 0.15 * np.sin(4 * phase)
    meow *= np.minimum(1, x / 0.08) * np.minimum(1, (1 - x) / 0.3)
    out["cat_meow"] = fade(meow * 0.5)
    # 布包打開：幾陣窸窣
    n = int(0.9 * SR)
    rustle = np.zeros(n)
    for k in range(5):
        m = int(rng.uniform(0.08, 0.18) * SR)
        burst = shaped_noise(m, 1500, 7000) * np.hanning(m) * rng.uniform(0.3, 0.6)
        place(rustle, burst, rng.uniform(0, 0.75), wrap=False)
    out["cloth_unwrap"] = fade(rustle)
    # 燈市人聲、鼓樂、爆竹：好幾層忽大忽小的人聲帶，加遠處的鼓和零星的爆竹
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    crowd = np.zeros(n)
    for k in range(6):
        band = shaped_noise(n, 250 + k * 120, 900 + k * 250)
        crowd += band * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(1.5, 4.0) * t + rng.uniform(0, 6))) * 0.18
    for k in range(8):
        place(crowd, drum(0.4, 140, 70, amp=0.35), k * 0.5, wrap=False)
    for k in range(10):
        m = int(0.05 * SR)
        place(crowd, shaped_noise(m, 1000, 8000) * env_exp(m, 0.008) * rng.uniform(0.4, 0.8), rng.uniform(0.2, 3.8), wrap=False)
    out["crowd_festival"] = fade(reverb(crowd, 1.2, 0.3), 0.3, 0.6)
    # 遠處騷動、尖叫：高一點、更亂的人聲，偶爾有拉高的叫聲
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    chaos = np.zeros(n)
    for k in range(5):
        chaos += shaped_noise(n, 400 + k * 200, 1600 + k * 300) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * rng.uniform(2, 6) * t))) * 0.15
    for k in range(5):
        m = int(rng.uniform(0.4, 0.7) * SR)
        xx = np.linspace(0, 1, m)
        ff = 700 + 500 * np.sin(np.pi * xx) + rng.uniform(-100, 100)
        cry = (np.sin(2 * np.pi * np.cumsum(ff) / SR) + 0.4 * shaped_noise(m, 800, 3000)) * np.sin(np.pi * xx) * 0.12
        place(chaos, cry, rng.uniform(0, 2.3), wrap=False)
    out["crowd_scream"] = fade(reverb(chaos, 1.6, 0.4), 0.3, 0.8)
    # 後門一開一關：木頭吱呀加關門的悶響
    n = int(0.7 * SR)
    x = np.linspace(0, 1, n)
    creak_f = 260 + 120 * x + 30 * np.sin(2 * np.pi * 7 * x)
    creak = np.sin(2 * np.pi * np.cumsum(creak_f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * x))) * np.sin(np.pi * x) * 0.3
    door = np.zeros(int(1.3 * SR))
    place(door, creak, 0.0, wrap=False)
    place(door, drum(0.4, 130, 70, amp=0.7, noise=0.5), 0.85, wrap=False)
    out["door_back"] = fade(door)
    # 馬蹄聲由遠而近：三匹馬的四拍蹄聲，越來越大聲
    n = int(4.0 * SR)
    hooves = np.zeros(n)
    for horse in range(3):
        offset = horse * 0.11
        t = 0.0
        while t < 3.8:
            for k, dt in enumerate([0.0, 0.09, 0.2, 0.27]):
                m = int(0.06 * SR)
                clop = shaped_noise(m, 300, 2500) * env_exp(m, 0.012) + drum(0.06, 200, 120, amp=0.5, noise=0.0)[:m]
                place(hooves, clop * (0.15 + 0.85 * (t / 3.8) ** 1.5), t + dt + offset, wrap=False)
            t += 0.42
    out["hooves"] = fade(hooves, 0.05, 0.3)
    # 號角：低沉的銅號，慢慢起音
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    f0 = 155 * (1 + 0.004 * np.sin(2 * np.pi * 4.5 * t))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    horn = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 9))
    horn *= np.minimum(1, t / 0.35) * np.minimum(1, (2.6 - t) / 0.6)
    out["horn"] = fade(reverb(horn * 0.25, 2.5, 0.45), 0.05, 0.3)
    # 水聲淹過一切：一大片往上湧、再變悶的水聲
    n = int(3.0 * SR)
    x = np.linspace(0, 1, n)
    rush = shaped_noise(n, 60, 5000, tilt=0.4) * np.minimum(1, x / 0.25)
    muffled = np.fft.irfft(np.fft.rfft(rush) * (np.fft.rfftfreq(n, 1 / SR) < 500), n)
    rush = rush * (1 - x) + muffled * x * 2.5
    out["water_rush"] = fade(rush * 0.6, 0.05, 0.5)
    # 竹哨一長一短
    whistle = np.zeros(int(1.8 * SR))
    place(whistle, flute(2350, 0.9, amp=0.5), 0.0, wrap=False)
    place(whistle, flute(2350, 0.25, amp=0.5), 1.15, wrap=False)
    out["whistle_long_short"] = fade(whistle)
    return out


# ---------------------------------------------------------------- 輸出

def write_ogg(path, y, quality=4):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp.wav"
    data = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", str(quality), path], check=True)
    os.remove(tmp)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/audio"
    jobs = {
        "music/title.ogg": lambda: music_title(66.0, 11),
        "music/village_day.ogg": lambda: music_village(64.0, 66, 21),
        "music/village_dusk.ogg": lambda: music_village(72.0, 56, 22, sparse=0.35, dusk=True),
        "music/dawn_tension.ogg": lambda: music_tension(48.0, 31),
        "music/night_raid.ogg": lambda: music_drums(40.0, 96, 41, intensity=0.85),
        "music/battle.ogg": lambda: music_drums(48.0, 116, 51, intensity=1.0, lead=True),
        "ambience/harbor_day.ogg": lambda: amb_harbor_day(45.0, 61),
        "ambience/harbor_night.ogg": lambda: amb_harbor_night(45.0, 62),
        "ambience/indoor.ogg": lambda: amb_indoor(30.0, 63),
    }
    for rel, make in jobs.items():
        write_ogg(os.path.join(out, rel), make())
        print("wrote", rel)
    for name, y in sfx_all().items():
        write_ogg(os.path.join(out, "sfx", name + ".ogg"), y, quality=5)
        print("wrote sfx", name)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sáng tác nhạc nền ORIGINAL 100% offline cho XỨ MỰC (ST1M).

Quy trình 3 bước tự động (cùng phương pháp với bộ công cụ compose_bgm.py):
  1. Python thuần viết nốt → file MIDI (.mid) — có 3 phong cách
     investigation / disaster / storytime (mỗi seed ra giai điệu khác)
     và bản dàn dựng riêng `episode` bám đúng 19 shot của Tập 01 (56s).
  2. FluidSynth 2.6.4 + GeneralUser-GS.sf2 (31 MB, đặt trong soundfonts/)
     đánh ra tiếng nhạc cụ thật (Grand Piano, Cello, Strings, Tremolo Strings,
     Music Box, Celesta, Tubular Bells, Choir Oohs, Harp, Timpani, Contrabass,
     Woodblock, trống...).
  3. FFmpeg: highpass + aecho (không gian) + afade + chuẩn hoá −14 LUFS
     → .wav (48 kHz stereo, dùng trộn phim) + .mp3 192k
     lưu tại 08-am-thanh/music/original/.

Chạy:
  python3 compose_bgm.py                              # Tập 01 (episode, 56s)
  python3 compose_bgm.py --theme investigation --seed 3 --duration 56
  python3 compose_bgm.py --theme disaster --seed 7 --duration 56
  python3 compose_bgm.py --theme storytime --seed 11 --duration 56
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOUNDFONT = HERE / "soundfonts" / "GeneralUser-GS.sf2"
OUT_DIR = HERE / "music" / "original"
MIDI_DIR = HERE / "music" / "midi"
TMP_DIR = Path("/data/user/0/ai.antigem/files/usr/tmp/opencode")

FF = "ffmpeg"
FP = "ffprobe"
SR = 48000
PPQ = 480                     # 1 giây = 480 tick (tempo hằng 60 BPM = 1.000.000 µs/beat)
US_PER_BEAT = 1_000_000
TARGET_LUFS = -14.0
TARGET_TP = -1.5


def sec(x: float) -> int:
    return int(round(x * PPQ))


def dur(x: float) -> int:
    return max(1, int(round(x * PPQ)))


class Track:
    """Một kênh MIDI (mỗi nhạc cụ 1 channel riêng, trống ở channel 9)."""

    def __init__(self, channel: int, program: int | None = None, volume: int = 100,
                 reverb: int = 70, pan: int = 64, chorus: int = 0, expression: int = 127):
        self.ch = channel & 0x0F
        self.events: list[tuple[int, bytes]] = []
        if program is not None:
            self.events.append((0, bytes([0xC0 | self.ch, program & 0x7F])))
        for cc, val in ((7, volume), (10, pan), (91, reverb), (93, chorus), (11, expression)):
            self.cc(0.0, cc, val)

    def cc(self, t: float, cc: int, val: float) -> None:
        v = int(max(0, min(127, round(val))))
        self.events.append((sec(t), bytes([0xB0 | self.ch, cc & 0x7F, v])))

    def curve(self, t0: float, t1: float, cc: int, v0: float, v1: float, steps: int = 24) -> None:
        if t1 <= t0:
            self.cc(t1, cc, v1)
            return
        for i in range(steps + 1):
            u = i / steps
            self.cc(t0 + (t1 - t0) * u, cc, v0 + (v1 - v0) * u)

    def note(self, t0: float, d: float, pitch: int, vel: int) -> None:
        p = int(max(0, min(127, round(pitch))))
        v = int(max(1, min(127, round(vel))))
        self.events.append((sec(t0), bytes([0x90 | self.ch, p, v])))
        self.events.append((sec(t0) + dur(max(0.015, d)), bytes([0x80 | self.ch, p, 0])))

    def to_bytes(self) -> bytes:
        ev = sorted(self.events, key=lambda e: (e[0], 0 if (e[1][0] & 0xF0) == 0x80 else 1))
        raw = bytearray()
        prev = 0
        for tick, msg in ev:
            raw.extend(_var_len(max(0, tick - prev)))
            raw.extend(msg)
            prev = tick
        raw.extend(b"\x00\xFF\x2F\x00")
        return b"MTrk" + struct.pack(">I", len(raw)) + bytes(raw)


def _var_len(val: int) -> bytes:
    buf = [val & 0x7F]
    val >>= 7
    while val:
        buf.append((val & 0x7F) | 0x80)
        val >>= 7
    buf.reverse()
    return bytes(buf)


def write_midi(tracks: list[Track], out_path: Path) -> None:
    meta = Track(15)  # chỉ chứa tempo + tên track, không phát nốt
    meta.events = [
        (0, b"\xFF\x03" + bytes([len("XU MUC")]) + b"XU MUC"),
        (0, b"\xFF\x51\x03" + US_PER_BEAT.to_bytes(3, "big")),
    ]
    all_tracks = [meta] + tracks
    out = bytearray(b"MThd" + struct.pack(">IHHH", 6, 1, len(all_tracks), PPQ))
    for tr in all_tracks:
        out.extend(tr.to_bytes())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(bytes(out))


# ============================================================ nhạc cụ dùng chung
PROGRESSIONS = [
    # Am – F – Dm – E (trinh thám tối)
    [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (50, [50, 53, 57, 62]), (52, [52, 56, 59, 64])],
    # Dm – Bb – Gm – A (kịch tính)
    [(50, [50, 53, 57, 62]), (46, [46, 50, 53, 58]), (43, [43, 46, 50, 55]), (45, [45, 49, 52, 57])],
    # Em – C – Am – B7 (u ám ma mị)
    [(52, [52, 55, 59, 64]), (48, [48, 52, 55, 60]), (45, [45, 48, 52, 57]), (47, [47, 51, 54, 57])],
]


# ============================================================ 3 phong cách
def build_investigation(duration_sec: float, seed: int) -> list[Track]:
    """96 BPM — điều tra: piano dạo hợp âm thứ + cello trầm + chuông nhà thờ + gõ đồng hồ."""
    rng = random.Random(seed)
    bpm = 96
    beat = 60.0 / bpm
    bars = max(2, int(duration_sec / (4 * beat)))
    prog = PROGRESSIONS[seed % len(PROGRESSIONS)]

    piano = Track(0, 0, volume=104, reverb=88, pan=52)
    cello = Track(1, 42, volume=102, reverb=78, pan=60)
    bells = Track(2, 14, volume=78, reverb=100, pan=66)
    timp = Track(3, 47, volume=104, reverb=82, pan=60)
    drums = Track(9, None, volume=88, reverb=84)

    for bar in range(bars):
        t0 = bar * 4 * beat
        if t0 > duration_sec:
            break
        root, chord = prog[bar % len(prog)]
        intense = bar >= 2
        arp = [0, 2, 1, 3, 2, 3, 1, 2]
        for step, idx in enumerate(arp):
            t = t0 + step * 0.5 * beat
            if t >= duration_sec - 0.05:
                break
            p = chord[idx % len(chord)] + (12 if step in (3, 7) and intense and rng.random() < 0.33 else 0)
            vel = rng.randint(66, 86) if step % 2 == 0 else rng.randint(50, 66)
            piano.note(t, 0.85 * beat, p, vel)
        cello.note(t0, min(3.8 * beat, duration_sec - t0), root - 12, 90 if intense else 74)
        if intense and t0 + 3.7 * beat < duration_sec:
            cello.note(t0, min(3.8 * beat, duration_sec - t0), chord[1], 60)
        base = root - 24 if root - 24 >= 36 else root - 12
        timp.note(t0, 0.85 * beat, base, 92 if bar % 2 == 0 else 78)
        if intense and t0 + 2.0 * beat < duration_sec:
            timp.note(t0 + 2.0 * beat, 0.7 * beat, base, 68)
        if bar % 2 == 0:
            bells.note(t0, min(3.2 * beat, duration_sec - t0), chord[2] + 12, 64)
        for k in range(8):
            t = t0 + k * 0.5 * beat
            if t >= duration_sec - 0.04:
                break
            if k % 2 == 0:
                drums.note(t, 0.12, 76 if k == 0 else 77, 78 if k == 0 else 58)
            elif intense:
                drums.note(t, 0.1, 42, 42)
    return [piano, cello, bells, timp, drums]


def build_disaster(duration_sec: float, seed: int) -> list[Track]:
    """108 BPM — dồn dập kịch tính: dàn dây tremolo + contrabass + timpani + piano giật."""
    rng = random.Random(seed)
    bpm = 108
    beat = 60.0 / bpm
    bars = max(2, int(duration_sec / (4 * beat)))
    prog = PROGRESSIONS[(seed + 1) % len(PROGRESSIONS)]

    strings = Track(0, 48, volume=94, reverb=92, pan=64)
    bass = Track(1, 43, volume=108, reverb=74, pan=64)
    piano = Track(2, 0, volume=104, reverb=88, pan=54)
    timp = Track(3, 47, volume=110, reverb=82, pan=60)
    drums = Track(9, None, volume=92, reverb=84)

    for bar in range(bars):
        t0 = bar * 4 * beat
        if t0 >= duration_sec:
            break
        root, chord = prog[bar % len(prog)]
        for step in range(8):
            t = t0 + step * 0.5 * beat
            if t >= duration_sec - 0.05:
                break
            accent = 92 if step in (0, 3, 6) else 66
            strings.note(t, 0.42 * beat, chord[step % 3] + (12 if step >= 4 else 0), accent + rng.randint(-5, 5))
        bass.note(t0, min(1.8 * beat, duration_sec - t0), root - 12, 98)
        if t0 + 2.0 * beat < duration_sec:
            bass.note(t0 + 2.0 * beat, min(1.8 * beat, duration_sec - t0 - 2.0 * beat), root - 12, 86)
        base = root - 24 if root - 24 >= 36 else root - 12
        timp.note(t0, 1.15 * beat, base, 106)
        if bar % 2 == 1 and t0 + 3.0 * beat < duration_sec:
            timp.note(t0 + 3.0 * beat, 0.75 * beat, base, 84)
        if t0 + 1.5 * beat < duration_sec:
            piano.note(t0, min(1.4 * beat, duration_sec - t0), chord[3] + 12, 84)
            piano.note(t0 + 1.5 * beat, min(1.4 * beat, duration_sec - t0 - 1.5 * beat), chord[2] + 12, 74)
        for k in range(8):
            t = t0 + k * 0.5 * beat
            if t >= duration_sec - 0.04:
                break
            drums.note(t, 0.13, 76 if k % 2 == 0 else 42, 74 if k % 2 == 0 else 50)
            if k in (0, 4):
                drums.note(t, 0.35, 41, 88)
    return [strings, bass, piano, timp, drums]


def build_storytime(duration_sec: float, seed: int) -> list[Track]:
    """76 BPM — kể chuyện êm dịu: piano chậm + pad ấm + cello + vibraphone."""
    rng = random.Random(seed)
    bpm = 76
    beat = 60.0 / bpm
    bars = max(2, int(duration_sec / (4 * beat)))
    prog = PROGRESSIONS[(seed + 2) % len(PROGRESSIONS)]

    piano = Track(0, 0, volume=102, reverb=94, pan=56)
    pad = Track(1, 89, volume=76, reverb=96, pan=64)
    cello = Track(2, 42, volume=88, reverb=86, pan=60)
    vibes = Track(3, 11, volume=74, reverb=96, pan=70)

    for bar in range(bars):
        t0 = bar * 4 * beat
        if t0 >= duration_sec:
            break
        root, chord = prog[bar % len(prog)]
        for b in range(4):
            t = t0 + b * beat
            if t >= duration_sec - 0.05:
                break
            piano.note(t, min(1.6 * beat, duration_sec - t), chord[b % len(chord)], rng.randint(54, 70))
        pad.note(t0, min(3.85 * beat, duration_sec - t0), chord[0], 58)
        pad.note(t0, min(3.85 * beat, duration_sec - t0), chord[2], 52)
        cello.note(t0, min(3.75 * beat, duration_sec - t0), root - 12, 68)
        if bar % 2 == 1 and t0 + 1.0 * beat < duration_sec:
            vibes.note(t0 + 1.0 * beat, min(2.1 * beat, duration_sec - t0 - 1.0 * beat), chord[3] + 12, 55)
    return [piano, pad, cello, vibes]


# ============================================================ EPISODE 01 — 56s
def build_episode(duration_sec: float = 56.0, seed: int = 101) -> list[Track]:
    """Nhạc nền ma mị bám 19 shot Tập 01 (D thứ, chuyển D trưởng khi đuốc bùng).

    Mốc khớp scene.py: hook 0–4.5 (mắt trong chữ Ố 4.04) · ban ngày 4.5–20.5 ·
    3 nhịp chạng vạng 21.3 / 22.0 / 22.7 · đêm 24.0 · Bóng Đói 27.0 ·
    11 nhịp cắn · vung đuốc 31.68 (hợp âm Rê trưởng) · mắt lớn 35.65 ·
    thanh đuốc 38.8 · ấm lại 43.55 · thẻ NGÀY 2 51.10 · giọt mực 54.56.
    """
    rng = random.Random(seed)

    # channel riêng cho từng nhạc cụ (0–8, 10–12; channel 9 = trống)
    piano = Track(0, 0, volume=102, reverb=86, pan=54)
    mbox = Track(1, 10, volume=96, reverb=102, pan=76)      # Music Box
    cel = Track(2, 8, volume=98, reverb=104, pan=70)        # Celesta
    cello = Track(3, 42, volume=104, reverb=82, pan=60)     # Cello
    strings = Track(4, 48, volume=88, reverb=98, pan=64)    # String Ensemble
    trem = Track(5, 44, volume=88, reverb=92, pan=68)       # Tremolo Strings
    trem_hi = Track(6, 44, volume=78, reverb=104, pan=58)   # Tremolo cao
    choir = Track(7, 53, volume=82, reverb=112, pan=60)     # Voice Oohs (ời ợ u ám)
    bells = Track(8, 14, volume=78, reverb=106, pan=64)     # Tubular Bells
    drums = Track(9, None, volume=86, reverb=86)            # percussion
    bass = Track(10, 43, volume=104, reverb=74, pan=64)     # Contrabass
    harp = Track(11, 46, volume=96, reverb=98, pan=72)      # Harp
    timp = Track(12, 47, volume=104, reverb=86, pan=60)     # Timpani

    def swell(tr: Track, t0: float, t1: float, notes: list[int], vel: int,
              v0: float, v_peak: float, v_end: float, peak_pos: float = 0.5, steps: int = 28):
        """Hợp âm/âm trầm ngân dài kèm đường CC11 (expression) hình vòm cung."""
        t_mid = t0 + (t1 - t0) * peak_pos
        for p in notes:
            tr.note(t0, max(0.05, t1 - t0), p, vel)
        tr.curve(t0, t_mid, 11, v0, v_peak, steps)
        tr.curve(t_mid, t1, 11, v_peak, v_end, steps)

    def arp(tr: Track, t0: float, notes: list[int], step: float = 0.08, d: float = 1.1, vel: int = 58):
        for i, p in enumerate(notes):
            tr.note(t0 + i * step, d, p, vel)

    def roll(t0: float, t1: float, pitch: int, v0: float, v1: float, step: float = 0.085):
        n = max(1, int((t1 - t0) / step))
        for i in range(n):
            t = t0 + i * step
            u = i / max(1, n - 1)
            timp.note(t, step * 0.92, pitch, v0 + (v1 - v0) * (u ** 1.35))

    # ---------------------------------------------------------- 0.0–4.5 HOOK
    swell(bass, 0.02, 2.0, [38], 78, 96, 88, 74, 0.35)            # D2
    swell(bass, 2.02, 4.42, [38], 86, 84, 90, 68, 0.4)
    swell(cello, 0.25, 2.0, [50], 62, 82, 92, 62, 0.4)            # D3
    swell(cello, 2.05, 4.35, [57], 58, 76, 88, 52, 0.45)          # A3
    timp.note(0.05, 1.2, 38, 86)
    timp.note(2.02, 1.2, 38, 76)
    timp.note(4.04, 0.5, 38, 66)
    bells.note(0.10, 2.2, 62, 66)                                 # D4
    bells.note(2.06, 2.2, 69, 58)                                 # A4
    bells.note(4.04, 1.5, 62, 48)
    for t, p, v in [(0.35, 74, 82), (0.95, 77, 74), (1.55, 76, 70),
                    (2.25, 69, 78), (2.85, 74, 74), (3.35, 77, 66), (3.75, 76, 60)]:
        mbox.note(t, 1.1, p, v)                                   # motif D–F–E–A
    for t, p, v in [(4.04, 81, 72), (4.09, 82, 62), (4.16, 88, 56), (4.34, 86, 46)]:
        cel.note(t, 0.7, p, v)                                    # A5 + Bb5 loé lên (mắt trong chữ Ố)
    piano.note(4.04, 0.55, 38, 72)
    swell(strings, 3.70, 4.52, [50, 57, 62], 56, 26, 96, 44, 0.62)

    # ---------------------------------------------------------- 4.5–8.0 TỈNH DẬY
    swell(strings, 4.56, 8.0, [50, 57, 62, 65], 55, 72, 106, 72, 0.35)
    swell(cello, 4.62, 6.05, [50], 68, 108, 116, 90, 0.45)
    swell(cello, 6.05, 6.85, [53], 66, 108, 114, 88, 0.45)
    swell(cello, 6.85, 7.78, [52], 62, 106, 112, 80, 0.45)
    for t, p, v in [(4.75, 74, 78), (5.40, 77, 70), (6.05, 76, 68), (6.85, 69, 72), (7.35, 74, 64)]:
        mbox.note(t, 1.15, p, v)
    cel.note(7.95, 0.8, 81, 56)                                   # "Vối…?"
    arp(harp, 4.62, [50, 57, 62, 65, 69], step=0.11, d=1.2, vel=56)

    # ---------------------------------------------------------- 8.0–15.0 TÌM ĐỒ
    swell(strings, 8.02, 10.0, [46, 53, 58, 62], 54, 80, 100, 80, 0.3)
    swell(strings, 10.0, 11.8, [53, 57, 60, 65], 54, 80, 100, 80, 0.3)
    swell(strings, 11.8, 13.4, [43, 50, 55, 58, 62], 52, 78, 98, 80, 0.3)
    swell(strings, 13.4, 15.02, [45, 57, 62, 65], 54, 78, 100, 78, 0.3)
    swell(cello, 8.0, 10.0, [46], 66, 104, 112, 94, 0.4)
    swell(cello, 10.0, 11.8, [41], 64, 104, 110, 92, 0.4)
    swell(cello, 11.8, 13.4, [43], 62, 102, 108, 90, 0.4)
    swell(cello, 13.4, 15.0, [45], 64, 102, 110, 92, 0.4)
    for t, p, v in [(8.70, 74, 76), (9.15, 77, 68), (9.50, 81, 72), (9.95, 79, 66),
                    (10.45, 77, 68), (10.95, 74, 64), (11.45, 76, 66), (11.80, 72, 60),
                    (12.24, 74, 70), (12.42, 77, 58), (12.86, 76, 66), (13.08, 79, 62), (13.45, 69, 68),
                    (14.55, 74, 62), (14.92, 77, 58)]:
        mbox.note(t, 0.95, p, v)
    cel.note(13.90, 0.7, 81, 62)                                  # tia lửa đá lửa
    cel.note(14.03, 0.7, 84, 58)
    arp(harp, 8.65, [46, 53, 58, 62, 65], step=0.085, d=1.1, vel=52)
    arp(harp, 11.05, [43, 50, 55, 58, 62], step=0.085, d=1.1, vel=50)
    arp(harp, 13.50, [45, 57, 62, 65, 69], step=0.085, d=1.0, vel=48)

    # ---------------------------------------------------------- 15.0–18.3 BÓ ĐUỐC
    swell(strings, 15.05, 16.42, [46, 53, 58, 62], 54, 82, 100, 82, 0.35)
    swell(strings, 16.42, 17.38, [48, 55, 60, 64], 56, 82, 104, 84, 0.35)
    swell(strings, 17.38, 18.28, [45, 52, 55, 61], 58, 86, 112, 95, 0.6)   # A7 chờ lửa
    swell(cello, 15.05, 16.42, [46], 64, 104, 112, 95, 0.4)
    swell(cello, 16.42, 17.38, [48], 66, 104, 114, 95, 0.4)
    swell(cello, 17.38, 18.28, [45], 68, 106, 118, 100, 0.65)
    for t, p, v in [(15.25, 77, 72), (15.75, 74, 68), (16.10, 70, 64),
                    (16.55, 76, 68), (16.95, 79, 70), (17.40, 81, 72), (17.78, 76, 66)]:
        mbox.note(t, 0.95, p, v)

    # ---------------------------------------------------------- 18.3–20.4 LỬA BÙNG (RÊ TRƯỞNG ẤM)
    swell(strings, 18.30, 20.36, [50, 57, 62, 66, 69], 60, 95, 118, 90, 0.35)
    swell(cello, 18.30, 20.25, [50], 68, 104, 118, 90, 0.35)
    timp.note(18.35, 1.2, 38, 78)
    for t, p, v in [(18.42, 74, 82), (18.85, 78, 74), (19.30, 81, 76), (19.85, 81, 68), (20.05, 74, 66)]:
        mbox.note(t, 1.0, p, v)
    for t, p, v in [(18.62, 81, 62), (19.10, 86, 58), (19.58, 81, 54)]:
        cel.note(t, 0.8, p, v)
    arp(harp, 18.32, [50, 57, 62, 66, 69, 74], step=0.055, d=1.3, vel=62)

    # ---------------------------------------------------------- 20.4–24.0 CHẠNG VẠNG (3 NHỊP TICK)
    swell(strings, 20.40, 23.05, [50, 57, 62], 52, 86, 96, 56, 0.25)
    swell(strings, 23.05, 24.02, [50, 51, 57, 62], 54, 56, 108, 84, 0.72)
    swell(cello, 20.40, 22.0, [45], 58, 95, 102, 85, 0.4)
    swell(cello, 22.0, 24.0, [50], 60, 90, 108, 92, 0.7)
    swell(bass, 20.45, 24.0, [38], 62, 95, 112, 96, 0.75)
    bells.note(20.55, 2.2, 62, 55)
    bells.note(23.20, 1.5, 57, 48)
    # 3 nhịp đồng hồ gỗ đúng mốc 21.3 / 22.0 / 22.7
    drums.note(21.30, 0.07, 76, 96)
    drums.note(22.00, 0.07, 77, 84)
    drums.note(22.70, 0.07, 76, 100)
    swell(trem, 23.0, 24.0, [62, 63], 55, 22, 102, 88, 0.75)         # D4+Eb4 rung
    roll(23.05, 23.95, 38, 34, 94, 0.09)

    # ---------------------------------------------------------- 24.0–26.92 MỰC LOANG / BÓNG ĐÓI TRỒI
    swell(trem, 24.0, 26.92, [50, 51, 57, 62], 66, 84, 122, 106, 0.85)
    swell(choir, 24.0, 26.92, [50, 57, 58, 62], 56, 55, 108, 92, 0.55)
    for t, p, v in [(24.0, 38, 78), (24.7, 38, 82), (25.4, 38, 86), (26.1, 38, 90), (26.72, 38, 94)]:
        bass.note(t, 0.62, p, v)
    timp.note(24.0, 1.0, 38, 90)
    roll(25.02, 26.88, 38, 40, 116, 0.085)
    timp.note(26.92, 1.25, 38, 122)
    piano.note(24.02, 1.6, 38, 82)
    piano.note(24.02, 1.6, 50, 74)
    for t, p, v in [(24.80, 81, 62), (25.55, 82, 58), (26.35, 81, 64)]:
        piano.note(t, 1.2, p, v)
    bells.note(26.92, 1.7, 62, 88)

    # ---------------------------------------------------------- 26.92–31.62 BÓNG ĐÓI & 5 NHỊP CẮN
    timp.note(27.90, 0.5, 38, 92)
    timp.note(28.80, 0.5, 38, 94)
    timp.note(29.70, 0.5, 38, 94)
    timp.note(30.60, 0.5, 38, 96)
    timp.note(31.28, 0.5, 38, 100)
    for t in (26.92, 31.68):
        drums.note(t, 0.5, 36, 104)                                 # bass drum
        drums.note(t, 1.6, 49, 92 if t < 30 else 110)             # crash
    for t in (27.90, 28.80, 29.70, 30.60, 31.28):
        drums.note(t, 0.3, 41, 82)
    swell(bass, 26.94, 31.62, [38], 100, 96, 124, 108, 0.85)
    swell(cello, 27.0, 31.64, [50], 84, 100, 122, 106, 0.85)
    for t, notes, v in [
        (27.0, [74, 81], 92), (28.80, [74, 82], 82), (30.15, [77, 84], 80),
        (31.28, [75, 82], 86), (31.68, [74, 78, 81, 86], 104),
    ]:
        d = 0.85 if t == 31.68 else 0.4
        for p in notes:
            piano.note(t, d, p, v)
    # dàn dây tremolo băm nốt dồn dập (26.92 → 31.6)
    step = 0.22
    pat = [62, 65, 63, 65]
    k = 0
    t = 27.0
    while t + 0.16 <= 31.66:
        p = pat[k % 4]
        vel = 86 if k % 4 == 0 else 64
        trem.note(t, 0.16, p, vel + rng.randint(-3, 3))
        t += step
        k += 1
    swell(trem_hi, 27.0, 31.62, [74, 75], 46, 38, 96, 82, 0.8)
    swell(strings, 31.68, 32.45, [50, 57, 62, 66, 69], 95, 118, 122, 102, 0.2)
    piano.note(31.68, 0.9, 38, 92)
    swell(cello, 31.68, 32.45, [50, 54], 96, 114, 120, 100, 0.2)
    bells.note(31.68, 2.0, 62, 86)

    # ---------------------------------------------------------- 32.45–35.6 LẮNG LẠI
    timp.note(31.68, 1.5, 38, 127)
    timp.note(32.90, 1.0, 38, 48)
    timp.note(33.95, 0.8, 38, 56)
    swell(strings, 32.45, 34.02, [50, 57, 62, 65], 54, 86, 100, 76, 0.35)
    swell(cello, 32.45, 34.02, [50], 62, 96, 102, 86, 0.4)
    swell(choir, 32.15, 34.02, [50, 57], 45, 55, 86, 66, 0.5)
    bass.note(32.55, 1.4, 38, 58)
    for t, p, v in [(32.55, 69, 56), (33.25, 74, 52), (33.80, 76, 48)]:
        mbox.note(t, 1.1, p, v)
    swell(strings, 34.05, 35.60, [50, 57, 62, 65], 52, 84, 96, 78, 0.4)
    swell(cello, 34.05, 35.60, [50], 60, 96, 104, 88, 0.4)
    bass.note(34.08, 1.5, 38, 62)

    # ---------------------------------------------------------- 35.6–43.55 MẮT LỚN + THANH ĐUỐC TỤT
    swell(strings, 35.60, 38.82, [50, 57, 62, 65], 56, 72, 104, 92, 0.35)
    swell(strings, 38.82, 43.52, [48, 52, 55, 58], 58, 82, 120, 104, 0.82)   # C7 → giải về Fa
    swell(choir, 35.60, 38.82, [50, 57, 62, 63], 56, 48, 102, 92, 0.55)      # D3 A3 D4 Eb4
    swell(choir, 38.82, 43.52, [48, 55, 58, 64], 58, 60, 112, 96, 0.8)       # C3 G3 Bb3 E4
    swell(cello, 35.60, 38.82, [50], 62, 96, 112, 96, 0.45)
    swell(cello, 38.82, 40.80, [55], 72, 102, 114, 100, 0.5)
    swell(cello, 40.80, 42.20, [58], 74, 102, 118, 102, 0.55)
    swell(cello, 42.20, 43.52, [57], 76, 104, 120, 104, 0.75)
    swell(bass, 35.62, 38.82, [38], 80, 96, 114, 100, 0.5)
    swell(bass, 38.82, 43.52, [36], 86, 98, 122, 108, 0.85)                  # C2
    swell(trem_hi, 35.62, 43.48, [74, 75], 52, 30, 102, 82, 0.72)            # D5+Eb5 rung cao
    # tremolo băm nốt từ 38.82 → 43.5
    k = 0
    t = 38.82
    pat2 = [60, 63, 62, 64]
    while t + 0.19 <= 43.50:
        p = pat2[k % 4]
        u = (t - 38.82) / (43.5 - 38.82)
        vel = (62 + 28 * u) + (10 if k % 4 == 0 else 0)
        trem.note(t, 0.19, p, vel + rng.randint(-2, 2))
        t += 0.24
        k += 1
    timp.note(35.65, 1.25, 38, 82)
    bells.note(35.65, 2.4, 62, 64)
    piano.note(35.65, 1.4, 38, 78)
    for t, p, v in [(36.0, 74, 64), (38.55, 76, 66), (39.72, 74, 70), (41.0, 82, 74), (42.10, 81, 78)]:
        piano.note(t, 0.8, p, v)
    for t, v in [(37.42, 86), (38.55, 88), (39.72, 92), (41.0, 94), (42.10, 98)]:
        timp.note(t, 0.5, 38, v)
        drums.note(t, 0.25, 41, 72)
    roll(42.22, 43.50, 38, 46, 108, 0.085)

    # ---------------------------------------------------------- 43.55–47.55 ẤM LẠI (FA → ĐÔ → RÊ THỨ)
    swell(strings, 43.56, 45.20, [53, 57, 60, 65], 66, 104, 114, 92, 0.4)
    swell(strings, 45.20, 46.42, [48, 55, 60, 64], 62, 92, 104, 86, 0.4)
    swell(strings, 46.42, 47.55, [50, 57, 62, 65], 58, 86, 98, 78, 0.4)
    swell(cello, 43.58, 45.20, [45], 66, 102, 110, 92, 0.4)
    swell(cello, 45.20, 46.42, [43], 64, 100, 108, 90, 0.4)
    swell(cello, 46.42, 47.55, [50], 62, 98, 104, 85, 0.4)
    bass.note(43.58, 1.45, 41, 88)                               # F2
    timp.note(43.56, 1.4, 41, 94)
    drums.note(43.56, 1.2, 49, 54)                                # crash nhẹ
    arp(harp, 43.62, [53, 57, 60, 65, 69, 72], step=0.07, d=1.3, vel=60)
    arp(harp, 45.25, [48, 55, 60, 64, 67], step=0.08, d=1.2, vel=54)
    arp(harp, 46.50, [50, 57, 62, 65], step=0.09, d=1.2, vel=50)
    for t, p, v in [(43.82, 77, 72), (44.35, 81, 66), (44.90, 79, 64),
                    (45.45, 72, 66), (46.00, 76, 62), (46.55, 74, 64), (47.05, 77, 58)]:
        mbox.note(t, 1.05, p, v)

    # ---------------------------------------------------------- 47.55–51.08 BƯỚC TỚI, MẮT KHÉP, THẺ NGÀY 2
    swell(strings, 47.58, 49.45, [50, 57, 62, 65], 52, 86, 92, 78, 0.4)
    swell(strings, 49.45, 51.04, [46, 53, 58, 62], 54, 78, 96, 88, 0.5)
    swell(cello, 47.58, 48.45, [50], 62, 100, 104, 92, 0.4)
    swell(cello, 48.45, 49.35, [52], 60, 100, 104, 92, 0.4)
    swell(cello, 49.35, 50.25, [53], 62, 100, 106, 94, 0.4)
    swell(cello, 50.25, 51.04, [57], 64, 102, 112, 98, 0.6)
    piano.note(47.32, 1.1, 38, 58)
    piano.note(49.52, 1.0, 46, 54)
    for t, p, v in [(47.78, 74, 62), (48.35, 77, 58), (48.95, 76, 56),
                    (49.55, 79, 58), (50.15, 77, 54), (50.70, 76, 58)]:
        mbox.note(t, 1.05, p, v)
    arp(harp, 49.48, [46, 53, 58, 62], step=0.09, d=1.2, vel=48)

    # ---------------------------------------------------------- 51.08–54.05 THẺ NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN
    timp.note(51.10, 1.35, 41, 108)                              # F2 impact
    drums.note(51.10, 0.5, 36, 100)
    drums.note(51.10, 1.6, 49, 74)
    bells.note(51.10, 2.1, 62, 78)
    swell(strings, 51.12, 52.32, [46, 53, 58, 62, 65], 70, 114, 118, 95, 0.3)
    swell(strings, 52.32, 53.24, [48, 55, 60, 64, 67], 68, 95, 104, 100, 0.5)
    swell(strings, 53.24, 54.04, [50, 57, 62, 65, 69], 68, 94, 122, 110, 0.85)
    swell(cello, 51.14, 52.32, [46], 74, 108, 116, 98, 0.4)
    swell(cello, 52.32, 53.24, [48], 72, 102, 110, 98, 0.45)
    swell(cello, 53.24, 54.04, [50], 76, 104, 122, 108, 0.8)
    swell(bass, 51.14, 52.32, [34], 80, 100, 110, 96, 0.4)
    swell(bass, 52.32, 53.24, [36], 80, 100, 110, 96, 0.45)
    swell(bass, 53.24, 54.04, [38], 86, 102, 120, 108, 0.8)
    arp(harp, 51.16, [46, 53, 58, 62, 65, 70], step=0.065, d=1.4, vel=62)
    arp(harp, 52.35, [48, 55, 60, 64, 67, 72], step=0.07, d=1.3, vel=58)
    arp(harp, 53.28, [50, 57, 62, 65, 69, 74], step=0.065, d=1.3, vel=60)
    for t, p, v in [(51.35, 77, 74), (51.80, 74, 68), (52.25, 70, 66),
                    (52.70, 72, 68), (53.15, 76, 70), (53.60, 79, 72), (53.95, 74, 66)]:
        mbox.note(t, 1.1, p, v)
    roll(52.88, 53.98, 38, 36, 106, 0.075)
    timp.note(54.0, 1.1, 38, 92)

    # ---------------------------------------------------------- 54.05–56.0 GIỌT MỰC → CON MẮT
    swell(bass, 54.18, 55.95, [38], 55, 82, 78, 42, 0.3)
    swell(strings, 54.56, 55.92, [50, 57, 62], 46, 82, 92, 54, 0.35)
    swell(cello, 54.56, 55.90, [50], 55, 96, 100, 70, 0.35)
    swell(choir, 54.56, 55.94, [50, 57, 63], 48, 68, 104, 58, 0.7)      # D3 A3 Eb4
    bells.note(54.56, 1.25, 62, 64)
    piano.note(54.56, 1.15, 38, 64)
    for t, p, v in [(54.98, 81, 58), (55.35, 82, 54), (55.70, 86, 56)]:
        cel.note(t, 0.55, p, v)

    return [piano, mbox, cel, cello, strings, trem, trem_hi, choir, bells, drums, bass, harp, timp]


THEMES = {
    "investigation": build_investigation,
    "disaster": build_disaster,
    "storytime": build_storytime,
    "episode": build_episode,
}


# ============================================================ RENDER + MASTER
def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def measure_loudness(path: Path) -> tuple[float, float]:
    """Trả về (integrated LUFS, true peak dBFS) đo bằng ffmpeg ebur128."""
    p = run([FF, "-hide_banner", "-nostats", "-i", str(path), "-filter_complex",
             "ebur128=peak=true", "-f", "null", "-"])
    txt = p.stderr
    mi = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", txt)
    mp = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", txt)
    if not mi or not mp:
        raise RuntimeError("Không đo được ebur128: " + txt[-500:])
    return float(mi[-1]), float(mp[-1])


def render_midi_to_wav(tracks: list[Track], mid_path: Path, raw_wav: Path, fs_gain: float = 0.62) -> None:
    write_midi(tracks, mid_path)
    proc = run([
        "fluidsynth", "-ni", "-F", str(raw_wav), "-r", str(SR), "-g", f"{fs_gain:.2f}",
        "-o", "synth.reverb.active=1",
        "-o", "synth.reverb.room-size=0.84",
        "-o", "synth.reverb.damp=0.42",
        "-o", "synth.reverb.width=0.85",
        "-o", "synth.reverb.level=0.72",
        "-o", "synth.chorus.active=0",
        "-o", "synth.polyphony=256",
        str(SOUNDFONT), str(mid_path),
    ])
    if proc.returncode != 0:
        raise RuntimeError("FluidSynth lỗi: " + proc.stderr.strip()[-800:])


def master_chain(raw_wav: Path, out_wav: Path, out_mp3: Path, duration: float,
                 fade_in: float = 0.25, fade_out: float = 0.6,
                 target_lufs: float = TARGET_LUFS, target_tp: float = TARGET_TP) -> dict:
    """FFmpeg: highpass + aecho + afade → volume + alimiter (lặp tới khi đúng −14 LUFS)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(TMP_DIR) if TMP_DIR.exists() else None) as td:
        td = Path(td)
        proc_wav = td / "processed.wav"
        fade_start = max(0.0, duration - fade_out)
        af = (f"highpass=f=35,aecho=0.8:0.70:80|160:0.18|0.10,"
              f"afade=t=in:st=0:d={fade_in:.3f},afade=t=out:st={fade_start:.3f}:d={fade_out:.3f},"
              f"atrim=0:{duration:.4f},asetpts=N/SR/TB")
        p = run([FF, "-y", "-v", "error", "-i", str(raw_wav), "-af", af,
                 "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(proc_wav)])
        if p.returncode != 0:
            raise RuntimeError("FFmpeg tiền xử lý lỗi: " + p.stderr.strip())
        i0, tp0 = measure_loudness(proc_wav)
        gain_db = target_lufs - i0
        limit = 10.0 ** (target_tp / 20.0)
        final_tmp = td / "final.wav"
        i_final, tp_final = i0, tp0
        for _ in range(4):
            af2 = f"volume={gain_db:.3f}dB,alimiter=limit={limit:.4f}:attack=5:release=60:level=false"
            q = run([FF, "-y", "-v", "error", "-i", str(proc_wav), "-af", af2,
                     "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_tmp)])
            if q.returncode != 0:
                raise RuntimeError("FFmpeg master lỗi: " + q.stderr.strip())
            i_final, tp_final = measure_loudness(final_tmp)
            err = target_lufs - i_final
            if abs(err) <= 0.15:
                break
            gain_db += err
        # đảm bảo đúng độ dài mẫu (pad/trim trong numpy nếu cần)
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        q = run([FF, "-y", "-v", "error", "-i", str(final_tmp), "-ar", str(SR), "-ac", "2",
                 "-c:a", "pcm_s16le", "-t", f"{duration:.4f}", str(out_wav)])
        if q.returncode != 0:
            raise RuntimeError(q.stderr.strip())
        out_mp3.parent.mkdir(parents=True, exist_ok=True)
        q = run([FF, "-y", "-v", "error", "-i", str(out_wav), "-c:a", "libmp3lame",
                 "-b:a", "192k", "-ar", str(SR), "-ac", "2",
                 "-metadata", "title=XU MUC - BGM (original, 100% offline)", str(out_mp3)])
        if q.returncode != 0:
            raise RuntimeError(q.stderr.strip())
        dur_s = float(run([FP, "-v", "error", "-show_entries", "format=duration",
                           "-of", "csv=p=0", str(out_wav)]).stdout.strip())
        return {
            "lufs_pre": round(i0, 2), "tp_pre": round(tp0, 2),
            "gain_db": round(gain_db, 2), "lufs": round(i_final, 2),
            "true_peak": round(tp_final, 2), "duration": round(dur_s, 3),
        }


def render_bgm(theme: str, duration: float, seed: int, out_mp3: Path,
               fade_in: float = 0.25, fade_out: float = 0.6, fs_gain: float = 0.62) -> dict:
    if not SOUNDFONT.exists():
        raise RuntimeError(f"Thiếu SoundFont: {SOUNDFONT}")
    tracks = THEMES[theme](duration, seed)
    out_mp3 = Path(out_mp3)
    stem = out_mp3.with_suffix("")
    mid_path = MIDI_DIR / (stem.name + ".mid")
    out_wav = out_mp3.with_suffix(".wav")
    raw_wav = MIDI_DIR / (stem.name + "_raw.wav")
    render_midi_to_wav(tracks, mid_path, raw_wav, fs_gain=fs_gain)
    info = master_chain(raw_wav, out_wav, out_mp3, duration, fade_in, fade_out)
    def _rel(p: Path) -> str:
        try:
            return str(Path(p).resolve().relative_to(HERE))
        except ValueError:
            return str(p)

    info.update({"theme": theme, "seed": seed, "duration_req": duration,
                 "midi": _rel(mid_path), "mp3": _rel(out_mp3), "wav": _rel(out_wav)})
    # xoá file raw trung gian (giữ .mid + .wav + .mp3)
    try:
        raw_wav.unlink()
    except OSError:
        pass
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description="Sáng tác nhạc nền original 100% offline (MIDI → FluidSynth → FFmpeg).")
    ap.add_argument("--theme", choices=list(THEMES), default="episode")
    ap.add_argument("--duration", type=float, default=56.0)
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--out", default=None, help="Đường dẫn file .mp3 (tuỳ chọn)")
    ap.add_argument("--keep-midi", action="store_true", help="(mặc định đã giữ .mid trong music/midi/)")
    ap.add_argument("--fs-gain", type=float, default=0.62)
    args = ap.parse_args()

    if args.out:
        out = Path(args.out)
    elif args.theme == "episode":
        out = OUT_DIR / "xu-muc-tap01-bgm.mp3"
    else:
        out = OUT_DIR / f"xu-muc-{args.theme}-s{args.seed}.mp3"

    info = render_bgm(args.theme, args.duration, args.seed, out, fs_gain=args.fs_gain)
    print(json.dumps(info, ensure_ascii=False, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

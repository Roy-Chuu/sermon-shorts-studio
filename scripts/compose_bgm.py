#!/usr/bin/env python3
"""
Compose 6 original, copyright-free worship/sermon underscore BGM tracks.
Pure-Python SMF Type-1 MIDI generator -> FluidSynth SF2 renderer -> FFmpeg mastering.
Outputs 128kbps stereo 44.1kHz MP3 files + bgm/catalog.json.
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import struct
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
BGM_DIR = BASE_DIR / "bgm"
PPQ = 480  # ticks per quarter note

SF2_CANDIDATES = [
    "/usr/share/sounds/sf2/FluidR3_GM.sf2",
    "/usr/share/sounds/sf2/TimGM6mb.sf2",
    "/usr/share/soundfonts/FluidR3_GM.sf2",
]


def find_soundfont() -> str:
    for p in SF2_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "No GM SoundFont (.sf2) found. Install fluid-soundfont-gm or timgm6mb-soundfont."
    )


# ---------- Pure-Python SMF Type-1 MIDI Builder ----------
def _vlq(value: int) -> bytes:
    value = max(0, int(value))
    out = [value & 0x7F]
    value >>= 7
    while value:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(out))


@dataclass
class MidiEvent:
    tick: int
    order: int  # tie-breaker: 0=meta/program/cc, 1=note_off, 2=note_on
    data: bytes


class MidiTrack:
    def __init__(self, name: str = ""):
        self.events: List[MidiEvent] = []
        if name:
            encoded = name.encode("utf-8")
            self.events.append(MidiEvent(0, 0, b"\xFF\x03" + _vlq(len(encoded)) + encoded))

    def set_tempo(self, tick: int, bpm: float):
        us_per_beat = int(round(60_000_000 / bpm))
        self.events.append(
            MidiEvent(tick, 0, b"\xFF\x51\x03" + us_per_beat.to_bytes(3, "big"))
        )

    def set_time_signature(self, tick: int, num: int = 4, den_pow: int = 2):
        self.events.append(
            MidiEvent(tick, 0, bytes([0xFF, 0x58, 0x04, num, den_pow, 24, 8]))
        )

    def program_change(self, tick: int, channel: int, program: int):
        self.events.append(MidiEvent(tick, 0, bytes([0xC0 | (channel & 0x0F), program & 0x7F])))

    def cc(self, tick: int, channel: int, controller: int, value: int):
        v = max(0, min(127, int(value)))
        self.events.append(
            MidiEvent(max(0, int(tick)), 0, bytes([0xB0 | (channel & 0x0F), controller & 0x7F, v]))
        )

    def note(
        self,
        start_tick: int,
        dur_tick: int,
        channel: int,
        pitch: int,
        velocity: int,
        jitter_ticks: int = 0,
    ):
        st = max(0, int(start_tick + jitter_ticks))
        en = max(st + 20, int(st + dur_tick))
        p = max(12, min(115, int(pitch)))
        vel = max(1, min(127, int(velocity)))
        ch = channel & 0x0F
        self.events.append(MidiEvent(st, 2, bytes([0x90 | ch, p, vel])))
        self.events.append(MidiEvent(en, 1, bytes([0x80 | ch, p, 0])))

    def pedal(self, start_tick: int, end_tick: int, channel: int):
        # Lift briefly before re-depressing for clean harmonic transitions
        self.cc(max(0, start_tick), channel, 64, 127)
        self.cc(max(0, end_tick - 30), channel, 64, 0)

    def cc_swell(
        self,
        start_tick: int,
        end_tick: int,
        channel: int,
        controller: int,
        v_start: int,
        v_peak: int,
        v_end: int,
        steps: int = 16,
    ):
        span = max(1, end_tick - start_tick)
        for i in range(steps + 1):
            frac = i / steps
            if frac <= 0.5:
                t = math.sin(frac * math.pi)
                val = v_start + (v_peak - v_start) * t
            else:
                t = math.sin((frac - 0.5) * math.pi)
                val = v_peak + (v_end - v_peak) * t
            self.cc(int(start_tick + span * frac), channel, controller, int(round(val)))

    def to_bytes(self) -> bytes:
        sorted_ev = sorted(self.events, key=lambda e: (e.tick, e.order))
        buf = bytearray()
        last_tick = 0
        for ev in sorted_ev:
            delta = max(0, ev.tick - last_tick)
            last_tick = ev.tick
            buf += _vlq(delta)
            buf += ev.data
        buf += b"\x00\xFF\x2F\x00"  # end of track
        return b"MTrk" + struct.pack(">I", len(buf)) + bytes(buf)


class MidiFile:
    def __init__(self, ppq: int = PPQ):
        self.ppq = ppq
        self.tracks: List[MidiTrack] = []

    def add_track(self, track: MidiTrack):
        self.tracks.append(track)

    def write(self, path: Path):
        header = b"MThd" + struct.pack(">IHHH", 6, 1, len(self.tracks), self.ppq)
        body = b"".join(t.to_bytes() for t in self.tracks)
        path.write_bytes(header + body)


# ---------- Musical Helpers ----------
NOTE_BASE = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
    "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
}


def n(name: str, octave: int) -> int:
    return 12 * (octave + 1) + NOTE_BASE[name]


def chord_pitches(root: str, quality: str, base_oct: int = 3, bass: Optional[str] = None) -> Tuple[int, List[int]]:
    r = NOTE_BASE[root]
    intervals_map = {
        "maj":     [0, 4, 7],
        "maj7":    [0, 4, 7, 11],
        "add9":    [0, 4, 7, 14],
        "maj9":    [0, 4, 7, 11, 14],
        "sus2":    [0, 2, 7, 14],
        "sus4":    [0, 5, 7, 12],
        "6":       [0, 4, 7, 9],
        "69":      [0, 4, 7, 9, 14],
        "min":     [0, 3, 7],
        "min7":    [0, 3, 7, 10],
        "min9":    [0, 3, 7, 10, 14],
        "min11":   [0, 3, 7, 10, 14, 17],
        "dim7":    [0, 3, 6, 9],
        "7sus4":   [0, 5, 7, 10, 14],
        "add9no3": [0, 7, 14],
    }
    ivs = intervals_map.get(quality, [0, 4, 7])
    bass_name = bass or root
    b_pc = NOTE_BASE[bass_name]
    bass_note = 12 * (base_oct - 1) + b_pc
    while bass_note > 50:
        bass_note -= 12
    while bass_note < 31:
        bass_note += 12

    voicing = []
    for iv in ivs:
        p = 12 * (base_oct + 1) + r + iv
        while p < 55:
            p += 12
        while p > 78:
            p -= 12
        voicing.append(p)
    voicing = sorted(set(voicing))
    return bass_note, voicing


def ms_to_ticks(ms: float, bpm: float) -> int:
    return int(round((ms / 1000.0) * (bpm / 60.0) * PPQ))


@dataclass
class ChordBar:
    root: str
    quality: str
    bass: Optional[str] = None
    beats: float = 4.0
    melody: List[Tuple[float, float, int, int]] = field(default_factory=list)
    # (beat_offset, dur_beats, midi_pitch, vel_delta)


@dataclass
class TrackSpec:
    filename: str
    title: str
    mood: str
    bpm: float
    key_label: str
    description: str
    seed: int
    bars: List[ChordBar]
    piano_prog: int = 0          # GM 0=Acoustic Grand Piano, 4=Electric Piano 1
    pad_prog: int = 89           # GM 89=Warm Pad, 91=Choir Pad
    string_prog: int = 48        # GM 48=String Ensemble 1, 49=Slow Strings
    lead_extra_prog: Optional[int] = None  # GM 42=Cello, 24=Nylon Guitar
    piano_vol: int = 92
    pad_vol: int = 56
    string_vol: int = 48
    extra_vol: int = 58
    arp_pattern: str = "flowing"   # flowing | sparse | gentle_pulse | ep_broken
    pad_enter_bar: int = 2
    string_enter_bar: int = 8
    extra_enter_bar: int = 8
    octave_base: int = 3


def add_arpeggio(
    tr: MidiTrack,
    ch: int,
    bar_start: int,
    bar_ticks: int,
    bass_note: int,
    voicing: List[int],
    rng: random.Random,
    bpm: float,
    pattern: str,
    intensity: float,
):
    jitter_max = ms_to_ticks(12, bpm)
    base_vel = int(42 + 26 * intensity)
    fifth = bass_note + 7
    oct_up = bass_note + 12

    tr.pedal(bar_start, bar_start + bar_ticks, ch)

    # Left hand root anchor
    tr.note(bar_start, int(bar_ticks * 0.92), ch, bass_note, base_vel + 6, rng.randint(-jitter_max, jitter_max))

    if pattern == "sparse":
        # Ultra calm contemplative broken chord
        hits = [
            (0.0, fifth, 0.85),
            (1.5, oct_up, 0.8),
            (2.25, voicing[0], 0.9),
            (3.0, voicing[-1], 0.78),
        ]
        for beat, p, vm in hits:
            st = bar_start + int(beat * PPQ)
            if st < bar_start + bar_ticks:
                tr.note(st, int(PPQ * 2.2), ch, p, int(base_vel * vm), rng.randint(-jitter_max, jitter_max))
    elif pattern == "gentle_pulse":
        # Flowing eighth-note worship motion
        notes_seq = [fifth, oct_up] + voicing[:3] + [voicing[-1], voicing[1] if len(voicing) > 1 else voicing[0]]
        step = PPQ // 2
        for idx, p in enumerate(notes_seq[:7]):
            st = bar_start + (idx + 1) * step
            if st >= bar_start + bar_ticks - 40:
                break
            vel = int(base_vel * (0.95 if idx % 2 == 0 else 0.76)) + rng.randint(-4, 4)
            tr.note(st, int(PPQ * 1.8), ch, p, vel, rng.randint(-jitter_max, jitter_max))
    elif pattern == "ep_broken":
        # Warm electric piano block + sparkle top
        chord_vel = int(base_vel * 0.88)
        for i, p in enumerate(voicing):
            tr.note(
                bar_start + i * 18,
                int(bar_ticks * 0.88),
                ch,
                p,
                chord_vel + rng.randint(-3, 3),
                rng.randint(-jitter_max // 2, jitter_max // 2),
            )
        if len(voicing) >= 2:
            tr.note(
                bar_start + int(PPQ * 2.0),
                int(PPQ * 1.8),
                ch,
                voicing[-1] + (12 if voicing[-1] < 72 else 0),
                int(base_vel * 0.72),
                rng.randint(-jitter_max, jitter_max),
            )
        tr.note(
            bar_start + int(PPQ * 3.0),
            int(PPQ * 1.0),
            ch,
            voicing[0],
            int(base_vel * 0.68),
            rng.randint(-jitter_max, jitter_max),
        )
    else:  # "flowing"
        seq = [fifth, oct_up] + voicing + [voicing[-2] if len(voicing) > 1 else voicing[0]]
        steps = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
        for i, beat in enumerate(steps):
            p = seq[i % len(seq)]
            st = bar_start + int(beat * PPQ)
            if st >= bar_start + bar_ticks - 30:
                break
            vel_curve = 0.88 + 0.14 * math.sin((i / len(steps)) * math.pi)
            vel = int(base_vel * vel_curve) + rng.randint(-4, 4)
            tr.note(st, int(PPQ * 2.1), ch, p, vel, rng.randint(-jitter_max, jitter_max))


def render_track_midi(spec: TrackSpec, midi_path: Path) -> float:
    rng = random.Random(spec.seed)
    mf = MidiFile(PPQ)

    meta = MidiTrack("Meta")
    meta.set_tempo(0, spec.bpm)
    meta.set_time_signature(0, 4, 2)
    mf.add_track(meta)

    tr_piano = MidiTrack("Keys")
    tr_piano.program_change(0, 0, spec.piano_prog)
    tr_piano.cc(0, 0, 7, spec.piano_vol)
    tr_piano.cc(0, 0, 10, 62)   # gentle stereo center-left
    tr_piano.cc(0, 0, 11, 102)
    tr_piano.cc(0, 0, 91, 78)   # reverb send

    tr_pad = MidiTrack("WarmPad")
    tr_pad.program_change(0, 1, spec.pad_prog)
    tr_pad.cc(0, 1, 7, spec.pad_vol)
    tr_pad.cc(0, 1, 10, 70)
    tr_pad.cc(0, 1, 11, 72)
    tr_pad.cc(0, 1, 91, 98)

    tr_str = MidiTrack("Strings")
    tr_str.program_change(0, 2, spec.string_prog)
    tr_str.cc(0, 2, 7, spec.string_vol)
    tr_str.cc(0, 2, 10, 56)
    tr_str.cc(0, 2, 11, 68)
    tr_str.cc(0, 2, 91, 96)

    tr_extra = None
    if spec.lead_extra_prog is not None:
        tr_extra = MidiTrack("CounterMelody")
        tr_extra.program_change(0, 3, spec.lead_extra_prog)
        tr_extra.cc(0, 3, 7, spec.extra_vol)
        tr_extra.cc(0, 3, 10, 76 if spec.lead_extra_prog == 24 else 48)
        tr_extra.cc(0, 3, 11, 88)
        tr_extra.cc(0, 3, 91, 88)

    total_bars = len(spec.bars)
    cur_tick = 0
    jitter_max = ms_to_ticks(12, spec.bpm)

    for idx, bar in enumerate(spec.bars):
        bar_ticks = int(round(bar.beats * PPQ))
        bass_note, voicing = chord_pitches(bar.root, bar.quality, spec.octave_base, bar.bass)

        # Gentle arc across the entire piece (intro -> lift -> climax -> soft outro)
        pos = idx / max(1, total_bars - 1)
        if pos < 0.15:
            intensity = 0.42 + (pos / 0.15) * 0.18
        elif pos < 0.55:
            intensity = 0.60 + ((pos - 0.15) / 0.40) * 0.25
        elif pos < 0.78:
            intensity = 0.85 - ((pos - 0.55) / 0.23) * 0.10
        else:
            intensity = max(0.30, 0.75 * (1.0 - (pos - 0.78) / 0.22) + 0.20)

        # Piano / EP arpeggio & accompaniment
        is_last = idx == total_bars - 1
        if is_last:
            # Final sustained resolving chord
            tr_piano.pedal(cur_tick, cur_tick + bar_ticks + PPQ * 2, 0)
            tr_piano.note(cur_tick, bar_ticks + PPQ * 2, 0, bass_note, 54, 0)
            for i, p in enumerate(voicing):
                tr_piano.note(cur_tick + i * 38, bar_ticks + PPQ * 2, 0, p, 48 + (i == len(voicing) - 1) * 5, 0)
        else:
            add_arpeggio(
                tr_piano, 0, cur_tick, bar_ticks, bass_note, voicing,
                rng, spec.bpm, spec.arp_pattern, intensity
            )

        # Melody notes (right hand keys + gentle octave touch on peak)
        for beat_off, dur_b, pitch, vd in bar.melody:
            vel = int(max(30, min(92, 56 + 22 * intensity + vd + rng.randint(-4, 4))))
            st = cur_tick + int(round(beat_off * PPQ))
            dur = int(round(dur_b * PPQ * (1.6 if is_last else 1.05)))
            tr_piano.note(st, dur, 0, pitch, vel, rng.randint(-jitter_max, jitter_max))

        # Warm pad chords
        if idx >= spec.pad_enter_bar:
            pad_start = cur_tick
            pad_dur = bar_ticks + (PPQ * 2 if is_last else 20)
            pad_vel = int(38 + 26 * intensity)
            tr_pad.note(pad_start, pad_dur, 1, bass_note + 12 if bass_note < 40 else bass_note, pad_vel)
            for p in voicing[:4]:
                tr_pad.note(pad_start, pad_dur, 1, p, pad_vel - 4)
            tr_pad.cc_swell(
                pad_start, pad_start + bar_ticks, 1, 11,
                int(58 + 25 * intensity), int(80 + 36 * intensity), int(62 + 24 * intensity), steps=10
            )

        # Lush strings
        if idx >= spec.string_enter_bar:
            str_dur = bar_ticks + (PPQ * 2 if is_last else 30)
            str_vel = int(34 + 28 * intensity)
            for p in voicing[-3:]:
                sp = p + 12 if p < 62 else p
                tr_str.note(cur_tick, str_dur, 2, sp, str_vel)
            tr_str.cc_swell(
                cur_tick, cur_tick + bar_ticks, 2, 11,
                int(48 + 20 * intensity), int(76 + 38 * intensity), int(54 + 22 * intensity), steps=10
            )

        # Extra instrument (cello countermelody or delicate nylon harmonics)
        if tr_extra is not None and idx >= spec.extra_enter_bar:
            if spec.lead_extra_prog == 42:  # Cello
                c_pitch = bass_note + 12
                while c_pitch < 48:
                    c_pitch += 12
                while c_pitch > 64:
                    c_pitch -= 12
                tr_extra.note(cur_tick, bar_ticks + (PPQ * 2 if is_last else 0), 3, c_pitch, int(46 + 24 * intensity))
                if not is_last and idx % 2 == 1 and len(voicing) >= 2:
                    mid_p = voicing[1] - 12 if voicing[1] > 64 else voicing[1]
                    tr_extra.note(cur_tick + PPQ * 2, PPQ * 2, 3, mid_p, int(44 + 22 * intensity))
                tr_extra.cc_swell(
                    cur_tick, cur_tick + bar_ticks, 3, 11,
                    int(54 + 18 * intensity), int(84 + 30 * intensity), int(58 + 18 * intensity), steps=8
                )
            else:  # Nylon guitar delicate sparkle
                if not is_last:
                    for b_i, p_idx in [(0.5, 0), (1.75, 1), (2.5, -1), (3.5, 0)]:
                        gp = voicing[p_idx % len(voicing)] + 12
                        while gp > 84:
                            gp -= 12
                        tr_extra.note(
                            cur_tick + int(b_i * PPQ),
                            int(PPQ * 1.4),
                            3,
                            gp,
                            int(38 + 18 * intensity) + rng.randint(-4, 4),
                            rng.randint(-jitter_max, jitter_max),
                        )

        cur_tick += bar_ticks

    # Extra ring-out tail bar (~4 beats)
    total_beats = (cur_tick / PPQ) + 4.0
    duration_sec = (total_beats / spec.bpm) * 60.0

    mf.add_track(tr_piano)
    mf.add_track(tr_pad)
    mf.add_track(tr_str)
    if tr_extra is not None:
        mf.add_track(tr_extra)
    mf.write(midi_path)
    return duration_sec


def _build_track_specs() -> List[TrackSpec]:
    tracks: List[TrackSpec] = []

    # 1. 은혜의 새벽 피아노 (64 BPM, C major, ~105s -> 28 bars)
    p1 = [
        ("C", "add9", None), ("G", "maj", "B"), ("A", "min9", None), ("F", "maj9", None),
        ("C", "add9", "E"), ("F", "maj7", None), ("G", "7sus4", None), ("C", "add9", None),
        ("F", "maj9", None), ("G", "add9", None), ("E", "min7", None), ("A", "min9", None),
        ("D", "min9", None), ("G", "7sus4", None), ("C", "add9", None), ("C", "maj7", "E"),
        ("F", "maj9", None), ("G", "add9", "F"), ("E", "min7", None), ("A", "min7", None),
        ("F", "maj9", None), ("C", "add9", "E"), ("D", "min9", None), ("G", "7sus4", None),
        ("C", "add9", None), ("A", "min9", None), ("F", "maj9", None), ("C", "add9", None),
    ]
    mel1 = {
        2: [(0, 2, n("E", 5), 0), (2, 2, n("G", 5), 2)],
        3: [(0, 3, n("A", 5), 4), (3, 1, n("G", 5), -2)],
        4: [(0, 2, n("G", 5), 0), (2, 2, n("E", 5), -2)],
        5: [(0, 2, n("F", 5), 2), (2, 2, n("D", 5), -2)],
        6: [(0, 4, n("D", 5), 0)],
        7: [(0, 4, n("E", 5), -4)],
        8: [(0, 1.5, n("C", 5), 2), (1.5, 1.5, n("E", 5), 4), (3, 1, n("G", 5), 2)],
        9: [(0, 2, n("G", 5), 6), (2, 2, n("D", 5), 0)],
        10: [(0, 2, n("E", 5), 4), (2, 2, n("B", 4), -2)],
        11: [(0, 3, n("C", 5), 2), (3, 1, n("D", 5), 0)],
        12: [(0, 2, n("F", 5), 4), (2, 2, n("E", 5), 0)],
        13: [(0, 2, n("D", 5), 2), (2, 2, n("C", 5), -2)],
        14: [(0, 4, n("E", 5), 2)],
        16: [(0, 2, n("A", 5), 6), (2, 1, n("G", 5), 2), (3, 1, n("F", 5), 0)],
        17: [(0, 2, n("G", 5), 8), (2, 2, n("B", 5), 4)],
        18: [(0, 2, n("B", 5), 6), (2, 2, n("G", 5), 2)],
        19: [(0, 3, n("E", 5), 2), (3, 1, n("G", 5), 0)],
        20: [(0, 2, n("A", 5), 4), (2, 2, n("G", 5), 0)],
        21: [(0, 2, n("G", 5), 2), (2, 2, n("E", 5), -2)],
        22: [(0, 2, n("F", 5), 0), (2, 2, n("D", 5), -4)],
        23: [(0, 4, n("D", 5), -2)],
        24: [(0, 4, n("E", 5), 0)],
        25: [(0, 2, n("C", 5), -4), (2, 2, n("D", 5), -4)],
        26: [(0, 4, n("E", 5), -6)],
        27: [(0, 4, n("C", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="01_은혜의_새벽_피아노.mp3",
        title="은혜의 새벽 피아노",
        mood="묵상 · 위로 · 새벽기도",
        bpm=64,
        key_label="C Major",
        description="따뜻한 그랜드 피아노 아르페지오와 잔잔한 패드가 조화를 이루는 대표 묵상 BGM",
        seed=101,
        bars=[ChordBar(r, q, b, 4.0, mel1.get(i, [])) for i, (r, q, b) in enumerate(p1)],
        piano_prog=0, pad_prog=89, string_prog=49, lead_extra_prog=None,
        piano_vol=94, pad_vol=54, string_vol=40, arp_pattern="flowing",
        pad_enter_bar=2, string_enter_bar=12, octave_base=3,
    ))

    # 2. 깊은 기도 앰비언트 (58 BPM, Eb major, ~108s -> 25 bars)
    p2 = [
        ("Eb", "add9", None), ("Ab", "maj9", None), ("C", "min9", None), ("Bb", "sus4", None),
        ("Eb", "add9", "G"), ("Ab", "maj9", None), ("F", "min9", None), ("Bb", "7sus4", None),
        ("Ab", "maj9", None), ("Bb", "add9", "Ab"), ("G", "min7", None), ("C", "min9", None),
        ("Ab", "maj9", None), ("Eb", "add9", "G"), ("F", "min11", None), ("Bb", "7sus4", None),
        ("C", "min9", None), ("Ab", "maj9", None), ("Eb", "add9", None), ("Bb", "add9", "D"),
        ("Ab", "maj9", None), ("F", "min9", None), ("Bb", "sus4", None), ("Eb", "maj9", None),
        ("Eb", "add9", None),
    ]
    mel2 = {
        4: [(0, 4, n("Bb", 4), -4)],
        5: [(0, 2, n("C", 5), -2), (2, 2, n("Eb", 5), 0)],
        6: [(0, 4, n("G", 5), -2)],
        7: [(0, 4, n("F", 5), -4)],
        9: [(0, 2, n("Eb", 5), 0), (2, 2, n("D", 5), -2)],
        10: [(0, 4, n("Bb", 4), -4)],
        12: [(0, 2, n("C", 5), 0), (2, 2, n("G", 5), 2)],
        13: [(0, 4, n("G", 5), 0)],
        15: [(0, 4, n("F", 5), -2)],
        17: [(0, 2, n("Eb", 5), 2), (2, 2, n("C", 5), 0)],
        18: [(0, 4, n("Bb", 4), -2)],
        20: [(0, 4, n("C", 5), -4)],
        22: [(0, 4, n("D", 5), -4)],
        23: [(0, 4, n("Eb", 5), -6)],
        24: [(0, 4, n("G", 4), -8)],
    }
    tracks.append(TrackSpec(
        filename="02_깊은_기도_앰비언트.mp3",
        title="깊은 기도 앰비언트",
        mood="기도 · 경배 · 부드러운 말씀",
        bpm=58,
        key_label="Eb Major",
        description="풍성한 워십 패드와 느린 스트링 위로 피아노가 여백 있게 흐르는 깊은 기도용 배경음",
        seed=202,
        bars=[ChordBar(r, q, b, 4.0, mel2.get(i, [])) for i, (r, q, b) in enumerate(p2)],
        piano_prog=0, pad_prog=89, string_prog=49, lead_extra_prog=None,
        piano_vol=76, pad_vol=72, string_vol=54, arp_pattern="sparse",
        pad_enter_bar=0, string_enter_bar=4, octave_base=3,
    ))

    # 3. 소망의 아침 스트링 피아노 (70 BPM, D major, ~103s -> 29 bars)
    p3 = [
        ("D", "add9", None), ("A", "maj", "C#"), ("B", "min7", None), ("G", "maj9", None),
        ("D", "add9", "F#"), ("G", "maj7", None), ("E", "min9", None), ("A", "7sus4", None),
        ("G", "maj9", None), ("A", "add9", None), ("F#", "min7", None), ("B", "min9", None),
        ("E", "min9", None), ("A", "7sus4", None), ("D", "add9", None), ("D", "add9", "F#"),
        ("G", "maj9", None), ("A", "add9", None), ("B", "min9", None), ("F#", "min7", "A"),
        ("G", "maj9", None), ("D", "add9", "F#"), ("E", "min9", None), ("A", "7sus4", None),
        ("B", "min9", None), ("G", "maj9", None), ("D", "add9", "F#"), ("A", "7sus4", None),
        ("D", "add9", None),
    ]
    mel3 = {
        2: [(0, 1.5, n("F#", 5), 0), (1.5, 1.5, n("A", 5), 4), (3, 1, n("F#", 5), 0)],
        3: [(0, 2, n("B", 5), 4), (2, 2, n("A", 5), 0)],
        4: [(0, 2, n("F#", 5), 0), (2, 2, n("E", 5), -2)],
        5: [(0, 2, n("D", 5), -2), (2, 2, n("F#", 5), 2)],
        6: [(0, 2, n("G", 5), 2), (2, 2, n("E", 5), -2)],
        7: [(0, 4, n("E", 5), 0)],
        8: [(0, 2, n("B", 5), 6), (2, 2, n("A", 5), 2)],
        9: [(0, 2, n("A", 5), 6), (2, 2, n("F#", 5), 2)],
        10: [(0, 2, n("E", 5), 2), (2, 2, n("D", 5), 0)],
        11: [(0, 3, n("F#", 5), 4), (3, 1, n("A", 5), 2)],
        12: [(0, 2, n("G", 5), 4), (2, 2, n("F#", 5), 0)],
        13: [(0, 4, n("E", 5), 2)],
        14: [(0, 4, n("F#", 5), 0)],
        16: [(0, 1, n("D", 5), 4), (1, 1, n("F#", 5), 6), (2, 2, n("B", 5), 8)],
        17: [(0, 2, n("A", 5), 8), (2, 2, n("C#", 6), 6)],
        18: [(0, 2, n("D", 6), 8), (2, 2, n("B", 5), 4)],
        19: [(0, 2, n("A", 5), 4), (2, 2, n("F#", 5), 2)],
        20: [(0, 2, n("G", 5), 4), (2, 2, n("A", 5), 4)],
        21: [(0, 2, n("F#", 5), 2), (2, 2, n("D", 5), 0)],
        22: [(0, 2, n("E", 5), 0), (2, 2, n("F#", 5), 0)],
        23: [(0, 4, n("E", 5), 0)],
        24: [(0, 2, n("F#", 5), 0), (2, 2, n("D", 5), -2)],
        25: [(0, 4, n("B", 4), -4)],
        26: [(0, 4, n("A", 4), -4)],
        27: [(0, 4, n("E", 5), -4)],
        28: [(0, 4, n("F#", 5), -6)],
    }
    tracks.append(TrackSpec(
        filename="03_소망의_아침_스트링피아노.mp3",
        title="소망의 아침 스트링 피아노",
        mood="소망 · 축복 · 감사",
        bpm=70,
        key_label="D Major",
        description="밝은 8분음표 피아노와 따뜻한 스트링·첼로가 희망찬 말씀을 받쳐주는 곡",
        seed=303,
        bars=[ChordBar(r, q, b, 4.0, mel3.get(i, [])) for i, (r, q, b) in enumerate(p3)],
        piano_prog=0, pad_prog=89, string_prog=48, lead_extra_prog=42,
        piano_vol=90, pad_vol=48, string_vol=50, extra_vol=52, arp_pattern="gentle_pulse",
        pad_enter_bar=2, string_enter_bar=8, extra_enter_bar=8, octave_base=3,
    ))

    # 4. 십자가 묵상 첼로 피아노 (62 BPM, A minor -> C major, ~105s -> 26 bars)
    p4 = [
        ("A", "min9", None), ("F", "maj9", None), ("C", "add9", "E"), ("G", "sus4", None),
        ("A", "min9", None), ("D", "min9", None), ("F", "maj7", None), ("E", "7sus4", None),
        ("F", "maj9", None), ("G", "add9", None), ("A", "min9", None), ("E", "min7", "G"),
        ("F", "maj9", None), ("D", "min9", None), ("G", "7sus4", None), ("C", "add9", None),
        ("A", "min9", None), ("F", "maj9", None), ("D", "min9", None), ("G", "add9", "B"),
        ("C", "maj9", None), ("A", "min9", None), ("F", "maj9", None), ("G", "7sus4", None),
        ("F", "maj9", None), ("C", "add9", None),
    ]
    mel4 = {
        2: [(0, 2, n("C", 5), -2), (2, 2, n("E", 5), 0)],
        3: [(0, 4, n("D", 5), -2)],
        4: [(0, 2, n("C", 5), 0), (2, 2, n("B", 4), -2)],
        5: [(0, 2, n("A", 4), 0), (2, 2, n("F", 5), 2)],
        6: [(0, 2, n("E", 5), 2), (2, 2, n("C", 5), -2)],
        7: [(0, 4, n("B", 4), -2)],
        8: [(0, 2, n("C", 5), 2), (2, 2, n("E", 5), 4)],
        9: [(0, 2, n("D", 5), 2), (2, 2, n("G", 5), 4)],
        10: [(0, 3, n("A", 5), 6), (3, 1, n("G", 5), 2)],
        11: [(0, 4, n("E", 5), 0)],
        12: [(0, 2, n("F", 5), 4), (2, 2, n("E", 5), 0)],
        13: [(0, 2, n("D", 5), 2), (2, 2, n("C", 5), -2)],
        14: [(0, 4, n("D", 5), 0)],
        15: [(0, 4, n("E", 5), 2)],
        16: [(0, 2, n("E", 5), 4), (2, 2, n("C", 5), 0)],
        17: [(0, 2, n("F", 5), 4), (2, 2, n("A", 5), 6)],
        18: [(0, 2, n("G", 5), 4), (2, 2, n("F", 5), 2)],
        19: [(0, 4, n("G", 5), 4)],
        20: [(0, 3, n("G", 5), 4), (3, 1, n("E", 5), 0)],
        21: [(0, 4, n("C", 5), 0)],
        22: [(0, 4, n("A", 4), -4)],
        23: [(0, 4, n("D", 5), -4)],
        24: [(0, 4, n("C", 5), -6)],
        25: [(0, 4, n("E", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="04_십자가_묵상_첼로피아노.mp3",
        title="십자가 묵상 첼로 피아노",
        mood="회개 · 고난 · 십자가 묵상",
        bpm=62,
        key_label="A minor → C",
        description="담담한 단조 피아노에서 은혜로운 장조로 풀리며 첼로 선율이 감싸는 깊은 묵상곡",
        seed=404,
        bars=[ChordBar(r, q, b, 4.0, mel4.get(i, [])) for i, (r, q, b) in enumerate(p4)],
        piano_prog=0, pad_prog=89, string_prog=49, lead_extra_prog=42,
        piano_vol=90, pad_vol=50, string_vol=44, extra_vol=64, arp_pattern="sparse",
        pad_enter_bar=2, string_enter_bar=10, extra_enter_bar=4, octave_base=3,
    ))

    # 5. 말씀의 확신 시네마틱 (74 BPM, F major, ~107s -> 32 bars)
    p5 = [
        ("F", "add9", None), ("C", "add9", "E"), ("D", "min9", None), ("Bb", "maj9", None),
        ("F", "add9", None), ("G", "min9", None), ("Bb", "maj7", None), ("C", "7sus4", None),
        ("D", "min9", None), ("Bb", "maj9", None), ("F", "add9", None), ("C", "add9", None),
        ("D", "min9", None), ("Bb", "maj9", None), ("G", "min9", None), ("C", "7sus4", None),
        ("Bb", "maj9", None), ("C", "add9", None), ("D", "min9", None), ("F", "add9", "A"),
        ("Bb", "maj9", None), ("C", "add9", "Bb"), ("A", "min7", None), ("D", "min9", None),
        ("G", "min9", None), ("C", "7sus4", None), ("F", "add9", None), ("D", "min9", None),
        ("Bb", "maj9", None), ("C", "7sus4", None), ("F", "maj9", None), ("F", "add9", None),
    ]
    mel5 = {
        4: [(0, 2, n("A", 5), 0), (2, 2, n("F", 5), -2)],
        5: [(0, 2, n("G", 5), 2), (2, 2, n("D", 5), -2)],
        6: [(0, 2, n("F", 5), 2), (2, 2, n("G", 5), 2)],
        7: [(0, 4, n("G", 5), 2)],
        8: [(0, 1.5, n("F", 5), 2), (1.5, 1.5, n("A", 5), 4), (3, 1, n("C", 6), 6)],
        9: [(0, 4, n("D", 6), 6)],
        10: [(0, 2, n("C", 6), 6), (2, 2, n("A", 5), 2)],
        11: [(0, 4, n("G", 5), 2)],
        12: [(0, 2, n("A", 5), 4), (2, 2, n("F", 5), 2)],
        13: [(0, 2, n("D", 5), 2), (2, 2, n("F", 5), 4)],
        14: [(0, 2, n("G", 5), 4), (2, 2, n("A", 5), 4)],
        15: [(0, 4, n("G", 5), 2)],
        16: [(0, 2, n("D", 6), 8), (2, 2, n("C", 6), 6)],
        17: [(0, 2, n("E", 6), 6), (2, 2, n("C", 6), 4)],
        18: [(0, 2, n("D", 6), 8), (2, 2, n("A", 5), 4)],
        19: [(0, 4, n("C", 6), 6)],
        20: [(0, 2, n("D", 6), 8), (2, 2, n("F", 6), 6)],
        21: [(0, 2, n("E", 6), 8), (2, 2, n("C", 6), 4)],
        22: [(0, 2, n("C", 6), 4), (2, 2, n("A", 5), 2)],
        23: [(0, 4, n("A", 5), 2)],
        24: [(0, 2, n("Bb", 5), 2), (2, 2, n("G", 5), 0)],
        25: [(0, 4, n("G", 5), 0)],
        26: [(0, 4, n("A", 5), 0)],
        28: [(0, 4, n("F", 5), -2)],
        29: [(0, 4, n("G", 5), -4)],
        30: [(0, 4, n("A", 5), -6)],
        31: [(0, 4, n("F", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="05_말씀의_확신_시네마틱.mp3",
        title="말씀의 확신 시네마틱",
        mood="선포 · 도전 · 클라이맥스",
        bpm=74,
        key_label="F Major",
        description="점진적으로 고조되는 피아노와 웅장한 스트링이 힘 있는 선포 구간에 어울리는 곡",
        seed=505,
        bars=[ChordBar(r, q, b, 4.0, mel5.get(i, [])) for i, (r, q, b) in enumerate(p5)],
        piano_prog=0, pad_prog=89, string_prog=48, lead_extra_prog=42,
        piano_vol=94, pad_vol=58, string_vol=58, extra_vol=56, arp_pattern="gentle_pulse",
        pad_enter_bar=0, string_enter_bar=6, extra_enter_bar=10, octave_base=3,
    ))

    # 6. 평안한 동행 워십 EP (68 BPM, G major, ~102s -> 28 bars)
    p6 = [
        ("G", "maj9", None), ("E", "min9", None), ("C", "maj9", None), ("D", "7sus4", None),
        ("G", "add9", "B"), ("C", "maj9", None), ("A", "min9", None), ("D", "7sus4", None),
        ("C", "maj9", None), ("D", "69", None), ("B", "min7", None), ("E", "min9", None),
        ("A", "min9", None), ("D", "7sus4", None), ("G", "maj9", None), ("G", "add9", "B"),
        ("C", "maj9", None), ("D", "add9", "C"), ("B", "min7", None), ("E", "min9", None),
        ("C", "maj9", None), ("G", "add9", "B"), ("A", "min9", None), ("D", "7sus4", None),
        ("E", "min9", None), ("C", "maj9", None), ("D", "7sus4", None), ("G", "maj9", None),
    ]
    mel6 = {
        2: [(0, 2, n("B", 4), 0), (2, 2, n("D", 5), 2)],
        3: [(0, 2, n("E", 5), 2), (2, 2, n("D", 5), -2)],
        4: [(0, 2, n("D", 5), 0), (2, 2, n("G", 5), 4)],
        5: [(0, 4, n("E", 5), 2)],
        6: [(0, 2, n("C", 5), 0), (2, 2, n("D", 5), 0)],
        7: [(0, 4, n("D", 5), -2)],
        8: [(0, 1.5, n("E", 5), 2), (1.5, 1.5, n("G", 5), 4), (3, 1, n("A", 5), 4)],
        9: [(0, 4, n("F#", 5), 2)],
        10: [(0, 2, n("F#", 5), 2), (2, 2, n("D", 5), 0)],
        11: [(0, 4, n("E", 5), 2)],
        12: [(0, 2, n("E", 5), 2), (2, 2, n("C", 5), -2)],
        13: [(0, 4, n("D", 5), -2)],
        14: [(0, 4, n("B", 4), -2)],
        16: [(0, 2, n("G", 5), 4), (2, 2, n("E", 5), 2)],
        17: [(0, 2, n("F#", 5), 4), (2, 2, n("A", 5), 4)],
        18: [(0, 2, n("B", 5), 6), (2, 2, n("F#", 5), 2)],
        19: [(0, 4, n("G", 5), 4)],
        20: [(0, 2, n("E", 5), 2), (2, 2, n("G", 5), 4)],
        21: [(0, 4, n("D", 5), 0)],
        22: [(0, 2, n("C", 5), -2), (2, 2, n("B", 4), -4)],
        23: [(0, 4, n("A", 4), -4)],
        24: [(0, 4, n("B", 4), -4)],
        25: [(0, 4, n("C", 5), -4)],
        26: [(0, 4, n("D", 5), -6)],
        27: [(0, 4, n("B", 4), -8)],
    }
    tracks.append(TrackSpec(
        filename="06_평안한_동행_워십EP.mp3",
        title="평안한 동행 워십 EP",
        mood="청년부 · 일상 묵상 · 공감",
        bpm=68,
        key_label="G Major",
        description="부드러운 일렉트릭 피아노와 나일론 기타 하모닉스가 어우러진 모던 워십 언더스코어",
        seed=606,
        bars=[ChordBar(r, q, b, 4.0, mel6.get(i, [])) for i, (r, q, b) in enumerate(p6)],
        piano_prog=4, pad_prog=89, string_prog=49, lead_extra_prog=24,
        piano_vol=88, pad_vol=52, string_vol=36, extra_vol=46, arp_pattern="ep_broken",
        pad_enter_bar=2, string_enter_bar=12, extra_enter_bar=4, octave_base=3,
    ))

    return tracks


def _probe_duration(path: Path) -> float:
    proc = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(proc.stdout.strip())


def _volumedetect(path: Path) -> Tuple[Optional[float], Optional[float]]:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "volumedetect", "-f", "null", os.devnull],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    mean_m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", proc.stderr or "")
    max_m = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", proc.stderr or "")
    return (float(mean_m.group(1)) if mean_m else None, float(max_m.group(1)) if max_m else None)


def compose_all():
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    sf2 = find_soundfont()
    print(f"Using SoundFont: {sf2}")

    specs = _build_track_specs()
    catalog = []

    with tempfile.TemporaryDirectory(prefix="sermon_bgm_") as td:
        tmp = Path(td)
        for spec in specs:
            mid_path = tmp / f"{spec.seed}.mid"
            wav_path = tmp / f"{spec.seed}.wav"
            mp3_path = BGM_DIR / spec.filename

            est_dur = render_track_midi(spec, mid_path)
            print(f"\n[{spec.filename}] est {est_dur:.1f}s ({spec.bpm} BPM, {spec.key_label})")

            subprocess.run(
                [
                    "fluidsynth", "-ni",
                    "-g", "0.85",
                    "-R", "1", "-C", "1",
                    "-o", "synth.reverb.room-size=0.82",
                    "-o", "synth.reverb.damp=0.45",
                    "-o", "synth.reverb.width=0.9",
                    "-o", "synth.reverb.level=0.52",
                    "-r", "44100",
                    "-F", str(wav_path),
                    sf2, str(mid_path),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            raw_dur = _probe_duration(wav_path)
            target_dur = min(raw_dur, 118.0)
            fade_out_st = max(1.0, target_dur - 3.5)

            af = (
                f"highpass=f=45,lowpass=f=9500,"
                f"equalizer=f=2200:t=q:w=1.2:g=-3.5,"
                f"afade=t=in:st=0:d=2.5,"
                f"afade=t=out:st={fade_out_st:.2f}:d=3.5,"
                f"loudnorm=I=-18:TP=-2.0:LRA=9"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(wav_path),
                    "-t", f"{target_dur:.2f}",
                    "-af", af,
                    "-c:a", "libmp3lame", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    "-metadata", f"title={spec.title}",
                    "-metadata", "artist=Sermon Shorts Studio (Original CC0)",
                    str(mp3_path),
                ],
                check=True,
            )

            final_dur = round(_probe_duration(mp3_path), 1)
            mean_db, max_db = _volumedetect(mp3_path)
            size_mb = round(mp3_path.stat().st_size / (1024 * 1024), 2)
            print(f"  -> {final_dur}s | {size_mb} MB | mean={mean_db} dB | max={max_db} dB")

            catalog.append({
                "filename": spec.filename,
                "title": spec.title,
                "mood": spec.mood,
                "bpm": spec.bpm,
                "key": spec.key_label,
                "duration_sec": final_dur,
                "description": spec.description,
                "license": "Original AI/Procedural Composition (Copyright-Free)",
            })

    catalog_path = BGM_DIR / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(catalog)} tracks and catalog to {catalog_path}")


if __name__ == "__main__":
    compose_all()

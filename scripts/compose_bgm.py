#!/usr/bin/env python3
"""
Compose 12 original, copyright-free worship/sermon underscore BGM tracks.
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
import sys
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
        "5":       [0, 7, 12],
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
    piano_prog: int = 0          # GM 0=Acoustic Grand Piano, 4=EP, 12=Marimba, 19=Church Organ, 24=Nylon Guitar, 46=Harp, 107=Koto
    pad_prog: int = 89           # GM 89=Warm Pad, 91=Choir Pad
    string_prog: int = 48        # GM 48=String Ensemble 1, 49=Slow Strings
    lead_extra_prog: Optional[int] = None  # GM 42=Cello, 24=Nylon Guitar, 77=Shakuhachi, 73=Flute, 11=Vibraphone, 52=Choir Aahs
    choir_brass_prog: Optional[int] = None # GM Ch. 4: 52=Choir Aahs, 60=French Horn, 91=Choir Pad, 47=Timpani
    piano_vol: int = 92
    pad_vol: int = 56
    string_vol: int = 48
    extra_vol: int = 58
    choir_brass_vol: int = 56
    arp_pattern: str = "flowing"   # flowing | sparse | gentle_pulse | ep_broken | gugak_gayageum | african_groove | fingerstyle | organ_chorale | lofi_rhodes | orchestral_march
    perc_pattern: str = "none"     # none | gugak_calm | african_baba | lofi_brush | orchestral_timpani
    pad_enter_bar: int = 2
    string_enter_bar: int = 8
    extra_enter_bar: int = 8
    choir_brass_enter_bar: int = 4
    octave_base: int = 3
    use_pedal: bool = True
    melody_on_extra: bool = False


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
    use_pedal: bool = True,
):
    jitter_max = ms_to_ticks(12, bpm)
    base_vel = int(42 + 26 * intensity)
    fifth = bass_note + 7
    oct_up = bass_note + 12

    if use_pedal:
        tr.pedal(bar_start, bar_start + bar_ticks, ch)

    if pattern == "gugak_gayageum":
        # Pentatonic plucked zither feel with delicate grace-note ornaments
        tr.note(bar_start, int(bar_ticks * 0.78), ch, bass_note + 12, int(base_vel * 0.92), rng.randint(-jitter_max, jitter_max))
        hits = [(0.5, fifth + 12, 0.72), (1.5, voicing[0], 0.85), (2.25, voicing[min(1, len(voicing) - 1)], 0.76), (3.0, voicing[-1], 0.88)]
        for beat, p, vm in hits:
            st = bar_start + int(beat * PPQ)
            if st >= bar_start + bar_ticks - 30:
                continue
            if beat in (1.5, 3.0) and rng.random() < 0.7:
                # Subtle grace note 2 semitones below (Korean sigimsae feel)
                tr.note(max(0, st - ms_to_ticks(45, bpm)), ms_to_ticks(48, bpm), ch, p - 2, int(base_vel * 0.42), 0)
            tr.note(st, int(PPQ * 1.45), ch, p, int(base_vel * vm) + rng.randint(-3, 3), rng.randint(-jitter_max, jitter_max))
        return

    if pattern == "african_groove":
        # Joyful Baba-Yetu-inspired syncopated marimba ostinato
        tr.note(bar_start, int(PPQ * 0.9), ch, bass_note + 12, int(base_vel * 0.92), 0)
        tr.note(bar_start + int(PPQ * 1.5), int(PPQ * 0.6), ch, fifth + 12, int(base_vel * 0.75), 0)
        tr.note(bar_start + int(PPQ * 3.0), int(PPQ * 0.8), ch, oct_up, int(base_vel * 0.86), 0)
        hi = [p + (12 if p < 62 else 0) for p in voicing]
        seq = [
            (0.0, hi[0], 0.92), (0.5, hi[-1], 0.68), (1.0, hi[min(1, len(hi) - 1)], 0.82),
            (1.5, hi[-1], 0.74), (2.0, hi[0], 0.88), (2.5, hi[min(2, len(hi) - 1)], 0.78),
            (3.0, hi[-1], 0.86), (3.5, hi[min(1, len(hi) - 1)], 0.68),
        ]
        for beat, p, vm in seq:
            st = bar_start + int(beat * PPQ)
            vel = int(base_vel * vm * (0.95 + 0.1 * intensity)) + rng.randint(-4, 4)
            tr.note(st, int(PPQ * 0.55), ch, p, vel, rng.randint(-jitter_max // 2, jitter_max // 2))
        return

    if pattern == "fingerstyle":
        # Warm acoustic guitar Travis picking
        picks = [
            (0.0, bass_note + 12, 1.8, 0.95),
            (0.5, voicing[0], 1.2, 0.72),
            (1.0, fifth + 12, 1.2, 0.82),
            (1.5, voicing[-1], 1.3, 0.86),
            (2.0, bass_note + 12, 1.8, 0.90),
            (2.5, voicing[min(1, len(voicing) - 1)], 1.2, 0.76),
            (3.0, fifth + 12, 1.0, 0.78),
            (3.5, voicing[-1], 1.1, 0.80),
        ]
        for beat, p, dur_b, vm in picks:
            st = bar_start + int(beat * PPQ)
            tr.note(st, int(PPQ * dur_b), ch, p, int(base_vel * vm) + rng.randint(-4, 4), rng.randint(-jitter_max, jitter_max))
        return

    if pattern == "organ_chorale":
        # Reverent pipe organ sustained hymn voicing + pedal anchor
        tr.note(bar_start, int(bar_ticks * 0.98), ch, bass_note, int(base_vel * 0.95), 0)
        for i, p in enumerate(voicing[:4]):
            tr.note(bar_start + i * 10, int(bar_ticks * 0.96), ch, p, int(base_vel * 0.84) + rng.randint(-2, 2), 0)
        if len(voicing) >= 3:
            tr.note(bar_start + int(PPQ * 2.0), int(PPQ * 1.9), ch, voicing[-1] + (12 if voicing[-1] < 68 else 0), int(base_vel * 0.62), 0)
        return

    if pattern == "lofi_rhodes":
        # Lush Rhodes 9th/11th chords with gentle laid-back swing
        tr.note(bar_start, int(bar_ticks * 0.92), ch, bass_note + 12 if bass_note < 40 else bass_note, int(base_vel * 0.86), 6)
        swing = ms_to_ticks(22, bpm)
        for i, p in enumerate(voicing):
            tr.note(bar_start + i * 24, int(PPQ * 2.3), ch, p, int(base_vel * 0.82) + rng.randint(-3, 3), 0)
        # Soft syncopated restrike on beat 2.5
        if len(voicing) >= 2:
            st2 = bar_start + int(PPQ * 2.5) + swing
            for p in voicing[-2:]:
                tr.note(st2, int(PPQ * 1.25), ch, p, int(base_vel * 0.58) + rng.randint(-3, 3), 0)
        return

    if pattern == "orchestral_march":
        # Sweeping harp/piano cinematic rising arpeggio
        tr.note(bar_start, int(bar_ticks * 0.95), ch, bass_note, int(base_vel * 0.94), 0)
        pool = [fifth + 12, oct_up] + voicing + [voicing[-1] + 12 if voicing[-1] < 72 else voicing[-1]]
        for i in range(8):
            st = bar_start + i * (PPQ // 2)
            p = pool[i % len(pool)]
            vel = int(base_vel * (0.72 + 0.25 * math.sin((i / 7.0) * math.pi))) + rng.randint(-3, 3)
            tr.note(st, int(PPQ * 1.6), ch, p, vel, rng.randint(-jitter_max // 2, jitter_max // 2))
        return

    # Left hand root anchor (legacy patterns)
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


def add_percussion(
    tr_perc: MidiTrack,
    tr_timp: Optional[MidiTrack],
    bar_idx: int,
    total_bars: int,
    bar_start: int,
    bass_note: int,
    rng: random.Random,
    bpm: float,
    pattern: str,
    intensity: float,
):
    if pattern == "none" or bar_idx == total_bars - 1:
        return
    jitter = ms_to_ticks(8, bpm)

    if pattern == "gugak_calm":
        # Ultra-gentle Korean temple drum (Low Floor Tom 41) & woodblock (77)
        if bar_idx % 2 == 0:
            tr_perc.note(bar_start, PPQ // 2, 9, 41, int(34 + 18 * intensity), 0)
        if bar_idx >= 4 and bar_idx % 4 == 2:
            tr_perc.note(bar_start + int(PPQ * 2.5), PPQ // 4, 9, 77, int(28 + 14 * intensity), rng.randint(-jitter, jitter))
        if bar_idx >= 8 and bar_idx % 4 == 3:
            tr_perc.note(bar_start + int(PPQ * 3.0), PPQ // 3, 9, 43, int(26 + 12 * intensity), 0)
    elif pattern == "african_baba":
        # Joyful African choral-orchestral groove: Kick 36, Congas 62/63/64, Bongos 60/61, Shaker 70
        v = 0.55 + 0.45 * intensity
        for i in range(8):
            st = bar_start + i * (PPQ // 2)
            # Continuous gentle shaker groove
            tr_perc.note(st, PPQ // 4, 9, 70, int((34 if i % 2 == 0 else 22) * v) + rng.randint(-3, 3), rng.randint(-jitter // 2, jitter // 2))
        if bar_idx >= 2:
            # Syncopated conga/bongo pattern (authentic 3-3-2 feel inside 4/4)
            hits = [
                (0.0, 64, 66), (0.75, 62, 54), (1.5, 63, 62),
                (2.0, 60, 48), (2.5, 62, 56), (3.0, 64, 62), (3.5, 61, 46),
            ]
            for beat, note_id, bv in hits:
                tr_perc.note(bar_start + int(beat * PPQ), PPQ // 3, 9, note_id, int(bv * v) + rng.randint(-4, 4), rng.randint(-jitter, jitter))
        if bar_idx >= 4:
            # Warm grounding kick pulse
            tr_perc.note(bar_start, PPQ // 2, 9, 36, int(72 * v), 0)
            tr_perc.note(bar_start + int(PPQ * 1.5), PPQ // 2, 9, 36, int(52 * v), 0)
            tr_perc.note(bar_start + int(PPQ * 2.5), PPQ // 2, 9, 36, int(58 * v), 0)
        if bar_idx % 8 == 0 and bar_idx >= 8:
            tr_perc.note(bar_start, PPQ, 9, 57, int(44 * v), 0)  # soft Crash 2 swell on section lift
    elif pattern == "lofi_brush":
        # Soft lo-fi chill worship groove
        v = 0.50 + 0.35 * intensity
        swing = ms_to_ticks(22, bpm)
        tr_perc.note(bar_start, PPQ // 3, 9, 36, int(58 * v), 0)
        if bar_idx % 2 == 1:
            tr_perc.note(bar_start + int(PPQ * 2.5) + swing, PPQ // 3, 9, 36, int(46 * v), 0)
        tr_perc.note(bar_start + PPQ, PPQ // 4, 9, 37, int(44 * v), rng.randint(-jitter, jitter))  # rim/side stick
        tr_perc.note(bar_start + PPQ * 3, PPQ // 4, 9, 37, int(42 * v), rng.randint(-jitter, jitter))
        for i in range(4):
            tr_perc.note(bar_start + i * PPQ, PPQ // 4, 9, 42, int(26 * v), 0)
            tr_perc.note(bar_start + i * PPQ + PPQ // 2 + swing, PPQ // 4, 9, 70, int(24 * v), 0)
    elif pattern == "orchestral_timpani":
        v = 0.45 + 0.55 * intensity
        if tr_timp is not None and bar_idx >= 4:
            tp = bass_note
            while tp < 36:
                tp += 12
            while tp > 50:
                tp -= 12
            if bar_idx % 2 == 0:
                tr_timp.note(bar_start, PPQ * 2, 5, tp, int(68 * v), 0)
            if bar_idx % 4 == 3 and bar_idx >= 8:
                # Rising orchestral fill into next section
                for b_off, vm in [(2.5, 0.45), (3.0, 0.60), (3.5, 0.78)]:
                    tr_timp.note(bar_start + int(b_off * PPQ), PPQ // 2, 5, tp, int(74 * v * vm), 0)
        if bar_idx >= 8 and bar_idx % 4 == 0:
            tr_perc.note(bar_start, PPQ, 9, 57, int(46 * v), 0)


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
        tr_extra.cc(0, 3, 10, 76 if spec.lead_extra_prog in (24, 73) else 52)
        tr_extra.cc(0, 3, 11, 92)
        tr_extra.cc(0, 3, 91, 94)

    tr_cb = None
    if spec.choir_brass_prog is not None:
        tr_cb = MidiTrack("ChoirBrass")
        tr_cb.program_change(0, 4, spec.choir_brass_prog)
        tr_cb.cc(0, 4, 7, spec.choir_brass_vol)
        tr_cb.cc(0, 4, 10, 64)
        tr_cb.cc(0, 4, 11, 76)
        tr_cb.cc(0, 4, 91, 102)

    tr_timp = None
    tr_perc = None
    if spec.perc_pattern != "none":
        tr_perc = MidiTrack("Percussion")
        tr_perc.cc(0, 9, 7, 78)
        tr_perc.cc(0, 9, 91, 66)
        if spec.perc_pattern == "orchestral_timpani":
            tr_timp = MidiTrack("Timpani")
            tr_timp.program_change(0, 5, 47)  # GM Timpani
            tr_timp.cc(0, 5, 7, 76)
            tr_timp.cc(0, 5, 91, 88)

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

        # Piano / Primary instrument arpeggio & accompaniment
        is_last = idx == total_bars - 1
        if is_last:
            if spec.use_pedal:
                tr_piano.pedal(cur_tick, cur_tick + bar_ticks + PPQ * 2, 0)
            tr_piano.note(cur_tick, bar_ticks + PPQ * 2, 0, bass_note, 54, 0)
            for i, p in enumerate(voicing):
                tr_piano.note(cur_tick + i * 38, bar_ticks + PPQ * 2, 0, p, 48 + (i == len(voicing) - 1) * 5, 0)
        else:
            add_arpeggio(
                tr_piano, 0, cur_tick, bar_ticks, bass_note, voicing,
                rng, spec.bpm, spec.arp_pattern, intensity, use_pedal=spec.use_pedal,
            )

        # Melody notes (either on primary keys or on Ch.3 extra solo/choir instrument)
        if spec.melody_on_extra and tr_extra is not None:
            for beat_off, dur_b, pitch, vd in bar.melody:
                vel = int(max(36, min(102, 58 + 26 * intensity + vd + rng.randint(-3, 3))))
                st = cur_tick + int(round(beat_off * PPQ))
                dur = int(round(dur_b * PPQ * (1.5 if is_last else 1.04)))
                tr_extra.note(st, dur, 3, pitch, vel, rng.randint(-jitter_max // 2, jitter_max // 2))
                if spec.lead_extra_prog == 52 and idx >= total_bars // 3 and not is_last:
                    # Lush choral harmony support a fifth/octave below on soaring Baba Yetu chorus
                    tr_extra.note(st, dur, 3, pitch - 12 if pitch >= 67 else pitch - 5, int(vel * 0.68), 0)
            if bar.melody:
                tr_extra.cc_swell(
                    cur_tick, cur_tick + bar_ticks, 3, 11,
                    int(62 + 20 * intensity), int(94 + 28 * intensity), int(64 + 18 * intensity), steps=8
                )
        else:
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

        # Extra instrument countermelody (only when bar.melody isn't routed to extra)
        if tr_extra is not None and not spec.melody_on_extra and idx >= spec.extra_enter_bar:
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

        # Optional Ch.4 Choir / French Horn layer
        if tr_cb is not None and idx >= spec.choir_brass_enter_bar:
            cb_dur = bar_ticks + (PPQ * 2 if is_last else 25)
            cb_vel = int(38 + 30 * intensity)
            if spec.choir_brass_prog == 60:  # French Horn warm fifths
                h_root = bass_note + 12
                while h_root < 50:
                    h_root += 12
                while h_root > 62:
                    h_root -= 12
                tr_cb.note(cur_tick, cb_dur, 4, h_root, cb_vel)
                if not is_last and idx >= spec.choir_brass_enter_bar + 4:
                    tr_cb.note(cur_tick + PPQ, int(PPQ * 2.8), 4, h_root + 7, int(cb_vel * 0.82))
            else:  # Choir Aahs / Choir Pad
                for p in voicing[-3:]:
                    tr_cb.note(cur_tick, cb_dur, 4, p, cb_vel)
            tr_cb.cc_swell(
                cur_tick, cur_tick + bar_ticks, 4, 11,
                int(52 + 22 * intensity), int(86 + 34 * intensity), int(58 + 20 * intensity), steps=8
            )

        # Optional Ch.9 percussion & Timpani
        if tr_perc is not None:
            add_percussion(tr_perc, tr_timp, idx, total_bars, cur_tick, bass_note, rng, spec.bpm, spec.perc_pattern, intensity)

        cur_tick += bar_ticks

    # Extra ring-out tail bar (~4 beats)
    total_beats = (cur_tick / PPQ) + 4.0
    duration_sec = (total_beats / spec.bpm) * 60.0

    mf.add_track(tr_piano)
    mf.add_track(tr_pad)
    mf.add_track(tr_str)
    if tr_extra is not None:
        mf.add_track(tr_extra)
    if tr_cb is not None:
        mf.add_track(tr_cb)
    if tr_timp is not None:
        mf.add_track(tr_timp)
    if tr_perc is not None:
        mf.add_track(tr_perc)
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

    # 7. 산사의 새벽 — 국악풍 묵상 (62 BPM, D 평조 5음계 D-E-G-A-B, ~101s -> 26 bars)
    p7 = [
        ("D", "5", None), ("A", "sus4", "D"), ("G", "add9no3", "D"), ("D", "sus2", None),
        ("B", "min7", None), ("G", "add9no3", None), ("A", "sus4", None), ("D", "5", None),
        ("E", "min7", None), ("D", "sus2", None), ("G", "add9no3", None), ("A", "sus4", None),
        ("B", "min7", None), ("E", "min7", None), ("A", "sus4", None), ("D", "5", None),
        ("G", "add9no3", None), ("A", "sus4", None), ("B", "min7", None), ("D", "sus2", None),
        ("E", "min7", None), ("G", "add9no3", None), ("A", "sus4", None), ("B", "min7", None),
        ("G", "add9no3", None), ("D", "5", None),
    ]
    mel7 = {
        2: [(0, 2.5, n("A", 5), 2), (2.5, 1.5, n("G", 5), -2)],
        3: [(0, 2.0, n("E", 5), 0), (2.0, 2.0, n("D", 5), -2)],
        4: [(0, 2.0, n("B", 4), -2), (2.0, 1.0, n("D", 5), 0), (3.0, 1.0, n("E", 5), 2)],
        5: [(0, 3.0, n("G", 5), 2), (3.0, 1.0, n("A", 5), 4)],
        6: [(0, 2.0, n("E", 5), 0), (2.0, 2.0, n("A", 5), 0)],
        7: [(0, 4.0, n("D", 5), -4)],
        8: [(0, 2.0, n("E", 5), 2), (2.0, 2.0, n("G", 5), 4)],
        9: [(0, 2.5, n("A", 5), 4), (2.5, 1.5, n("B", 5), 6)],
        10: [(0, 2.0, n("D", 6), 6), (2.0, 2.0, n("B", 5), 4)],
        11: [(0, 4.0, n("A", 5), 2)],
        12: [(0, 2.0, n("B", 5), 4), (2.0, 2.0, n("A", 5), 2)],
        13: [(0, 2.0, n("G", 5), 0), (2.0, 2.0, n("E", 5), -2)],
        14: [(0, 2.0, n("D", 5), -2), (2.0, 2.0, n("E", 5), 0)],
        15: [(0, 4.0, n("D", 5), -4)],
        16: [(0, 1.5, n("G", 5), 4), (1.5, 1.5, n("A", 5), 6), (3.0, 1.0, n("B", 5), 4)],
        17: [(0, 2.0, n("A", 5), 4), (2.0, 2.0, n("E", 5), 0)],
        18: [(0, 2.5, n("B", 5), 6), (2.5, 1.5, n("D", 6), 8)],
        19: [(0, 4.0, n("A", 5), 4)],
        20: [(0, 2.0, n("G", 5), 2), (2.0, 2.0, n("E", 5), 0)],
        21: [(0, 2.0, n("D", 5), -2), (2.0, 2.0, n("G", 5), 0)],
        22: [(0, 4.0, n("E", 5), -2)],
        23: [(0, 4.0, n("D", 5), -4)],
        24: [(0, 2.0, n("E", 5), -4), (2.0, 2.0, n("D", 5), -6)],
        25: [(0, 4.0, n("D", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="07_산사의_새벽_국악풍.mp3",
        title="산사의 새벽 (국악풍 묵상)",
        mood="국악풍 · 고요한 묵상 · 한국적 정서",
        bpm=62,
        key_label="D 평조 (5음계)",
        description="가야금 느낌의 뜯는 현 선율과 대금풍 피리, 절제된 장구가 어우러진 한국적 새벽 묵상곡",
        seed=707,
        bars=[ChordBar(r, q, b, 4.0, mel7.get(i, [])) for i, (r, q, b) in enumerate(p7)],
        piano_prog=107, pad_prog=89, string_prog=49, lead_extra_prog=77,
        piano_vol=90, pad_vol=42, string_vol=44, extra_vol=74,
        arp_pattern="gugak_gayageum", perc_pattern="gugak_calm",
        pad_enter_bar=2, string_enter_bar=8, extra_enter_bar=2, octave_base=3,
        use_pedal=False, melody_on_extra=True,
    ))

    # 8. 온 열방의 찬양 — 바바예투 스타일 아프리칸 오케스트라·합창 (112 BPM, D Major, ~103s -> 48 bars)
    baba_phrase_a = [("D", "add9", None), ("G", "maj", "D"), ("A", "sus4", "D"), ("G", "maj", "B")]
    baba_phrase_b = [("B", "min7", None), ("G", "maj9", None), ("D", "add9", "F#"), ("A", "sus4", None)]
    baba_phrase_c = [("G", "maj9", None), ("A", "add9", None), ("B", "min9", None), ("A", "add9", "C#")]
    p8 = (
        baba_phrase_a * 2 + baba_phrase_b * 2 + baba_phrase_c + baba_phrase_a
        + baba_phrase_b * 2 + baba_phrase_c + baba_phrase_b + baba_phrase_a
        + [("G", "maj9", None), ("A", "sus4", None), ("D", "add9", None), ("D", "add9", None)]
    )  # 48 bars
    mel8 = {}
    for base in (8, 24, 36):
        mel8[base + 0] = [(0, 1.5, n("F#", 5), 6), (1.5, 1.5, n("G", 5), 6), (3, 1, n("A", 5), 8)]
        mel8[base + 1] = [(0, 2.0, n("B", 5), 8), (2, 1.0, n("A", 5), 6), (3, 1, n("G", 5), 4)]
        mel8[base + 2] = [(0, 2.5, n("A", 5), 8), (2.5, 1.5, n("F#", 5), 6)]
        mel8[base + 3] = [(0, 4.0, n("E", 5), 4)]
        mel8[base + 4] = [(0, 1.5, n("D", 5), 4), (1.5, 1.5, n("F#", 5), 6), (3, 1, n("A", 5), 8)]
        mel8[base + 5] = [(0, 2.0, n("B", 5), 10), (2, 2.0, n("D", 6), 10)]
        mel8[base + 6] = [(0, 2.0, n("A", 5), 8), (2, 2.0, n("F#", 5), 6)]
        mel8[base + 7] = [(0, 4.0, n("A", 5), 6)]
    for base in (16, 32):
        mel8[base + 0] = [(0, 2.0, n("B", 5), 8), (2, 2.0, n("G", 5), 6)]
        mel8[base + 1] = [(0, 2.0, n("A", 5), 8), (2, 2.0, n("C#", 6), 10)]
        mel8[base + 2] = [(0, 2.0, n("D", 6), 12), (2, 2.0, n("B", 5), 8)]
        mel8[base + 3] = [(0, 4.0, n("A", 5), 6)]
    mel8[44] = [(0, 2.0, n("G", 5), 4), (2, 2.0, n("B", 5), 4)]
    mel8[45] = [(0, 4.0, n("A", 5), 2)]
    mel8[46] = [(0, 4.0, n("F#", 5), -2)]
    mel8[47] = [(0, 4.0, n("D", 5), -6)]
    tracks.append(TrackSpec(
        filename="08_온_열방의_찬양_아프리칸합창.mp3",
        title="온 열방의 찬양 (바바예투 스타일)",
        mood="월드 오케스트라 · 웅장한 합창 · 선교/비전",
        bpm=112,
        key_label="D Major",
        description="아프리칸 마림바·콩가 리듬 위에 장엄한 합창과 호른, 스트링이 비상하는 월드 찬양 언더스코어",
        seed=808,
        bars=[ChordBar(r, q, b, 4.0, mel8.get(i, [])) for i, (r, q, b) in enumerate(p8)],
        piano_prog=12, pad_prog=91, string_prog=48, lead_extra_prog=52, choir_brass_prog=60,
        piano_vol=88, pad_vol=50, string_vol=64, extra_vol=76, choir_brass_vol=54,
        arp_pattern="african_groove", perc_pattern="african_baba",
        pad_enter_bar=4, string_enter_bar=8, extra_enter_bar=8, choir_brass_enter_bar=12,
        octave_base=3, use_pedal=False, melody_on_extra=True,
    ))

    # 9. 고요한 호숫가 어쿠스틱 기타 (72 BPM, G Major, ~106s -> 32 bars)
    p9 = [
        ("G", "add9", None), ("D", "maj", "F#"), ("E", "min7", None), ("C", "maj9", None),
        ("G", "add9", "B"), ("C", "add9", None), ("A", "min7", None), ("D", "7sus4", None),
        ("C", "maj9", None), ("D", "6", None), ("B", "min7", None), ("E", "min7", None),
        ("A", "min7", None), ("D", "7sus4", None), ("G", "add9", None), ("G", "maj7", "F#"),
        ("E", "min7", None), ("B", "min7", None), ("C", "maj9", None), ("G", "add9", "B"),
        ("A", "min7", None), ("G", "add9", "B"), ("C", "maj9", None), ("D", "7sus4", None),
        ("G", "add9", None), ("C", "maj9", None), ("E", "min7", None), ("D", "7sus4", None),
        ("C", "maj9", None), ("A", "min7", None), ("D", "7sus4", None), ("G", "add9", None),
    ]
    mel9 = {
        4: [(0, 2, n("B", 5), 0), (2, 2, n("D", 6), 2)],
        5: [(0, 3, n("C", 6), 2), (3, 1, n("B", 5), 0)],
        6: [(0, 2, n("A", 5), 0), (2, 2, n("G", 5), -2)],
        7: [(0, 4, n("A", 5), -2)],
        8: [(0, 2, n("G", 5), 2), (2, 2, n("B", 5), 4)],
        9: [(0, 4, n("A", 5), 2)],
        10: [(0, 2, n("F#", 5), 0), (2, 2, n("G", 5), 2)],
        11: [(0, 4, n("E", 5), 0)],
        12: [(0, 2, n("E", 5), 0), (2, 2, n("C", 5), -2)],
        13: [(0, 4, n("D", 5), -2)],
        14: [(0, 4, n("B", 4), -2)],
        16: [(0, 2, n("B", 5), 4), (2, 2, n("A", 5), 2)],
        17: [(0, 4, n("F#", 5), 2)],
        18: [(0, 2, n("G", 5), 4), (2, 2, n("E", 5), 0)],
        19: [(0, 4, n("D", 5), 0)],
        20: [(0, 2, n("E", 5), 2), (2, 2, n("G", 5), 4)],
        21: [(0, 4, n("B", 5), 2)],
        22: [(0, 2, n("C", 6), 4), (2, 2, n("B", 5), 2)],
        23: [(0, 4, n("A", 5), 0)],
        24: [(0, 4, n("G", 5), -2)],
        25: [(0, 2, n("E", 5), -2), (2, 2, n("G", 5), -2)],
        26: [(0, 4, n("B", 4), -4)],
        27: [(0, 4, n("A", 4), -4)],
        28: [(0, 4, n("G", 4), -4)],
        31: [(0, 4, n("G", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="09_고요한_호숫가_어쿠스틱기타.mp3",
        title="고요한 호숫가 어쿠스틱 기타",
        mood="어쿠스틱 포크 · 따뜻한 간증 · 위로",
        bpm=72,
        key_label="G Major",
        description="핑거스타일 나일론 기타 아르페지오와 맑은 플루트 선율이 포근하게 감싸는 어쿠스틱 언더스코어",
        seed=909,
        bars=[ChordBar(r, q, b, 4.0, mel9.get(i, [])) for i, (r, q, b) in enumerate(p9)],
        piano_prog=24, pad_prog=89, string_prog=49, lead_extra_prog=73, choir_brass_prog=None,
        piano_vol=94, pad_vol=40, string_vol=38, extra_vol=64,
        arp_pattern="fingerstyle", perc_pattern="none",
        pad_enter_bar=4, string_enter_bar=12, extra_enter_bar=4, octave_base=3,
        use_pedal=False, melody_on_extra=True,
    ))

    # 10. 은혜의 성가대 오르간 & 합창 (60 BPM, F Major, ~104s -> 26 bars)
    p10 = [
        ("F", "maj", None), ("C", "maj", "E"), ("D", "min7", None), ("A", "min", "C"),
        ("Bb", "maj7", None), ("F", "maj", "A"), ("G", "min7", None), ("C", "7sus4", None),
        ("F", "maj", None), ("D", "min7", None), ("Bb", "maj7", None), ("C", "add9", None),
        ("A", "min7", None), ("D", "min7", None), ("G", "min7", None), ("C", "7sus4", None),
        ("Bb", "maj7", None), ("C", "maj", "Bb"), ("A", "min7", None), ("D", "min7", None),
        ("G", "min7", None), ("C", "7sus4", None), ("F", "maj", "A"), ("Bb", "maj7", None),
        ("C", "7sus4", None), ("F", "maj", None),
    ]
    mel10 = {
        2: [(0, 2, n("A", 4), 2), (2, 2, n("C", 5), 4)],
        3: [(0, 4, n("F", 5), 4)],
        4: [(0, 2, n("E", 5), 2), (2, 2, n("D", 5), 0)],
        5: [(0, 4, n("C", 5), 0)],
        6: [(0, 2, n("D", 5), 2), (2, 2, n("Bb", 4), 0)],
        7: [(0, 4, n("C", 5), 0)],
        8: [(0, 2, n("A", 4), 0), (2, 2, n("C", 5), 2)],
        9: [(0, 4, n("F", 5), 4)],
        10: [(0, 2, n("G", 5), 6), (2, 2, n("F", 5), 4)],
        11: [(0, 4, n("E", 5), 4)],
        12: [(0, 2, n("E", 5), 2), (2, 2, n("C", 5), 0)],
        13: [(0, 4, n("D", 5), 2)],
        14: [(0, 2, n("D", 5), 2), (2, 2, n("Bb", 4), 0)],
        15: [(0, 4, n("C", 5), 0)],
        16: [(0, 2, n("F", 5), 6), (2, 2, n("D", 5), 4)],
        17: [(0, 4, n("E", 5), 6)],
        18: [(0, 2, n("E", 5), 4), (2, 2, n("C", 5), 2)],
        19: [(0, 4, n("D", 5), 4)],
        20: [(0, 2, n("Bb", 4), 0), (2, 2, n("C", 5), 2)],
        21: [(0, 4, n("C", 5), 0)],
        22: [(0, 4, n("A", 4), -2)],
        23: [(0, 4, n("Bb", 4), -2)],
        24: [(0, 4, n("A", 4), -4)],
        25: [(0, 4, n("F", 4), -8)],
    }
    tracks.append(TrackSpec(
        filename="10_은혜의_성가대_오르간합창.mp3",
        title="은혜의 성가대 오르간 & 합창",
        mood="전통 예배 · 경건한 성가 · 축도",
        bpm=60,
        key_label="F Major",
        description="예배당 파이프 오르간 화성 위에 경건한 성가대 합창과 현악이 장엄하게 울리는 전통 예배곡",
        seed=1010,
        bars=[ChordBar(r, q, b, 4.0, mel10.get(i, [])) for i, (r, q, b) in enumerate(p10)],
        piano_prog=19, pad_prog=91, string_prog=49, lead_extra_prog=42, choir_brass_prog=52,
        piano_vol=76, pad_vol=48, string_vol=50, extra_vol=52, choir_brass_vol=58,
        arp_pattern="organ_chorale", perc_pattern="none",
        pad_enter_bar=0, string_enter_bar=4, extra_enter_bar=8, choir_brass_enter_bar=2,
        octave_base=3, use_pedal=False,
    ))

    # 11. 따뜻한 다락방 로파이(Lo-Fi) 묵상 (76 BPM, Eb Major, ~101s -> 32 bars)
    p11 = [
        ("Eb", "maj9", None), ("C", "min9", None), ("Ab", "maj9", None), ("Bb", "7sus4", None),
        ("G", "min7", None), ("C", "min9", None), ("F", "min9", None), ("Bb", "7sus4", None),
        ("Ab", "maj9", None), ("G", "min7", None), ("F", "min9", None), ("Eb", "maj9", None),
        ("Ab", "maj9", None), ("Bb", "69", None), ("G", "min7", None), ("C", "min9", None),
        ("F", "min9", None), ("Bb", "7sus4", None), ("Eb", "maj9", None), ("C", "min9", None),
        ("Ab", "maj9", None), ("G", "min7", None), ("F", "min9", None), ("Bb", "7sus4", None),
        ("Eb", "maj9", None), ("Ab", "maj9", None), ("C", "min9", None), ("Bb", "7sus4", None),
        ("Ab", "maj9", None), ("F", "min9", None), ("Bb", "7sus4", None), ("Eb", "maj9", None),
    ]
    mel11 = {
        2: [(0, 2, n("G", 5), 0), (2.5, 1.5, n("Eb", 5), -2)],
        3: [(0, 4, n("F", 5), 0)],
        4: [(0, 2, n("Bb", 4), -2), (2, 2, n("D", 5), 0)],
        5: [(0, 4, n("Eb", 5), 0)],
        6: [(0, 2, n("C", 5), -2), (2.5, 1.5, n("Eb", 5), 0)],
        7: [(0, 4, n("F", 5), -2)],
        8: [(0, 1.5, n("G", 5), 2), (1.5, 1.5, n("Bb", 5), 4), (3, 1, n("G", 5), 0)],
        9: [(0, 4, n("F", 5), 0)],
        10: [(0, 2, n("Eb", 5), 0), (2, 2, n("C", 5), -2)],
        11: [(0, 4, n("G", 5), 0)],
        12: [(0, 2, n("C", 5), 0), (2.5, 1.5, n("Eb", 5), 2)],
        13: [(0, 4, n("F", 5), 2)],
        14: [(0, 2, n("Bb", 4), -2), (2, 2, n("D", 5), 0)],
        15: [(0, 4, n("Eb", 5), 0)],
        16: [(0, 2, n("G", 5), 2), (2, 2, n("Ab", 5), 4)],
        17: [(0, 4, n("F", 5), 0)],
        18: [(0, 4, n("G", 5), 0)],
        19: [(0, 2, n("Eb", 5), -2), (2, 2, n("G", 5), 0)],
        20: [(0, 2, n("C", 5), 0), (2, 2, n("Eb", 5), 2)],
        21: [(0, 4, n("D", 5), -2)],
        22: [(0, 4, n("C", 5), -2)],
        23: [(0, 4, n("Bb", 4), -4)],
        24: [(0, 4, n("G", 4), -4)],
        27: [(0, 4, n("F", 4), -6)],
        31: [(0, 4, n("G", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="11_따뜻한_다락방_로파이묵상.mp3",
        title="따뜻한 다락방 로파이(Lo-Fi) 묵상",
        mood="로파이 · 청년부/QT · 감성 일상",
        bpm=76,
        key_label="Eb Major",
        description="스윙감 있는 로즈 EP 9화음과 비브라폰, 잔잔한 림샷 비트가 어우러진 청년부·QT용 감성 로파이",
        seed=1111,
        bars=[ChordBar(r, q, b, 4.0, mel11.get(i, [])) for i, (r, q, b) in enumerate(p11)],
        piano_prog=4, pad_prog=89, string_prog=49, lead_extra_prog=11,
        piano_vol=88, pad_vol=48, string_vol=30, extra_vol=56,
        arp_pattern="lofi_rhodes", perc_pattern="lofi_brush",
        pad_enter_bar=2, string_enter_bar=16, extra_enter_bar=2, octave_base=3,
        use_pedal=True, melody_on_extra=True,
    ))

    # 12. 승리의 행진 시네마틱 오케스트라 (84 BPM, C Major, ~103s -> 36 bars)
    p12 = [
        ("C", "add9", None), ("G", "maj", "B"), ("A", "min7", None), ("F", "maj9", None),
        ("C", "add9", "E"), ("F", "maj9", None), ("G", "sus4", None), ("G", "maj", None),
        ("A", "min7", None), ("E", "min7", "G"), ("F", "maj9", None), ("C", "add9", "E"),
        ("D", "min7", None), ("F", "maj", "G"), ("G", "sus4", None), ("G", "maj", None),
        ("C", "add9", None), ("G", "maj", "B"), ("A", "min7", None), ("E", "min7", None),
        ("F", "maj9", None), ("C", "add9", "E"), ("D", "min7", None), ("G", "sus4", None),
        ("A", "min7", None), ("F", "maj9", None), ("C", "add9", None), ("G", "maj", "B"),
        ("F", "maj9", None), ("G", "add9", None), ("A", "min7", None), ("F", "maj9", None),
        ("C", "add9", "G"), ("G", "sus4", None), ("C", "add9", None), ("C", "add9", None),
    ]
    mel12 = {
        4: [(0, 2, n("G", 5), 2), (2, 2, n("E", 5), 0)],
        5: [(0, 2, n("F", 5), 4), (2, 2, n("A", 5), 6)],
        6: [(0, 4, n("G", 5), 4)],
        7: [(0, 2, n("G", 5), 4), (2, 2, n("B", 5), 6)],
        8: [(0, 2, n("C", 6), 8), (2, 2, n("A", 5), 4)],
        9: [(0, 2, n("B", 5), 6), (2, 2, n("G", 5), 2)],
        10: [(0, 2, n("A", 5), 6), (2, 2, n("F", 5), 2)],
        11: [(0, 4, n("G", 5), 4)],
        12: [(0, 2, n("F", 5), 4), (2, 2, n("A", 5), 6)],
        13: [(0, 2, n("A", 5), 6), (2, 2, n("G", 5), 4)],
        14: [(0, 4, n("G", 5), 6)],
        16: [(0, 2, n("C", 6), 10), (2, 2, n("G", 5), 6)],
        17: [(0, 2, n("B", 5), 8), (2, 2, n("D", 6), 10)],
        18: [(0, 2, n("E", 6), 12), (2, 2, n("C", 6), 8)],
        19: [(0, 4, n("B", 5), 6)],
        20: [(0, 2, n("C", 6), 10), (2, 2, n("A", 5), 6)],
        21: [(0, 4, n("G", 5), 6)],
        22: [(0, 2, n("F", 5), 4), (2, 2, n("A", 5), 6)],
        23: [(0, 4, n("G", 5), 6)],
        24: [(0, 2, n("E", 5), 4), (2, 2, n("A", 5), 6)],
        25: [(0, 4, n("F", 5), 6)],
        26: [(0, 4, n("G", 5), 6)],
        27: [(0, 4, n("B", 5), 8)],
        28: [(0, 2, n("C", 6), 10), (2, 2, n("A", 5), 6)],
        29: [(0, 4, n("B", 5), 8)],
        30: [(0, 4, n("C", 6), 8)],
        31: [(0, 4, n("A", 5), 4)],
        32: [(0, 4, n("G", 5), 2)],
        33: [(0, 4, n("D", 5), 0)],
        34: [(0, 4, n("E", 5), -4)],
        35: [(0, 4, n("C", 5), -8)],
    }
    tracks.append(TrackSpec(
        filename="12_승리의_행진_오케스트라.mp3",
        title="승리의 행진 시네마틱 오케스트라",
        mood="시네마틱 · 결단 · 부흥/도전",
        bpm=84,
        key_label="C Major",
        description="오케스트라 하프와 스트링, 프렌치 호른, 팀파니가 점층적으로 고조되는 힘 있는 결단·비전 BGM",
        seed=1212,
        bars=[ChordBar(r, q, b, 4.0, mel12.get(i, [])) for i, (r, q, b) in enumerate(p12)],
        piano_prog=46, pad_prog=91, string_prog=48, lead_extra_prog=42, choir_brass_prog=60,
        piano_vol=88, pad_vol=52, string_vol=64, extra_vol=52, choir_brass_vol=58,
        arp_pattern="orchestral_march", perc_pattern="orchestral_timpani",
        pad_enter_bar=2, string_enter_bar=4, extra_enter_bar=4, choir_brass_enter_bar=8,
        octave_base=3, use_pedal=True,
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


def compose_all(missing_only: bool = False):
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

            if missing_only and mp3_path.exists() and mp3_path.stat().st_size > 100_000:
                final_dur = round(_probe_duration(mp3_path), 1)
                size_mb = round(mp3_path.stat().st_size / (1024 * 1024), 2)
                print(f"[SKIP] {spec.filename} ({final_dur}s | {size_mb} MB)")
            else:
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
    compose_all(missing_only=("--missing-only" in sys.argv))

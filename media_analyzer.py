"""
Multimodal Audio-Visual Highlight & Auto-Preset Engine for Worship & Event videos.
Pure Python stdlib + pydantic + FFmpeg (no numpy/Pillow required for lean PyInstaller builds).

Provides:
- analyze_audio_timeline(): fast whole-video loudness/high-freq energy scan + act segmentation
- discover_energy_clips(): zero-API-cost multi-zone peak highlight discovery (always includes finale)
- _select_storyboard_timestamps() & build_storyboard_sheets(): timestamped FFmpeg contact sheets
- analyze_multimodal_highlights(): 4-stage global audio+vision Gemini director + targeted clip STT
"""

from __future__ import annotations

import array
import json
import math
import subprocess
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

from bin_manager import get_ffmpeg_bin, subprocess_kwargs
from config_manager import (
    BUNDLED_FONTS_DIR,
    FONTS_DIR,
    get_gemini_client,
    load_config,
    resolve_stt_engine,
)
from stt_ai import (
    GeminiTranscriptChunk,
    _call_gemini_safe,
    _split_text_proportional,
    build_timed_captions,
    format_preset_catalog_for_prompt,
    normalize_multiline_text,
    resolve_valid_preset,
    transcribe_groq,
    transcribe_local_whisper,
)
from video_engine import probe_duration

ProgressCB = Optional[Callable[[float, str], None]]


def _fmt_ts(sec: float) -> str:
    s = max(0, int(round(sec)))
    hh, rem = divmod(s, 3600)
    mm, ss = divmod(rem, 60)
    if hh > 0:
        return f"{hh}:{mm:02d}:{ss:02d}"
    return f"{mm:02d}:{ss:02d}"


def _moving_avg(vals: List[float], win: int = 3) -> List[float]:
    n = len(vals)
    if n == 0 or win <= 1:
        return list(vals)
    half = win // 2
    prefix = [0.0]
    for v in vals:
        prefix.append(prefix[-1] + v)
    out = []
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        out.append((prefix[hi] - prefix[lo]) / max(1, hi - lo))
    return out


def _percentile(vals: List[float], q: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(round((len(s) - 1) * q))))
    return s[idx]


def _phase_label(center: float, dur: float) -> str:
    if dur <= 0:
        return "전체"
    frac = center / dur
    if frac < 0.25:
        return "초반"
    if frac < 0.60:
        return "중반"
    if frac < 0.82:
        return "후반"
    return "피날레"


def compact_timeline_profile(profile: dict) -> dict:
    """Keep job.json lightweight by stripping large per-second raw arrays."""
    return {
        "duration_sec": round(float(profile.get("duration_sec") or 0.0), 1),
        "bin_sec": int(profile.get("bin_sec") or 1),
        "waveform": list(profile.get("waveform") or []),
        "acts": list(profile.get("acts") or []),
    }


def _find_ffmpeg_fontfile() -> Optional[Path]:
    for folder in (FONTS_DIR, BUNDLED_FONTS_DIR):
        if folder and folder.exists():
            for pat in ("*Pretendard*Bold*.ttf", "*Pretendard*Bold*.otf", "*.ttf", "*.otf"):
                hits = sorted(folder.glob(pat))
                if hits:
                    return hits[0]
    return None


def _escape_ffmpeg_filter_path(p: Path) -> str:
    s = str(p).replace("\\", "/")
    s = s.replace(":", "\\:")
    s = s.replace("'", "\\'")
    return s


# ---------- Stage 1: Fast Pure-Python Audio Energy & Act Segmentation ----------
def analyze_audio_timeline(source_mp4: Path, progress_cb: ProgressCB = None) -> dict:
    """
    Stream mono 2000Hz s16le PCM through FFmpeg and compute 1-second RMS loudness +
    high-frequency activity proxy (captures applause, cheers, drums, upbeat rap/vocals).
    Returns waveform (<=240 ints 0..100), normalized per-second arrays, and structural acts.
    """
    dur = probe_duration(source_mp4)
    if progress_cb:
        progress_cb(5.0, "전체 영상 오디오 에너지 파형 스캔 중...")

    sr = 2000
    bytes_per_sec = sr * 2
    raw_rms: List[float] = []
    raw_hf: List[float] = []

    cmd = [
        get_ffmpeg_bin(), "-hide_banner", "-loglevel", "error",
        "-i", str(source_mp4),
        "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-",
    ]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **subprocess_kwargs())
        assert proc.stdout is not None
        while True:
            chunk = proc.stdout.read(bytes_per_sec)
            if len(chunk) < 4:
                break
            usable = len(chunk) - (len(chunk) % 2)
            samples = array.array("h")
            samples.frombytes(chunk[:usable])
            sub = samples[::4]  # 500 samples/sec
            n = len(sub)
            if n == 0:
                break
            s2 = sum(v * v for v in sub)
            rms = math.sqrt(s2 / n) / 32768.0
            if n > 1:
                d2 = sum((sub[i] - sub[i - 1]) ** 2 for i in range(1, n))
                hf = math.sqrt(d2 / (n - 1)) / 32768.0
            else:
                hf = 0.0
            raw_rms.append(rms)
            raw_hf.append(hf)
        proc.wait()
    except Exception:
        raw_rms, raw_hf = [], []

    n_sec = len(raw_rms)
    if dur <= 0 and n_sec > 0:
        dur = float(n_sec)
    if n_sec == 0:
        total = max(1.0, dur)
        return {
            "duration_sec": round(total, 1),
            "bin_sec": 1,
            "waveform": [25] * min(240, max(12, int(total))),
            "energies": [0.25] * max(1, int(total)),
            "hf": [0.2] * max(1, int(total)),
            "acts": [{
                "id": 1,
                "start": 0.0,
                "end": round(total, 1),
                "duration": round(total, 1),
                "avg_energy": 0.25,
                "peak_energy": 0.25,
                "peak_time": round(total * 0.5, 1),
                "applause_score": 0.0,
                "phase": "전체",
                "label": "전체 영상",
            }],
        }

    sm_rms = _moving_avg(raw_rms, win=3)
    sm_hf = _moving_avg(raw_hf, win=3)
    p95_rms = max(_percentile(sm_rms, 0.95), max(sm_rms), 1e-5)
    p95_hf = max(_percentile(sm_hf, 0.95), max(sm_hf), 1e-5)

    # Guard against near-silent tracks so noise floor doesn't blow up to 1.0
    norm_rms_scale = max(p95_rms, 0.008)
    norm_hf_scale = max(p95_hf, 0.006)

    norm_rms = [min(1.0, v / norm_rms_scale) for v in sm_rms]
    norm_hf = [min(1.0, v / norm_hf_scale) for v in sm_hf]
    energies = [min(1.0, 0.65 * r + 0.35 * h) for r, h in zip(norm_rms, norm_hf)]
    applause = [max(0.0, h - r * 0.85) for r, h in zip(norm_rms, norm_hf)]

    # Downsample to <=240 bars for UI waveform
    bins = min(240, max(16, n_sec))
    waveform: List[int] = []
    for b in range(bins):
        i0 = int(b * n_sec / bins)
        i1 = max(i0 + 1, int((b + 1) * n_sec / bins))
        seg = energies[i0:i1]
        # Blend peak and average so short applause/rap bursts stay visible
        val = 0.65 * max(seg) + 0.35 * (sum(seg) / len(seg))
        waveform.append(int(round(max(2, min(100, val * 100)))))

    # Segment structural acts
    acts = _segment_acts(energies, norm_rms, applause, dur)

    if progress_cb:
        progress_cb(25.0, f"오디오 분석 완료 ({_fmt_ts(dur)}, {len(acts)}개 구간 감지)")

    return {
        "duration_sec": round(dur, 1),
        "bin_sec": 1,
        "waveform": waveform,
        "energies": [round(x, 3) for x in energies],
        "hf": [round(x, 3) for x in norm_hf],
        "acts": acts,
    }


def _segment_acts(
    energies: List[float],
    norm_rms: List[float],
    applause: List[float],
    dur: float,
) -> List[dict]:
    n = len(energies)
    if dur < 60 or n < 60:
        peak_i = max(range(n), key=lambda i: energies[i]) if n else 0
        avg_e = sum(energies) / max(1, n)
        app_e = sum(applause) / max(1, n)
        return [{
            "id": 1,
            "start": 0.0,
            "end": round(dur, 1),
            "duration": round(dur, 1),
            "avg_energy": round(avg_e, 3),
            "peak_energy": round(energies[peak_i] if n else 0.0, 3),
            "peak_time": round(float(peak_i), 1),
            "applause_score": round(app_e, 3),
            "phase": "전체",
            "label": "순서 #1 (전체)",
        }]

    active_vals = [v for v in norm_rms if v > 0.08]
    med_active = _percentile(active_vals, 0.5) if active_vals else 0.25
    quiet_thr = max(0.06, med_active * 0.35)
    roll = _moving_avg(norm_rms, win=7)

    # Detect quiet valley midpoints (>=4s below threshold)
    min_act = max(20, min(180, int(dur / 14)))
    cuts: List[int] = [0]
    run_start: Optional[int] = None
    for i, rv in enumerate(roll):
        if rv < quiet_thr:
            if run_start is None:
                run_start = i
        else:
            if run_start is not None:
                run_len = i - run_start
                if run_len >= 4:
                    mid = (run_start + i) // 2
                    if mid - cuts[-1] >= min_act and (n - mid) >= min_act:
                        cuts.append(mid)
                run_start = None
    cuts.append(n)

    # If nonstop music/worship yielded < 3 acts on a >= 180s video, split into 6-8 windows snapped to local minima
    if len(cuts) - 1 < 3 and dur >= 180:
        num_windows = 8 if dur >= 1200 else 6
        cuts = [0]
        win_sz = n / num_windows
        search_pad = max(5, int(win_sz * 0.18))
        for k in range(1, num_windows):
            target = int(round(k * win_sz))
            lo = max(cuts[-1] + min_act // 2, target - search_pad)
            hi = min(n - min_act // 2, target + search_pad)
            if hi > lo:
                best = min(range(lo, hi + 1), key=lambda idx: roll[idx])
                cuts.append(best)
            elif target > cuts[-1] and target < n:
                cuts.append(target)
        cuts.append(n)

    # Cap excessive acts (e.g. noisy pauses) by keeping largest acts up to 12 boundaries
    if len(cuts) - 1 > 12:
        # Merge shortest adjacent act iteratively
        while len(cuts) - 1 > 12:
            lens = [(cuts[i + 1] - cuts[i], i) for i in range(len(cuts) - 1)]
            _min_l, idx = min(lens)
            if idx == 0:
                cuts.pop(1)
            elif idx == len(cuts) - 2:
                cuts.pop(-2)
            else:
                left_l = cuts[idx] - cuts[idx - 1]
                right_l = cuts[idx + 2] - cuts[idx + 1]
                cuts.pop(idx if left_l <= right_l else idx + 1)

    acts: List[dict] = []
    for i in range(len(cuts) - 1):
        s_i = cuts[i]
        e_i = cuts[i + 1]
        if e_i <= s_i:
            continue
        seg_e = energies[s_i:e_i]
        seg_a = applause[s_i:e_i]
        local_peak_off = max(range(len(seg_e)), key=lambda j: seg_e[j])
        st = round(float(s_i), 1)
        en = round(dur if i == len(cuts) - 2 else float(e_i), 1)
        ph = _phase_label((st + en) * 0.5, dur)
        acts.append({
            "id": len(acts) + 1,
            "start": st,
            "end": en,
            "duration": round(max(0.5, en - st), 1),
            "avg_energy": round(sum(seg_e) / len(seg_e), 3),
            "peak_energy": round(seg_e[local_peak_off], 3),
            "peak_time": round(float(s_i + local_peak_off), 1),
            "applause_score": round(max(seg_a) if seg_a else 0.0, 3),
            "phase": ph,
            "label": f"순서 #{len(acts) + 1} ({ph})",
        })
    return acts


# ---------- Zero-API Multi-Peak Highlight Discovery ----------
def _pick_heuristic_preset(studio_mode: str, avg_e: float, avg_hf: float) -> Tuple[str, str, str]:
    mode = (studio_mode or "event").strip().lower()
    if mode == "worship":
        if avg_e >= 0.62:
            pid, lbl = resolve_valid_preset("worship", "worshipStageGlow")
            return pid, lbl, "에너지가 높고 뜨거운 라이브 워십 클라이맥스 구간"
        if avg_e < 0.36:
            pid, lbl = resolve_valid_preset("worship", "worshipAcousticWarm")
            return pid, lbl, "잔잔하고 차분한 어쿠스틱·묵상 찬양 구간"
        pid, lbl = resolve_valid_preset("worship", "worshipLyricCinema")
        return pid, lbl, "안정적인 몰입감의 찬양 후렴·고백 구간"
    if mode == "event":
        if avg_hf >= 0.50 or avg_e >= 0.66:
            pid, lbl = resolve_valid_preset("event", "eventFestivalPop")
            return pid, lbl, "리듬·박수·환호 에너지가 높은 활기찬 하이라이트 무대"
        if avg_e < 0.38:
            pid, lbl = resolve_valid_preset("event", "eventRecitalClassic")
            return pid, lbl, "차분하고 우아한 합창·연주·독창 무대 분위기"
        pid, lbl = resolve_valid_preset("event", "eventChristmasGold")
        return pid, lbl, "따뜻하고 균형 잡힌 교회 행사·발표회 무대"
    pid, lbl = resolve_valid_preset("sermon", "splitCleanHeader")
    return pid, lbl, "깔끔하고 단정한 기본 설교 레이아웃"


def discover_energy_clips(
    timeline_profile: dict,
    studio_mode: str = "event",
    min_sec: int = 40,
    max_sec: int = 90,
    max_clips: int = 6,
    video_title: str = "",
) -> List[dict]:
    """
    Deterministic multi-zone audio-energy highlight discovery covering 0%..100% of the video.
    Explicitly reserves the final zone for the finale (~last 20%) so closing acts are never missed.
    """
    dur = float(timeline_profile.get("duration_sec") or 0.0)
    energies = list(timeline_profile.get("energies") or [])
    hfs = list(timeline_profile.get("hf") or [])
    n = len(energies)
    clean_title = normalize_multiline_text(video_title, single_line=True) or (
        "찬양·워십" if studio_mode == "worship" else "행사·공연" if studio_mode == "event" else "설교 하이라이트"
    )
    default_badge = "찬양·워십" if studio_mode == "worship" else "행사·공연" if studio_mode == "event" else ""

    if dur <= max_sec + 5 or n < max(10, min_sec):
        avg_e = sum(energies) / max(1, n)
        avg_hf = sum(hfs) / max(1, len(hfs))
        rec_pid, rec_lbl, rec_rsn = _pick_heuristic_preset(studio_mode, avg_e, avg_hf)
        return [{
            "badge": default_badge,
            "title": clean_title,
            "reason": "전체 구간 (짧은 영상)",
            "act_name": "전체 구간",
            "start": 0.0,
            "end": round(max(1.0, dur), 1),
            "start_seg_id": 0,
            "end_seg_id": 0,
            "subtitles": [],
            "recommended_preset": rec_pid,
            "preset_label": rec_lbl,
            "preset_reason": rec_rsn,
            "source": "energy",
        }]

    target_dur = max(min_sec, min(max_sec, int(round((min_sec + max_sec) * 0.55))))
    target_dur = min(target_dur, max(5, int(dur) - 1))
    num_zones = min(max_clips, max(2, int(dur // max(target_dur, 45))))

    # Build zone boundaries with the final zone explicitly covering the last ~20% finale
    zones: List[Tuple[int, int, str]] = []
    if num_zones == 2:
        split = max(target_dur, min(n - target_dur, int(n * 0.55)))
        zones = [(0, split, "전반 하이라이트"), (split, n, "피날레 하이라이트")]
    else:
        finale_start = min(n - target_dur, int(n * 0.80))
        finale_start = max(target_dur * (num_zones - 1), finale_start) if finale_start >= target_dur * (num_zones - 1) else max(0, n - max(target_dur, int(n * 0.22)))
        front_zones = num_zones - 1
        step = max(1.0, finale_start / front_zones)
        for z in range(front_zones):
            z0 = int(round(z * step))
            z1 = int(round((z + 1) * step)) if z < front_zones - 1 else finale_start
            ph = _phase_label((z0 + z1) * 0.5, dur)
            zones.append((z0, max(z0 + 1, z1), f"{ph} 구간"))
        zones.append((finale_start, n, "피날레 구간"))

    # Weighted energy signal per second
    weights: List[float] = []
    for i in range(n):
        e = energies[i]
        h = hfs[i] if i < len(hfs) else e
        if studio_mode == "event":
            weights.append(e + 0.25 * h)
        elif studio_mode == "worship":
            # Favor sustained loud choruses (penalize abrupt spikes slightly via local balance)
            weights.append(e * 0.9 + min(e, h) * 0.15)
        else:
            weights.append(e)

    prefix = [0.0]
    for w in weights:
        prefix.append(prefix[-1] + w)

    picked_ranges: List[Tuple[float, float]] = []
    clips_out: List[dict] = []

    for z_idx, (z0, z1, z_name) in enumerate(zones):
        w_len = min(target_dur, max(5, z1 - z0))
        best_s = z0
        best_score = -1.0
        for s in range(z0, max(z0 + 1, z1 - w_len + 1)):
            e = s + w_len
            if e > n:
                break
            # Skip windows that strongly overlap already-picked clips
            if any(min(float(e), pe) - max(float(s), ps) > 3.0 for ps, pe in picked_ranges):
                continue
            sc = (prefix[e] - prefix[s]) / max(1, w_len)
            if sc > best_score:
                best_score = sc
                best_s = s
        if best_score < 0:
            continue

        # Nudge start slightly earlier (up to 3s) to capture energy ramp-up / stage intro
        nudged_s = best_s
        for back in range(1, min(4, best_s - z0 + 1)):
            if energies[best_s - back] >= energies[best_s] * 0.45:
                nudged_s = best_s - back
        c_start = round(float(max(0, nudged_s)), 1)
        c_end = round(min(dur, c_start + target_dur), 1)
        picked_ranges.append((c_start, c_end))

        si0, si1 = max(0, int(c_start)), min(n, max(int(c_start) + 1, int(c_end)))
        avg_e = sum(energies[si0:si1]) / max(1, si1 - si0)
        avg_hf = sum(hfs[si0:si1]) / max(1, si1 - si0) if hfs else avg_e
        rec_pid, rec_lbl, rec_rsn = _pick_heuristic_preset(studio_mode, avg_e, avg_hf)
        ph = _phase_label((c_start + c_end) * 0.5, dur)
        phase_tag = "피날레" if z_idx == len(zones) - 1 else ph

        clips_out.append({
            "badge": f"{default_badge} · {phase_tag}".strip(" ·"),
            "title": f"{clean_title} ({phase_tag} 하이라이트)",
            "reason": f"오디오 에너지 자동 감지 ({_fmt_ts(c_start)}~{_fmt_ts(c_end)} · 강도 {int(round(avg_e * 100))}%)",
            "act_name": z_name,
            "start": c_start,
            "end": c_end,
            "start_seg_id": 0,
            "end_seg_id": 0,
            "subtitles": [],
            "recommended_preset": rec_pid,
            "preset_label": rec_lbl,
            "preset_reason": rec_rsn,
            "source": "energy",
        })

    clips_out.sort(key=lambda c: c["start"])
    return clips_out


# ---------- Stage 2: Timestamped Storyboard Contact Sheets ----------
def _select_storyboard_timestamps(timeline_profile: dict, max_frames: int = 48) -> List[float]:
    dur = float(timeline_profile.get("duration_sec") or 0.0)
    if dur <= 2.0:
        return [0.0]

    if dur <= 180:
        target = min(max_frames, max(6, min(12, int(round(dur / 12)))))
    elif dur <= 1200:
        target = min(max_frames, 16)
    elif dur <= 3600:
        target = min(max_frames, 32)
    else:
        target = min(max_frames, 48)

    raw_ts: List[float] = []
    # (a) Evenly spaced full-timeline sweep (0%..98%)
    even_cnt = max(4, int(round(target * 0.55)))
    for i in range(even_cnt):
        frac = (i + 0.35) / even_cnt
        raw_ts.append(min(max(0.5, dur - 1.5), frac * dur))

    # (b) Every detected act's opening + peak
    for act in (timeline_profile.get("acts") or []):
        a_s = float(act.get("start") or 0.0)
        a_e = float(act.get("end") or dur)
        a_pk = float(act.get("peak_time") or (a_s + a_e) * 0.5)
        raw_ts.append(min(max(0.5, dur - 1.5), a_s + min(10.0, max(1.0, (a_e - a_s) * 0.15))))
        raw_ts.append(min(max(0.5, dur - 1.5), a_pk))

    # (c) Extra dense sampling across the final 20% (finale acts!)
    finale_cnt = max(3, int(round(target * 0.22)))
    fin_start = dur * 0.80
    for i in range(finale_cnt):
        t = fin_start + ((i + 0.3) / finale_cnt) * (dur - fin_start - 1.0)
        raw_ts.append(min(max(0.5, dur - 1.5), t))

    min_gap = max(2.0, dur / (max_frames * 2.5))
    raw_ts.sort()
    dedup: List[float] = []
    for t in raw_ts:
        t_r = round(t, 1)
        if not dedup or (t_r - dedup[-1]) >= min_gap:
            dedup.append(t_r)

    if len(dedup) > max_frames:
        # Subsample evenly while preserving first and last timestamps
        picked = []
        for i in range(max_frames):
            idx = int(round(i * (len(dedup) - 1) / max(1, max_frames - 1)))
            picked.append(dedup[idx])
        dedup = sorted(set(picked))
    return dedup


def _grid_dims(count: int) -> Tuple[int, int]:
    if count <= 1:
        return 1, 1
    if count <= 4:
        return 2, 2
    if count <= 6:
        return 3, 2
    if count <= 8:
        return 4, 2
    if count <= 9:
        return 3, 3
    if count <= 12:
        return 4, 3
    return 4, 4


def _render_single_sheet(
    source_mp4: Path,
    chunk_ts: List[float],
    out_jpg: Path,
    cols: int,
    rows: int,
    with_drawtext: bool,
) -> None:
    cmd = [get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error"]
    for ts in chunk_ts:
        cmd += ["-ss", f"{ts:.1f}", "-i", str(source_mp4)]

    font_path = _find_ffmpeg_fontfile() if with_drawtext else None
    font_opt = f":fontfile='{_escape_ffmpeg_filter_path(font_path)}'" if font_path else ""

    filters: List[str] = []
    for idx, ts in enumerate(chunk_ts):
        chain = (
            f"[{idx}:v]trim=end_frame=1,"
            f"scale=320:180:force_original_aspect_ratio=decrease,"
            f"pad=320:180:(ow-iw)/2:(oh-ih)/2:black"
        )
        if with_drawtext:
            lbl = _fmt_ts(ts).replace(":", "\\:")
            chain += (
                f",drawbox=x=0:y=0:w=108:h=26:color=black@0.72:t=fill"
                f",drawtext=text='{lbl}':x=6:y=5:fontsize=18:fontcolor=yellow{font_opt}"
            )
        filters.append(f"{chain}[v{idx}]")

    total_slots = cols * rows
    pad_nodes = []
    for p_idx in range(len(chunk_ts), total_slots):
        filters.append(f"color=c=black:s=320x180:d=1,trim=end_frame=1[p{p_idx}]")
        pad_nodes.append(f"[p{p_idx}]")

    concat_inputs = "".join(f"[v{i}]" for i in range(len(chunk_ts))) + "".join(pad_nodes)
    filters.append(f"{concat_inputs}concat=n={total_slots}:v=1:a=0,tile={cols}x{rows}[sheet]")

    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[sheet]",
        "-frames:v", "1",
        "-update", "1",
        "-q:v", "4",
        str(out_jpg),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, **subprocess_kwargs())
    if proc.returncode != 0 or not out_jpg.exists() or out_jpg.stat().st_size == 0:
        raise RuntimeError(proc.stderr[-300:] or f"ffmpeg exit {proc.returncode} (empty storyboard sheet)")


def build_storyboard_sheets(source_mp4: Path, timestamps: List[float], out_dir: Path) -> List[dict]:
    """Build 1..3 tiled JPEG contact sheets with timestamp labels (falls back without drawtext if needed)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    clean_ts = [round(max(0.0, float(t)), 1) for t in timestamps if t is not None]
    if not clean_ts:
        clean_ts = [0.0]

    sheets: List[dict] = []
    for sheet_idx in range(0, len(clean_ts), 16):
        chunk = clean_ts[sheet_idx : sheet_idx + 16]
        cols, rows = _grid_dims(len(chunk))
        out_jpg = out_dir / f"sheet_{len(sheets) + 1}.jpg"
        try:
            _render_single_sheet(source_mp4, chunk, out_jpg, cols, rows, with_drawtext=True)
        except Exception:
            _render_single_sheet(source_mp4, chunk, out_jpg, cols, rows, with_drawtext=False)
        sheets.append({
            "path": out_jpg,
            "cols": cols,
            "rows": rows,
            "timestamps": chunk,
        })
    return sheets


# ---------- Stage 3 & 4: Global Multimodal Gemini Director + Targeted Clip STT ----------
class DetectedActSchema(BaseModel):
    start_sec: float = Field(description="순서/무대 시작 초")
    end_sec: float = Field(description="순서/무대 종료 초")
    title: str = Field(description="순서 또는 무대 이름 (예: 아동부 워십, 성가대 합창, 청년부 특별 무대)")
    mood: str = Field(default="", description="분위기 한 단어/짧은 구절 (예: 신남, 경건, 감동, 유쾌)")


class MultimodalClipSchema(BaseModel):
    start_sec: float = Field(description="추천 쇼츠 시작 초 (전체 영상 기준)")
    end_sec: float = Field(description="추천 쇼츠 종료 초 (전체 영상 기준)")
    act_name: str = Field(default="", description="해당 무대/순서 이름")
    badge: str = Field(description="상단 소제목/순서 태그 (10~20자)")
    title: str = Field(description="메인 큰 제목 (8~18자, 핵심 단어 하나에만 {c}단어{/c} 강조. 실제 줄바꿈만 사용하고 \\n이나 /n 글자를 절대 적지 말 것)")
    reason: str = Field(description="이 구간이 하이라이트인 이유 한 줄")
    recommended_preset: str = Field(default="", description="이 무대/찬양 분위기에 가장 잘 어울리는 프리셋 ID")
    preset_reason: str = Field(default="", description="이 프리셋을 추천한 이유 한 줄")


class MultimodalHighlightResult(BaseModel):
    event_date: str = Field(default="", description="날짜 (예: 2026.12.20). 없으면 빈 문자열")
    program_title: str = Field(default="", description="전체 행사명 또는 찬양집회명")
    scripture_or_theme: str = Field(default="", description="대표 주제/곡명/부제")
    acts: List[DetectedActSchema] = Field(default_factory=list, description="영상 전체에서 파악한 주요 순서/무대 목록")
    clips: List[MultimodalClipSchema] = Field(description="초반·중반·후반·피날레에 고르게 분포한 하이라이트 추천 5~6개")


def _build_zone_peak_summary(timeline_profile: dict, num_zones: int = 5) -> str:
    energies = timeline_profile.get("energies") or []
    hfs = timeline_profile.get("hf") or []
    n = len(energies)
    if n < 10:
        return "오디오 데이터 부족"
    lines = []
    for z in range(num_zones):
        z0 = int(round(z * n / num_zones))
        z1 = int(round((z + 1) * n / num_zones))
        if z1 <= z0:
            continue
        seg_e = energies[z0:z1]
        best_off = max(range(len(seg_e)), key=lambda i: seg_e[i])
        pk_t = z0 + best_off
        pk_e = seg_e[best_off]
        pk_hf = hfs[pk_t] if pk_t < len(hfs) else pk_e
        tag = " [★피날레 구간]" if z == num_zones - 1 else ""
        lines.append(
            f"- 구간 {z+1} ({_fmt_ts(z0)}~{_fmt_ts(z1)}){tag}: 최고 피크 {_fmt_ts(pk_t)} ({pk_t}초, 에너지 {int(pk_e*100)}%, 타격/환호 {int(pk_hf*100)}%)"
        )
    return "\n".join(lines)


def _transcribe_single_clip_soft(
    source_mp4: Path,
    start_sec: float,
    end_sec: float,
    total_dur: float,
    studio_mode: str,
    video_title: str,
    stt_mode: str,
    cfg: dict,
    tmp_dir: Path,
    idx: int,
) -> List[dict]:
    ext_s = max(0.0, start_sec - 1.5)
    ext_e = min(total_dur, end_sec + 1.5) if total_dur > 0 else end_sec + 1.5
    clip_dur = max(1.0, ext_e - ext_s)
    clip_mp3 = tmp_dir / f"clip_{idx}.mp3"
    try:
        subprocess.run(
            [
                get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{ext_s:.2f}", "-t", f"{clip_dur:.2f}",
                "-i", str(source_mp4),
                "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k",
                str(clip_mp3),
            ],
            check=True,
            **subprocess_kwargs(),
        )
        if not clip_mp3.exists() or clip_mp3.stat().st_size < 1024:
            return []

        if stt_mode == "groq":
            raw_segs, wrds = transcribe_groq(clip_mp3, prompt_hint=f"{video_title} {studio_mode} 가사 멘트")
            shifted_segs = [
                {"start": round(s["start"] + ext_s, 2), "end": round(s["end"] + ext_s, 2), "text": s["text"]}
                for s in raw_segs
                if s["end"] + ext_s > start_sec and s["start"] + ext_s < end_sec
            ]
            shifted_words = [
                {"word": w["word"], "start": round(w["start"] + ext_s, 2), "end": round(w["end"] + ext_s, 2)}
                for w in wrds
                if w["end"] + ext_s > start_sec and w["start"] + ext_s < end_sec
            ]
            if not shifted_segs and not shifted_words:
                return []
            return build_timed_captions(segments=shifted_segs, words=shifted_words or None, max_chars=18, max_lines=2, max_dur=4.0)

        if stt_mode == "local_whisper":
            raw_segs, wrds = transcribe_local_whisper(
                clip_mp3,
                model_size=cfg.get("local_whisper_model") or "small",
                prompt_hint=video_title,
            )
            shifted_segs = [
                {"start": round(s["start"] + ext_s, 2), "end": round(s["end"] + ext_s, 2), "text": s["text"]}
                for s in raw_segs
                if s["end"] + ext_s > start_sec and s["start"] + ext_s < end_sec
            ]
            return build_timed_captions(segments=shifted_segs, max_chars=18, max_lines=2, max_dur=4.0)

        # Lightweight Gemini audio transcription for a single 40~90s clip
        from google.genai import types
        client = get_gemini_client()
        model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
        audio_bytes = clip_mp3.read_bytes()
        hint_type = "찬양 가사 및 멘트" if studio_mode == "worship" else "공연 대사·랩·노래·멘트"
        prompt = (
            f"이 짧은 교회 {hint_type} 오디오(길이 약 {clip_dur:.1f}초)에서 들리는 한국어 가사/발화만 정확히 받아쓰세요.\n"
            f"- start_sec, end_sec는 이 클립 0.0~{clip_dur:.1f}초 기준입니다.\n"
            f"- 기악 연주/박수/함성만 있고 말이나 가사가 전혀 없으면 빈 목록을 반환하세요."
        )
        resp, _used = _call_gemini_safe(
            client,
            model=model,
            contents=[types.Part.from_bytes(data=audio_bytes, mime_type="audio/mp3"), prompt],
            schema=GeminiTranscriptChunk,
            thinking_level="MINIMAL",
        )
        parsed = json.loads(resp.text)
        subs: List[dict] = []
        for u in parsed.get("utterances", []):
            txt = normalize_multiline_text(u.get("text"), single_line=True)
            if not txt:
                continue
            st = max(0.0, min(clip_dur, float(u.get("start_sec", 0.0)))) + ext_s
            en = max(st + 0.2, min(clip_dur + 0.5, float(u.get("end_sec", 2.0))) + ext_s)
            if en > start_sec and st < end_sec:
                subs.extend(_split_text_proportional(max(start_sec, st), min(end_sec, en), txt, max_chunk_chars=34))
        return subs
    except Exception:
        return []


def analyze_multimodal_highlights(
    source_mp4: Path,
    video_title: str,
    studio_mode: str,
    min_sec: int,
    max_sec: int,
    church_name: str = "",
    pastor_name: str = "",
    timeline_profile: Optional[dict] = None,
    progress_cb: ProgressCB = None,
) -> dict:
    """
    4-Stage Multimodal Highlight Director for Worship & Event videos:
    1) Whole-video audio loudness & high-freq energy scan + act segmentation
    2) Timestamped storyboard contact sheets covering 0%..100% (extra dense on finale!)
    3) Global Gemini vision+audio-profile director selecting 5-6 diverse clips + ideal presets
    4) Targeted per-clip audio transcription (soft-fail for instrumental/dance clips)
    """
    mode = (studio_mode or "event").strip().lower()
    if mode not in ("worship", "event"):
        mode = "event"

    # Stage 1: Whole-video audio timeline
    if timeline_profile is None or not timeline_profile.get("energies"):
        timeline_profile = analyze_audio_timeline(source_mp4, progress_cb=progress_cb)
    dur = float(timeline_profile.get("duration_sec") or probe_duration(source_mp4) or 0.0)
    if dur <= 0:
        dur = 60.0

    # Stage 2: Build timestamped storyboard contact sheets
    if progress_cb:
        progress_cb(30.0, "전체 영상 핵심 장면 스토리보드 시트 생성 중...")
    timestamps = _select_storyboard_timestamps(timeline_profile, max_frames=48)
    with tempfile.TemporaryDirectory(prefix="ss_mm_") as td:
        tmp_path = Path(td)
        sheets = build_storyboard_sheets(source_mp4, timestamps, tmp_path / "sheets")

        # Build legends for Gemini
        legend_lines = []
        for s_idx, sh in enumerate(sheets, start=1):
            entries = ", ".join(f"[{j+1}]={_fmt_ts(t)}({int(round(t))}s)" for j, t in enumerate(sh["timestamps"]))
            legend_lines.append(f"- 시트 {s_idx} ({sh['cols']}x{sh['rows']} 격자, 좌상단→우하단 순서): {entries}")
        sheet_legend = "\n".join(legend_lines)

        act_lines = []
        for act in (timeline_profile.get("acts") or []):
            act_lines.append(
                f"- #{act['id']} [{act['phase']}] {_fmt_ts(act['start'])}~{_fmt_ts(act['end'])} "
                f"({int(act['start'])}s~{int(act['end'])}s, 평균에너지 {int(act['avg_energy']*100)}%, "
                f"피크 {_fmt_ts(act['peak_time'])}={int(act['peak_energy']*100)}%, 환호/타격 {int(act['applause_score']*100)}%)"
            )
        acts_summary = "\n".join(act_lines) if act_lines else "전체 단일 구간"
        zone_peaks = _build_zone_peak_summary(timeline_profile, num_zones=5)
        preset_guide = format_preset_catalog_for_prompt(mode)
        team_hint = " · ".join(x for x in (church_name, pastor_name) if x and x.strip()) or "정보 없음"

        role_desc = (
            "한국 교회 행사·공연 총괄 숏폼 PD (성탄 발표회, 부서별 무대, 청년부 랩/댄스, 성가대, 특별 공연 전문가)"
            if mode == "event"
            else "한국 교회 찬양·워십 숏폼 총괄 PD (찬양 인도, 후렴/브릿지 클라이맥스, 어쿠스틱/밴드 연출 전문가)"
        )
        anti_bias_rule = (
            "가장 앞 인트로·개회 멘트만 뽑는 것은 실패입니다! 반드시 **초반·중반·후반·피날레(마지막 20%)**의 서로 다른 무대/순서를 고르게 선정하세요. "
            "특히 스토리보드 시트 후반부(마지막 20%)에서 무대 조명·복장·인물·배너가 바뀌는 특별한 순서(예: 청년부 무대, 담임목사님 깜짝 참여/랩/댄스, 단체 피날레)와 "
            "오디오 환호/타격 피크가 겹치는 장면을 최우선으로 포착하세요!"
            if mode == "event"
            else "가장 앞 첫 곡의 도입부만 뽑지 마세요! 반드시 **초반·중반·후반·피날레(마지막 20%)**에 걸쳐 "
            "서로 다른 곡 또는 클라이맥스·후렴·브릿지·기도 고백 구간을 고르게 선정하세요."
        )

        prompt = f"""당신은 {role_desc}입니다.
첨부된 스토리보드 이미지 시트(영상 0%→100% 전체 핵심 장면, 각 칸 좌상단에 노란색 타임스탬프 표기)와
아래 **전체 오디오 에너지·구간 분석표**를 종합해, 이 영상 전체의 무대/순서를 파악하고 최고의 쇼츠 하이라이트 5~6개와 최적 프리셋을 선정하세요.

[영상 정보]
- 제목: {video_title}
- 전체 길이: {_fmt_ts(dur)} ({int(round(dur))}초)
- 교회/팀 힌트: {team_hint}

[스토리보드 이미지 시트 안내]
{sheet_legend}

[감지된 오디오 순서(Acts) 요약]
{acts_summary}

[시간대별 오디오 최고 피크]
{zone_peaks}

[사용 가능한 프리셋 ID 목록]
{preset_guide}

[필수 선정 규칙]
1. **안티 인트로 편향**: {anti_bias_rule}
2. 각 클립 길이는 **{min_sec}초 이상 ~ {max_sec}초 이하**(영상 자체가 짧으면 전체 길이 이내)로 설정하고, 클립 간 시간대가 겹치지 않게 하세요.
3. start_sec, end_sec는 반드시 **전체 영상 기준 초(0 ~ {int(round(dur))})**로 정확히 계산하세요.
4. 각 클립에 화면 분위기·무대 구성·에너지에 가장 잘 어울리는 `recommended_preset` ID와 `preset_reason`을 반드시 지정하세요.
5. `title`(메인 큰 제목)은 8~18자로 임팩트 있게 작성하고 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그를 적용하세요.
   **절대 `\\n`이나 `/n` 같은 이스케이프 글자를 직접 출력하지 마세요!** (줄바꿈이 필요하면 실제 개행 문자만 사용하세요.)
6. `acts` 목록에는 시트에서 확인한 실제 주요 순서/무대들을 시간순으로 채워주세요(화면 자막/현수막이 보이면 그 이름 활용).
"""

        # Stage 3: Global Multimodal Gemini Director
        if progress_cb:
            progress_cb(48.0, "멀티모달 AI가 전체 무대·장면·오디오 피크를 종합 분석 중...")

        from google.genai import types
        cfg = load_config()
        model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
        thinking_level = cfg.get("gemini_thinking_level") or "LOW"
        client = get_gemini_client()

        contents = [
            types.Part.from_bytes(data=sh["path"].read_bytes(), mime_type="image/jpeg")
            for sh in sheets
        ]
        contents.append(prompt)

        def _mm_status(msg: str) -> None:
            if progress_cb:
                progress_cb(55.0, msg)

        resp, used_model = _call_gemini_safe(
            client,
            model=model,
            contents=contents,
            schema=MultimodalHighlightResult,
            thinking_level=thinking_level,
            status_cb=_mm_status,
        )
        parsed = json.loads(resp.text)

        # Normalize & clamp returned clips
        clips_out: List[dict] = []
        raw_clips = parsed.get("clips") or []
        for rc in raw_clips[:6]:
            s = max(0.0, min(max(0.0, dur - 2.0), float(rc.get("start_sec") or 0.0)))
            e = float(rc.get("end_sec") or (s + min_sec))
            if e <= s:
                e = s + min(min_sec, dur)
            # Enforce sensible duration bounds
            if e - s < min(min_sec, dur) * 0.7 and dur >= min_sec:
                e = min(dur, s + min_sec)
            if e - s > max_sec + 15:
                e = s + max_sec
            e = min(dur, e)
            s = round(s, 1)
            e = round(max(s + 1.0, e), 1)
            # Skip heavily overlapping clip
            if any(min(e, c["end"]) - max(s, c["start"]) > 5.0 for c in clips_out):
                continue
            rec_pid, rec_lbl = resolve_valid_preset(mode, str(rc.get("recommended_preset") or ""))
            clips_out.append({
                "badge": normalize_multiline_text(rc.get("badge"), single_line=True),
                "title": normalize_multiline_text(rc.get("title"), single_line=False),
                "reason": normalize_multiline_text(rc.get("reason"), single_line=True),
                "act_name": normalize_multiline_text(rc.get("act_name"), single_line=True),
                "start": s,
                "end": e,
                "start_seg_id": 0,
                "end_seg_id": 0,
                "subtitles": [],
                "recommended_preset": rec_pid,
                "preset_label": rec_lbl,
                "preset_reason": normalize_multiline_text(rc.get("preset_reason"), single_line=True),
                "source": "multimodal",
            })

        # Safety guard: if Gemini returned < 2 clips on a long video (> max_sec * 2), merge non-overlapping energy peaks
        if len(clips_out) < 2 and dur > max_sec * 2:
            fallback_clips = discover_energy_clips(
                timeline_profile,
                studio_mode=mode,
                min_sec=min_sec,
                max_sec=max_sec,
                max_clips=5,
                video_title=video_title,
            )
            for fc in fallback_clips:
                if len(clips_out) >= 6:
                    break
                if not any(min(fc["end"], c["end"]) - max(fc["start"], c["start"]) > 5.0 for c in clips_out):
                    clips_out.append(fc)

        if not clips_out:
            clips_out = discover_energy_clips(
                timeline_profile,
                studio_mode=mode,
                min_sec=min_sec,
                max_sec=max_sec,
                max_clips=5,
                video_title=video_title,
            )

        clips_out.sort(key=lambda c: c["start"])

        # Merge Gemini-identified acts with audio-segmented acts
        gemini_acts: List[dict] = []
        for idx, ra in enumerate(parsed.get("acts") or []):
            a_s = max(0.0, min(dur, float(ra.get("start_sec") or 0.0)))
            a_e = max(a_s + 1.0, min(dur, float(ra.get("end_sec") or a_s + 30.0)))
            title_clean = normalize_multiline_text(ra.get("title"), single_line=True)
            if not title_clean:
                continue
            gemini_acts.append({
                "id": idx + 1,
                "start": round(a_s, 1),
                "end": round(a_e, 1),
                "duration": round(a_e - a_s, 1),
                "phase": _phase_label((a_s + a_e) * 0.5, dur),
                "label": title_clean,
                "mood": normalize_multiline_text(ra.get("mood"), single_line=True),
            })
        merged_acts = gemini_acts if len(gemini_acts) >= 2 else list(timeline_profile.get("acts") or [])

        # Stage 4: Targeted per-clip audio transcription (soft-fail for instrumental/music-only clips)
        stt_mode = resolve_stt_engine(cfg)
        all_segments: List[dict] = []
        for c_idx, clip in enumerate(clips_out):
            pct = 72.0 + (c_idx / max(1, len(clips_out))) * 24.0
            if progress_cb:
                progress_cb(pct, f"선택 구간 자막·가사 추출 중 ({c_idx + 1}/{len(clips_out)}: {clip.get('act_name') or _fmt_ts(clip['start'])})")
            subs = _transcribe_single_clip_soft(
                source_mp4=source_mp4,
                start_sec=clip["start"],
                end_sec=clip["end"],
                total_dur=dur,
                studio_mode=mode,
                video_title=video_title,
                stt_mode=stt_mode,
                cfg=cfg,
                tmp_dir=tmp_path,
                idx=c_idx,
            )
            clip["subtitles"] = subs
            for sb in subs:
                all_segments.append({
                    "id": len(all_segments),
                    "start": sb["start"],
                    "end": sb["end"],
                    "text": sb["text"],
                    "raw_text": sb["text"],
                })

    if progress_cb:
        progress_cb(100.0, f"멀티모달 분석 완료 ({len(clips_out)}개 구간 · {len(merged_acts)}개 순서)")

    compact_tp = compact_timeline_profile({**timeline_profile, "acts": merged_acts})
    return {
        "sermon_date": normalize_multiline_text(parsed.get("event_date"), single_line=True),
        "scripture": normalize_multiline_text(parsed.get("scripture_or_theme"), single_line=True),
        "sermon_title": normalize_multiline_text(parsed.get("program_title"), single_line=True) or normalize_multiline_text(video_title, single_line=True),
        "segments": all_segments,
        "words": [],
        "clips": clips_out,
        "acts": merged_acts,
        "timeline_profile": compact_tp,
        "applied_corrections": 0,
        "model_used": used_model,
        "analysis_engine": "multimodal",
    }

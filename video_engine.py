"""
Video rendering engine for Sermon Shorts Studio v4.
Features:
- Real 1-frame hardware encoder probe (NVENC / QSV / AMF / VideoToolbox / CPU)
- Bitrate-capped quality presets for lean file sizes
- Fixed ASS timestamp rollover (no 0:00:60.00 bug)
- Non-truncating Korean ASS wrapping
- 3 layouts: crop (9:16 fill), blur (16:9 + blurred bg), split (3-band clean header)
- Single-pass unified FFmpeg graph (overlay PNG + subtitle ASS + outro PNG + continuous BGM)
- Loudnorm-calibrated (-16 LUFS) BGM volume recommendation
- Custom frame & clean (no-subtitle) thumbnail extraction
"""

from __future__ import annotations

import base64
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

from bin_manager import get_ffmpeg_bin, get_ffprobe_bin, subprocess_kwargs
from config_manager import BGM_DIR, FONTS_DIR, JOBS_DIR, OUTPUTS_DIR, safe_resolve

ProgressCallback = Optional[Callable[[str, float, Optional[int], str], None]]

QUALITY_MAP = {
    "ultra":    {"crf": 18, "cq": 19, "qsv": 20, "amf": 19, "vt": "9000k", "maxrate": "10M", "bufsize": "20M", "label": "최고화질 (대용량)"},
    "high":     {"crf": 21, "cq": 22, "qsv": 23, "amf": 22, "vt": "6500k", "maxrate": "7M",  "bufsize": "14M", "label": "고화질 (추천)"},
    "standard": {"crf": 23, "cq": 24, "qsv": 25, "amf": 24, "vt": "4500k", "maxrate": "5M",  "bufsize": "10M", "label": "표준 / 빠름"},
    "compact":  {"crf": 27, "cq": 28, "qsv": 29, "amf": 28, "vt": "2600k", "maxrate": "3M",  "bufsize": "6M",  "label": "저용량 / SNS 전송"},
}

ENCODER_LABELS = {
    "nvenc": "NVIDIA GPU (NVENC)",
    "qsv": "Intel GPU (QSV)",
    "amf": "AMD GPU (AMF)",
    "videotoolbox": "Apple Silicon GPU (VideoToolbox)",
    "cpu": "CPU (libx264)",
}

_DETECTED_ENCODERS: Optional[List[str]] = None
_DETECTED_FFMPEG_BIN: Optional[str] = None
_ENCODER_DIAGNOSTICS: Dict[str, str] = {}
_ENC_LOCK = threading.Lock()


def _probe_single_encoder(ffmpeg_bin: str, codec: str) -> Tuple[bool, str]:
    """Run a 640x360 encode probe (above NVENC 145px min width) and return (ok, reason)."""
    try:
        proc = subprocess.run(
            [
                ffmpeg_bin, "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=black:s=640x360:r=30:d=0.2",
                "-frames:v", "1", "-c:v", codec, "-pix_fmt", "yuv420p",
                "-f", "null", os.devnull,
            ],
            capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=12,
            **subprocess_kwargs(),
        )
        if proc.returncode == 0:
            return True, "OK"
        err_lines = [ln.strip() for ln in (proc.stderr or "").splitlines() if ln.strip()]
        ignored = ("nothing was written into output file", "conversion failed", "error opening output")
        meaningful = [ln for ln in err_lines if not any(tok in ln.lower() for tok in ignored)]
        reason = (meaningful[0] if meaningful else (err_lines[0] if err_lines else f"exit code {proc.returncode}"))[:200]
        lower_err = (proc.stderr or "").lower()
        if "nvenc api version" in lower_err or "minimum required nvidia driver" in lower_err:
            reason = f"NVIDIA 그래픽 드라이버 업데이트 필요: {reason}"
        return False, reason
    except Exception as exc:
        return False, str(exc)[:200]


def get_hw_encoder_diagnostics() -> Dict[str, str]:
    with _ENC_LOCK:
        return dict(_ENCODER_DIAGNOSTICS)


def detect_hw_encoders(force_refresh: bool = False) -> List[str]:
    global _DETECTED_ENCODERS, _DETECTED_FFMPEG_BIN, _ENCODER_DIAGNOSTICS
    with _ENC_LOCK:
        ffmpeg_bin = get_ffmpeg_bin()
        if _DETECTED_ENCODERS is not None and not force_refresh and _DETECTED_FFMPEG_BIN == ffmpeg_bin:
            return list(_DETECTED_ENCODERS)

        candidates = [("nvenc", "h264_nvenc"), ("qsv", "h264_qsv"), ("amf", "h264_amf")]
        if platform.system() == "Darwin":
            candidates.insert(0, ("videotoolbox", "h264_videotoolbox"))

        working: List[str] = []
        diags: Dict[str, str] = {}
        try:
            listed = subprocess.run(
                [ffmpeg_bin, "-hide_banner", "-encoders"],
                capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=8,
                **subprocess_kwargs(),
            ).stdout or ""
        except Exception:
            listed = ""

        for key, codec in candidates:
            if codec not in listed:
                diags[key] = "FFmpeg 빌드에 미포함"
                continue
            ok, reason = _probe_single_encoder(ffmpeg_bin, codec)
            if ok:
                working.append(key)
                diags[key] = "사용 가능"
            else:
                diags[key] = reason

        working.append("cpu")
        diags["cpu"] = "사용 가능 (기본 소프트웨어 인코딩)"
        _DETECTED_ENCODERS = working
        _DETECTED_FFMPEG_BIN = ffmpeg_bin
        _ENCODER_DIAGNOSTICS = diags
        return list(working)


def encoder_args(encoder: str, quality: str = "high") -> List[str]:
    q = QUALITY_MAP.get(quality, QUALITY_MAP["high"])
    if encoder == "nvenc":
        return [
            "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr",
            "-cq", str(q["cq"]), "-b:v", "0",
            "-maxrate", q["maxrate"], "-bufsize", q["bufsize"],
            "-pix_fmt", "yuv420p",
        ]
    if encoder == "qsv":
        return [
            "-c:v", "h264_qsv", "-global_quality", str(q["qsv"]),
            "-maxrate", q["maxrate"], "-bufsize", q["bufsize"],
            "-pix_fmt", "yuv420p",
        ]
    if encoder == "amf":
        return [
            "-c:v", "h264_amf", "-rc", "cqp",
            "-qp_i", str(q["amf"]), "-qp_p", str(q["amf"]),
            "-maxrate", q["maxrate"], "-bufsize", q["bufsize"],
            "-pix_fmt", "yuv420p",
        ]
    if encoder == "videotoolbox":
        return [
            "-c:v", "h264_videotoolbox", "-b:v", q["vt"],
            "-maxrate", q["maxrate"], "-bufsize", q["bufsize"],
            "-pix_fmt", "yuv420p",
        ]
    return [
        "-c:v", "libx264", "-preset", "medium", "-crf", str(q["crf"]),
        "-maxrate", q["maxrate"], "-bufsize", q["bufsize"],
        "-pix_fmt", "yuv420p",
    ]


def probe_duration(media_path: Path) -> float:
    try:
        proc = subprocess.run(
            [
                get_ffprobe_bin(), "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(media_path),
            ],
            capture_output=True, text=True, timeout=15,
            **subprocess_kwargs(),
        )
        return max(0.0, float(proc.stdout.strip()))
    except Exception:
        return 0.0


def measure_mean_volume_db(media_path: Path, start: float = 0.0, duration: float = 60.0) -> Optional[float]:
    cmd = [get_ffmpeg_bin(), "-hide_banner", "-nostats"]
    if start > 0:
        cmd += ["-ss", str(round(start, 2))]
    if duration > 0:
        cmd += ["-t", str(round(min(duration, 120.0), 2))]
    cmd += ["-i", str(media_path), "-vn", "-af", "volumedetect", "-f", "null", os.devnull]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=30,
            **subprocess_kwargs(),
        )
        m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", proc.stderr or "")
        if m:
            return float(m.group(1))
    except Exception:
        pass
    return None


def recommend_bgm_volume_for_loudnorm(
    bgm_path: Path,
    source_mp4: Optional[Path] = None,
    start: float = 0.0,
    end: float = 30.0,
    voice_loudnorm: bool = True,
) -> Dict:
    """
    Calibrate BGM gain against the post-loudnorm voice target (-16 dB) when loudnorm is enabled,
    otherwise against measured sermon mean volume. Targets BGM 18 dB beneath sermon speech.
    """
    bgm_db = measure_mean_volume_db(bgm_path, start=0.0, duration=60.0)
    raw_sermon_db = None
    if source_mp4 and source_mp4.exists():
        dur = max(5.0, min(end - start, 45.0))
        raw_sermon_db = measure_mean_volume_db(source_mp4, start=start, duration=dur)

    if bgm_db is None:
        return {
            "recommended_volume_pct": 12,
            "sermon_db": raw_sermon_db,
            "bgm_db": None,
            "reason": "음량 측정 실패로 기본 권장값(12%)을 적용했습니다.",
        }

    effective_sermon_db = -16.0 if voice_loudnorm else (raw_sermon_db if raw_sermon_db is not None else -18.0)
    target_bgm_db = effective_sermon_db - 18.0
    gain_db = target_bgm_db - bgm_db
    linear = 10 ** (gain_db / 20.0)
    pct = int(round(min(max(linear * 100.0, 4.0), 38.0)))

    if voice_loudnorm:
        reason = f"평준화 설교(-16.0dB) · BGM({bgm_db:.1f}dB) 기준 -18dB 밸런스"
    else:
        reason = f"원본 설교({effective_sermon_db:.1f}dB) · BGM({bgm_db:.1f}dB) 기준 -18dB 밸런스"
    if raw_sermon_db is not None and voice_loudnorm:
        reason += f" (원본 설교 {raw_sermon_db:.1f}dB)"

    return {
        "recommended_volume_pct": pct,
        "sermon_db": round(raw_sermon_db, 1) if raw_sermon_db is not None else None,
        "effective_sermon_db": round(effective_sermon_db, 1),
        "bgm_db": round(bgm_db, 1),
        "reason": reason,
    }


# ---------- Request Models ----------
class SubtitleLine(BaseModel):
    start: float
    end: float
    text: str


class TimedOverlayItem(BaseModel):
    id: str = ""
    kind: str = "scripture"       # scripture | image
    start: float
    end: float
    png_data: str                 # 1080x1920 RGBA PNG data URL
    layer: str = "above_sub"      # above_sub | below_sub
    fade_sec: float = 0.25        # 0.0 ~ 1.0
    hide_captions: bool = False


class RenderRequest(BaseModel):
    job_id: str
    start: float
    end: float
    # Canvas WYSIWYG 1080x1920 transparent PNG overlays
    overlay_png: Optional[str] = None
    outro_png: Optional[str] = None
    timed_overlays: List[TimedOverlayItem] = Field(default_factory=list)
    # Fallback text fields if overlay_png is omitted
    badge: str = ""
    title: str = ""
    footer: str = ""
    # Video layout & framing
    layout: str = "split"            # crop | blur | split
    video_zoom: float = 100.0        # 100 ~ 200 (%)
    video_pan_x: float = 0.0         # -100 ~ 100 (%)
    video_pan_y: float = 0.0         # -100 ~ 100 (%)
    video_brightness: float = -0.02  # -0.4 ~ 0.3
    video_contrast: float = 1.03     # 0.7 ~ 1.4
    video_saturation: float = 1.0    # 0.5 ~ 1.5
    blur_strength: int = 24          # 5 ~ 45
    split_top_pct: float = 19.0      # 8 ~ 34 (%)
    split_bottom_pct: float = 17.0   # 8 ~ 30 (%)
    split_top_color: str = "#EFECE6"
    split_bottom_color: str = "#2E4A72"
    # Encoding
    encoder: str = "auto"
    quality: str = "high"
    # Subtitle (ASS) customization
    cap_on: bool = True
    font_name: str = "Malgun Gothic"
    sub_size: int = 50
    sub_color: str = "#FFFFFF"
    sub_outline_color: str = "#121212"
    sub_outline_width: float = 3.0
    sub_shadow: float = 1.5
    sub_bold: bool = True
    sub_italic: bool = False
    sub_pos_y: float = 79.0          # 8 ~ 92 (%)
    sub_bg_mode: str = "box"         # none | box | band
    sub_bg_color: str = "#1F2227"
    sub_bg_opacity: int = 76         # 0 ~ 100
    sub_band_height: int = 210       # px (1080x1920)
    sub_max_chars: int = 18
    # Audio / BGM
    bgm_file: Optional[str] = None
    bgm_volume: float = 0.12
    bgm_ducking: bool = False
    bgm_fade_in: float = 1.2
    voice_loudnorm: bool = True
    fade_out: bool = True
    fade_out_sec: float = 1.2
    # Outro
    outro_enabled: bool = False
    outro_duration: float = 2.5
    outro_style: str = "solid"           # solid | gradient | card | splitBand | blurOverlay
    outro_transition: str = "fade"       # fade | crossfade | slideup | wiperight | zoomin
    # Custom thumbnail
    thumb_time_sec: Optional[float] = None  # relative to clip start
    thumb_clean_no_sub: bool = False
    # Captions
    subtitles: List[SubtitleLine]
    task_id: str = ""


# ---------- ASS Formatting & Color Helpers ----------
def hex_to_ass_color(hex_str: str, opacity_pct: int = 100) -> str:
    h = (hex_str or "#FFFFFF").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        h = "FFFFFF"
    r, g, b = h[0:2].upper(), h[2:4].upper(), h[4:6].upper()
    op = min(max(int(opacity_pct), 0), 100)
    alpha = int(round((100 - op) * 2.55))
    return f"&H{alpha:02X}{b}{g}{r}"


def hex_to_ffmpeg_color(hex_str: str, opacity_pct: int = 100) -> str:
    h = (hex_str or "#000000").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        h = "000000"
    op = min(max(int(opacity_pct), 0), 100) / 100.0
    return f"0x{h.upper()}@{op:.2f}"


def format_ass_time(seconds: float) -> str:
    """Properly carry centiseconds -> seconds -> minutes -> hours (never emits :60.00)."""
    total_cs = int(round(max(0.0, float(seconds)) * 100))
    cs = total_cs % 100
    total_s = total_cs // 100
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass(text: str) -> str:
    return (text or "").replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def wrap_korean_ass(text: str, max_chars: int = 18) -> str:
    """Wrap Korean text cleanly into ASS lines WITHOUT silently truncating any words."""
    clean = (text or "").strip().replace("\r", "")
    if not clean:
        return ""
    if "\n" in clean:
        return "\\N".join(escape_ass(ln.strip()) for ln in clean.split("\n") if ln.strip())
    escaped = escape_ass(clean)
    if len(clean) <= max_chars:
        return escaped
    words = clean.split(" ")
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if cur and len(cand) > max_chars:
            lines.append(escape_ass(cur))
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(escape_ass(cur))
    return "\\N".join(lines)


def _escape_filter_path(path: Path) -> str:
    """Escape path safely for FFmpeg filter options on Windows/macOS/Linux."""
    s = str(path.resolve()).replace("\\", "/")
    s = s.replace(":", "\\:")
    s = s.replace("'", "\\'")
    return s


def _subtract_time_ranges(start: float, end: float, blocked: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Subtract blocked (s, e) intervals from [start, end], dropping slices shorter than 0.15s."""
    if end <= start:
        return []
    intervals: List[Tuple[float, float]] = [(start, end)]
    for bs, be in sorted(blocked):
        if be <= bs:
            continue
        next_intervals: List[Tuple[float, float]] = []
        for s, e in intervals:
            if be <= s or bs >= e:
                next_intervals.append((s, e))
                continue
            if bs > s:
                next_intervals.append((s, bs))
            if be < e:
                next_intervals.append((be, e))
        intervals = next_intervals
        if not intervals:
            break
    return [(s, e) for s, e in intervals if (e - s) >= 0.15]


def build_caption_ass(req: RenderRequest, output_path: Path, include_fallback_chrome: bool = False) -> None:
    font = (req.font_name or "Malgun Gothic").strip() or "Malgun Gothic"
    dur = max(0.5, req.end - req.start)
    end_ts = format_ass_time(dur)

    sub_size = min(max(int(req.sub_size), 24), 120)
    sub_prim = hex_to_ass_color(req.sub_color, 100)
    sub_bold = -1 if req.sub_bold else 0
    sub_italic = -1 if req.sub_italic else 0
    sub_outline = round(min(max(float(req.sub_outline_width), 0.0), 18.0), 1)
    sub_shadow = round(min(max(float(req.sub_shadow), 0.0), 10.0), 1)

    pos_y_pct = min(max(float(req.sub_pos_y), 8.0), 94.0)
    cap_y_px = int(round(1920 * (pos_y_pct / 100.0)))

    if req.sub_bg_mode == "box":
        sub_bs = 3
        bg_ass = hex_to_ass_color(req.sub_bg_color, req.sub_bg_opacity)
        sub_out = bg_ass
        sub_back = bg_ass
        sub_outline = max(sub_outline, 11.0)
        sub_shadow = 0.0
    else:
        sub_bs = 1
        sub_out = hex_to_ass_color(req.sub_outline_color, 100)
        sub_back = hex_to_ass_color("#000000", 55)

    max_chars = max(8, int(req.sub_max_chars or 18))

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Badge,{font},38,&H00FFFFFF,&H000000FF,&H10485DD9,&H10485DD9,-1,0,0,0,100,100,0,0,3,14,0,8,80,80,200,1
Style: MainTitle,{font},84,&H00F2EFE9,&H000000FF,&H00181818,&H80000000,-1,0,0,0,100,100,-1,0,1,5,3,8,70,70,290,1
Style: Caption,{font},{sub_size},{sub_prim},&H000000FF,{sub_out},{sub_back},{sub_bold},{sub_italic},0,0,100,100,0,0,{sub_bs},{sub_outline},{sub_shadow},5,64,64,0,1
Style: Footer,{font},32,&H00E8E8E8,&H000000FF,&H00101010,&H80000000,0,0,0,0,100,100,1,0,1,2,1,2,60,60,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: List[str] = []
    if include_fallback_chrome:
        if req.badge.strip():
            events.append(f"Dialogue: 2,0:00:00.00,{end_ts},Badge,,0,0,0,,  {escape_ass(req.badge.strip())}  ")
        if req.title.strip():
            clean_title = re.sub(r"\{[^}]+\}", "", req.title.strip()).replace("\n", "\\N")
            events.append(f"Dialogue: 2,0:00:00.00,{end_ts},MainTitle,,0,0,0,,{escape_ass(clean_title)}")
        if req.footer.strip():
            events.append(f"Dialogue: 2,0:00:00.00,{end_ts},Footer,,0,0,0,,{wrap_korean_ass(req.footer.strip(), 40)}")

    if req.cap_on:
        hidden_ranges = [
            (float(ov.start), float(ov.end))
            for ov in req.timed_overlays
            if ov.hide_captions and float(ov.end) > float(ov.start)
        ]
        for line in req.subtitles:
            txt = wrap_korean_ass(line.text, max_chars=max_chars)
            if not txt:
                continue
            visible_slices = _subtract_time_ranges(float(line.start), float(line.end), hidden_ranges)
            for abs_s, abs_e in visible_slices:
                rel_start = abs_s - req.start
                rel_end = abs_e - req.start
                if rel_end <= 0 or rel_start >= dur:
                    continue
                s_ts = format_ass_time(max(0.0, rel_start))
                e_ts = format_ass_time(min(dur, rel_end))
                events.append(f"Dialogue: 1,{s_ts},{e_ts},Caption,,0,0,0,,{{\\an5\\pos(540,{cap_y_px})}}{txt}")

    output_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")


def _decode_data_url_png(data_url: Optional[str], dest: Path) -> bool:
    if not data_url:
        return False
    raw = data_url.strip()
    if "," in raw:
        raw = raw.split(",", 1)[1]
    if not raw:
        return False
    dest.write_bytes(base64.b64decode(raw))
    return dest.exists() and dest.stat().st_size > 0


def _run_ffmpeg_with_progress(
    cmd: List[str],
    total_duration: float,
    progress_cb: ProgressCallback,
    stage: str,
    pct_start: float,
    pct_end: float,
    cwd: Optional[Path] = None,
) -> None:
    full_cmd = cmd[:1] + ["-progress", "pipe:1", "-nostats"] + cmd[1:]
    proc = subprocess.Popen(
        full_cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="ignore",
        bufsize=1,
        **subprocess_kwargs(),
    )
    start_wall = time.time()
    stderr_lines: List[str] = []

    def _drain_stderr():
        assert proc.stderr is not None
        for line in proc.stderr:
            stderr_lines.append(line)
            if len(stderr_lines) > 60:
                stderr_lines.pop(0)

    t_err = threading.Thread(target=_drain_stderr, daemon=True)
    t_err.start()

    assert proc.stdout is not None
    for line in proc.stdout:
        line = line.strip()
        if line.startswith("out_time_us=") or line.startswith("out_time_ms="):
            try:
                us = int(line.split("=", 1)[1])
                cur_sec = max(0.0, us / 1_000_000.0)
                if total_duration > 0 and progress_cb:
                    ratio = min(cur_sec / total_duration, 1.0)
                    pct = pct_start + (pct_end - pct_start) * ratio
                    elapsed = time.time() - start_wall
                    eta = int(elapsed * (1 - ratio) / ratio) if ratio > 0.03 else None
                    progress_cb(stage, pct, eta, f"{stage} ({int(ratio * 100)}%)")
            except ValueError:
                pass

    ret = proc.wait()
    t_err.join(timeout=3)
    if ret != 0:
        raise RuntimeError("".join(stderr_lines[-15:]).strip() or f"FFmpeg exited with code {ret}")


def _even(val: float, minimum: int = 2) -> int:
    n = int(round(val))
    if n % 2 != 0:
        n += 1
    return max(minimum, n)


def _extract_clean_thumbnail(
    req: RenderRequest,
    source_mp4: Path,
    overlay_path: Optional[Path],
    thumb_path: Path,
    rel_sec: float,
    v_base_expr: str,
    cwd: Path,
) -> None:
    ffmpeg_bin = get_ffmpeg_bin()
    abs_sec = max(0.0, req.start + rel_sec)
    cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{abs_sec:.2f}", "-i", str(source_mp4)]
    if overlay_path and overlay_path.exists():
        cmd += ["-i", str(overlay_path)]
        fc = f"{v_base_expr};[v_base][1:v]overlay=0:0:format=auto,setsar=1[t_out]"
    else:
        fc = f"{v_base_expr};[v_base]setsar=1[t_out]"
    cmd += ["-filter_complex", fc, "-map", "[t_out]", "-frames:v", "1", "-q:v", "2", str(thumb_path)]
    subprocess.run(cmd, cwd=str(cwd), check=True, capture_output=True, **subprocess_kwargs())


def render_short_video(
    req: RenderRequest,
    progress_cb: ProgressCallback = None,
    output_filename: Optional[str] = None,
) -> Dict:
    """
    Execute a complete single-pass FFmpeg render (video + WYSIWYG PNG + ASS captions +
    optional outro PNG + continuous ducked/normalized BGM + custom thumbnail JPG).
    """
    job_dir = safe_resolve(JOBS_DIR, req.job_id)
    source_mp4 = job_dir / "source.mp4"
    if not source_mp4.exists():
        raise RuntimeError("원본 영상(source.mp4)이 존재하지 않습니다.")

    duration = round(req.end - req.start, 2)
    if duration < 2.0:
        raise RuntimeError("구간 길이는 최소 2초 이상이어야 합니다.")

    render_id = uuid.uuid4().hex[:8]
    out_name = output_filename or f"short_{req.job_id}_{render_id[:5]}.mp4"
    out_path = OUTPUTS_DIR / out_name
    thumb_path = out_path.with_suffix(".jpg")

    outro_dur = min(max(float(req.outro_duration), 1.0), 8.0) if req.outro_enabled else 0.0
    temp_dir = Path(tempfile.gettempdir())
    ass_path = job_dir / f"subtitles_{render_id}.ass"
    overlay_path = temp_dir / f"overlay_{render_id}.png"
    outro_png_path = temp_dir / f"outro_{render_id}.png"
    final_temp = temp_dir / f"out_{render_id}_{out_name}"
    temp_files: List[Path] = [ass_path, overlay_path, outro_png_path, final_temp]

    ffmpeg_bin = get_ffmpeg_bin()
    try:
        if progress_cb:
            progress_cb("오버레이·자막 준비", 3.0, None, "WYSIWYG 오버레이와 자막 파일을 준비하는 중...")

        has_overlay = _decode_data_url_png(req.overlay_png, overlay_path)
        has_outro_png = bool(req.outro_enabled and _decode_data_url_png(req.outro_png, outro_png_path))
        actual_outro_dur = outro_dur if has_outro_png else 0.0
        o_style = req.outro_style if req.outro_style in {"solid", "gradient", "card", "splitBand", "blurOverlay"} else "solid"
        o_trans = req.outro_transition if req.outro_transition in {"fade", "crossfade", "slideup", "wiperight", "zoomin"} else "fade"
        use_xfade = bool(has_outro_png and o_trans != "fade")
        xfade_d = round(min(0.65, actual_outro_dur * 0.35, duration * 0.25), 2) if use_xfade else 0.0
        outro_in_dur = round(actual_outro_dur + xfade_d, 2)
        total_dur = round(duration + actual_outro_dur, 2)

        build_caption_ass(req, ass_path, include_fallback_chrome=not has_overlay)

        # Build FFmpeg inputs with dynamic index tracking
        base_cmd = [ffmpeg_bin, "-y", "-ss", f"{req.start:.2f}", "-t", f"{duration:.2f}", "-i", str(source_mp4)]
        next_idx = 1
        ov_idx = None
        bgm_idx = None
        outro_idx = None

        if has_overlay:
            base_cmd += ["-i", str(overlay_path)]
            ov_idx = next_idx
            next_idx += 1

        bgm_path = None
        if req.bgm_file:
            cand = safe_resolve(BGM_DIR, req.bgm_file)
            if cand.exists():
                bgm_path = cand

        if bgm_path and req.bgm_volume > 0:
            base_cmd += ["-stream_loop", "-1", "-t", f"{total_dur:.2f}", "-i", str(bgm_path)]
            bgm_idx = next_idx
            next_idx += 1

        if has_outro_png:
            base_cmd += ["-loop", "1", "-t", f"{outro_in_dur:.2f}", "-r", "30", "-i", str(outro_png_path)]
            outro_idx = next_idx
            next_idx += 1

        # Decode up to 20 timed mid-clip overlays (scripture cards / custom images)
        below_sub_overlays: List[dict] = []
        above_sub_overlays: List[dict] = []
        for idx, ov in enumerate((req.timed_overlays or [])[:20]):
            rel_start = max(0.0, round(float(ov.start) - req.start, 3))
            rel_end = min(duration, round(float(ov.end) - req.start, 3))
            ov_dur = round(rel_end - rel_start, 3)
            if ov_dur < 0.1:
                continue
            tov_path = temp_dir / f"tov_{render_id}_{idx}.png"
            if not _decode_data_url_png(ov.png_data, tov_path):
                continue
            temp_files.append(tov_path)
            fade_d = round(min(max(0.0, float(ov.fade_sec)), ov_dur * 0.4, 1.0), 2)
            if fade_d >= 0.05:
                base_cmd += ["-loop", "1", "-t", f"{ov_dur:.3f}", "-r", "30", "-i", str(tov_path)]
            else:
                base_cmd += ["-i", str(tov_path)]
            meta = {
                "idx": idx,
                "input_idx": next_idx,
                "rel_start": rel_start,
                "rel_end": rel_end,
                "ov_dur": ov_dur,
                "fade_d": fade_d,
                "layer": ov.layer,
            }
            next_idx += 1
            if ov.layer == "below_sub":
                below_sub_overlays.append(meta)
            else:
                above_sub_overlays.append(meta)

        # Video framing expression
        zoom = max(1.0, min(2.2, float(req.video_zoom) / 100.0))
        pan_x = max(-1.0, min(1.0, float(req.video_pan_x) / 100.0))
        pan_y = max(-1.0, min(1.0, float(req.video_pan_y) / 100.0))
        bright = max(-0.4, min(0.3, float(req.video_brightness)))
        contrast = max(0.7, min(1.4, float(req.video_contrast)))
        sat = max(0.4, min(1.6, float(req.video_saturation)))
        eq_expr = f"eq=brightness={bright:.3f}:contrast={contrast:.3f}:saturation={sat:.3f}"

        if req.layout == "blur":
            blur_r = max(4, min(45, int(req.blur_strength)))
            fg_w = _even(1080 * zoom, 1080)
            v_base_expr = (
                f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
                f"crop=1080:1920,boxblur={blur_r}:5,eq=brightness={max(-0.5, bright - 0.10):.3f}:saturation=0.92[bg];"
                f"[0:v]scale={fg_w}:-2:flags=lanczos,"
                f"crop='min(iw,1080)':'min(ih,1920)':'(iw-min(iw,1080))*(0.5+{pan_x:.3f}*0.5)':'(ih-min(ih,1920))*(0.5+{pan_y:.3f}*0.5)',"
                f"{eq_expr}[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[v_base]"
            )
        elif req.layout == "split":
            top_pct = max(8.0, min(34.0, float(req.split_top_pct)))
            bot_pct = max(8.0, min(30.0, float(req.split_bottom_pct)))
            top_h = _even(1920 * (top_pct / 100.0), 120)
            bot_h = _even(1920 * (bot_pct / 100.0), 120)
            win_h = _even(1920 - top_h - bot_h, 480)
            top_h = 1920 - bot_h - win_h  # exact sum = 1920
            sw = _even(1080 * zoom, 1080)
            sh = _even(win_h * zoom, win_h)
            v_base_expr = (
                f"[0:v]scale={sw}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop=1080:{win_h}:'(iw-1080)*(0.5+{pan_x:.3f}*0.5)':'(ih-{win_h})*(0.5+{pan_y:.3f}*0.5)',"
                f"{eq_expr},"
                f"pad=1080:1920:0:{top_h}:color=black[v_base]"
            )
        else:  # crop
            sw = _even(1080 * zoom, 1080)
            sh = _even(1920 * zoom, 1920)
            v_base_expr = (
                f"[0:v]scale={sw}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop=1080:1920:'(iw-1080)*(0.5+{pan_x:.3f}*0.5)':'(ih-1920)*(0.5+{pan_y:.3f}*0.5)',"
                f"{eq_expr}[v_base]"
            )

        v_chain = v_base_expr
        cur_v = "[v_base]"

        # Composite full-width subtitle band behind text when mode == "band"
        if req.cap_on and req.sub_bg_mode == "band":
            band_h = min(max(int(req.sub_band_height), 80), 600)
            pos_y_pct = min(max(float(req.sub_pos_y), 8.0), 94.0)
            band_y = max(0, int(round(1920 * (pos_y_pct / 100.0) - band_h / 2)))
            band_col = hex_to_ffmpeg_color(req.sub_bg_color, req.sub_bg_opacity)
            v_chain += f";{cur_v}drawbox=x=0:y={band_y}:w=1080:h={band_h}:color={band_col}:t=fill[v_band]"
            cur_v = "[v_band]"

        # Composite 1080x1920 WYSIWYG overlay PNG (for split layout, this draws textured header + navy footer + titles + logo!)
        if ov_idx is not None:
            v_chain += f";{cur_v}[{ov_idx}:v]overlay=0:0:format=auto[v_ov]"
            cur_v = "[v_ov]"

        # Burn speech captions with ASS (using relative filename in job_dir + optional local fontsdir)
        has_local_fonts = FONTS_DIR.exists() and any(
            f.suffix.lower() in {".ttf", ".otf", ".ttc"} for f in FONTS_DIR.iterdir() if f.is_file()
        )
        if has_local_fonts:
            fonts_esc = _escape_filter_path(FONTS_DIR)
            ass_expr = f"ass={ass_path.name}:fontsdir='{fonts_esc}'"
        else:
            ass_expr = f"ass={ass_path.name}"

        v_fade_str = ""
        fade_sec = min(max(float(req.fade_out_sec), 0.3), min(4.0, duration / 2.0)) if req.fade_out else 0.0
        apply_main_vfade = req.fade_out and fade_sec > 0 and (
            not has_outro_png or (o_trans == "fade" and o_style != "blurOverlay")
        )
        if apply_main_vfade:
            v_fade_str = f",fade=t=out:st={max(0.0, duration - fade_sec):.2f}:d={fade_sec:.2f}"

        def _apply_timed_overlays(stream_in: str, items: List[dict], prefix: str) -> Tuple[str, str]:
            expr_parts: List[str] = []
            cur = stream_in
            for j, item in enumerate(items):
                tag = f"tov_{prefix}_{j}"
                out_tag = f"[v_{prefix}_{j}]"
                iidx = item["input_idx"]
                rs = item["rel_start"]
                re_ = item["rel_end"]
                od = item["ov_dur"]
                fd = item["fade_d"]
                if fd >= 0.05:
                    fade_out_st = max(0.0, od - fd)
                    expr_parts.append(
                        f"[{iidx}:v]scale=1080:1920,format=rgba,"
                        f"fade=t=in:st=0:d={fd:.2f}:alpha=1,"
                        f"fade=t=out:st={fade_out_st:.3f}:d={fd:.2f}:alpha=1,"
                        f"setpts=PTS-STARTPTS+{rs:.3f}/TB[{tag}]"
                    )
                    expr_parts.append(
                        f"{cur}[{tag}]overlay=0:0:format=auto:eof_action=pass:shortest=0:"
                        f"enable='between(t,{rs:.3f},{re_:.3f})'{out_tag}"
                    )
                else:
                    expr_parts.append(f"[{iidx}:v]scale=1080:1920,format=rgba[{tag}]")
                    expr_parts.append(
                        f"{cur}[{tag}]overlay=0:0:format=auto:"
                        f"enable='between(t,{rs:.3f},{re_:.3f})'{out_tag}"
                    )
                cur = out_tag
            return (";" + ";".join(expr_parts)) if expr_parts else "", cur

        if below_sub_overlays or above_sub_overlays:
            v_chain += f";{cur_v}setpts=PTS-STARTPTS,fps=30,format=yuv420p[v_pre_tov]"
            cur_v = "[v_pre_tov]"
            if below_sub_overlays:
                b_expr, cur_v = _apply_timed_overlays(cur_v, below_sub_overlays, "bsub")
                v_chain += b_expr
            v_chain += f";{cur_v}{ass_expr}[v_sub]"
            cur_v = "[v_sub]"
            if above_sub_overlays:
                a_expr, cur_v = _apply_timed_overlays(cur_v, above_sub_overlays, "asub")
                v_chain += a_expr
            v_chain += f";{cur_v}{v_fade_str.lstrip(',') + ',' if v_fade_str else ''}fps=30,format=yuv420p,setsar=1[v_main]"
        else:
            v_chain += f";{cur_v}{ass_expr}{v_fade_str},fps=30,format=yuv420p,setsar=1[v_main]"

        # Single-pass Outro Composite & Transition (matched 1/90000 timebase avoids xfade mismatch)
        if outro_idx is not None:
            if o_style == "blurOverlay":
                v_chain += (
                    f";[v_main]tpad=stop_mode=clone:stop_duration={outro_in_dur + 1.0:.2f},split=2[vm_a][vm_b];"
                    f"[vm_a]trim=0:{duration:.2f},setpts=PTS-STARTPTS,fps=30,settb=1/90000,format=yuv420p,setsar=1[v_main_ready];"
                    f"[vm_b]trim=start={max(0.0, duration - 0.04):.2f}:duration={outro_in_dur:.2f},setpts=PTS-STARTPTS,"
                    f"fps=30,gblur=sigma=24,eq=brightness=-0.10:saturation=0.85,format=rgba[v_obg];"
                    f"[{outro_idx}:v]scale=1080:1920,format=rgba,fps=30,setsar=1[v_ofg];"
                    f"[v_obg][v_ofg]overlay=0:0:format=auto,fps=30,settb=1/90000,format=yuv420p,setsar=1[v_outro_base]"
                )
            else:
                v_chain += (
                    f";[v_main]settb=1/90000,format=yuv420p,setsar=1[v_main_ready];"
                    f"[{outro_idx}:v]scale=1080:1920,fps=30,settb=1/90000,format=yuv420p,setsar=1[v_outro_base]"
                )

            if use_xfade:
                xf_name = {"crossfade": "fade", "slideup": "slideup", "wiperight": "wiperight", "zoomin": "zoomin"}[o_trans]
                ofade_out = min(0.55, actual_outro_dur / 3.0) if req.fade_out else 0.0
                fade_out_expr = (
                    f"fade=t=out:st={max(0.0, outro_in_dur - ofade_out):.2f}:d={ofade_out:.2f}"
                    if ofade_out > 0 else "null"
                )
                v_chain += (
                    f";[v_outro_base]{fade_out_expr}[v_outro_ready];"
                    f"[v_main_ready][v_outro_ready]xfade=transition={xf_name}:duration={xfade_d:.2f}:"
                    f"offset={max(0.1, duration - xfade_d):.2f},format=yuv420p,setsar=1[vout]"
                )
            else:
                ofade = min(0.55, actual_outro_dur / 3.0)
                fade_in_expr = f"fade=t=in:st=0:d={ofade:.2f}" if o_style != "blurOverlay" else "null"
                fade_out_expr = f"fade=t=out:st={max(0.0, outro_in_dur - ofade):.2f}:d={ofade:.2f}"
                v_chain += (
                    f";[v_outro_base]{fade_in_expr},{fade_out_expr}[v_outro_ready];"
                    f"[v_main_ready][v_outro_ready]concat=n=2:v=1:a=0[vout]"
                )
        else:
            v_chain += ";[v_main]null[vout]"

        # Audio Chain (single fade-out, no double fade, BGM continues seamlessly through outro!)
        voice_fx = "loudnorm=I=-16:TP=-1.5:LRA=11" if req.voice_loudnorm else "anull"
        if fade_sec > 0:
            voice_fx += f",afade=t=out:st={max(0.0, duration - fade_sec):.2f}:d={fade_sec:.2f}"
        if actual_outro_dur > 0:
            voice_fx += f",apad=whole_dur={total_dur:.2f}"

        if bgm_idx is not None:
            bgm_vol = round(min(max(float(req.bgm_volume), 0.0), 1.0), 3)
            fade_in_d = max(0.0, min(5.0, float(req.bgm_fade_in)))
            final_fade_d = fade_sec if fade_sec > 0 else min(1.8, total_dur / 4.0)
            final_fade_st = max(0.0, total_dur - final_fade_d)
            bgm_fx = f"volume={bgm_vol}"
            if fade_in_d > 0:
                bgm_fx += f",afade=t=in:st=0:d={fade_in_d:.2f}"
            if final_fade_d > 0:
                bgm_fx += f",afade=t=out:st={final_fade_st:.2f}:d={final_fade_d:.2f}"

            if req.bgm_ducking:
                a_chain = (
                    f"[0:a]{voice_fx},asplit=2[v_main_a][v_sc];"
                    f"[{bgm_idx}:a]{bgm_fx}[bgm_raw];"
                    f"[bgm_raw][v_sc]sidechaincompress=threshold=0.03:ratio=4.5:attack=80:release=420[bgm_duck];"
                    f"[v_main_a][bgm_duck]amix=inputs=2:duration=first:normalize=0[aout]"
                )
            else:
                a_chain = (
                    f"[0:a]{voice_fx}[v_main_a];"
                    f"[{bgm_idx}:a]{bgm_fx}[bgm_raw];"
                    f"[v_main_a][bgm_raw]amix=inputs=2:duration=first:normalize=0[aout]"
                )
        else:
            a_chain = f"[0:a]{voice_fx}[aout]"

        filter_complex = f"{v_chain};{a_chain}"

        # Select verified encoder with CPU fallback
        available = detect_hw_encoders()
        chosen = available[0] if req.encoder == "auto" else req.encoder
        if chosen not in available:
            chosen = "cpu"
        try_order = [chosen] + (["cpu"] if chosen != "cpu" else [])

        used_encoder = "cpu"
        last_err = ""
        for enc in try_order:
            used_encoder = enc
            label = ENCODER_LABELS.get(enc, enc)
            if progress_cb:
                q_label = QUALITY_MAP.get(req.quality, QUALITY_MAP["high"])["label"]
                progress_cb(f"렌더링 ({label})", 6.0, None, f"{label} · {q_label}")
            cmd = base_cmd + [
                "-filter_complex", filter_complex,
                "-map", "[vout]", "-map", "[aout]",
                "-t", f"{total_dur:.2f}",
                *encoder_args(enc, req.quality),
                "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k",
                "-movflags", "+faststart",
                str(final_temp),
            ]
            try:
                _run_ffmpeg_with_progress(
                    cmd,
                    total_duration=total_dur,
                    progress_cb=progress_cb,
                    stage=f"렌더링 ({label})",
                    pct_start=6.0,
                    pct_end=94.0,
                    cwd=job_dir,
                )
                last_err = ""
                break
            except Exception as err:
                last_err = str(err)
                final_temp.unlink(missing_ok=True)
                if enc != "cpu" and progress_cb:
                    progress_cb("CPU 전환 중", 6.0, None, "하드웨어 인코딩 실패로 CPU 인코딩으로 자동 전환합니다...")

        if last_err:
            raise RuntimeError(f"FFmpeg 렌더링 실패: {last_err}")

        if progress_cb:
            progress_cb("파일 저장 · 썸네일", 96.0, 2, "보관함 이동 및 썸네일 JPG 추출 중...")

        shutil.move(str(final_temp), str(out_path))

        # Extract custom or default thumbnail
        rel_thumb = req.thumb_time_sec if req.thumb_time_sec is not None else min(1.5, duration / 3.0)
        rel_thumb = max(0.0, min(duration - 0.1, float(rel_thumb)))
        try:
            if req.thumb_clean_no_sub:
                _extract_clean_thumbnail(req, source_mp4, overlay_path if has_overlay else None, thumb_path, rel_thumb, v_base_expr, job_dir)
            else:
                subprocess.run(
                    [
                        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{rel_thumb:.2f}", "-i", str(out_path),
                        "-frames:v", "1", "-q:v", "2", str(thumb_path),
                    ],
                    check=True, capture_output=True,
                    **subprocess_kwargs(),
                )
        except Exception:
            pass

        size_mb = round(out_path.stat().st_size / (1024 * 1024), 1)
        return {
            "filename": out_name,
            "url": f"/api/outputs/{out_name}",
            "thumb_url": f"/api/outputs/{thumb_path.name}" if thumb_path.exists() else None,
            "encoder": used_encoder,
            "size_mb": size_mb,
            "duration_sec": total_dur,
        }
    finally:
        for tf in temp_files:
            try:
                tf.unlink(missing_ok=True)
            except Exception:
                pass

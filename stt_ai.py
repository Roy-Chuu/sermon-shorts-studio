"""
Speech-to-Text (Groq Whisper / Gemini 1-Key Solo / Local faster-whisper),
Korean word-level non-truncating caption splitting, YouTube ID extraction,
and token-efficient Gemini highlight recommendation with sparse typo proofreading.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from pydantic import BaseModel, Field

from bin_manager import get_ffmpeg_bin, subprocess_kwargs
from config_manager import GEMINI_FALLBACK_MODELS, get_gemini_client, get_groq_client, load_config

ProgressCB = Optional[Callable[[float, str], None]]

COMMON_BIBLICAL_TERMS = (
    "하나님, 예수님, 예수 그리스도, 성령님, 복음, 은혜, 믿음, 기도, 예배, 말씀, 축복, "
    "사가랴, 엘리사벳, 아브라함, 이삭, 야곱, 요셉, 모세, 다윗, 솔로몬, 엘리야, 이사야, "
    "예레미야, 에스겔, 다니엘, 베드로, 바울, 요한, 누가복음, 마태복음, 마가복음, 요한복음, "
    "사도행전, 로마서, 고린도전서, 갈라디아서, 에베소서, 빌립보서, 히브리서, 시편, 잠언, "
    "겟세마네, 골고다, 갈릴리, 예루살렘, 여호와, 할렐루야, 아멘"
)


def extract_youtube_id(url: str) -> Optional[str]:
    u = (url or "").strip()
    if not u:
        return None
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", u):
        return u
    try:
        parsed = urlparse(u)
        host = (parsed.hostname or "").lower()
        if "youtu.be" in host:
            vid = parsed.path.strip("/").split("/")[0]
            return vid if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None
        if "youtube.com" in host or "youtube-nocookie.com" in host:
            if parsed.path.startswith("/watch"):
                qs = parse_qs(parsed.query)
                vid = (qs.get("v") or [""])[0]
                return vid if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) else None
            m = re.search(r"/(?:shorts|live|embed|v)/([A-Za-z0-9_-]{11})", parsed.path)
            if m:
                return m.group(1)
    except Exception:
        pass
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", u)
    return m.group(1) if m else None


def build_stt_prompt_hint(video_title: str = "", church_name: str = "", pastor_name: str = "") -> str:
    parts = [p.strip() for p in (church_name, pastor_name, video_title) if p and p.strip()]
    header = " · ".join(parts)
    if header:
        return f"{header}. 설교 주요 용어: {COMMON_BIBLICAL_TERMS}"
    return f"한국 교회 주일 설교 말씀. 주요 용어: {COMMON_BIBLICAL_TERMS}"


def get_attr(obj, key: str, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


# ---------- Text Normalization & Mode Preset Catalog ----------
MODE_PRESETS_INFO: Dict[str, List[Tuple[str, str, str]]] = {
    "sermon": [
        ("splitCleanHeader", "3단 분할 클린 헤더", "깔끔하고 단정한 주일 설교 기본형 (본문·핵심 메시지)"),
        ("coralBadge", "코랄 뱃지 클래식", "강한 질문이나 핵심 훅이 있는 선명한 설교 하이라이트"),
        ("roseEditorial", "로즈 에디토리얼", "따뜻한 권면·가정·사랑 주제의 에디토리얼 분위기"),
        ("forestSerif", "감성 명조 묵상형", "차분한 묵상·위로·기도·시편 말씀 톤"),
        ("navyClassic", "딥 네이비 밴드", "신뢰감 있고 진중한 강해·교리·역사 설교"),
        ("yellowImpact", "옐로우 임팩트", "시선을 강하게 끄는 도전·결단·강조 설교 멘트"),
        ("blurCinema", "16:9 블러 액자", "가로 예배 무대/와이드 샷을 살리고 싶을 때"),
        ("minimalBroadcast", "모던 화이트 미니멀", "깔끔한 뉴스·인터뷰·강의형 깔끔한 화이트 톤"),
    ],
    "worship": [
        ("worshipLyricCinema", "시네마틱 가사형", "몰입감 있는 일반 찬양·경배·후렴 클라이맥스"),
        ("worshipStageGlow", "라이브 무대 글로우", "뜨거운 라이브 워십·신나는 찬양·떼창·밴드 클라이맥스"),
        ("worshipAcousticWarm", "어쿠스틱 16:9 블러", "잔잔한 어쿠스틱·피아노·기도회·독창·와이드 밴드 샷"),
        ("worshipMinimalLyric", "미니멀 리릭 집중", "가사 자체에 온전히 집중하고 싶은 조용한 고백 구간"),
        ("worshipSplitStage", "와이드 무대 3단 분할", "전체 찬양팀과 회중 무대를 넓게 보여주는 3단 구성"),
    ],
    "event": [
        ("eventChristmasGold", "성탄 골드 & 크림슨", "성탄·절기·감사 발표회, 따뜻한 축제 분위기의 무대"),
        ("eventStageWide", "무대 전체 16:9 블러", "합창·단체 율동·무대 전체 안무가 넓게 펼쳐진 공연"),
        ("eventFestivalPop", "행사·청년부 팝", "신나는 청년부 무대, 랩/댄스/특별 퍼포먼스, 유쾌한 반전 하이라이트"),
        ("eventRecitalClassic", "클래식 음악회·성가대", "성가대·오케스트라·기악 연주·클래식한 독창 무대"),
        ("eventHighlightClean", "행사 스케치 클린형", "인사·인터뷰·간증·축사·행사 현장 스케치"),
    ],
}


def resolve_valid_preset(studio_mode: str, candidate: str) -> Tuple[str, str]:
    """Validate and return (preset_id, korean_label) for the given studio_mode."""
    mode = (studio_mode or "sermon").strip().lower()
    entries = MODE_PRESETS_INFO.get(mode) or MODE_PRESETS_INFO["sermon"]
    cand = (candidate or "").strip()
    for pid, label, _desc in entries:
        if pid == cand or pid.lower() == cand.lower():
            return pid, label
    return entries[0][0], entries[0][1]


def format_preset_catalog_for_prompt(studio_mode: str) -> str:
    mode = (studio_mode or "sermon").strip().lower()
    entries = MODE_PRESETS_INFO.get(mode) or MODE_PRESETS_INFO["sermon"]
    return "\n".join(f"  - `{pid}` ({label}): {desc}" for pid, label, desc in entries)


def normalize_multiline_text(text: Any, single_line: bool = False) -> str:
    """Convert literal \\n, /n, <br/> escapes to real newlines (or spaces when single_line=True)."""
    if text is None:
        return ""
    s = str(text)
    if not s:
        return ""
    # Replace escaped CRLF / LF / CR sequences first
    s = s.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    # Replace HTML break tags
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.IGNORECASE)
    # Replace standalone/Korean-adjacent literal "/n" while keeping URLs like https://example.com/news safe
    s = re.sub(r"(?<![A-Za-z0-9_:/])/n(?![A-Za-z0-9_])", "\n", s)
    if single_line:
        return re.sub(r"\s+", " ", s).strip()
    lines = [ln.strip() for ln in s.split("\n")]
    s = "\n".join(lines)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


# ---------- Non-Truncating Korean Word-Level Caption Splitter ----------
def _split_text_proportional(start: float, end: float, text: str, max_chunk_chars: int = 34) -> List[dict]:
    """Fallback splitter for long segment-only utterances using clause/word boundaries."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return []
    dur = max(0.2, end - start)
    if len(clean) <= max_chunk_chars and dur <= 5.5:
        return [{"start": round(start, 2), "end": round(end, 2), "text": clean}]

    # First prefer splitting at sentence endings
    sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", clean) if s.strip()]
    if len(sentences) == 1:
        # Split by words into balanced chunks <= max_chunk_chars
        words = clean.split(" ")
        target_chunks = max(2, int((len(clean) + max_chunk_chars - 1) // max_chunk_chars))
        if dur > 5.5:
            target_chunks = max(target_chunks, int((dur + 4.4) // 4.5))
        ideal_len = max(10, len(clean) / target_chunks)
        chunks: List[str] = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if cur and (len(cand) > max_chunk_chars or (len(cur) >= ideal_len and len(chunks) < target_chunks - 1)):
                chunks.append(cur)
                cur = w
            else:
                cur = cand
        if cur:
            chunks.append(cur)
    else:
        chunks = []
        for sent in sentences:
            if len(sent) <= max_chunk_chars:
                chunks.append(sent)
            else:
                words = sent.split(" ")
                cur = ""
                for w in words:
                    cand = f"{cur} {w}".strip()
                    if cur and len(cand) > max_chunk_chars:
                        chunks.append(cur)
                        cur = w
                    else:
                        cur = cand
                if cur:
                    chunks.append(cur)

    # Guard against tiny trailing orphan word (<4 chars) by merging if still within budget + slack
    merged: List[str] = []
    for ch in chunks:
        if merged and len(ch) <= 4 and len(merged[-1]) + 1 + len(ch) <= max_chunk_chars + 6:
            merged[-1] = f"{merged[-1]} {ch}"
        else:
            merged.append(ch)

    total_chars = sum(max(1, len(c)) for c in merged)
    out = []
    t = start
    for i, c in enumerate(merged):
        piece_dur = dur * (max(1, len(c)) / total_chars)
        t_end = end if i == len(merged) - 1 else min(end, t + piece_dur)
        out.append({"start": round(t, 2), "end": round(max(t + 0.15, t_end), 2), "text": c})
        t = t_end
    return out


def build_timed_captions(
    segments: Optional[List[dict]] = None,
    words: Optional[List[dict]] = None,
    max_chars: int = 18,
    max_lines: int = 2,
    max_dur: float = 4.2,
    pause_gap: float = 0.45,
) -> List[dict]:
    """
    Build clean, readable, NEVER-truncated Korean subtitle chunks.
    Uses word-level timestamps when available; falls back to proportional clause splitting.
    """
    budget = max(10, int(max_chars) * max(1, int(max_lines)))
    if words:
        clean_words = []
        for w in words:
            wt = str(get_attr(w, "word", "") or get_attr(w, "text", "")).strip()
            if not wt:
                continue
            ws = float(get_attr(w, "start", 0.0))
            we = max(ws + 0.05, float(get_attr(w, "end", ws + 0.1)))
            clean_words.append({"word": wt, "start": ws, "end": we})

        if clean_words:
            captions: List[dict] = []
            cur_words: List[dict] = []
            cur_text = ""
            for w in clean_words:
                if not cur_words:
                    cur_words = [w]
                    cur_text = w["word"]
                    continue

                prev = cur_words[-1]
                gap = w["start"] - prev["end"]
                cand_text = f"{cur_text} {w['word']}"
                cand_dur = w["end"] - cur_words[0]["start"]
                ends_sentence = bool(re.search(r"[.?!]$", prev["word"]))
                ends_clause = bool(re.search(r"[,;:]$", prev["word"])) and len(cur_text) >= int(budget * 0.55)

                should_break = (
                    gap >= pause_gap
                    or ends_sentence
                    or ends_clause
                    or len(cand_text) > budget
                    or cand_dur > max_dur
                )
                if should_break:
                    captions.append({
                        "start": round(cur_words[0]["start"], 2),
                        "end": round(max(cur_words[0]["start"] + 0.2, prev["end"]), 2),
                        "text": cur_text,
                    })
                    cur_words = [w]
                    cur_text = w["word"]
                else:
                    cur_words.append(w)
                    cur_text = cand_text

            if cur_words:
                captions.append({
                    "start": round(cur_words[0]["start"], 2),
                    "end": round(max(cur_words[0]["start"] + 0.2, cur_words[-1]["end"]), 2),
                    "text": cur_text,
                })
            return captions

    # Fallback: segment-only splitting
    out: List[dict] = []
    for seg in (segments or []):
        txt = str(get_attr(seg, "text", "")).strip()
        if not txt:
            continue
        st = float(get_attr(seg, "start", 0.0))
        en = max(st + 0.2, float(get_attr(seg, "end", st + 1.0)))
        out.extend(_split_text_proportional(st, en, txt, max_chunk_chars=budget))
    return out


# ---------- Audio Chunking Helper ----------
def _probe_audio_duration(path: Path) -> float:
    from bin_manager import get_ffprobe_bin
    try:
        proc = subprocess.run(
            [
                get_ffprobe_bin(), "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            capture_output=True, text=True, timeout=15,
            **subprocess_kwargs(),
        )
        return max(0.0, float(proc.stdout.strip()))
    except Exception:
        return 0.0


def _split_audio_chunks(audio_mp3: Path, chunk_sec: int, out_dir: Path) -> List[Tuple[Path, float]]:
    pattern = out_dir / "chunk_%03d.mp3"
    subprocess.run(
        [
            get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(audio_mp3),
            "-f", "segment", "-segment_time", str(chunk_sec),
            "-c", "copy", str(pattern),
        ],
        check=True,
        **subprocess_kwargs(),
    )
    files = sorted(out_dir.glob("chunk_*.mp3"))
    chunks: List[Tuple[Path, float]] = []
    offset = 0.0
    for f in files:
        d = _probe_audio_duration(f)
        chunks.append((f, offset))
        offset += d
    return chunks


# ---------- Transient Error Classification ----------
def _is_thinking_error(msg_lower: str) -> bool:
    return "thinking" in msg_lower or "minimal" in msg_lower or "thinking_level" in msg_lower


def _is_auth_error(msg_lower: str) -> bool:
    return (
        "api_key_invalid" in msg_lower
        or "401" in msg_lower
        or "403" in msg_lower
        or "permission_denied" in msg_lower
        or "unauthenticated" in msg_lower
    )


def _is_model_missing_error(msg_lower: str) -> bool:
    return (
        "404" in msg_lower
        or "not_found" in msg_lower
        or "not found" in msg_lower
        or "is not supported for generatecontent" in msg_lower
        or "deprecated" in msg_lower
    )


def _is_transient_error(msg_lower: str) -> bool:
    return any(
        tok in msg_lower
        for tok in (
            "503", "unavailable", "overloaded", "high demand",
            "429", "resource_exhausted", "rate limit", "quota",
            "500", "502", "504", "deadline", "timeout", "temporarily", "internal",
        )
    )


# ---------- STT Engine 1: Groq Whisper (2-Key Pro Mode) ----------
def transcribe_groq(
    audio_mp3: Path,
    prompt_hint: str = "",
    progress_cb: ProgressCB = None,
) -> Tuple[List[dict], List[dict]]:
    groq_client = get_groq_client()
    size_mb = audio_mp3.stat().st_size / (1024 * 1024)

    def _call_one(path: Path, offset: float) -> Tuple[List[dict], List[dict]]:
        with open(path, "rb") as af:
            data = af.read()
        backoff_waits = [2, 5]
        stt = None
        for attempt in range(1, len(backoff_waits) + 2):
            try:
                stt = groq_client.audio.transcriptions.create(
                    file=(path.name, data),
                    model="whisper-large-v3-turbo",
                    language="ko",
                    prompt=prompt_hint[:800] if prompt_hint else None,
                    response_format="verbose_json",
                    timestamp_granularities=["word", "segment"],
                )
                break
            except Exception as e:
                if _is_transient_error(str(e).lower()) and attempt <= len(backoff_waits):
                    wait = backoff_waits[attempt - 1]
                    if progress_cb:
                        progress_cb(
                            20.0,
                            f"Groq 서버 응답 지연 — {wait}초 후 자동 재시도 ({attempt}/{len(backoff_waits) + 1})...",
                        )
                    time.sleep(wait)
                    continue
                raise
        segs = []
        for s in (get_attr(stt, "segments", None) or []):
            t = str(get_attr(s, "text", "")).strip()
            if not t:
                continue
            segs.append({
                "start": round(float(get_attr(s, "start", 0.0)) + offset, 2),
                "end": round(float(get_attr(s, "end", 0.0)) + offset, 2),
                "text": t,
            })
        wrds = []
        for w in (get_attr(stt, "words", None) or []):
            wt = str(get_attr(w, "word", "") or get_attr(w, "text", "")).strip()
            if not wt:
                continue
            wrds.append({
                "word": wt,
                "start": round(float(get_attr(w, "start", 0.0)) + offset, 2),
                "end": round(float(get_attr(w, "end", 0.0)) + offset, 2),
            })
        return segs, wrds

    all_segs: List[dict] = []
    all_words: List[dict] = []

    if size_mb > 20.0:
        # Automatically chunk long services (>~2h) to stay well under Groq's 25MB limit
        with tempfile.TemporaryDirectory(prefix="ss_groq_") as td:
            chunks = _split_audio_chunks(audio_mp3, 2700, Path(td))
            for i, (ch_path, offset) in enumerate(chunks):
                if progress_cb:
                    progress_cb((i / max(1, len(chunks))) * 100.0, f"장시간 음성 분할 인식 중 ({i+1}/{len(chunks)})")
                segs, wrds = _call_one(ch_path, offset)
                all_segs.extend(segs)
                all_words.extend(wrds)
    else:
        if progress_cb:
            progress_cb(25.0, "Groq Whisper로 단어별 정밀 자막 추출 중...")
        all_segs, all_words = _call_one(audio_mp3, 0.0)

    if progress_cb:
        progress_cb(100.0, f"음성 인식 완료 ({len(all_segs)}개 구간, {len(all_words)}개 단어)")

    raw_segments = [
        {"id": i, "start": s["start"], "end": s["end"], "text": s["text"], "raw_text": s["text"]}
        for i, s in enumerate(all_segs)
    ]
    return raw_segments, all_words


# ---------- STT Engine 2: Gemini Solo (1-Key Beginner Mode) ----------
class GeminiUtterance(BaseModel):
    start_sec: float = Field(description="이 청크 시작 기준 발화 시작 초")
    end_sec: float = Field(description="이 청크 시작 기준 발화 종료 초")
    text: str = Field(description="들리는 그대로의 한국어 원문 문장 (요약·의역 절대 금지)")


class GeminiTranscriptChunk(BaseModel):
    utterances: List[GeminiUtterance]


def _make_gemini_config(schema=None, thinking_level: Optional[str] = None, temperature: Optional[float] = None):
    from google.genai import types

    kwargs = {"response_mime_type": "application/json"}
    if schema is not None:
        kwargs["response_schema"] = schema
    if thinking_level:
        try:
            lvl_enum = getattr(types.ThinkingLevel, thinking_level.upper(), None)
            if lvl_enum is not None:
                kwargs["thinking_config"] = types.ThinkingConfig(thinking_level=lvl_enum)
        except Exception:
            pass
    elif temperature is not None:
        kwargs["temperature"] = temperature
    return types.GenerateContentConfig(**kwargs)


def _format_exhausted_gemini_error(last_err: Optional[Exception], tried_models: List[str]) -> RuntimeError:
    raw = str(last_err or "")
    low = raw.lower()
    summary = raw[:200]
    models_str = ", ".join(tried_models)
    if "429" in low or "resource_exhausted" in low or "quota" in low or "rate limit" in low:
        return RuntimeError(
            "Google Gemini 무료 호출 한도(429)에 도달했습니다. "
            f"시도한 모델({models_str})이 모두 응답하지 못했습니다. "
            "1~2분 뒤 다시 시도하거나, [⚙ API 키·엔진 설정]에서 무료 Groq API 키를 추가해 보세요 "
            f"(초고속 Whisper 인식 사용). [{summary}]"
        )
    if "503" in low or "unavailable" in low or "overloaded" in low or "high demand" in low:
        return RuntimeError(
            "Google Gemini 서버가 일시적으로 과부하 상태(503)입니다. "
            f"예비 모델({models_str})까지 자동 재시도했으나 모두 혼잡했습니다. "
            "1~2분 뒤 다시 [분석 시작]을 누르면 다운로드한 영상과 완료된 구간부터 이어서 진행됩니다. "
            "계속 혼잡할 경우 [⚙ API 키·엔진 설정]에서 다른 모델을 고르거나 무료 Groq API 키를 추가해 보세요. "
            f"[{summary}]"
        )
    return RuntimeError(
        f"Gemini API 요청에 실패했습니다 (시도 모델: {models_str}). "
        f"잠시 후 다시 시도해 주세요. [{summary}]"
    )


def _call_gemini_safe(
    client,
    model: str,
    contents,
    schema=None,
    thinking_level: Optional[str] = "LOW",
    fallback_models: Optional[List[str]] = None,
    status_cb: Optional[Callable[[str], None]] = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Tuple[Any, str]:
    pool = list(fallback_models) if fallback_models is not None else list(GEMINI_FALLBACK_MODELS)
    candidates = [model] + [m for m in pool if m and m != model]
    tried_models: List[str] = []
    last_err: Optional[Exception] = None

    for cand_idx, cand_model in enumerate(candidates):
        tried_models.append(cand_model)
        is_primary = cand_idx == 0
        waits = [3, 7] if is_primary else [3]
        max_attempts = len(waits) + 1
        use_thinking = thinking_level

        for attempt in range(1, max_attempts + 1):
            try:
                if use_thinking:
                    try:
                        cfg = _make_gemini_config(schema=schema, thinking_level=use_thinking)
                        resp = client.models.generate_content(model=cand_model, contents=contents, config=cfg)
                        return resp, cand_model
                    except Exception as te:
                        if _is_thinking_error(str(te).lower()):
                            use_thinking = None
                            cfg = _make_gemini_config(schema=schema, thinking_level=None)
                            resp = client.models.generate_content(model=cand_model, contents=contents, config=cfg)
                            return resp, cand_model
                        raise
                else:
                    cfg = _make_gemini_config(schema=schema, thinking_level=None)
                    resp = client.models.generate_content(model=cand_model, contents=contents, config=cfg)
                    return resp, cand_model
            except Exception as e:
                last_err = e
                low = str(e).lower()
                if _is_auth_error(low):
                    raise RuntimeError(
                        "Gemini API 키가 올바르지 않거나 권한이 없습니다. "
                        "[⚙ API 키·엔진 설정]에서 키를 다시 확인해 주세요."
                    ) from e
                if _is_model_missing_error(low):
                    if cand_idx + 1 < len(candidates) and status_cb:
                        status_cb(f"{cand_model} 모델을 사용할 수 없어 예비 모델({candidates[cand_idx + 1]})로 전환 중...")
                    break
                if _is_transient_error(low):
                    if attempt <= len(waits):
                        wait = waits[attempt - 1]
                        if status_cb:
                            status_cb(
                                f"Google 서버가 일시적으로 혼잡합니다({cand_model}). "
                                f"{wait}초 후 자동 재시도 ({attempt}/{max_attempts})..."
                            )
                        sleep_fn(wait)
                        continue
                    if cand_idx + 1 < len(candidates) and status_cb:
                        status_cb(f"{cand_model} 응답 지연/혼잡 → 예비 모델({candidates[cand_idx + 1]})로 자동 전환 중...")
                    break
                raise

    raise _format_exhausted_gemini_error(last_err, tried_models)


def _save_stt_cache(cache_path: Path, data: dict) -> None:
    tmp = cache_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(cache_path)


def transcribe_gemini_solo(
    audio_mp3: Path,
    prompt_hint: str = "",
    progress_cb: ProgressCB = None,
    cache_path: Optional[Path] = None,
) -> Tuple[List[dict], List[dict]]:
    """
    1-Key Beginner Mode: Transcribes Korean sermon audio using only Gemini API
    in 5-minute chunks with auto-retry, multi-model fallback, sticky healthy model,
    and per-chunk checkpoint caching.
    """
    from google.genai import types

    cfg = load_config()
    active_model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
    client = get_gemini_client()

    cache_chunks: Dict[str, List[dict]] = {}
    if cache_path and cache_path.exists():
        try:
            loaded = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("chunks"), dict):
                cache_chunks = loaded["chunks"]
        except Exception:
            cache_chunks = {}

    all_segs: List[dict] = []
    with tempfile.TemporaryDirectory(prefix="ss_gem_stt_") as td:
        chunks = _split_audio_chunks(audio_mp3, 300, Path(td))
        if not chunks:
            raise RuntimeError("오디오 청크를 생성하지 못했습니다.")

        for i, (ch_path, offset) in enumerate(chunks):
            ch_key = str(i)
            pct = (i / max(1, len(chunks))) * 95.0
            if ch_key in cache_chunks:
                if progress_cb:
                    progress_cb(pct, f"이전 완료 구간 불러오기 ({i+1}/{len(chunks)} 구간)")
                all_segs.extend(cache_chunks[ch_key])
                continue

            ch_dur = _probe_audio_duration(ch_path)
            if progress_cb:
                progress_cb(pct, f"Gemini 음성 인식 중 ({i+1}/{len(chunks)} 구간 · 약 {int(offset//60)}분 · {active_model})")

            audio_bytes = ch_path.read_bytes()
            prompt = (
                f"당신은 한국 교회 설교 속기사입니다. 이 오디오 조각(길이 약 {ch_dur:.1f}초)에서 "
                f"들리는 설교자 음성을 **요약·의역·생략 없이 실제 발화 그대로** 한국어 문장으로 받아쓰세요.\n"
                f"- 각 발화(utterance)는 자연스러운 짧은 문장/구절 단위(2~5초, 15~38자)로 나누세요.\n"
                f"- start_sec, end_sec는 이 오디오 조각의 0.0초부터 {ch_dur:.1f}초 사이의 정확한 초 단위입니다.\n"
                f"- 성경 인명·지명·신학 용어 철자를 정확히 적으세요.\n"
                f"- 참고 힌트: {prompt_hint}\n"
                f"- 무음/박수/음악만 있으면 빈 목록을 반환하세요."
            )

            def _status(msg: str, cur_pct: float = pct) -> None:
                if progress_cb:
                    progress_cb(cur_pct, msg)

            resp, used_model = _call_gemini_safe(
                client,
                model=active_model,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/mp3"),
                    prompt,
                ],
                schema=GeminiTranscriptChunk,
                thinking_level="MINIMAL",
                status_cb=_status,
            )
            active_model = used_model  # Sticky healthy model for remaining chunks

            parsed = json.loads(resp.text)
            chunk_pieces: List[dict] = []
            for u in parsed.get("utterances", []):
                txt = str(u.get("text", "")).strip()
                if not txt:
                    continue
                st = max(0.0, min(ch_dur, float(u.get("start_sec", 0.0))))
                en = max(st + 0.2, min(ch_dur + 0.5, float(u.get("end_sec", st + 2.0))))
                for piece in _split_text_proportional(offset + st, offset + en, txt, max_chunk_chars=36):
                    chunk_pieces.append(piece)

            all_segs.extend(chunk_pieces)
            if cache_path:
                cache_chunks[ch_key] = chunk_pieces
                try:
                    _save_stt_cache(cache_path, {"chunks": cache_chunks})
                except Exception:
                    pass

            if i < len(chunks) - 1:
                time.sleep(0.8)

    if progress_cb:
        progress_cb(100.0, f"Gemini 음성 인식 완료 ({len(all_segs)}개 구간 · {active_model})")

    raw_segments = [
        {"id": i, "start": s["start"], "end": s["end"], "text": s["text"], "raw_text": s["text"]}
        for i, s in enumerate(all_segs)
    ]
    return raw_segments, []


# ---------- STT Engine 3: Local faster-whisper (Offline Free Mode) ----------
def transcribe_local_whisper(
    audio_mp3: Path,
    model_size: str = "small",
    prompt_hint: str = "",
    progress_cb: ProgressCB = None,
) -> Tuple[List[dict], List[dict]]:
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        raise RuntimeError(
            "로컬 Whisper(faster-whisper) 패키지가 설치되어 있지 않습니다. "
            "[⚙ API 키·엔진 설정]에서 Groq 또는 Gemini 모드를 선택하거나 faster-whisper를 설치해 주세요."
        )

    if progress_cb:
        progress_cb(10.0, f"로컬 Whisper 모델({model_size}) 준비 중...")
    model = WhisperModel(model_size, device="auto", compute_type="int8")
    segments_gen, _info = model.transcribe(
        str(audio_mp3),
        language="ko",
        initial_prompt=prompt_hint or None,
        word_timestamps=True,
        vad_filter=True,
    )
    all_segs: List[dict] = []
    all_words: List[dict] = []
    for seg in segments_gen:
        t = (seg.text or "").strip()
        if not t:
            continue
        all_segs.append({"start": round(float(seg.start), 2), "end": round(float(seg.end), 2), "text": t})
        for w in (getattr(seg, "words", None) or []):
            wt = (w.word or "").strip()
            if wt:
                all_words.append({"word": wt, "start": round(float(w.start), 2), "end": round(float(w.end), 2)})
        if progress_cb:
            progress_cb(min(95.0, 20.0 + len(all_segs) * 0.25), f"로컬 음성 인식 중 ({len(all_segs)}구간)")

    if progress_cb:
        progress_cb(100.0, f"로컬 음성 인식 완료 ({len(all_segs)}개 구간)")

    raw_segments = [
        {"id": i, "start": s["start"], "end": s["end"], "text": s["text"], "raw_text": s["text"]}
        for i, s in enumerate(all_segs)
    ]
    return raw_segments, all_words


# ---------- Token-Saving Gemini Highlight Selection + Sparse Typo Proofreading ----------
class HighlightClipSchema(BaseModel):
    badge: str = Field(description="상단 소제목 또는 성경 본문 (10~20자, 핵심 질문/상황/본문)")
    title: str = Field(description="메인 큰 제목 (8~18자, 핵심 단어 하나에만 {c}단어{/c} 강조. 2줄 구성 시 실제 개행만 사용하고 \\n이나 /n 글자를 직접 적지 말 것)")
    reason: str = Field(description="이 구간이 숏츠로 좋은 이유 한 줄")
    start_seg_id: int = Field(description="시작 세그먼트 id (정확히 녹취록 [id] 참조)")
    end_seg_id: int = Field(description="종료 세그먼트 id (시작 id 이상)")
    recommended_preset: str = Field(default="", description="이 구간 분위기에 가장 잘 어울리는 프리셋 ID")
    preset_reason: str = Field(default="", description="이 프리셋을 추천한 이유 한 줄")


class SubtitleCorrection(BaseModel):
    seg_id: int = Field(description="오타/띄어쓰기/성경용어 수정이 필요한 세그먼트 id")
    corrected_text: str = Field(description="실제 발화를 요약·의역하지 않고 오타·성경용어·띄어쓰기만 고친 문장")


class SermonAnalysisResult(BaseModel):
    sermon_date: str = Field(default="", description="설교 날짜 (예: 2026.12.06). 없으면 빈 문자열")
    scripture: str = Field(default="", description="성경 본문 (예: 누가복음 1:5-25). 없으면 빈 문자열")
    sermon_title: str = Field(default="", description="원래 설교 제목. 없으면 빈 문자열")
    clips: List[HighlightClipSchema] = Field(description="은혜롭고 메시지가 완결되는 숏츠 추천 구간 5개")
    corrections: List[SubtitleCorrection] = Field(
        default_factory=list,
        description="추천 5구간 내부에서 실제 오인식·성경 용어 오타·심한 띄어쓰기 오류가 있는 세그먼트만 선별 교정",
    )


def _clamp_segment_range(segments: List[dict], start_idx: int, end_idx: int, min_sec: int, max_sec: int) -> Tuple[int, int]:
    """Ensure clip indices stay within bounds and nudge gently toward [min_sec, max_sec]."""
    n = len(segments)
    if n == 0:
        return 0, 0
    s = max(0, min(n - 1, int(start_idx)))
    e = max(s, min(n - 1, int(end_idx)))

    # Expand if shorter than min_sec
    while (segments[e]["end"] - segments[s]["start"]) < min_sec and (e < n - 1 or s > 0):
        cur_dur = segments[e]["end"] - segments[s]["start"]
        next_dur = (segments[e + 1]["end"] - segments[s]["start"]) if e < n - 1 else 99999
        if e < n - 1 and next_dur <= max_sec + 8:
            e += 1
        elif s > 0 and (segments[e]["end"] - segments[s - 1]["start"]) <= max_sec + 8:
            s -= 1
        else:
            if e < n - 1 and cur_dur < min_sec * 0.7:
                e += 1
            break

    # Trim if noticeably longer than max_sec
    while (segments[e]["end"] - segments[s]["start"]) > max_sec + 12 and e > s:
        e -= 1

    return s, e


def recommend_clips_with_gemini(
    video_title: str,
    raw_segments: List[dict],
    words: Optional[List[dict]] = None,
    min_sec: int = 40,
    max_sec: int = 90,
    progress_cb: ProgressCB = None,
    studio_mode: str = "sermon",
) -> Dict:
    """
    Token-efficient Gemini highlight analysis:
    - Requests segment ID ranges + SPARSE corrections instead of duplicating every subtitle line.
    - Applies corrections directly back into segments so UI '다시 불러오기' keeps them!
    - Builds non-truncated timed subtitles using word-level timestamps where possible.
    - Supports studio_mode: "sermon" | "worship" | "event".
    """
    cfg = load_config()
    model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
    thinking_level = cfg.get("gemini_thinking_level") or "LOW"
    client = get_gemini_client()

    id_to_idx = {s["id"]: idx for idx, s in enumerate(raw_segments)}
    transcript_lines = "\n".join(
        f"[{s['id']}] ({s['start']}s~{s['end']}s) {s['text']}" for s in raw_segments
    )

    mode = (studio_mode or "sermon").strip().lower()
    preset_guide = format_preset_catalog_for_prompt(mode)
    if mode == "worship":
        prompt = f"""당신은 한국 교회 찬양·워십 숏폼 전문 PD이자 찬양 가사 교정 전문가입니다.
아래 찬양 영상 제목과 번호가 매겨진 가사/녹취록을 분석해, 가장 은혜롭고 감동이 깊은 후렴·클라이맥스·브릿지 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}

[사용 가능한 프리셋 ID 목록]
{preset_guide}

[필수 조건]
1. 각 구간은 start_seg_id ~ end_seg_id 범위의 길이가 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되도록 잡으세요.
   (중요: 녹취록의 시작/종료 초 차이를 계산해 {min_sec}초 미만인 짧은 구간을 뽑지 마세요!)
2. **전체 타임라인(초반·중반·후반·피날레)**에 고르게 분포하도록 서로 겹치지 않는 핵심 찬양 구간 5개를 고르세요.
3. 각 구간 메타:
   - badge: 곡 제목 또는 예배/찬양 테마 (10~20자)
   - title: 메인 큰 제목 (감동적인 핵심 가사 훅 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그를 적용하세요. 2줄로 나눌 때는 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 찬양 구간이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 위 프리셋 ID 목록 중 이 구간 분위기에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/녹취록에서 sermon_date(예배 날짜 예: 2026.12.20), scripture(곡 제목 또는 예배명), sermon_title(찬양팀/행사 제목)을 추출하세요.
5. ★토큰 절약 + 정확한 가사 교정★
   전체 자막을 복사해 출력하지 마세요! 대신 **추천된 5구간 안에 포함된 세그먼트 중** 실제 음성 인식 오타(찬양 가사·신학 용어·띄어쓰기 오류)가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요.
   **절대 요약·의역·가사 삭제하지 마세요.** 실제 불린 가사 그대로 유지하세요.

[찬양 녹취록]
{transcript_lines}
"""
    elif mode == "event":
        prompt = f"""당신은 한국 교회 행사·공연 숏폼 전문 PD이자 자막 교정 전문가입니다.
아래 교회 행사/공연 영상 제목과 번호가 매겨진 녹취록을 분석해, 가장 생동감 있고 감동적이거나 웃음/여운이 남는 하이라이트 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}

[사용 가능한 프리셋 ID 목록]
{preset_guide}

[필수 조건]
1. 각 구간은 start_seg_id ~ end_seg_id 범위의 길이가 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되도록 잡으세요.
   (중요: 녹취록의 시작/종료 초 차이를 계산해 {min_sec}초 미만인 짧은 구간을 뽑지 마세요!)
2. 성탄 발표회, 성가대/특송, 아동·청년 공연, 수련회, 간증 등 맥락에서 **초반·중반·후반·피날레**에 고르게 퍼진 서로 겹치지 않는 최고의 하이라이트 5개를 고르세요. (가장 앞 인트로만 뽑지 마세요!)
3. 각 구간 메타:
   - badge: 순서명 또는 행사 부제 (10~20자)
   - title: 메인 큰 제목 (활기차고 매력적인 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그를 적용하세요. 2줄로 나눌 때는 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 장면이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 위 프리셋 ID 목록 중 이 무대 분위기에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/녹취록에서 sermon_date(행사 날짜 예: 2026.12.25), scripture(프로그램/순서명), sermon_title(행사명)을 추출하세요.
5. ★토큰 절약 + 정확한 원문 교정★
   전체 자막을 복사해 출력하지 마세요! 대신 **추천된 5구간 안에 포함된 세그먼트 중** 실제 음성 인식 오타·고유명사·띄어쓰기 오류가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요.
   **절대 요약·의역·문장 삭제하지 마세요.** 실제 발화 그대로 유지하세요.

[행사/공연 녹취록]
{transcript_lines}
"""
    else:
        prompt = f"""당신은 한국 교회 설교 숏폼 전문 PD이자 성경 용어 교정 전문가입니다.
아래 설교 영상 제목과 번호가 매겨진 녹취록을 분석해, 은혜롭고 메시지가 기승전결 있게 완결되는 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}

[사용 가능한 프리셋 ID 목록]
{preset_guide}

[필수 조건]
1. 각 구간은 start_seg_id ~ end_seg_id 범위의 길이가 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되도록 잡으세요.
   (중요: 녹취록의 시작/종료 초 차이를 계산해 {min_sec}초 미만인 짧은 구간을 뽑지 마세요!)
2. **전체 설교 흐름(서론·본론·결론)**에서 서로 겹치지 않는 다양한 핵심 포인트를 5개 고르세요.
3. 각 구간 메타:
   - badge: 상단 소제목 또는 본문 표기 (10~20자)
   - title: 메인 큰 제목 (임팩트 있게 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그를 적용하세요. 2줄로 나눌 때는 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 구간이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 위 프리셋 ID 목록 중 이 구간 톤과 메시지에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/설교 서두에서 sermon_date(예: 2026.12.06), scripture(예: 누가복음 1:5-25), sermon_title을 추출하세요.
5. ★토큰 절약 + 정확한 원문 교정★
   전체 자막을 복사해 출력하지 마세요! 대신 **추천된 5구간 안에 포함된 세그먼트 중** 실제 음성 인식 오타(예: 사가라→사가랴, 바로 없기는→바라옵기는, 성경 인명/지명/신학 용어 오인식, 어색한 띄어쓰기)가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요.
   **절대 요약·의역·문장 삭제하지 마세요.** 목사님이 실제로 하신 말씀 그대로 유지하세요.

[설교 녹취록]
{transcript_lines}
"""

    def _status(msg: str) -> None:
        if progress_cb:
            progress_cb(85.0, msg)

    resp, used_model = _call_gemini_safe(
        client,
        model=model,
        contents=prompt,
        schema=SermonAnalysisResult,
        thinking_level=thinking_level,
        status_cb=_status,
    )
    parsed = json.loads(resp.text)

    # Apply sparse corrections directly into segments (preserving raw_text for reference)
    corrected_segments = [dict(s) for s in raw_segments]
    applied_corrections = 0
    for corr in (parsed.get("corrections") or []):
        sid = corr.get("seg_id")
        new_txt = normalize_multiline_text(corr.get("corrected_text"), single_line=True)
        if sid in id_to_idx and new_txt:
            idx = id_to_idx[sid]
            old_txt = corrected_segments[idx]["text"]
            # Safety guard: reject extreme LLM truncation/summarization (>40% length drop)
            if len(old_txt) >= 12 and len(new_txt) < len(old_txt) * 0.6:
                continue
            if new_txt != old_txt:
                corrected_segments[idx]["text"] = new_txt
                corrected_segments[idx]["corrected"] = True
                applied_corrections += 1

    # Build deterministic clips with exact timestamps and smart short caption splits
    clips_out = []
    for raw_clip in (parsed.get("clips") or [])[:5]:
        s_id = raw_clip.get("start_seg_id", 0)
        e_id = raw_clip.get("end_seg_id", s_id)
        s_idx = id_to_idx.get(s_id, 0)
        e_idx = id_to_idx.get(e_id, s_idx)
        s_idx, e_idx = _clamp_segment_range(corrected_segments, s_idx, e_idx, min_sec, max_sec)

        c_start = corrected_segments[s_idx]["start"]
        c_end = corrected_segments[e_idx]["end"]
        slice_segs = corrected_segments[s_idx : e_idx + 1]

        # Build crisp non-truncated subtitles: prefer word-level grouping ONLY if no segment in slice was manually corrected;
        # otherwise split each corrected segment cleanly so Gemini typo fixes are always preserved!
        has_corr = any(s.get("corrected") for s in slice_segs)
        if words and not has_corr:
            slice_words = [w for w in words if w["end"] > c_start and w["start"] < c_end]
            subs = build_timed_captions(segments=slice_segs, words=slice_words, max_chars=18, max_lines=2, max_dur=4.2)
        else:
            subs = build_timed_captions(segments=slice_segs, words=None, max_chars=18, max_lines=2, max_dur=4.5)

        rec_pid, rec_label = resolve_valid_preset(mode, str(raw_clip.get("recommended_preset") or ""))
        clips_out.append({
            "badge": normalize_multiline_text(raw_clip.get("badge"), single_line=True),
            "title": normalize_multiline_text(raw_clip.get("title"), single_line=False),
            "reason": normalize_multiline_text(raw_clip.get("reason"), single_line=True),
            "start": c_start,
            "end": c_end,
            "start_seg_id": corrected_segments[s_idx]["id"],
            "end_seg_id": corrected_segments[e_idx]["id"],
            "subtitles": subs,
            "recommended_preset": rec_pid,
            "preset_label": rec_label,
            "preset_reason": normalize_multiline_text(raw_clip.get("preset_reason"), single_line=True),
        })

    return {
        "sermon_date": normalize_multiline_text(parsed.get("sermon_date"), single_line=True),
        "scripture": normalize_multiline_text(parsed.get("scripture"), single_line=True),
        "sermon_title": normalize_multiline_text(parsed.get("sermon_title"), single_line=True) or normalize_multiline_text(video_title, single_line=True),
        "segments": corrected_segments,
        "clips": clips_out,
        "applied_corrections": applied_corrections,
        "model_used": used_model,
    }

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
        if d <= 0.0:
            try:
                d = max(1.0, min(float(chunk_sec) * 1.2, f.stat().st_size / 3000.0))
            except Exception:
                d = float(chunk_sec)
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
    total_dur = _probe_audio_duration(audio_mp3)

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

    if size_mb > 18.0 or total_dur > 1500.0:
        # Chunk long sermons into 20-minute (1200s) slices to stay well under Groq limits and avoid single-shot truncation
        with tempfile.TemporaryDirectory(prefix="ss_groq_") as td:
            chunks = _split_audio_chunks(audio_mp3, 1200, Path(td))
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
            if ch_dur <= 1.0:
                try:
                    ch_dur = max(30.0, ch_path.stat().st_size / 3000.0)
                except Exception:
                    ch_dur = 300.0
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
    zone: int = Field(default=0, description="이 클립이 속한 타임라인 구간 번호 (1~5)")
    badge: str = Field(description="상단 소제목 또는 성경 본문 (10~20자, 핵심 질문/상황/본문)")
    title: str = Field(description="메인 큰 제목 (8~18자, 핵심 단어 하나에만 {c}단어{/c} 강조. 2줄 구성 시 실제 개행만 사용하고 \\n이나 /n 글자를 직접 적지 말 것)")
    reason: str = Field(description="이 구간이 숏츠로 좋은 이유 한 줄")
    start_seg_id: int = Field(description="시작 세그먼트 #번호 정수 (녹취록의 #숫자만 입력, 초 단위 시간 절대 금지)")
    end_seg_id: int = Field(description="종료 세그먼트 #번호 정수 (시작 번호 이상, 초 단위 시간 절대 금지)")
    recommended_preset: str = Field(default="", description="이 구간 분위기에 가장 잘 어울리는 프리셋 ID")
    preset_reason: str = Field(default="", description="이 프리셋을 추천한 이유 한 줄")


class SubtitleCorrection(BaseModel):
    seg_id: int = Field(description="오타/띄어쓰기/성경용어 수정이 필요한 세그먼트 #번호 정수")
    corrected_text: str = Field(description="실제 발화를 요약·의역하지 않고 오타·성경용어·띄어쓰기만 고친 문장")


class SermonAnalysisResult(BaseModel):
    sermon_date: str = Field(default="", description="설교 날짜 (예: 2026.12.06). 없으면 빈 문자열")
    scripture: str = Field(default="", description="성경 본문 (예: 누가복음 1:5-25). 없으면 빈 문자열")
    sermon_title: str = Field(default="", description="원래 설교 제목. 없으면 빈 문자열")
    clips: List[HighlightClipSchema] = Field(description="은혜롭고 메시지가 완결되며 전체 타임라인에 고르게 분포된 숏츠 추천 구간 5개")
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


def _fmt_mmss(sec: float) -> str:
    total = max(0, int(round(float(sec))))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def _nearest_seg_idx_by_time(segments: List[dict], target_sec: float) -> int:
    if not segments:
        return 0
    best_idx = 0
    best_dist = float("inf")
    for idx, seg in enumerate(segments):
        st = float(seg.get("start", 0.0))
        en = float(seg.get("end", st))
        if st <= target_sec <= en:
            return idx
        mid = (st + en) * 0.5
        dist = abs(mid - target_sec)
        if dist < best_dist:
            best_dist = dist
            best_idx = idx
    return best_idx


def _resolve_seg_idx(
    raw_val: Any,
    segments: List[dict],
    id_to_idx: Dict[int, int],
    allow_time_fallback: bool = True,
) -> Optional[int]:
    """Parse segment id robustly (int/str/'#285'/'[285]') and convert mistaken seconds to nearest segment instead of 0."""
    if not segments or raw_val is None or isinstance(raw_val, bool):
        return None
    num: Optional[float] = None
    if isinstance(raw_val, (int, float)):
        num = float(raw_val)
    else:
        cleaned = str(raw_val).strip().lstrip("#").strip("[](){}").strip()
        if not cleaned:
            return None
        try:
            num = float(cleaned)
        except ValueError:
            m = re.search(r"-?\d+(?:\.\d+)?", cleaned)
            if not m:
                return None
            num = float(m.group(0))

    int_val = int(round(num))
    if int_val in id_to_idx:
        return id_to_idx[int_val]

    if allow_time_fallback and id_to_idx:
        max_id = max(id_to_idx.keys())
        last_end = float(segments[-1].get("end", 0.0))
        if num > max_id and 0.0 <= num <= last_end + 15.0:
            return _nearest_seg_idx_by_time(segments, num)

    return max(0, min(len(segments) - 1, int_val))


def _build_transcript_zones(segments: List[dict], num_zones: int = 5) -> List[dict]:
    """Partition a long transcript into 5 balanced, non-empty, contiguous chronological zones."""
    n = len(segments)
    if n < 15 or num_zones < 2:
        return []
    t0 = float(segments[0].get("start", 0.0))
    t1 = float(segments[-1].get("end", t0))
    span = t1 - t0
    if span < 240.0:
        return []

    labels_5 = ["초반·서론", "전개 1 (초중반)", "핵심 전개 (중반)", "클라이맥스 (중후반)", "결론·적용 (후반)"]
    labels = labels_5 if num_zones == 5 else [f"구간 {k + 1}" for k in range(num_zones)]

    # Attempt time-based partitioning first
    buckets: List[List[int]] = [[] for _ in range(num_zones)]
    for idx, seg in enumerate(segments):
        mid = (float(seg.get("start", 0.0)) + float(seg.get("end", 0.0))) * 0.5
        rel = max(0.0, min(0.999999, (mid - t0) / max(1e-6, span)))
        z_idx = int(rel * num_zones)
        buckets[z_idx].append(idx)

    # Fall back to balanced index partitioning if any time bucket is empty
    if any(len(b) == 0 for b in buckets):
        buckets = []
        for k in range(num_zones):
            s_i = int((n * k) / num_zones)
            e_i = int((n * (k + 1)) / num_zones) - 1
            if k == num_zones - 1:
                e_i = n - 1
            e_i = max(s_i, e_i)
            buckets.append(list(range(s_i, e_i + 1)))

    zones: List[dict] = []
    for k, idxs in enumerate(buckets):
        s_idx, e_idx = idxs[0], idxs[-1]
        zones.append({
            "zone_num": k + 1,
            "label": labels[k],
            "start_idx": s_idx,
            "end_idx": e_idx,
            "start_seg_id": segments[s_idx]["id"],
            "end_seg_id": segments[e_idx]["id"],
            "start_sec": float(segments[s_idx]["start"]),
            "end_sec": float(segments[e_idx]["end"]),
        })
    return zones


def _format_zoned_transcript(segments: List[dict], zones: List[dict]) -> Tuple[str, str]:
    """Format transcript cleanly as '#id [mm:ss] text' with zone divider banners."""
    banner_by_start: Dict[int, str] = {}
    overview_lines: List[str] = []
    for z in zones:
        s_mm = _fmt_mmss(z["start_sec"])
        e_mm = _fmt_mmss(z["end_sec"])
        overview_lines.append(
            f"- 구간 {z['zone_num']}/{len(zones)} ({z['label']}): "
            f"#{z['start_seg_id']} ~ #{z['end_seg_id']} ({s_mm} ~ {e_mm})"
        )
        banner_by_start[z["start_idx"]] = (
            f"\n=== [구간 {z['zone_num']}/{len(zones)}: {z['label']} · "
            f"#{z['start_seg_id']}~#{z['end_seg_id']} · {s_mm}~{e_mm}] ==="
        )

    lines: List[str] = []
    for idx, s in enumerate(segments):
        if idx in banner_by_start:
            lines.append(banner_by_start[idx])
        lines.append(f"#{s['id']} [{_fmt_mmss(s['start'])}] {s['text']}")

    return "\n".join(overview_lines), "\n".join(lines).lstrip("\n")


def _clips_overlap(a_start: float, a_end: float, b_start: float, b_end: float) -> bool:
    ov = min(float(a_end), float(b_end)) - max(float(a_start), float(b_start))
    min_dur = max(1.0, min(float(a_end) - float(a_start), float(b_end) - float(b_start)))
    return ov > max(12.0, 0.35 * min_dur)


def _zone_of_time(sec: float, zones: List[dict]) -> int:
    for z in zones:
        if z["start_sec"] <= sec <= z["end_sec"]:
            return int(z["zone_num"])
    if zones:
        if sec < zones[0]["start_sec"]:
            return int(zones[0]["zone_num"])
        return int(zones[-1]["zone_num"])
    return 0


def _needs_spread_retry(clips: List[dict], segments: List[dict], zones: List[dict]) -> bool:
    """Detect front-clustering or missing coverage across a 5-zone transcript."""
    if len(zones) < 5 or not segments:
        return False
    if len(clips) < 4:
        return True
    t0 = float(segments[0].get("start", 0.0))
    span = max(1.0, float(segments[-1].get("end", t0)) - t0)
    mid_rels = [(((float(c["start"]) + float(c["end"])) * 0.5) - t0) / span for c in clips]
    max_end_rel = max((float(c["end"]) - t0) / span for c in clips)
    if max_end_rel < 0.52:
        return True
    if sum(1 for r in mid_rels if r < 0.28) >= 3:
        return True
    if sum(1 for r in mid_rels if r >= 0.45) < 2:
        return True
    return False


def _apply_sparse_corrections(
    corrections: List[dict],
    corrected_segments: List[dict],
    id_to_idx: Dict[int, int],
) -> int:
    applied = 0
    for corr in (corrections or []):
        idx = _resolve_seg_idx(corr.get("seg_id"), corrected_segments, id_to_idx, allow_time_fallback=False)
        new_txt = normalize_multiline_text(corr.get("corrected_text"), single_line=True)
        if idx is None or not new_txt:
            continue
        old_txt = corrected_segments[idx]["text"]
        # Safety guard: reject extreme LLM truncation/summarization (>40% length drop)
        if len(old_txt) >= 12 and len(new_txt) < len(old_txt) * 0.6:
            continue
        if new_txt != old_txt:
            corrected_segments[idx]["text"] = new_txt
            corrected_segments[idx]["corrected"] = True
            applied += 1
    return applied


def _build_clip_from_range(
    segments: List[dict],
    s_idx: int,
    e_idx: int,
    words: Optional[List[dict]],
    min_sec: int,
    max_sec: int,
    mode: str,
    badge: str,
    title: str,
    reason: str,
    rec_preset: str,
    preset_reason: str,
    zone_num: int = 0,
) -> dict:
    s_idx, e_idx = _clamp_segment_range(segments, s_idx, e_idx, min_sec, max_sec)
    c_start = segments[s_idx]["start"]
    c_end = segments[e_idx]["end"]
    slice_segs = segments[s_idx : e_idx + 1]

    # Prefer word-level grouping ONLY if no segment in slice was corrected;
    # otherwise split corrected segments cleanly so Gemini typo fixes are always preserved.
    has_corr = any(s.get("corrected") for s in slice_segs)
    if words and not has_corr:
        slice_words = [w for w in words if w["end"] > c_start and w["start"] < c_end]
        subs = build_timed_captions(segments=slice_segs, words=slice_words, max_chars=18, max_lines=2, max_dur=4.2)
    else:
        subs = build_timed_captions(segments=slice_segs, words=None, max_chars=18, max_lines=2, max_dur=4.5)

    rec_pid, rec_label = resolve_valid_preset(mode, str(rec_preset or ""))
    clip = {
        "badge": normalize_multiline_text(badge, single_line=True),
        "title": normalize_multiline_text(title, single_line=False),
        "reason": normalize_multiline_text(reason, single_line=True),
        "start": c_start,
        "end": c_end,
        "start_seg_id": segments[s_idx]["id"],
        "end_seg_id": segments[e_idx]["id"],
        "subtitles": subs,
        "recommended_preset": rec_pid,
        "preset_label": rec_label,
        "preset_reason": normalize_multiline_text(preset_reason, single_line=True),
    }
    if zone_num:
        clip["zone"] = int(zone_num)
    return clip


def _materialize_raw_clips(
    raw_clips: List[dict],
    corrected_segments: List[dict],
    id_to_idx: Dict[int, int],
    words: Optional[List[dict]],
    min_sec: int,
    max_sec: int,
    mode: str,
    zones: List[dict],
) -> List[dict]:
    out: List[dict] = []
    for raw_clip in (raw_clips or [])[:8]:
        s_idx = _resolve_seg_idx(raw_clip.get("start_seg_id"), corrected_segments, id_to_idx, allow_time_fallback=True)
        if s_idx is None:
            continue
        e_idx = _resolve_seg_idx(raw_clip.get("end_seg_id"), corrected_segments, id_to_idx, allow_time_fallback=True)
        if e_idx is None:
            e_idx = s_idx
        if e_idx < s_idx:
            s_idx, e_idx = e_idx, s_idx

        cand_s, cand_e = _clamp_segment_range(corrected_segments, s_idx, e_idx, min_sec, max_sec)
        c_start = corrected_segments[cand_s]["start"]
        c_end = corrected_segments[cand_e]["end"]
        if any(_clips_overlap(c_start, c_end, x["start"], x["end"]) for x in out):
            continue

        z_num = _zone_of_time((c_start + c_end) * 0.5, zones)
        clip = _build_clip_from_range(
            segments=corrected_segments,
            s_idx=cand_s,
            e_idx=cand_e,
            words=words,
            min_sec=min_sec,
            max_sec=max_sec,
            mode=mode,
            badge=raw_clip.get("badge"),
            title=raw_clip.get("title"),
            reason=raw_clip.get("reason"),
            rec_preset=raw_clip.get("recommended_preset"),
            preset_reason=raw_clip.get("preset_reason"),
            zone_num=z_num,
        )
        out.append(clip)
        if len(out) >= 5:
            break
    return out


def _select_balanced_clips(
    primary_clips: List[dict],
    secondary_clips: List[dict],
    zones: List[dict],
    target_count: int = 5,
) -> List[dict]:
    """Pick at most 1 non-overlapping clip per zone preferring primary_clips; fill missing zones via rescue."""
    selected: List[dict] = []

    if len(zones) >= 5:
        for z_num in range(1, len(zones) + 1):
            for pool in (primary_clips, secondary_clips):
                match = next(
                    (
                        c for c in pool
                        if _zone_of_time((c["start"] + c["end"]) * 0.5, zones) == z_num
                        and not any(_clips_overlap(c["start"], c["end"], s["start"], s["end"]) for s in selected)
                    ),
                    None,
                )
                if match is not None:
                    selected.append(match)
                    break
        return selected[:target_count]

    for c in (list(primary_clips) + list(secondary_clips)):
        if len(selected) >= target_count:
            break
        if any(_clips_overlap(c["start"], c["end"], s["start"], s["end"]) for s in selected):
            continue
        selected.append(c)

    return selected[:target_count]


def _extract_auto_title(slice_segs: List[dict], fallback_label: str) -> str:
    """Create a concise readable title with one {c}...{/c} highlight from the most substantive sentence."""
    best = ""
    for seg in slice_segs:
        txt = normalize_multiline_text(seg.get("text", ""), single_line=True)
        for sent in re.split(r"[.?!]\s*", txt):
            s = sent.strip(" ,;:\"'")
            if 10 <= len(s) <= 28 and len(s) > len(best):
                best = s
    if not best and slice_segs:
        best = normalize_multiline_text(slice_segs[0].get("text", ""), single_line=True)[:22].strip()
    if not best:
        return f"{{c}}{fallback_label}{{/c}}"

    words = best.split()
    if len(words) > 4:
        words = words[:4]
    if len(words) >= 2:
        key_idx = max(range(len(words)), key=lambda i: len(words[i]))
        words[key_idx] = f"{{c}}{words[key_idx]}{{/c}}"
        return " ".join(words)[:32]
    return f"{{c}}{best[:18]}{{/c}}"


def _rescue_uncovered_zones(
    clips: List[dict],
    corrected_segments: List[dict],
    words: Optional[List[dict]],
    min_sec: int,
    max_sec: int,
    mode: str,
    zones: List[dict],
    target_count: int = 5,
) -> List[dict]:
    """Deterministically fill uncovered zones with the densest non-overlapping substantive window."""
    if len(zones) < 5 or not corrected_segments:
        return clips

    result = list(clips)

    # Always prune duplicate-zone clips if front-clustering / poor spread persists, so uncovered zones get filled
    if _needs_spread_retry(result, corrected_segments, zones):
        pruned: List[dict] = []
        seen_zones = set()
        for c in sorted(result, key=lambda x: (-_zone_of_time((x["start"] + x["end"]) * 0.5, zones), x["start"])):
            zn = _zone_of_time((c["start"] + c["end"]) * 0.5, zones)
            if zn in seen_zones:
                continue
            seen_zones.add(zn)
            pruned.append(c)
        result = pruned

    covered = {_zone_of_time((c["start"] + c["end"]) * 0.5, zones) for c in result}
    target_dur = (float(min_sec) + float(max_sec)) * 0.5
    zone_map = {z["zone_num"]: z for z in zones}
    fill_order = [3, 4, 5, 2, 1]

    for zn in fill_order:
        if len(result) >= target_count:
            break
        if zn in covered or zn not in zone_map:
            continue
        z = zone_map[zn]
        z_start_i = z["start_idx"]
        z_end_i = z["end_idx"]
        if z_end_i < z_start_i:
            continue

        best_score = -1.0
        best_range: Optional[Tuple[int, int]] = None
        step = max(1, (z_end_i - z_start_i + 1) // 16)
        for s_cand in range(z_start_i, z_end_i + 1, step):
            # Build candidate end near target_dur inside the zone (clamp will adjust if needed)
            e_cand = s_cand
            while e_cand < z_end_i and (corrected_segments[e_cand]["end"] - corrected_segments[s_cand]["start"]) < min_sec:
                e_cand += 1
            cs, ce = _clamp_segment_range(corrected_segments, s_cand, e_cand, min_sec, max_sec)
            c_start = corrected_segments[cs]["start"]
            c_end = corrected_segments[ce]["end"]
            if any(_clips_overlap(c_start, c_end, x["start"], x["end"]) for x in result):
                continue
            slice_segs = corrected_segments[cs : ce + 1]
            char_count = sum(len(re.sub(r"\s+", "", str(s.get("text", "")))) for s in slice_segs)
            dur = max(1.0, c_end - c_start)
            dur_penalty = abs(dur - target_dur) * 0.6
            score = float(char_count) - dur_penalty
            if score > best_score:
                best_score = score
                best_range = (cs, ce)

        if best_range is not None:
            cs, ce = best_range
            slice_segs = corrected_segments[cs : ce + 1]
            clip = _build_clip_from_range(
                segments=corrected_segments,
                s_idx=cs,
                e_idx=ce,
                words=words,
                min_sec=min_sec,
                max_sec=max_sec,
                mode=mode,
                badge=f"{z['label']} 핵심 구간",
                title=_extract_auto_title(slice_segs, z["label"]),
                reason=f"전체 흐름({z['label']}) 균형을 위해 핵심 발화 구간을 자동 선별했습니다.",
                rec_preset="",
                preset_reason="구간 분위기 기본 프리셋 자동 적용",
                zone_num=zn,
            )
            result.append(clip)
            covered.add(zn)

    return result[:target_count]


def _build_zone_retry_prompt(
    video_title: str,
    mode: str,
    min_sec: int,
    max_sec: int,
    zones: List[dict],
    zone_overview: str,
    transcript_lines: str,
    preset_guide: str,
) -> str:
    mode_role = {
        "worship": "찬양·워십",
        "event": "행사·공연",
    }.get(mode, "설교")
    mandates = "\n".join(
        f"- 클립 {z['zone_num']} (zone={z['zone_num']}, {z['label']}): "
        f"반드시 **#{z['start_seg_id']} ~ #{z['end_seg_id']}** ({_fmt_mmss(z['start_sec'])} ~ {_fmt_mmss(z['end_sec'])}) 안에서 {min_sec}~{max_sec}초 구간 1개 선정"
        for z in zones
    )
    return f"""이전 추천 결과가 영상 앞부분에 너무 몰려 있었습니다.
이번에는 **반드시 아래 5개 구간에서 각각 정확히 1개씩** {mode_role} 숏츠 클립을 골라 전체 타임라인을 고르게 덮으세요.

[영상 제목]: {video_title}

[강제 구간 배정 (위반 금지)]
{mandates}

[전체 타임라인 5개 구간 범위]
{zone_overview}

[필수 조건]
1. `start_seg_id`, `end_seg_id`는 반드시 녹취록의 `#번호`(예: `#285` → `285`)만 정수로 적으세요. **초 단위 시간 숫자를 절대 적지 마세요.**
2. 각 클립 길이는 **{min_sec}초 이상 ~ {max_sec}초 이하**로 잡으세요.
3. 서로 겹치지 않게 구간 1~5에서 각각 1개씩 총 5개를 반환하세요.
4. `title`은 8~18자, 핵심 단어 하나만 `{{c}}단어{{/c}}` 강조. 2줄 시 실제 줄바꿈만 쓰고 `\\n`이나 `/n` 글자를 직접 적지 마세요.
5. `corrections`에는 추천 5구간 내 오타/성경용어 수정이 필요한 세그먼트만 선별해 넣으세요 (요약·의역 금지).

[사용 가능한 프리셋 ID 목록 (참고)]
{preset_guide}

[전체 녹취록]
{transcript_lines}
"""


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
    - Structures long transcripts into 5 chronological zones to prevent front-clustering.
    - Uses '#id [mm:ss]' format so Gemini never confuses raw float seconds with segment IDs.
    - Resolves segment IDs safely (converting mistaken seconds via timestamp lookup, never collapsing to 0).
    - Automatically retries once with strict 1-clip-per-zone mandates when front-clustering is detected,
      and applies deterministic spread rescue as a final safeguard.
    - Applies sparse corrections directly back into segments so UI '다시 불러오기' keeps them.
    """
    cfg = load_config()
    model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
    cfg_thinking = (cfg.get("gemini_thinking_level") or "LOW").upper()
    thinking_level = "MEDIUM" if (cfg_thinking == "LOW" and len(raw_segments) >= 80) else cfg_thinking
    client = get_gemini_client()

    id_to_idx = {s["id"]: idx for idx, s in enumerate(raw_segments)}
    zones = _build_transcript_zones(raw_segments, num_zones=5)
    zone_overview, transcript_lines = _format_zoned_transcript(raw_segments, zones)
    overview_block = f"\n[전체 타임라인 5개 구간 범위]\n{zone_overview}\n" if zone_overview else ""

    mode = (studio_mode or "sermon").strip().lower()
    preset_guide = format_preset_catalog_for_prompt(mode)
    if mode == "worship":
        prompt = f"""당신은 한국 교회 찬양·워십 숏폼 전문 PD이자 찬양 가사 교정 전문가입니다.
아래 찬양 영상 제목과 구간별 가사/녹취록을 분석해, 전체 흐름에 고르게 분포된 핵심 후렴·클라이맥스·브릿지 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}
{overview_block}
[필수 조건]
1. `start_seg_id`, `end_seg_id`는 반드시 녹취록의 `#번호`(예: `#285` → `285`)만 정수로 적으세요. **절대 초(시간) 숫자를 적지 마세요.** 각 구간 길이는 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되어야 합니다.
2. **초반 편중 절대 금지**: `구간 1/5`에서 2개 이상 뽑지 말고, 오프닝 멘트·전주만 몰아 뽑지 마세요. `구간 1~5` 전체에서 **각 구간당 1개씩(최소 중반·후반·피날레에서 3개 이상)** 서로 겹치지 않는 5개를 선별하세요.
3. 각 구간 메타:
   - zone: 해당 클립이 속한 구간 번호 (1~5)
   - badge: 곡 제목 또는 예배/찬양 테마 (10~20자)
   - title: 메인 큰 제목 (감동적인 핵심 가사 훅 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그 적용. 2줄 시 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 찬양 구간이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 아래 프리셋 ID 목록 중 이 구간 분위기에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/녹취록에서 sermon_date(예배 날짜 예: 2026.12.20), scripture(곡 제목 또는 예배명), sermon_title(찬양팀/행사 제목)을 추출하세요.
5. ★토큰 절약 + 정확한 가사 교정★
   추천된 5구간 안에 포함된 세그먼트 중 실제 음성 인식 오타(찬양 가사·신학 용어·띄어쓰기 오류)가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요. **절대 요약·의역·가사 삭제하지 마세요.**

[사용 가능한 프리셋 ID 목록 (참고)]
{preset_guide}

[찬양 녹취록]
{transcript_lines}
"""
    elif mode == "event":
        prompt = f"""당신은 한국 교회 행사·공연 숏폼 전문 PD이자 자막 교정 전문가입니다.
아래 교회 행사/공연 영상 제목과 구간별 녹취록을 분석해, 전체 순서에 고르게 분포된 하이라이트 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}
{overview_block}
[필수 조건]
1. `start_seg_id`, `end_seg_id`는 반드시 녹취록의 `#번호`(예: `#285` → `285`)만 정수로 적으세요. **절대 초(시간) 숫자를 적지 마세요.** 각 구간 길이는 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되어야 합니다.
2. **초반 편중 절대 금지**: `구간 1/5`에서 2개 이상 뽑지 말고, 가장 앞 인트로·환영사만 몰아 뽑지 마세요. `구간 1~5` 전체에서 **각 구간당 1개씩(최소 중반·후반·피날레에서 3개 이상)** 서로 겹치지 않는 최고의 하이라이트 5개를 선별하세요.
3. 각 구간 메타:
   - zone: 해당 클립이 속한 구간 번호 (1~5)
   - badge: 순서명 또는 행사 부제 (10~20자)
   - title: 메인 큰 제목 (활기차고 매력적인 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그 적용. 2줄 시 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 장면이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 아래 프리셋 ID 목록 중 이 무대 분위기에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/녹취록에서 sermon_date(행사 날짜 예: 2026.12.25), scripture(프로그램/순서명), sermon_title(행사명)을 추출하세요.
5. ★토큰 절약 + 정확한 원문 교정★
   추천된 5구간 안에 포함된 세그먼트 중 실제 음성 인식 오타·고유명사·띄어쓰기 오류가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요. **절대 요약·의역·문장 삭제하지 마세요.**

[사용 가능한 프리셋 ID 목록 (참고)]
{preset_guide}

[행사/공연 녹취록]
{transcript_lines}
"""
    else:
        prompt = f"""당신은 한국 교회 설교 숏폼 전문 PD이자 성경 용어 교정 전문가입니다.
아래 설교 영상 제목과 5개 구간으로 나뉜 녹취록을 끝까지 읽고, 서론·전개·클라이맥스·결론 전체에 고르게 분포된 숏츠 구간 5개를 선정하세요.

[영상 제목]: {video_title}
{overview_block}
[필수 조건]
1. `start_seg_id`, `end_seg_id`는 반드시 녹취록의 `#번호`(예: `#285` → `285`)만 정수로 적으세요. **절대 초(시간) 숫자를 적지 마세요.** 각 구간 길이는 반드시 **{min_sec}초 이상 ~ {max_sec}초 이하**가 되어야 합니다.
2. **초반 편중 절대 금지**: `구간 1/5`에서 2개 이상 뽑지 말고, 오프닝 인사·대표기도·본문 봉독만 몰아 뽑지 마세요. `구간 1~5` 전체에서 **각 구간당 1개씩(최소 중반·후반·결론에서 3개 이상)** 서로 겹치지 않는 핵심 메시지 5개를 선별하세요.
3. 각 구간 메타:
   - zone: 해당 클립이 속한 구간 번호 (1~5)
   - badge: 상단 소제목 또는 본문 표기 (10~20자)
   - title: 메인 큰 제목 (임팩트 있게 8~18자, 핵심 단어 하나에만 {{c}}강조단어{{/c}} 태그 적용. 2줄 시 **실제 줄바꿈만** 사용하고 `\\n`이나 `/n` 글자를 절대 직접 적지 마세요!)
   - reason: 왜 이 구간이 숏츠로 좋은지 한 줄 설명
   - recommended_preset: 아래 프리셋 ID 목록 중 이 구간 톤과 메시지에 가장 잘 맞는 ID 1개
   - preset_reason: 해당 프리셋을 추천한 이유 한 줄
4. 영상 제목/설교 서두에서 sermon_date(예: 2026.12.06), scripture(예: 누가복음 1:5-25), sermon_title을 추출하세요.
5. ★토큰 절약 + 정확한 원문 교정★
   추천된 5구간 안에 포함된 세그먼트 중 실제 음성 인식 오타(예: 사가라→사가랴, 바로 없기는→바라옵기는, 성경 인명/지명/신학 용어 오인식, 어색한 띄어쓰기)가 있는 세그먼트만 `corrections` 목록에 담아 수정하세요. **절대 요약·의역·문장 삭제하지 마세요.**

[사용 가능한 프리셋 ID 목록 (참고)]
{preset_guide}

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

    corrected_segments = [dict(s) for s in raw_segments]
    applied_corrections = _apply_sparse_corrections(parsed.get("corrections") or [], corrected_segments, id_to_idx)
    attempt1_clips = _materialize_raw_clips(
        parsed.get("clips") or [], corrected_segments, id_to_idx, words, min_sec, max_sec, mode, zones
    )

    clips_out = attempt1_clips
    if _needs_spread_retry(attempt1_clips, corrected_segments, zones):
        _status("초반 편중 감지 → 전체 구간(초반·중반·후반·결론) 균형 재선별 중...")
        retry_prompt = _build_zone_retry_prompt(
            video_title=video_title,
            mode=mode,
            min_sec=min_sec,
            max_sec=max_sec,
            zones=zones,
            zone_overview=zone_overview,
            transcript_lines=transcript_lines,
            preset_guide=preset_guide,
        )
        try:
            resp2, used_model2 = _call_gemini_safe(
                client,
                model=used_model or model,
                contents=retry_prompt,
                schema=SermonAnalysisResult,
                thinking_level=thinking_level,
                status_cb=_status,
            )
            used_model = used_model2
            parsed2 = json.loads(resp2.text)
            applied_corrections += _apply_sparse_corrections(parsed2.get("corrections") or [], corrected_segments, id_to_idx)
            attempt2_clips = _materialize_raw_clips(
                parsed2.get("clips") or [], corrected_segments, id_to_idx, words, min_sec, max_sec, mode, zones
            )
            clips_out = _select_balanced_clips(attempt2_clips, attempt1_clips, zones, target_count=5)
        except Exception:
            # Keep attempt1_clips and let deterministic zone rescue guarantee balanced spread
            clips_out = attempt1_clips

    if zones and (len(clips_out) < min(5, len(zones)) or _needs_spread_retry(clips_out, corrected_segments, zones)):
        clips_out = _rescue_uncovered_zones(
            clips_out, corrected_segments, words, min_sec, max_sec, mode, zones, target_count=5
        )

    # Final safety fallback for short videos if all Gemini IDs were unparseable
    if not clips_out and corrected_segments:
        n = len(corrected_segments)
        target_n = min(5, max(1, n))
        step = max(1, n // target_n)
        for k in range(0, n, step):
            if len(clips_out) >= 5:
                break
            cs, ce = _clamp_segment_range(corrected_segments, k, k, min_sec, max_sec)
            c_start = corrected_segments[cs]["start"]
            c_end = corrected_segments[ce]["end"]
            if any(_clips_overlap(c_start, c_end, x["start"], x["end"]) for x in clips_out):
                continue
            clips_out.append(_build_clip_from_range(
                segments=corrected_segments,
                s_idx=cs,
                e_idx=ce,
                words=words,
                min_sec=min_sec,
                max_sec=max_sec,
                mode=mode,
                badge=f"추천 구간 {len(clips_out) + 1}",
                title=_extract_auto_title(corrected_segments[cs : ce + 1], f"추천 구간 {len(clips_out) + 1}"),
                reason="기본 타임라인 균형 선별 구간",
                rec_preset="",
                preset_reason="기본 프리셋 자동 적용",
                zone_num=_zone_of_time((c_start + c_end) * 0.5, zones),
            ))

    clips_out.sort(key=lambda c: (float(c["start"]), float(c["end"])))

    return {
        "sermon_date": normalize_multiline_text(parsed.get("sermon_date"), single_line=True),
        "scripture": normalize_multiline_text(parsed.get("scripture"), single_line=True),
        "sermon_title": normalize_multiline_text(parsed.get("sermon_title"), single_line=True) or normalize_multiline_text(video_title, single_line=True),
        "segments": corrected_segments,
        "clips": clips_out,
        "applied_corrections": applied_corrections,
        "model_used": used_model,
    }

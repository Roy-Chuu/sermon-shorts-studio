"""
Sermon Shorts Studio v4 — FastAPI backend server.
Unifies Plan A backend optimizations, Canvas WYSIWYG overlay rendering,
6 built-in copyright-free worship BGM tracks, 3 STT modes (Groq / Gemini 1-Key / Local Whisper),
and beginner-friendly API key & engine setup APIs.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from bin_manager import (
    build_subprocess_env,
    download_engine,
    find_binary,
    get_engine_status,
    get_ffmpeg_bin,
    get_ytdlp_cmd_prefix,
    install_korean_font_pack,
    open_folder_in_os,
    subprocess_kwargs,
    update_yt_dlp,
)
from config_manager import (
    APP_VERSION,
    AVAILABLE_GEMINI_MODELS,
    BGM_DIR,
    FONTS_DIR,
    JOBS_DIR,
    LOGOS_DIR,
    MEDIA_DIR,
    OUTPUTS_DIR,
    STATIC_DIR,
    default_os_font_name,
    get_install_location_warning,
    get_public_config,
    load_config,
    resolve_stt_engine,
    safe_resolve,
    save_config,
    test_api_keys,
)
from media_analyzer import (
    analyze_audio_timeline,
    analyze_multimodal_highlights,
    compact_timeline_profile,
    discover_energy_clips,
)
from stt_ai import (
    build_stt_prompt_hint,
    build_timed_captions,
    extract_youtube_id,
    normalize_multiline_text,
    recommend_clips_with_gemini,
    transcribe_gemini_solo,
    transcribe_groq,
    transcribe_local_whisper,
)
from updater import check_for_updates, download_and_launch_update
from video_engine import (
    ENCODER_LABELS,
    QUALITY_MAP,
    RenderRequest,
    detect_hw_encoders,
    get_hw_encoder_diagnostics,
    probe_duration,
    recommend_bgm_volume_for_loudnorm,
    render_short_video,
)

app = FastAPI(title=f"Sermon Shorts Studio v{APP_VERSION}")


@app.middleware("http")
async def _no_cache_static_ui(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith((".html", ".js", ".css")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


# ---------- Progress Store (with TTL eviction) ----------
PROGRESS_LOCK = threading.Lock()
PROGRESS: Dict[str, dict] = {}
PROGRESS_TTL_SEC = 7200  # 2 hours


def _prune_old_progress() -> None:
    cutoff = time.time() - PROGRESS_TTL_SEC
    stale = [k for k, v in PROGRESS.items() if v.get("updated_at", v.get("started_at", 0)) < cutoff]
    for k in stale:
        PROGRESS.pop(k, None)


def set_progress(
    task_id: str,
    *,
    status: str = "running",
    stage: str = "",
    percent: Optional[float] = None,
    eta_sec: Optional[int] = None,
    message: str = "",
    error: Optional[str] = None,
    result: Optional[dict] = None,
) -> None:
    if not task_id:
        return
    with PROGRESS_LOCK:
        _prune_old_progress()
        now = time.time()
        existing = PROGRESS.get(task_id)
        started_at = existing["started_at"] if existing else now
        if percent is None:
            pct_val = existing["percent"] if existing else 0.0
        else:
            pct_val = round(min(max(float(percent), 0.0), 100.0), 1)
        PROGRESS[task_id] = {
            "task_id": task_id,
            "status": status,
            "stage": stage,
            "percent": pct_val,
            "eta_sec": eta_sec,
            "elapsed_sec": int(now - started_at),
            "started_at": started_at,
            "updated_at": now,
            "message": message,
            "error": error,
            "result": result,
        }


# ---------- Request Schemas ----------
class ConfigUpdateRequest(BaseModel):
    gemini_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    gemini_model: Optional[str] = None
    gemini_thinking_level: Optional[str] = None
    stt_engine: Optional[str] = None
    local_whisper_model: Optional[str] = None
    default_church_name: Optional[str] = None
    default_pastor_name: Optional[str] = None


class KeyTestRequest(BaseModel):
    gemini_api_key: str = ""
    groq_api_key: str = ""


class EngineInstallRequest(BaseModel):
    engine: str
    task_id: str = ""


class UpdateInstallRequest(BaseModel):
    asset_url: str
    asset_name: str
    task_id: str = ""


class OpenFolderRequest(BaseModel):
    folder: str  # bgm | fonts | outputs | logos


class AnalyzeRequest(BaseModel):
    url: str
    church_name: str = ""
    pastor_name: str = ""
    min_sec: int = 40
    max_sec: int = 90
    reuse_existing: bool = True
    studio_mode: str = "sermon"
    skip_ai: bool = False
    task_id: str = ""


class ReanalyzeRequest(BaseModel):
    min_sec: int = 40
    max_sec: int = 90
    studio_mode: str = "sermon"
    task_id: str = ""


class ResplitRequest(BaseModel):
    max_chars: int = 18
    max_lines: int = 2
    subtitles: List[dict]


class BgmRecommendRequest(BaseModel):
    job_id: str = ""
    start: float = 0.0
    end: float = 30.0
    bgm_file: str
    voice_loudnorm: bool = True


# ---------- Helpers ----------
def parse_eta_str(eta_str: str) -> Optional[int]:
    parts = eta_str.strip().split(":")
    try:
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    except Exception:
        pass
    return None


def _find_job_by_video_id(video_id: str) -> Optional[Path]:
    if not video_id:
        return None
    for d in sorted(JOBS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not d.is_dir():
            continue
        meta = d / "job.json"
        if meta.exists() and (d / "source.mp4").exists():
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                if data.get("youtube_id") == video_id:
                    return d
                if extract_youtube_id(data.get("url", "")) == video_id:
                    return d
            except Exception:
                continue
    return None


def _find_partial_job_by_video_id(video_id: str) -> Optional[Tuple[Path, dict]]:
    if not video_id:
        return None
    for d in sorted(JOBS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not d.is_dir():
            continue
        if (d / "job.json").exists():
            continue
        dl_meta = d / "download_meta.json"
        if dl_meta.exists() and (d / "source.mp4").exists():
            try:
                data = json.loads(dl_meta.read_text(encoding="utf-8"))
                if data.get("youtube_id") == video_id or extract_youtube_id(data.get("url", "")) == video_id:
                    return d, data
            except Exception:
                continue
    return None


def _load_bgm_catalog() -> Dict[str, dict]:
    cat_path = BGM_DIR / "catalog.json"
    if not cat_path.exists():
        return {}
    try:
        items = json.loads(cat_path.read_text(encoding="utf-8"))
        return {item["filename"]: item for item in items if isinstance(item, dict) and item.get("filename")}
    except Exception:
        return {}


# ---------- System / Settings APIs ----------
@app.get("/api/health")
def health():
    return {
        "ok": True,
        "app": "Sermon Shorts Studio v4",
        "version": APP_VERSION,
        "pid": os.getpid(),
        "exe": sys.executable,
    }


@app.get("/api/system-info")
def system_info(refresh_gpu: bool = False):
    encoders = detect_hw_encoders(force_refresh=refresh_gpu)
    pub_cfg = get_public_config()
    return {
        "app_version": APP_VERSION,
        "encoders": [{"id": e, "label": ENCODER_LABELS.get(e, e)} for e in encoders],
        "encoder_diagnostics": get_hw_encoder_diagnostics(),
        "recommended": encoders[0],
        "qualities": [{"id": k, "label": v["label"]} for k, v in QUALITY_MAP.items()],
        "gemini_models": AVAILABLE_GEMINI_MODELS,
        "gemini_model": pub_cfg["gemini_model"],
        "default_font": default_os_font_name(),
        "has_gemini_key": pub_cfg["has_gemini_key"],
        "has_groq_key": pub_cfg["has_groq_key"],
        "active_stt_engine": resolve_stt_engine(),
        "engines": get_engine_status(),
        "install_warning": get_install_location_warning(),
    }


@app.post("/api/encoders/refresh")
def api_refresh_encoders():
    encoders = detect_hw_encoders(force_refresh=True)
    return {
        "encoders": [{"id": e, "label": ENCODER_LABELS.get(e, e)} for e in encoders],
        "recommended": encoders[0],
        "encoder_diagnostics": get_hw_encoder_diagnostics(),
    }


@app.get("/api/update/check")
def api_update_check():
    return check_for_updates()


@app.post("/api/update/install")
def api_update_install(req: UpdateInstallRequest):
    task_id = req.task_id.strip() or f"upd_{uuid.uuid4().hex[:8]}"
    set_progress(task_id, status="running", stage="업데이트 준비", percent=2, message="업데이트 파일 확인 중...")

    def _run():
        try:
            def _cb(pct: float, msg: str):
                set_progress(task_id, stage="업데이트 다운로드", percent=pct, message=msg)
            res = download_and_launch_update(req.asset_url, req.asset_name, progress_cb=_cb)
            set_progress(
                task_id,
                status="done",
                stage="업데이트 준비 완료",
                percent=100,
                message=res.get("message") or "완료",
                result=res,
            )
            if res.get("should_shutdown"):
                def _exit_after_notice():
                    time.sleep(2.5)
                    os._exit(0)
                threading.Thread(target=_exit_after_notice, daemon=True).start()
        except Exception as e:
            _set_task_error(task_id, "업데이트", f"업데이트 실패: {e}", e)

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": task_id}


@app.get("/api/config")
def get_config():
    return get_public_config()


@app.post("/api/config")
def update_config(req: ConfigUpdateRequest):
    updates = {}
    for field in (
        "gemini_model", "gemini_thinking_level", "stt_engine",
        "local_whisper_model", "default_church_name", "default_pastor_name",
    ):
        val = getattr(req, field)
        if val is not None:
            updates[field] = val
    # Only overwrite API keys if caller explicitly sent a string (non-None)
    if req.gemini_api_key is not None:
        updates["gemini_api_key"] = req.gemini_api_key
    if req.groq_api_key is not None:
        updates["groq_api_key"] = req.groq_api_key
    save_config(updates)
    return get_public_config()


@app.post("/api/test-keys")
def api_test_keys(req: KeyTestRequest):
    return test_api_keys(req.gemini_api_key, req.groq_api_key)


@app.post("/api/engines/install")
def api_install_engine(req: EngineInstallRequest):
    task_id = req.task_id.strip() or f"eng_{uuid.uuid4().hex[:8]}"
    set_progress(task_id, status="running", stage="엔진 설치 준비", percent=2, message=f"{req.engine} 다운로드 준비 중...")

    def _run():
        try:
            def _cb(pct: float, msg: str):
                set_progress(task_id, stage=f"{req.engine} 설치", percent=pct, message=msg)
            path = download_engine(req.engine, _cb)
            detect_hw_encoders(force_refresh=True)
            set_progress(task_id, status="done", stage="설치 완료", percent=100, message=f"{req.engine} 설치 완료", result={"path": path, "engines": get_engine_status()})
        except Exception as e:
            set_progress(task_id, status="error", stage="설치 실패", message=str(e), error=str(e))

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": task_id}


@app.post("/api/engines/update-ytdlp")
def api_update_ytdlp():
    try:
        msg = update_yt_dlp()
        return {"ok": True, "message": msg, "engines": get_engine_status()}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/fonts/install")
def api_install_fonts():
    task_id = f"fnt_{uuid.uuid4().hex[:8]}"
    set_progress(task_id, status="running", stage="폰트 설치", percent=2, message="한글 무료 폰트팩 다운로드 시작...")

    def _run():
        try:
            def _cb(pct: float, msg: str):
                set_progress(task_id, stage="폰트 설치", percent=pct, message=msg)
            installed = install_korean_font_pack(_cb)
            set_progress(task_id, status="done", stage="완료", percent=100, message="한글 무료 폰트 설치 완료", result={"files": installed, "engines": get_engine_status()})
        except Exception as e:
            set_progress(task_id, status="error", stage="오류", message=str(e), error=str(e))

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": task_id}


@app.post("/api/open-folder")
def api_open_folder(req: OpenFolderRequest):
    mapping = {"bgm": BGM_DIR, "fonts": FONTS_DIR, "outputs": OUTPUTS_DIR, "logos": LOGOS_DIR, "media": MEDIA_DIR}
    target = mapping.get(req.folder)
    if target is None:
        raise HTTPException(400, "지원하지 않는 폴더입니다.")
    try:
        open_folder_in_os(target)
        return {"ok": True, "path": str(target)}
    except Exception as e:
        return {"ok": False, "path": str(target), "message": f"폴더 경로: {target} ({e})"}


@app.post("/api/shutdown")
def api_shutdown():
    def _exit_soon():
        time.sleep(0.5)
        os._exit(0)
    threading.Thread(target=_exit_soon, daemon=True).start()
    return {"ok": True, "message": "서버를 종료합니다."}


@app.get("/api/progress/{task_id}")
def get_progress(task_id: str):
    with PROGRESS_LOCK:
        info = PROGRESS.get(task_id)
    if not info:
        return {"task_id": task_id, "status": "unknown", "percent": 0, "stage": "", "message": "대기 중..."}
    return info


# ---------- BGM APIs ----------
@app.get("/api/bgm-list")
def list_bgm():
    exts = {".mp3", ".wav", ".m4a", ".ogg"}
    catalog = _load_bgm_catalog()
    files = sorted([f for f in BGM_DIR.iterdir() if f.is_file() and f.suffix.lower() in exts], key=lambda p: p.name)
    items = []
    for f in files:
        meta = catalog.get(f.name, {})
        items.append({
            "filename": f.name,
            "title": meta.get("title") or f.stem,
            "mood": meta.get("mood") or "사용자 추가 BGM",
            "bpm": meta.get("bpm"),
            "key": meta.get("key"),
            "duration_sec": meta.get("duration_sec"),
            "description": meta.get("description") or "",
            "builtin": f.name in catalog,
            "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
        })
    return {"files": [x["filename"] for x in items], "tracks": items}


@app.get("/api/bgm/{filename}")
def get_bgm_file(filename: str):
    path = safe_resolve(BGM_DIR, filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "BGM 파일이 존재하지 않습니다.")
    return FileResponse(path)


@app.post("/api/upload-bgm")
async def upload_bgm(file: UploadFile = File(...)):
    orig = Path(file.filename or "bgm.mp3")
    ext = orig.suffix.lower()
    if ext not in {".mp3", ".wav", ".m4a", ".ogg"}:
        raise HTTPException(400, "MP3, WAV, M4A, OGG 오디오 파일만 업로드할 수 있습니다.")
    safe_stem = re.sub(r"[^\w가-힣\-]+", "_", orig.stem).strip("_")[:40] or "custom_bgm"
    fname = f"custom_{safe_stem}_{uuid.uuid4().hex[:4]}{ext}"
    dest = safe_resolve(BGM_DIR, fname)
    dest.write_bytes(await file.read())
    return {"filename": fname, "url": f"/api/bgm/{fname}"}


@app.delete("/api/bgm/{filename}")
def delete_bgm(filename: str):
    path = safe_resolve(BGM_DIR, filename)
    if not path.exists():
        raise HTTPException(404, "BGM 파일이 존재하지 않습니다.")
    path.unlink()
    return {"ok": True}


@app.post("/api/recommend-bgm-volume")
def recommend_bgm_volume(req: BgmRecommendRequest):
    bgm_path = safe_resolve(BGM_DIR, req.bgm_file)
    if not bgm_path.exists():
        raise HTTPException(404, "BGM 파일이 없습니다.")
    source_mp4 = None
    if req.job_id:
        job_dir = safe_resolve(JOBS_DIR, req.job_id)
        cand = job_dir / "source.mp4"
        if cand.exists():
            source_mp4 = cand
    return recommend_bgm_volume_for_loudnorm(
        bgm_path=bgm_path,
        source_mp4=source_mp4,
        start=req.start,
        end=req.end,
        voice_loudnorm=req.voice_loudnorm,
    )


# ---------- Logo APIs ----------
@app.get("/api/logos")
def list_logos():
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = sorted([f.name for f in LOGOS_DIR.iterdir() if f.is_file() and f.suffix.lower() in exts])
    return {"files": files}


@app.get("/api/logos/{filename}")
def get_logo_file(filename: str):
    path = safe_resolve(LOGOS_DIR, filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "로고 파일이 존재하지 않습니다.")
    return FileResponse(path)


@app.post("/api/upload-logo")
async def upload_logo(file: UploadFile = File(...)):
    ext = Path(file.filename or "logo.png").suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(400, "PNG, JPG, WEBP 이미지 파일만 업로드할 수 있습니다.")
    safe_name = f"logo_{uuid.uuid4().hex[:6]}{ext}"
    dest = safe_resolve(LOGOS_DIR, safe_name)
    dest.write_bytes(await file.read())
    return {"filename": safe_name, "url": f"/api/logos/{safe_name}"}


@app.delete("/api/logos/{filename}")
def delete_logo(filename: str):
    path = safe_resolve(LOGOS_DIR, filename)
    if not path.exists():
        raise HTTPException(404, "로고 파일이 존재하지 않습니다.")
    path.unlink()
    return {"ok": True}


# ---------- Media Insert Image APIs ----------
@app.get("/api/media")
def list_media():
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = sorted(
        [f for f in MEDIA_DIR.iterdir() if f.is_file() and f.suffix.lower() in exts],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return {"files": [f.name for f in files]}


@app.get("/api/media/{filename}")
def get_media_file(filename: str):
    path = safe_resolve(MEDIA_DIR, filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "이미지 파일이 존재하지 않습니다.")
    return FileResponse(path)


@app.post("/api/upload-media")
async def upload_media(file: UploadFile = File(...)):
    orig = Path(file.filename or "image.png")
    ext = orig.suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(400, "PNG, JPG, WEBP 이미지 파일만 업로드할 수 있습니다.")
    safe_stem = re.sub(r"[^\w가-힣\-]+", "_", orig.stem).strip("_")[:32] or "image"
    fname = f"img_{safe_stem}_{uuid.uuid4().hex[:5]}{ext}"
    dest = safe_resolve(MEDIA_DIR, fname)
    dest.write_bytes(await file.read())
    return {"filename": fname, "url": f"/api/media/{fname}"}


@app.delete("/api/media/{filename}")
def delete_media(filename: str):
    path = safe_resolve(MEDIA_DIR, filename)
    if not path.exists():
        raise HTTPException(404, "이미지 파일이 존재하지 않습니다.")
    path.unlink()
    return {"ok": True}


# ---------- Jobs & Analysis APIs ----------
@app.get("/api/jobs")
def list_jobs():
    items = []
    for job_dir in sorted(JOBS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not job_dir.is_dir():
            continue
        meta = job_dir / "job.json"
        if meta.exists():
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                src = job_dir / "source.mp4"
                items.append({
                    "job_id": data["job_id"],
                    "video_title": data.get("video_title", "제목 없음"),
                    "sermon_date": data.get("sermon_date", ""),
                    "scripture": data.get("scripture", ""),
                    "church_name": data.get("church_name", ""),
                    "pastor_name": data.get("pastor_name", ""),
                    "clip_count": len(data.get("clips", [])),
                    "stt_engine": data.get("stt_engine", "groq"),
                    "studio_mode": data.get("studio_mode", "sermon"),
                    "skip_ai": bool(data.get("skip_ai", False)),
                    "size_mb": round(src.stat().st_size / (1024 * 1024), 1) if src.exists() else 0,
                })
            except Exception:
                continue
    return {"jobs": items}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    meta = safe_resolve(JOBS_DIR, job_id) / "job.json"
    if not meta.exists():
        raise HTTPException(404, "작업 정보를 찾을 수 없습니다.")
    return json.loads(meta.read_text(encoding="utf-8"))


@app.get("/api/jobs/{job_id}/source")
def get_job_source(job_id: str):
    path = safe_resolve(JOBS_DIR, job_id) / "source.mp4"
    if not path.exists():
        raise HTTPException(404, "원본 영상 파일이 존재하지 않습니다.")
    return FileResponse(path, media_type="video/mp4")


@app.get("/api/jobs/{job_id}/timeline")
def get_job_timeline(job_id: str):
    job_dir = safe_resolve(JOBS_DIR, job_id)
    meta = job_dir / "job.json"
    source_mp4 = job_dir / "source.mp4"
    if not meta.exists() or not source_mp4.exists():
        raise HTTPException(404, "작업 또는 원본 영상 파일을 찾을 수 없습니다.")
    data = json.loads(meta.read_text(encoding="utf-8"))
    tp = data.get("timeline_profile")
    if isinstance(tp, dict) and tp.get("waveform"):
        return {
            "duration_sec": tp.get("duration_sec") or data.get("duration_sec") or 0,
            "waveform": tp.get("waveform") or [],
            "acts": data.get("acts") or tp.get("acts") or [],
        }
    full_tp = analyze_audio_timeline(source_mp4)
    compact = compact_timeline_profile(full_tp)
    data["timeline_profile"] = compact
    if not data.get("acts"):
        data["acts"] = compact["acts"]
    meta.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "duration_sec": compact["duration_sec"],
        "waveform": compact["waveform"],
        "acts": data["acts"],
    }


@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: str):
    job_dir = safe_resolve(JOBS_DIR, job_id)
    if not job_dir.exists():
        raise HTTPException(404, "작업 폴더가 존재하지 않습니다.")
    shutil.rmtree(job_dir)
    return {"ok": True}


def _build_direct_edit_job(
    job_id: str,
    job_dir: Path,
    source_mp4: Path,
    video_title: str,
    church_name: str,
    pastor_name: str,
    max_sec: int,
    url: str = "",
    youtube_id: Optional[str] = None,
    studio_mode: str = "sermon",
    min_sec: int = 40,
    progress_cb=None,
) -> dict:
    clean_title = normalize_multiline_text(video_title, single_line=True) or "영상"
    full_tp = analyze_audio_timeline(source_mp4, progress_cb=progress_cb)
    total_dur = float(full_tp.get("duration_sec") or probe_duration(source_mp4) or 0.0)
    discovered = discover_energy_clips(
        full_tp,
        studio_mode=studio_mode,
        min_sec=min_sec,
        max_sec=max_sec,
        max_clips=6,
        video_title=clean_title,
    )
    compact_tp = compact_timeline_profile(full_tp)
    job_data = {
        "job_id": job_id,
        "url": url,
        "youtube_id": youtube_id,
        "video_title": clean_title,
        "duration_sec": round(total_dur, 1),
        "sermon_date": "",
        "scripture": "",
        "sermon_title": clean_title,
        "church_name": church_name,
        "pastor_name": pastor_name,
        "stt_engine": "energy",
        "analysis_engine": "energy",
        "model_used": "local-energy",
        "applied_corrections": 0,
        "studio_mode": studio_mode,
        "skip_ai": True,
        "segments": [],
        "words": [],
        "acts": compact_tp["acts"],
        "timeline_profile": compact_tp,
        "clips": discovered,
    }
    (job_dir / "job.json").write_text(json.dumps(job_data, ensure_ascii=False, indent=2), encoding="utf-8")
    return job_data


def _extract_audio_and_transcribe(
    task_id: str,
    job_dir: Path,
    source_mp4: Path,
    video_title: str,
    church_name: str,
    pastor_name: str,
    min_sec: int,
    max_sec: int,
    url: str = "",
    youtube_id: Optional[str] = None,
    job_id: str = "",
    studio_mode: str = "sermon",
) -> dict:
    clean_title = normalize_multiline_text(video_title, single_line=True) or "영상"
    cfg = load_config()
    mode = (studio_mode or "sermon").strip().lower()

    # Worship & Event modes use dedicated Multimodal Audio-Visual Highlight Director
    if mode in ("worship", "event"):
        has_gemini = bool((cfg.get("gemini_api_key") or "").strip())
        if not has_gemini:
            set_progress(
                task_id,
                stage="2/2 로컬 오디오 에너지 스캔",
                percent=60,
                eta_sec=8,
                message="Gemini API 키 미설정 → 로컬 오디오 에너지 전체 스캔으로 전환합니다...",
            )
            return _build_direct_edit_job(
                job_id=job_id,
                job_dir=job_dir,
                source_mp4=source_mp4,
                video_title=clean_title,
                church_name=church_name,
                pastor_name=pastor_name,
                min_sec=min_sec,
                max_sec=max_sec,
                url=url,
                youtube_id=youtube_id,
                studio_mode=mode,
            )

        def _mm_cb(pct: float, msg: str):
            mapped = 45.0 + (max(0.0, min(100.0, pct)) / 100.0) * 53.0
            set_progress(task_id, stage="멀티모달 하이라이트 분석", percent=mapped, message=msg)

        set_progress(
            task_id,
            stage="멀티모달 하이라이트 분석",
            percent=46,
            eta_sec=45,
            message="전체 영상 오디오 파형·스토리보드·AI 감독 분석을 시작합니다...",
        )
        analysis = analyze_multimodal_highlights(
            source_mp4=source_mp4,
            video_title=clean_title,
            studio_mode=mode,
            min_sec=min_sec,
            max_sec=max_sec,
            church_name=church_name,
            pastor_name=pastor_name,
            progress_cb=_mm_cb,
        )
        total_dur = float(analysis.get("timeline_profile", {}).get("duration_sec") or probe_duration(source_mp4) or 0.0)
        job_data = {
            "job_id": job_id,
            "url": url,
            "youtube_id": youtube_id,
            "video_title": clean_title,
            "duration_sec": round(total_dur, 1),
            "sermon_date": analysis["sermon_date"],
            "scripture": analysis["scripture"],
            "sermon_title": analysis["sermon_title"],
            "church_name": church_name,
            "pastor_name": pastor_name,
            "stt_engine": resolve_stt_engine(cfg),
            "analysis_engine": "multimodal",
            "model_used": analysis["model_used"],
            "applied_corrections": analysis["applied_corrections"],
            "studio_mode": mode,
            "skip_ai": False,
            "segments": analysis["segments"],
            "words": analysis.get("words") or [],
            "acts": analysis.get("acts") or [],
            "timeline_profile": analysis.get("timeline_profile") or {},
            "clips": analysis["clips"],
        }
        (job_dir / "job.json").write_text(json.dumps(job_data, ensure_ascii=False, indent=2), encoding="utf-8")
        return job_data

    # Sermon mode: full STT + Gemini highlight selection + sparse proofreading + audio waveform profile
    audio_mp3 = job_dir / "audio_stt.mp3"
    total_dur = probe_duration(source_mp4)
    ffmpeg_bin = get_ffmpeg_bin()

    if not (audio_mp3.exists() and audio_mp3.stat().st_size > 4096):
        set_progress(task_id, stage="2/4 음성 추출", percent=46, eta_sec=35, message="음성을 경량 MP3로 추출 중...")
        subprocess.run(
            [
                ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(source_mp4), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "24k",
                str(audio_mp3),
            ],
            check=True,
            **subprocess_kwargs(),
        )
    else:
        set_progress(task_id, stage="2/4 음성 재사용", percent=50, eta_sec=25, message="기존 추출 음성을 재사용합니다...")

    stt_mode = resolve_stt_engine(cfg)
    prompt_hint = build_stt_prompt_hint(clean_title, church_name, pastor_name)
    stt_cache_path = job_dir / "stt_cache.json"

    def _stt_cb(pct: float, msg: str):
        set_progress(task_id, stage=f"3/4 음성 인식 ({stt_mode})", percent=55.0 + pct * 0.25, message=msg)

    set_progress(task_id, stage=f"3/4 음성 인식 ({stt_mode})", percent=55, eta_sec=25, message="실제 발화 그대로 자막을 추출하는 중...")
    if stt_mode == "groq":
        raw_segments, words = transcribe_groq(audio_mp3, prompt_hint=prompt_hint, progress_cb=_stt_cb)
    elif stt_mode == "gemini":
        raw_segments, words = transcribe_gemini_solo(
            audio_mp3, prompt_hint=prompt_hint, progress_cb=_stt_cb, cache_path=stt_cache_path
        )
    else:
        raw_segments, words = transcribe_local_whisper(
            audio_mp3, model_size=cfg.get("local_whisper_model") or "small",
            prompt_hint=prompt_hint, progress_cb=_stt_cb,
        )

    if not raw_segments:
        raise RuntimeError("음성에서 자막을 추출하지 못했습니다. 오디오 볼륨이나 API 설정을 확인해 주세요.")

    def _hl_cb(pct: float, msg: str):
        set_progress(task_id, stage="4/4 AI 하이라이트 추천 (Gemini)", percent=pct, message=msg)

    set_progress(task_id, stage="4/4 AI 하이라이트 추천 (Gemini)", percent=82, eta_sec=15, message="하이라이트 5구간 선별 및 자막 교정 중...")
    analysis = recommend_clips_with_gemini(
        video_title=clean_title,
        raw_segments=raw_segments,
        words=words,
        min_sec=min_sec,
        max_sec=max_sec,
        progress_cb=_hl_cb,
        studio_mode=mode,
    )

    # Also compute lightweight waveform profile so sermon jobs get the full-video range slider immediately
    try:
        compact_tp = compact_timeline_profile(analyze_audio_timeline(source_mp4))
    except Exception:
        compact_tp = {}

    job_data = {
        "job_id": job_id,
        "url": url,
        "youtube_id": youtube_id,
        "video_title": clean_title,
        "duration_sec": round(total_dur, 1),
        "sermon_date": analysis["sermon_date"],
        "scripture": analysis["scripture"],
        "sermon_title": analysis["sermon_title"],
        "church_name": church_name,
        "pastor_name": pastor_name,
        "stt_engine": stt_mode,
        "analysis_engine": "stt_ai",
        "model_used": analysis["model_used"],
        "applied_corrections": analysis["applied_corrections"],
        "studio_mode": mode,
        "skip_ai": False,
        "segments": analysis["segments"],
        "words": words,
        "acts": compact_tp.get("acts") or [],
        "timeline_profile": compact_tp,
        "clips": analysis["clips"],
    }
    (job_dir / "job.json").write_text(json.dumps(job_data, ensure_ascii=False, indent=2), encoding="utf-8")
    stt_cache_path.unlink(missing_ok=True)
    return job_data


def _friendly_task_error(error: Exception) -> str:
    raw = str(error)
    low = raw.lower()
    if isinstance(error, FileNotFoundError) or "errno 2" in low or "no such file or directory" in low:
        if "ffmpeg" in low or "ffprobe" in low:
            return (
                "FFmpeg 엔진을 찾을 수 없습니다. (.dmg 안에서 바로 실행했거나 앱 실행 중 파일을 삭제/이동했을 수 있습니다.) "
                "상단 [⏹ 종료] 후 '응용 프로그램(Applications)' 폴더의 최신 앱을 다시 실행하거나 "
                "[⚙ API 키·엔진 설정 → 2. 엔진 설치]에서 FFmpeg를 재설치해 주세요."
            )
        if "yt-dlp" in low:
            return (
                "yt-dlp(유튜브 다운로더)를 찾을 수 없습니다. "
                "[⚙ API 키·엔진 설정 → 2. 엔진 설치]에서 설치하거나 앱을 다시 실행해 주세요."
            )
    return raw


def _set_task_error(task_id: str, fallback_stage: str, message: str, error: Exception) -> None:
    with PROGRESS_LOCK:
        prev_stage = (PROGRESS.get(task_id) or {}).get("stage") or fallback_stage
    if not prev_stage.endswith("(오류)"):
        prev_stage = f"{prev_stage} (오류)"
    set_progress(task_id, status="error", stage=prev_stage, percent=None, message=message, error=_friendly_task_error(error))


def _run_analyze_job(task_id: str, req: AnalyzeRequest):
    try:
        vid_id = extract_youtube_id(req.url)
        existing_dir = _find_job_by_video_id(vid_id) if (req.reuse_existing and vid_id) else None
        if existing_dir:
            existing_data = json.loads((existing_dir / "job.json").read_text(encoding="utf-8"))
            same_mode = (existing_data.get("studio_mode") or "sermon") == req.studio_mode
            has_ai_clips = (not existing_data.get("skip_ai")) and len(existing_data.get("clips") or []) >= 1
            has_tp = isinstance(existing_data.get("timeline_profile"), dict) and bool(existing_data["timeline_profile"].get("waveform"))
            if same_mode and ((req.skip_ai and has_tp) or (not req.skip_ai and has_ai_clips)):
                set_progress(
                    task_id,
                    status="done",
                    stage="캐시 재사용 완료",
                    percent=100,
                    eta_sec=0,
                    message="이미 불러온 동일 영상을 즉시 열었습니다! (원하면 [AI 재추천]을 누르세요)",
                    result=existing_data,
                )
                return
            # Reuse cached source.mp4 and run the requested mode's analysis cleanly
            job_dir = existing_dir
            job_id = job_dir.name
            source_mp4 = job_dir / "source.mp4"
            video_title = normalize_multiline_text(existing_data.get("video_title") or "영상", single_line=True)
            if req.skip_ai:
                set_progress(
                    task_id,
                    stage="오디오 에너지 탐색",
                    percent=55,
                    eta_sec=10,
                    message="기존 다운로드 영상의 전체 오디오 에너지를 스캔 중...",
                )
                job_data = _build_direct_edit_job(
                    job_id=job_id, job_dir=job_dir, source_mp4=source_mp4,
                    video_title=video_title, church_name=req.church_name, pastor_name=req.pastor_name,
                    min_sec=req.min_sec, max_sec=req.max_sec, url=req.url, youtube_id=vid_id, studio_mode=req.studio_mode,
                )
                set_progress(
                    task_id, status="done", stage="완료", percent=100, eta_sec=0,
                    message=f"전체 구간 오디오 에너지 탐색 완료! ({len(job_data['clips'])}개 구간)",
                    result=job_data,
                )
                return
            set_progress(
                task_id,
                stage="1/4 다운로드 재사용",
                percent=45,
                eta_sec=40,
                message="기존 다운로드 영상으로 AI 분석을 시작합니다...",
            )
            job_data = _extract_audio_and_transcribe(
                task_id=task_id, job_dir=job_dir, source_mp4=source_mp4,
                video_title=video_title, church_name=req.church_name, pastor_name=req.pastor_name,
                min_sec=req.min_sec, max_sec=req.max_sec, url=req.url, youtube_id=vid_id,
                job_id=job_id, studio_mode=req.studio_mode,
            )
            done_msg = (
                f"멀티모달 분석 완료! ({len(job_data['clips'])}개 구간 · {len(job_data.get('acts') or [])}개 순서)"
                if job_data.get("analysis_engine") == "multimodal"
                else f"분석 완료! ({job_data['applied_corrections']}건 오타 교정됨)"
            )
            set_progress(
                task_id, status="done", stage="완료", percent=100, eta_sec=0,
                message=done_msg,
                result=job_data,
            )
            return

        partial = _find_partial_job_by_video_id(vid_id) if vid_id else None
        if partial:
            job_dir, dl_meta = partial
            job_id = job_dir.name
            source_mp4 = job_dir / "source.mp4"
            video_title = normalize_multiline_text(dl_meta.get("video_title") or "영상", single_line=True)
            set_progress(
                task_id,
                stage="1/4 다운로드 재사용",
                percent=45,
                eta_sec=40,
                message="다운로드된 영상 재사용 — 작업 이어서 진행 중...",
            )
        else:
            job_id = uuid.uuid4().hex[:8]
            job_dir = JOBS_DIR / job_id
            job_dir.mkdir(parents=True, exist_ok=True)
            source_mp4 = job_dir / "source.mp4"

            ytdlp = get_ytdlp_cmd_prefix()
            yt_env = build_subprocess_env()
            ff_bin = find_binary("ffmpeg")
            ff_loc_args = ["--ffmpeg-location", str(Path(ff_bin).parent)] if ff_bin else []
            set_progress(task_id, stage="1/4 유튜브 정보 확인", percent=3, eta_sec=80, message="유튜브 영상 제목을 확인하는 중...")
            title_proc = subprocess.run(
                ytdlp + ["--get-title", req.url],
                capture_output=True, text=True, check=True, encoding="utf-8", errors="ignore",
                env=yt_env,
                **subprocess_kwargs(),
            )
            raw_title = title_proc.stdout.strip().splitlines()[0] if title_proc.stdout.strip() else "영상"
            video_title = normalize_multiline_text(raw_title, single_line=True) or "영상"

            set_progress(task_id, stage="1/4 유튜브 다운로드", percent=5, eta_sec=65, message=f"'{video_title}' 다운로드 시작...")
            dl_proc = subprocess.Popen(
                ytdlp + [
                    "--newline", "--progress",
                    *ff_loc_args,
                    "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                    "--merge-output-format", "mp4",
                    "-o", str(source_mp4),
                    req.url,
                ],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="ignore", bufsize=1,
                env=yt_env,
                **subprocess_kwargs(),
            )
            pct_re = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%.*?ETA\s+([\d:]+)")
            last_lines: List[str] = []
            assert dl_proc.stdout is not None
            for line in dl_proc.stdout:
                last_lines.append(line.strip())
                if len(last_lines) > 10:
                    last_lines.pop(0)
                m = pct_re.search(line)
                if m:
                    dl_pct = float(m.group(1))
                    dl_eta = parse_eta_str(m.group(2)) or 0
                    set_progress(
                        task_id,
                        stage="1/4 유튜브 다운로드",
                        percent=5.0 + dl_pct * 0.40,
                        eta_sec=dl_eta + 35,
                        message=f"영상 다운로드 중... {dl_pct:.1f}%",
                    )
            if dl_proc.wait() != 0:
                shutil.rmtree(job_dir, ignore_errors=True)
                raise RuntimeError("유튜브 다운로드 실패: " + " | ".join(last_lines[-3:]))

            (job_dir / "download_meta.json").write_text(
                json.dumps({"youtube_id": vid_id, "video_title": video_title, "url": req.url}, ensure_ascii=False),
                encoding="utf-8",
            )

        if req.skip_ai:
            job_data = _build_direct_edit_job(
                job_id=job_id, job_dir=job_dir, source_mp4=source_mp4,
                video_title=video_title, church_name=req.church_name, pastor_name=req.pastor_name,
                min_sec=req.min_sec, max_sec=req.max_sec, url=req.url, youtube_id=vid_id, studio_mode=req.studio_mode,
            )
            set_progress(
                task_id, status="done", stage="완료", percent=100, eta_sec=0,
                message=f"전체 구간 오디오 에너지 탐색 완료! ({len(job_data['clips'])}개 구간)",
                result=job_data,
            )
            return

        job_data = _extract_audio_and_transcribe(
            task_id=task_id, job_dir=job_dir, source_mp4=source_mp4,
            video_title=video_title, church_name=req.church_name, pastor_name=req.pastor_name,
            min_sec=req.min_sec, max_sec=req.max_sec, url=req.url, youtube_id=vid_id,
            job_id=job_id, studio_mode=req.studio_mode,
        )
        done_msg = (
            f"멀티모달 분석 완료! ({len(job_data['clips'])}개 구간 · {len(job_data.get('acts') or [])}개 순서)"
            if job_data.get("analysis_engine") == "multimodal"
            else f"분석 완료! ({job_data['applied_corrections']}건 오타 교정됨)"
        )
        set_progress(
            task_id, status="done", stage="완료", percent=100, eta_sec=0,
            message=done_msg,
            result=job_data,
        )
    except Exception as e:
        _set_task_error(task_id, "분석", "분석 실패", e)


@app.post("/api/analyze")
def analyze_sermon(req: AnalyzeRequest):
    task_id = req.task_id.strip() or f"an_{uuid.uuid4().hex[:10]}"
    set_progress(task_id, status="running", stage="준비 중", percent=1, eta_sec=80, message="분석 작업을 시작합니다...")
    threading.Thread(target=_run_analyze_job, args=(task_id, req), daemon=True).start()
    return {"task_id": task_id}


@app.post("/api/upload-video")
async def upload_local_video(
    file: UploadFile = File(...),
    church_name: str = Form(""),
    pastor_name: str = Form(""),
    min_sec: int = Form(40),
    max_sec: int = Form(90),
    studio_mode: str = Form("sermon"),
    skip_ai: bool = Form(False),
    task_id: str = Form(""),
):
    ext = Path(file.filename or "video.mp4").suffix.lower()
    if ext not in {".mp4", ".mov", ".mkv", ".webm", ".m4v"}:
        raise HTTPException(400, "MP4, MOV, MKV, WEBM 영상 파일만 업로드할 수 있습니다.")

    tid = task_id.strip() or f"up_{uuid.uuid4().hex[:10]}"
    job_id = uuid.uuid4().hex[:8]
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    raw_path = job_dir / f"upload{ext}"
    source_mp4 = job_dir / "source.mp4"

    with open(raw_path, "wb") as out_f:
        while chunk := await file.read(1024 * 1024):
            out_f.write(chunk)

    video_title = normalize_multiline_text(Path(file.filename or "로컬 영상").stem, single_line=True) or "로컬 영상"
    init_msg = "오디오 에너지 전체 스캔 준비 중..." if skip_ai else "영상 파일 분석을 시작합니다..."
    set_progress(tid, status="running", stage="업로드 완료", percent=42, eta_sec=5 if skip_ai else 45, message=init_msg)

    def _run():
        try:
            if ext != ".mp4":
                subprocess.run(
                    [get_ffmpeg_bin(), "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_path), "-c", "copy", str(source_mp4)],
                    check=True,
                    **subprocess_kwargs(),
                )
                raw_path.unlink(missing_ok=True)
            else:
                shutil.move(str(raw_path), str(source_mp4))

            if skip_ai:
                job_data = _build_direct_edit_job(
                    job_id=job_id, job_dir=job_dir, source_mp4=source_mp4,
                    video_title=video_title, church_name=church_name, pastor_name=pastor_name,
                    min_sec=min_sec, max_sec=max_sec, url="", youtube_id=None, studio_mode=studio_mode,
                )
                set_progress(tid, status="done", stage="완료", percent=100, eta_sec=0, message=f"로컬 영상 탐색 완료! ({len(job_data['clips'])}개 구간)", result=job_data)
                return

            job_data = _extract_audio_and_transcribe(
                task_id=tid, job_dir=job_dir, source_mp4=source_mp4,
                video_title=video_title, church_name=church_name, pastor_name=pastor_name,
                min_sec=min_sec, max_sec=max_sec, url="", youtube_id=None,
                job_id=job_id, studio_mode=studio_mode,
            )
            done_msg = (
                f"멀티모달 분석 완료! ({len(job_data['clips'])}개 구간)"
                if job_data.get("analysis_engine") == "multimodal"
                else "로컬 영상 분석 완료!"
            )
            set_progress(tid, status="done", stage="완료", percent=100, eta_sec=0, message=done_msg, result=job_data)
        except Exception as e:
            _set_task_error(tid, "분석", "분석 실패", e)

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": tid}


@app.post("/api/jobs/{job_id}/reanalyze")
def reanalyze_job(job_id: str, req: ReanalyzeRequest):
    """Re-run Gemini highlight recommendation (multimodal for worship/event, transcript-based for sermon)."""
    job_dir = safe_resolve(JOBS_DIR, job_id)
    meta = job_dir / "job.json"
    if not meta.exists():
        raise HTTPException(404, "작업 정보를 찾을 수 없습니다.")

    task_id = req.task_id.strip() or f"ra_{uuid.uuid4().hex[:10]}"
    set_progress(task_id, status="running", stage="AI 재추천 중", percent=25, message="새 하이라이트 구간을 준비하는 중...")

    def _run():
        try:
            data = json.loads(meta.read_text(encoding="utf-8"))
            segs = data.get("segments") or []
            target_mode = (req.studio_mode or data.get("studio_mode", "sermon")).strip().lower()
            source_mp4 = job_dir / "source.mp4"

            is_truncated_sermon = False
            if target_mode == "sermon" and segs and source_mp4.exists():
                total_dur = float(data.get("duration_sec") or probe_duration(source_mp4) or 0.0)
                max_seg_end = max((float(s.get("end", 0.0)) for s in segs), default=0.0)
                if total_dur >= 300.0 and max_seg_end < total_dur * 0.45:
                    is_truncated_sermon = True

            # Worship / Event always re-run full-video multimodal director (or local energy fallback if no Gemini key).
            # Sermon mode also re-runs full STT if cached segments are missing or truncated.
            if target_mode in ("worship", "event") or not segs or is_truncated_sermon:
                if not source_mp4.exists():
                    raise RuntimeError("저장된 녹취록과 원본 영상이 모두 없습니다.")
                if is_truncated_sermon:
                    (job_dir / "stt_cache.json").unlink(missing_ok=True)
                    set_progress(
                        task_id,
                        stage="음성 전체 재인식",
                        percent=45,
                        message="기존 녹취록이 앞부분만 저장되어 있어 전체 음성을 다시 인식합니다...",
                    )
                job_data = _extract_audio_and_transcribe(
                    task_id=task_id, job_dir=job_dir, source_mp4=source_mp4,
                    video_title=data.get("video_title", "영상"),
                    church_name=data.get("church_name", ""),
                    pastor_name=data.get("pastor_name", ""),
                    min_sec=req.min_sec, max_sec=req.max_sec,
                    url=data.get("url", ""), youtube_id=data.get("youtube_id"),
                    job_id=job_id, studio_mode=target_mode,
                )
                msg = (
                    f"멀티모달 재분석 완료! ({len(job_data['clips'])}개 구간)"
                    if job_data.get("analysis_engine") == "multimodal"
                    else "AI 음성분석 및 5구간 추천 완료!"
                )
                set_progress(task_id, status="done", stage="완료", percent=100, eta_sec=0, message=msg, result=job_data)
                return

            def _hl_cb(pct: float, msg: str):
                set_progress(task_id, stage="AI 재추천 중", percent=pct, message=msg)

            analysis = recommend_clips_with_gemini(
                video_title=data.get("video_title", "영상"),
                raw_segments=segs,
                words=data.get("words") or [],
                min_sec=req.min_sec,
                max_sec=req.max_sec,
                progress_cb=_hl_cb,
                studio_mode=target_mode,
            )
            data["sermon_date"] = analysis["sermon_date"] or data.get("sermon_date", "")
            data["scripture"] = analysis["scripture"] or data.get("scripture", "")
            data["sermon_title"] = analysis["sermon_title"] or data.get("sermon_title", "")
            data["segments"] = analysis["segments"]
            data["clips"] = analysis["clips"]
            data["model_used"] = analysis["model_used"]
            data["applied_corrections"] = analysis["applied_corrections"]
            data["studio_mode"] = target_mode
            data["skip_ai"] = False
            if source_mp4.exists() and not (isinstance(data.get("timeline_profile"), dict) and data["timeline_profile"].get("waveform")):
                try:
                    compact_tp = compact_timeline_profile(analyze_audio_timeline(source_mp4))
                    data["timeline_profile"] = compact_tp
                    data["acts"] = compact_tp.get("acts") or []
                except Exception:
                    pass
            meta.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            set_progress(task_id, status="done", stage="완료", percent=100, eta_sec=0, message="새 5구간 추천 완료!", result=data)
        except Exception as e:
            _set_task_error(task_id, "AI 재추천 중", "재추천 실패", e)

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": task_id}


@app.post("/api/resplit-subtitles")
def api_resplit_subtitles(req: ResplitRequest):
    return {"subtitles": build_timed_captions(segments=req.subtitles, max_chars=req.max_chars, max_lines=req.max_lines, max_dur=4.2)}


# ---------- Output Library APIs ----------
@app.get("/api/outputs")
def list_outputs():
    files = sorted([f for f in OUTPUTS_DIR.glob("*.mp4")], key=lambda p: p.stat().st_mtime, reverse=True)
    items = []
    for f in files:
        thumb = f.with_suffix(".jpg")
        items.append({
            "filename": f.name,
            "size_mb": round(f.stat().st_size / (1024 * 1024), 1),
            "thumb_url": f"/api/outputs/{thumb.name}" if thumb.exists() else None,
        })
    return {"outputs": items}


@app.get("/api/outputs/{filename}")
def get_output_file(filename: str):
    path = safe_resolve(OUTPUTS_DIR, filename)
    if not path.exists() or not path.is_file():
        raise HTTPException(404, "파일이 존재하지 않습니다.")
    mt = "image/jpeg" if path.suffix.lower() in {".jpg", ".jpeg"} else "video/mp4"
    return FileResponse(path, media_type=mt, filename=path.name)


@app.delete("/api/outputs/{filename}")
def delete_output_file(filename: str):
    path = safe_resolve(OUTPUTS_DIR, filename)
    if not path.exists():
        raise HTTPException(404, "파일이 존재하지 않습니다.")
    path.unlink()
    thumb = path.with_suffix(".jpg")
    if thumb.exists():
        thumb.unlink(missing_ok=True)
    return {"ok": True}


# ---------- Render API ----------
@app.post("/api/render")
def render_short(req: RenderRequest):
    task_id = req.task_id.strip() or f"rd_{uuid.uuid4().hex[:10]}"
    set_progress(task_id, status="running", stage="준비 중", percent=1, eta_sec=None, message="렌더링 작업을 시작합니다...")

    def _run():
        try:
            def _cb(stage: str, pct: float, eta: Optional[int], msg: str):
                set_progress(task_id, stage=stage, percent=pct, eta_sec=eta, message=msg)

            result = render_short_video(req, progress_cb=_cb)
            set_progress(
                task_id,
                status="done",
                stage="완료",
                percent=100,
                eta_sec=0,
                message=f"제작 완료! ({ENCODER_LABELS.get(result['encoder'], result['encoder'])} · {result['size_mb']} MB)",
                result=result,
            )
        except Exception as e:
            set_progress(task_id, status="error", stage="오류", message="렌더링 실패", error=_friendly_task_error(e))

    threading.Thread(target=_run, daemon=True).start()
    return {"task_id": task_id}


app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")

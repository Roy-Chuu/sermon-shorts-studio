"""
Configuration, OS-aware persistent paths, lazy AI client factories, and strict path safety.
"""

from __future__ import annotations

import gzip
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import HTTPException

# Load local .env only as a fallback when config.json keys are empty
load_dotenv()

IS_FROZEN = getattr(sys, "frozen", False)
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_SOURCE_DIR = Path(__file__).resolve().parent


def _resolve_user_config_dir() -> Path:
    override = os.getenv("SERMON_SHORTS_DATA_DIR", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    system = platform.system()
    if system == "Windows":
        local_app = os.getenv("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local_app) / "SermonShortsStudio"
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "SermonShortsStudio"
    return Path(os.getenv("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "SermonShortsStudio"


APP_VERSION = "4.3.3"
GITHUB_REPO = "Roy-Chuu/sermon-shorts-studio"

USER_CONFIG_DIR: Path = _resolve_user_config_dir()
DATA_DIR: Path = USER_CONFIG_DIR if (IS_FROZEN or os.getenv("SERMON_SHORTS_DATA_DIR", "").strip()) else APP_SOURCE_DIR

CONFIG_PATH: Path = USER_CONFIG_DIR / "config.json"
JOBS_DIR: Path = DATA_DIR / "jobs"
OUTPUTS_DIR: Path = DATA_DIR / "outputs"
BGM_DIR: Path = DATA_DIR / "bgm"
LOGOS_DIR: Path = DATA_DIR / "logos"
MEDIA_DIR: Path = DATA_DIR / "media"
FONTS_DIR: Path = DATA_DIR / "fonts"
BIN_DIR: Path = DATA_DIR / "bin"
UPDATES_DIR: Path = DATA_DIR / "updates"
STATIC_DIR: Path = BUNDLE_DIR / "static"
BUNDLED_BIN_DIR: Path = BUNDLE_DIR / "bundled_bin"
BUNDLED_FONTS_DIR: Path = BUNDLE_DIR / "bundled_fonts"

_CONFIG_LOCK = threading.Lock()

DEFAULT_CONFIG: Dict[str, Any] = {
    "gemini_api_key": "",
    "groq_api_key": "",
    "gemini_model": "gemini-3.5-flash-lite",
    "gemini_thinking_level": "LOW",
    "stt_engine": "auto",  # auto | groq | gemini | local_whisper
    "local_whisper_model": "small",
    "default_church_name": "",
    "default_pastor_name": "",
}

AVAILABLE_GEMINI_MODELS = [
    {"id": "gemini-3.5-flash-lite", "label": "Gemini 3.5 Flash-Lite (기본 · 초저비용 · 무료티어 추천)"},
    {"id": "gemini-3.6-flash", "label": "Gemini 3.6 Flash (안정 추천 · 3.5 혼잡 시 자동 전환)"},
    {"id": "gemini-3.8-flash", "label": "Gemini 3.8 Flash (고성능 · 문맥 파악·오타 교정 우수)"},
    {"id": "gemini-2.5-flash", "label": "Gemini 2.5 Flash (안정 예비 · 대용량 오디오 호환)"},
    {"id": "gemini-2.5-flash-lite", "label": "Gemini 2.5 Flash-Lite (경량 예비)"},
]

GEMINI_FALLBACK_MODELS = [m["id"] for m in AVAILABLE_GEMINI_MODELS]


def _merge_bgm_catalog(bundled_catalog: Path, target_catalog: Path) -> None:
    """Merge bundled catalog entries into target_catalog while preserving custom entries."""
    try:
        bundled_items = json.loads(bundled_catalog.read_text(encoding="utf-8"))
        if not isinstance(bundled_items, list):
            return
    except Exception:
        return

    existing_items = []
    if target_catalog.exists():
        try:
            loaded = json.loads(target_catalog.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing_items = loaded
        except Exception:
            existing_items = []

    bundled_names = set()
    merged = []
    for item in bundled_items:
        if isinstance(item, dict) and item.get("filename"):
            bundled_names.add(item["filename"])
            merged.append(item)

    for item in existing_items:
        if isinstance(item, dict) and item.get("filename") and item["filename"] not in bundled_names:
            merged.append(item)

    target_catalog.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")


SYNC_BIN_NAMES = {
    "ffmpeg", "ffprobe", "deno", "yt-dlp",
    "ffmpeg.exe", "ffprobe.exe", "deno.exe", "yt-dlp.exe",
}


def _unquarantine_darwin(path: Path) -> None:
    if platform.system() != "Darwin" or not path.exists():
        return
    try:
        xattr_bin = shutil.which("xattr") or ("/usr/bin/xattr" if os.path.exists("/usr/bin/xattr") else None)
        if not xattr_bin:
            return
        subprocess.run(
            [xattr_bin, "-d", "com.apple.quarantine", str(path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=5,
        )
    except Exception:
        pass


def ensure_dirs() -> None:
    USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    for d in (DATA_DIR, JOBS_DIR, OUTPUTS_DIR, BGM_DIR, LOGOS_DIR, MEDIA_DIR, FONTS_DIR, BIN_DIR, UPDATES_DIR):
        d.mkdir(parents=True, exist_ok=True)

    # When running frozen or with a separate DATA_DIR, seed bundled BGM files if missing
    # and merge catalog.json so upgrades (e.g. v4.0.x -> v4.1.0) expose new built-in tracks.
    bundled_bgm = BUNDLE_DIR / "bgm"
    if bundled_bgm.exists() and bundled_bgm.resolve() != BGM_DIR.resolve():
        for src in bundled_bgm.iterdir():
            if src.is_file() and src.name != "catalog.json":
                dst = BGM_DIR / src.name
                if not dst.exists():
                    shutil.copy2(src, dst)
        bundled_cat = bundled_bgm / "catalog.json"
        if bundled_cat.exists():
            _merge_bgm_catalog(bundled_cat, BGM_DIR / "catalog.json")

    # Seed pre-bundled Korean fonts into writable FONTS_DIR if missing
    if BUNDLED_FONTS_DIR.exists() and BUNDLED_FONTS_DIR.resolve() != FONTS_DIR.resolve():
        for src in BUNDLED_FONTS_DIR.iterdir():
            if src.is_file() and src.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                dst = FONTS_DIR / src.name
                if not dst.exists():
                    shutil.copy2(src, dst)

    # Atomically unpack gzip-wrapped bundled binaries (e.g. macOS yt-dlp.gz) and permanently
    # sync ffmpeg/ffprobe/deno into writable BIN_DIR so ejecting a .dmg or moving .app never breaks them.
    if BUNDLED_BIN_DIR.exists() and BUNDLED_BIN_DIR.resolve() != BIN_DIR.resolve():
        for src in BUNDLED_BIN_DIR.glob("*.gz"):
            if not src.is_file():
                continue
            dst = BIN_DIR / src.stem
            if dst.exists() and dst.stat().st_size >= 1024:
                continue
            tmp_dst = BIN_DIR / f".{src.stem}.tmp"
            try:
                with gzip.open(src, "rb") as gz_in, open(tmp_dst, "wb") as out_f:
                    shutil.copyfileobj(gz_in, out_f, length=1024 * 256)
                if platform.system() != "Windows":
                    tmp_dst.chmod(tmp_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                _unquarantine_darwin(tmp_dst)
                tmp_dst.replace(dst)
            except OSError:
                tmp_dst.unlink(missing_ok=True)

        for src in BUNDLED_BIN_DIR.iterdir():
            if not src.is_file() or src.name not in SYNC_BIN_NAMES:
                continue
            dst = BIN_DIR / src.name
            try:
                if not dst.exists() or dst.stat().st_size < 1024:
                    needs_copy = True
                elif src.name not in {"yt-dlp", "yt-dlp.exe"} and dst.stat().st_size != src.stat().st_size:
                    needs_copy = True
                else:
                    needs_copy = False
                if not needs_copy:
                    continue
                tmp_dst = BIN_DIR / f".{src.name}.tmp"
                try:
                    shutil.copy2(src, tmp_dst)
                    if platform.system() != "Windows":
                        tmp_dst.chmod(tmp_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                    _unquarantine_darwin(tmp_dst)
                    tmp_dst.replace(dst)
                except OSError:
                    tmp_dst.unlink(missing_ok=True)
            except OSError:
                pass


def get_install_location_warning(
    exe_path: Optional[str] = None,
    system: Optional[str] = None,
    is_frozen: Optional[bool] = None,
) -> Dict[str, Any]:
    """Detect unsafe macOS execution locations (.dmg mount, AppTranslocation, Trash)."""
    exe = exe_path if exe_path is not None else sys.executable
    sys_name = system if system is not None else platform.system()
    frozen = IS_FROZEN if is_frozen is None else is_frozen
    if not frozen:
        return {"warning": False, "code": "", "message": "", "exe_path": exe}

    if sys_name == "Darwin":
        try:
            real_exe = os.path.realpath(exe) if (exe and os.path.exists(exe)) else exe
        except Exception:
            real_exe = exe
        if "/AppTranslocation/" in exe or "/AppTranslocation/" in real_exe:
            return {
                "warning": True,
                "code": "macos_translocation",
                "message": "현재 임시 보안 격리 경로(AppTranslocation)에서 실행 중입니다. Finder에서 SermonShortsStudio.app을 '응용 프로그램(Applications)' 폴더로 옮긴 뒤 다시 실행해 주세요.",
                "exe_path": exe,
            }
        if exe.startswith("/Volumes/") or real_exe.startswith("/Volumes/"):
            return {
                "warning": True,
                "code": "macos_dmg",
                "message": "현재 설치 디스크(.dmg) 안에서 직접 실행 중입니다. SermonShortsStudio.app을 '응용 프로그램(Applications)' 폴더로 드래그 복사한 뒤 디스크를 추출하고 응용 프로그램 폴더에서 실행해 주세요.",
                "exe_path": exe,
            }
        if "/.Trash/" in exe or "/.Trash/" in real_exe:
            return {
                "warning": True,
                "code": "macos_trash",
                "message": "현재 휴지통에 있는 앱이 실행 중입니다. 상단 [⏹ 종료]를 누른 뒤 '응용 프로그램(Applications)' 폴더의 최신 앱을 실행해 주세요.",
                "exe_path": exe,
            }

    return {"warning": False, "code": "", "message": "", "exe_path": exe}


ensure_dirs()


def default_os_font_name() -> str:
    system = platform.system()
    if system == "Darwin":
        return "Apple SD Gothic Neo"
    if system == "Windows":
        return "Malgun Gothic"
    return "Noto Sans KR"


def load_config() -> Dict[str, Any]:
    with _CONFIG_LOCK:
        cfg = dict(DEFAULT_CONFIG)
        if CONFIG_PATH.exists():
            try:
                saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    for k in DEFAULT_CONFIG:
                        if k in saved and saved[k] is not None:
                            cfg[k] = saved[k]
            except Exception:
                pass
        # Transparent env fallbacks (never persisted back automatically)
        if not cfg.get("gemini_api_key"):
            cfg["gemini_api_key"] = os.getenv("GEMINI_API_KEY", "").strip()
        if not cfg.get("groq_api_key"):
            cfg["groq_api_key"] = os.getenv("GROQ_API_KEY", "").strip()
        if not cfg.get("gemini_model"):
            cfg["gemini_model"] = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        return cfg


def save_config(updates: Dict[str, Any]) -> Dict[str, Any]:
    with _CONFIG_LOCK:
        USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        existing: Dict[str, Any] = dict(DEFAULT_CONFIG)
        if CONFIG_PATH.exists():
            try:
                saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    for k in DEFAULT_CONFIG:
                        if k in saved and saved[k] is not None:
                            existing[k] = saved[k]
            except Exception:
                pass

        for k, v in updates.items():
            if k not in DEFAULT_CONFIG:
                continue
            if isinstance(v, str):
                existing[k] = v.strip()
            elif v is not None:
                existing[k] = v

        CONFIG_PATH.write_text(
            json.dumps(existing, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return existing


def _mask_key(key: str) -> str:
    k = (key or "").strip()
    if not k:
        return ""
    if len(k) <= 10:
        return k[:3] + "..."
    return f"{k[:6]}...{k[-4:]}"


def get_public_config() -> Dict[str, Any]:
    cfg = load_config()
    gem = str(cfg.get("gemini_api_key") or "").strip()
    grq = str(cfg.get("groq_api_key") or "").strip()
    return {
        "has_gemini_key": bool(gem),
        "has_groq_key": bool(grq),
        "gemini_key_masked": _mask_key(gem),
        "groq_key_masked": _mask_key(grq),
        "gemini_model": cfg.get("gemini_model") or "gemini-3.5-flash-lite",
        "gemini_thinking_level": cfg.get("gemini_thinking_level") or "LOW",
        "stt_engine": cfg.get("stt_engine") or "auto",
        "local_whisper_model": cfg.get("local_whisper_model") or "small",
        "default_church_name": cfg.get("default_church_name") or "",
        "default_pastor_name": cfg.get("default_pastor_name") or "",
        "config_path": str(CONFIG_PATH),
        "data_dir": str(DATA_DIR),
    }


def resolve_stt_engine(cfg: Optional[Dict[str, Any]] = None) -> str:
    cfg = cfg or load_config()
    pref = (cfg.get("stt_engine") or "auto").strip()
    has_groq = bool(str(cfg.get("groq_api_key") or "").strip())
    has_gemini = bool(str(cfg.get("gemini_api_key") or "").strip())

    if pref == "groq":
        return "groq"
    if pref == "gemini":
        return "gemini"
    if pref == "local_whisper":
        return "local_whisper"
    # Auto mode: prefer Groq (ultra-fast word timestamps), else Gemini 1-key mode, else local_whisper
    if has_groq:
        return "groq"
    if has_gemini:
        return "gemini"
    return "local_whisper"


def get_gemini_client(api_key: Optional[str] = None):
    key = (api_key if api_key is not None else load_config().get("gemini_api_key", "")).strip()
    if not key:
        raise RuntimeError(
            "Gemini API 키가 설정되어 있지 않습니다. 우측 상단 [⚙ API 키·엔진 설정]에서 무료 키를 입력해 주세요."
        )
    from google import genai
    return genai.Client(api_key=key)


def get_groq_client(api_key: Optional[str] = None):
    key = (api_key if api_key is not None else load_config().get("groq_api_key", "")).strip()
    if not key:
        raise RuntimeError(
            "Groq API 키가 설정되어 있지 않습니다. [⚙ API 키·엔진 설정]에서 Groq 키를 입력하거나, "
            "Gemini 단독(키 1개) 모드로 전환해 주세요."
        )
    from groq import Groq
    return Groq(api_key=key)


def safe_resolve(base_dir: Path, *parts: str) -> Path:
    """Strictly prevent path traversal outside base_dir."""
    if not parts:
        raise HTTPException(400, "유효하지 않은 파일 경로입니다.")
    clean_parts = []
    for raw in parts:
        if raw is None:
            raise HTTPException(400, "유효하지 않은 파일 이름입니다.")
        s = str(raw)
        if "\x00" in s or "/" in s or "\\" in s or s in ("", ".", ".."):
            raise HTTPException(400, "허용되지 않는 경로 문자가 포함되어 있습니다.")
        name = Path(s).name
        if name != s or name in ("", ".", ".."):
            raise HTTPException(400, "허용되지 않는 파일 이름입니다.")
        clean_parts.append(name)

    base_resolved = base_dir.resolve()
    target = (base_resolved.joinpath(*clean_parts)).resolve()
    try:
        if not target.is_relative_to(base_resolved):
            raise HTTPException(400, "허용된 폴더 밖의 경로에는 접근할 수 없습니다.")
    except AttributeError:
        # Python < 3.9 fallback
        if str(base_resolved) not in str(target):
            raise HTTPException(400, "허용된 폴더 밖의 경로에는 접근할 수 없습니다.")
    return target


def test_api_keys(gemini_key: str = "", groq_key: str = "") -> Dict[str, Any]:
    """Perform lightweight, non-billable connectivity tests for Gemini and Groq keys."""
    cfg = load_config()
    gem = (gemini_key or cfg.get("gemini_api_key") or "").strip()
    grq = (groq_key or cfg.get("groq_api_key") or "").strip()

    result: Dict[str, Any] = {
        "gemini": {"tested": False, "ok": False, "message": "키가 입력되지 않았습니다."},
        "groq": {"tested": False, "ok": False, "message": "키가 입력되지 않았습니다 (선택 사항 · 간편 모드에서는 불필요)."},
    }

    if gem:
        result["gemini"]["tested"] = True
        try:
            client = get_gemini_client(gem)
            models = list(client.models.list())
            result["gemini"]["ok"] = True
            result["gemini"]["message"] = f"연결 성공! (사용 가능 모델 {len(models)}개 확인)"
        except Exception as e:
            msg = str(e)
            if "API_KEY_INVALID" in msg or "401" in msg or "403" in msg or "invalid" in msg.lower():
                result["gemini"]["message"] = "연결 실패: API 키가 올바르지 않거나 만료되었습니다. Google AI Studio에서 키를 다시 복사해 주세요."
            else:
                result["gemini"]["message"] = f"연결 실패: {msg[:160]}"

    if grq:
        result["groq"]["tested"] = True
        try:
            client = get_groq_client(grq)
            models = client.models.list()
            count = len(getattr(models, "data", []) or [])
            result["groq"]["ok"] = True
            result["groq"]["message"] = f"연결 성공! (Whisper 초고속 모드 준비 완료 · 모델 {count}개)"
        except Exception as e:
            msg = str(e)
            if "401" in msg or "invalid" in msg.lower() or "api key" in msg.lower():
                result["groq"]["message"] = "연결 실패: Groq 키(gsk_...)가 올바르지 않습니다. console.groq.com에서 다시 확인해 주세요."
            else:
                result["groq"]["message"] = f"연결 실패: {msg[:160]}"

    return result

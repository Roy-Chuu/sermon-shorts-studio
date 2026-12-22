"""
Cross-platform external binary & Korean OFL font pack manager (Windows / macOS / Linux).
Handles ffmpeg, ffprobe, yt-dlp, deno discovery, one-click installation, updates, and OS folder opening.
"""

from __future__ import annotations

import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Dict, List, Optional

from config_manager import BIN_DIR, BUNDLED_BIN_DIR, FONTS_DIR, IS_FROZEN

ProgressCB = Optional[Callable[[float, str], None]]


def subprocess_kwargs() -> Dict[str, object]:
    """Hide flashing black console windows on Windows GUI (--noconsole) builds."""
    if platform.system() == "Windows" and hasattr(subprocess, "CREATE_NO_WINDOW"):
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}


def build_subprocess_env() -> Dict[str, str]:
    """Return environment with user BIN_DIR and bundled binaries prepended to PATH."""
    env = os.environ.copy()
    prefix_dirs = [BIN_DIR, BUNDLED_BIN_DIR]
    if platform.system() == "Darwin":
        prefix_dirs += [Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
    existing_entries = [str(d) for d in prefix_dirs if d.exists()]
    if existing_entries:
        cur_path = env.get("PATH", "")
        env["PATH"] = os.pathsep.join(existing_entries + ([cur_path] if cur_path else []))
    return env


FONT_PACK_URLS = [
    (
        "Pretendard-Bold.otf",
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Bold.otf",
    ),
    (
        "Pretendard-Regular.otf",
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Regular.otf",
    ),
    (
        "GmarketSansTTFBold.ttf",
        "https://cdn.jsdelivr.net/gh/projectnoonnu/noonfonts_2001@1.1/GmarketSansBold.woff",
    ),
]


def _exe_name(base: str) -> str:
    return f"{base}.exe" if platform.system() == "Windows" else base


def _extra_search_dirs() -> List[Path]:
    dirs = [BIN_DIR, BUNDLED_BIN_DIR]
    system = platform.system()
    if system == "Darwin":
        dirs += [Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
    elif system == "Windows":
        local_app = os.getenv("LOCALAPPDATA", "")
        if local_app:
            dirs.append(Path(local_app) / "Microsoft" / "WinGet" / "Links")
    return dirs


def _ensure_posix_executable(cand: Path, target: str) -> Path:
    if platform.system() == "Windows":
        return cand
    if os.access(cand, os.X_OK):
        return cand
    try:
        cand.chmod(cand.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        if os.access(cand, os.X_OK):
            return cand
    except OSError:
        pass
    # Read-only bundle (e.g. mounted .app/DMG) -> copy into writable BIN_DIR
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    dst = BIN_DIR / target
    shutil.copy2(cand, dst)
    _make_executable_and_unquarantine(dst)
    return dst


def find_binary(name: str) -> Optional[str]:
    target = _exe_name(name)
    for d in _extra_search_dirs():
        cand = d / target
        if cand.exists() and cand.is_file():
            resolved = _ensure_posix_executable(cand, target)
            return str(resolved)
    found = shutil.which(name)
    if found:
        return found
    return None


def get_ffmpeg_bin() -> str:
    return find_binary("ffmpeg") or "ffmpeg"


def get_ffprobe_bin() -> str:
    return find_binary("ffprobe") or "ffprobe"


def get_ytdlp_cmd_prefix() -> List[str]:
    external = find_binary("yt-dlp")
    if external:
        return [external]
    if IS_FROZEN:
        return [sys.executable, "--run-ytdlp"]
    return [sys.executable, "-m", "yt_dlp"]


def _probe_version(cmd: List[str]) -> Optional[str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=6,
            **subprocess_kwargs(),
        )
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return out[0][:100] if out else None
    except Exception:
        return None


def has_faster_whisper() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("faster_whisper") is not None
    except Exception:
        return False


def get_engine_status() -> Dict[str, dict]:
    ff = find_binary("ffmpeg")
    fp = find_binary("ffprobe")
    yt = find_binary("yt-dlp")
    deno = find_binary("deno")

    yt_available = bool(yt)
    yt_source = yt or ""
    yt_ver = None
    if yt:
        yt_ver = _probe_version([yt, "--version"])
    else:
        try:
            import yt_dlp  # type: ignore
            yt_available = True
            yt_source = f"python:{yt_dlp.__file__}"
            yt_ver = getattr(getattr(yt_dlp, "version", None), "__version__", "installed")
        except Exception:
            pass

    font_files = [
        f.name for f in FONTS_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in {".ttf", ".otf", ".ttc"}
    ] if FONTS_DIR.exists() else []

    return {
        "ffmpeg": {
            "available": bool(ff),
            "path": ff or "",
            "version": _probe_version([ff, "-version"]) if ff else None,
            "required": True,
            "label": "FFmpeg (영상 편집·인코딩)",
        },
        "ffprobe": {
            "available": bool(fp),
            "path": fp or "",
            "version": _probe_version([fp, "-version"]) if fp else None,
            "required": True,
            "label": "FFprobe (영상 정보 분석)",
        },
        "yt_dlp": {
            "available": yt_available,
            "path": yt_source,
            "version": yt_ver,
            "required": True,
            "label": "yt-dlp (유튜브 다운로드)",
        },
        "deno": {
            "available": bool(deno),
            "path": deno or "",
            "version": _probe_version([deno, "--version"]) if deno else None,
            "required": False,
            "label": "Deno (최신 유튜브 JS 해독 권장)",
        },
        "faster_whisper": {
            "available": has_faster_whisper(),
            "path": "python package" if has_faster_whisper() else "",
            "version": "설치됨" if has_faster_whisper() else None,
            "required": False,
            "label": "로컬 Whisper (오프라인 무료 STT 선택)",
        },
        "fonts": {
            "available": len(font_files) > 0,
            "count": len(font_files),
            "files": sorted(font_files),
            "label": "자막용 무료 한글 폰트팩",
        },
    }


def _make_executable_and_unquarantine(path: Path) -> None:
    if platform.system() != "Windows" and path.exists():
        mode = path.stat().st_mode
        path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    if platform.system() == "Darwin" and path.exists():
        subprocess.run(
            ["xattr", "-d", "com.apple.quarantine", str(path)],
            capture_output=True,
            **subprocess_kwargs(),
        )


def _download_file(url: str, dest: Path, progress_cb: ProgressCB = None, label: str = "다운로드") -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "SermonShortsStudio/4.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        with open(dest, "wb") as f:
            while True:
                chunk = resp.read(1024 * 128)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if progress_cb and total > 0:
                    pct = min(90.0, (done / total) * 90.0)
                    mb_done = done / (1024 * 1024)
                    mb_tot = total / (1024 * 1024)
                    progress_cb(pct, f"{label} ({mb_done:.1f} / {mb_tot:.1f} MB)")


def _install_ytdlp(progress_cb: ProgressCB = None) -> str:
    system = platform.system()
    if system == "Windows":
        url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
        dest = BIN_DIR / "yt-dlp.exe"
    elif system == "Darwin":
        url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_macos"
        dest = BIN_DIR / "yt-dlp"
    else:
        url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp"
        dest = BIN_DIR / "yt-dlp"

    _download_file(url, dest, progress_cb, "yt-dlp 다운로드 중")
    _make_executable_and_unquarantine(dest)
    if progress_cb:
        progress_cb(100.0, "yt-dlp 설치 완료")
    return str(dest)


def _install_ffmpeg(progress_cb: ProgressCB = None) -> str:
    system = platform.system()
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ss_ffmpeg_") as td:
        tmp = Path(td)
        if system == "Windows":
            url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
            arc = tmp / "ffmpeg.zip"
            _download_file(url, arc, progress_cb, "FFmpeg (Windows) 다운로드 중")
            if progress_cb:
                progress_cb(92.0, "FFmpeg 압축 해제 중...")
            with zipfile.ZipFile(arc, "r") as zf:
                for member in zf.namelist():
                    base = Path(member).name.lower()
                    if base in ("ffmpeg.exe", "ffprobe.exe"):
                        out = BIN_DIR / base
                        with zf.open(member) as src, open(out, "wb") as dst:
                            shutil.copyfileobj(src, dst)
        elif system == "Darwin":
            arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "amd64"
            for tool in ("ffmpeg", "ffprobe"):
                primary_url = f"https://ffmpeg.martin-riedl.de/redirect/latest/macos/{arch}/release/{tool}.zip"
                arc = tmp / f"{tool}.zip"
                try:
                    _download_file(primary_url, arc, progress_cb, f"{tool} (macOS {arch}) 다운로드 중")
                except Exception:
                    if arch != "amd64":
                        raise
                    fallback_url = f"https://evermeet.cx/ffmpeg/getrelease/{tool}/zip"
                    _download_file(fallback_url, arc, progress_cb, f"{tool} (macOS Intel fallback) 다운로드 중")
                with zipfile.ZipFile(arc, "r") as zf:
                    for member in zf.namelist():
                        if Path(member).name == tool:
                            out = BIN_DIR / tool
                            with zf.open(member) as src, open(out, "wb") as dst:
                                shutil.copyfileobj(src, dst)
                            _make_executable_and_unquarantine(out)
        else:
            url = "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"
            arc = tmp / "ffmpeg.tar.xz"
            _download_file(url, arc, progress_cb, "FFmpeg (Linux) 다운로드 중")
            if progress_cb:
                progress_cb(92.0, "FFmpeg 압축 해제 중...")
            with tarfile.open(arc, "r:xz") as tf:
                for m in tf.getmembers():
                    base = Path(m.name).name
                    if base in ("ffmpeg", "ffprobe") and m.isfile():
                        out = BIN_DIR / base
                        src = tf.extractfile(m)
                        if src:
                            with src, open(out, "wb") as dst:
                                shutil.copyfileobj(src, dst)
                            _make_executable_and_unquarantine(out)

    if progress_cb:
        progress_cb(100.0, "FFmpeg/FFprobe 설치 완료")
    return get_ffmpeg_bin()


def _install_deno(progress_cb: ProgressCB = None) -> str:
    system = platform.system()
    machine = platform.machine().lower()
    is_arm = machine in ("arm64", "aarch64")
    if system == "Windows":
        target = "x86_64-pc-windows-msvc"
    elif system == "Darwin":
        target = "aarch64-apple-darwin" if is_arm else "x86_64-apple-darwin"
    else:
        target = "aarch64-unknown-linux-gnu" if is_arm else "x86_64-unknown-linux-gnu"

    url = f"https://github.com/denoland/deno/releases/latest/download/deno-{target}.zip"
    with tempfile.TemporaryDirectory(prefix="ss_deno_") as td:
        arc = Path(td) / "deno.zip"
        _download_file(url, arc, progress_cb, "Deno 다운로드 중")
        with zipfile.ZipFile(arc, "r") as zf:
            exe = _exe_name("deno")
            out = BIN_DIR / exe
            with zf.open(exe) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)
            _make_executable_and_unquarantine(out)
    if progress_cb:
        progress_cb(100.0, "Deno 설치 완료")
    return str(BIN_DIR / _exe_name("deno"))


def download_engine(engine_name: str, progress_cb: ProgressCB = None) -> str:
    name = (engine_name or "").strip().lower()
    if name in ("ffmpeg", "ffprobe"):
        return _install_ffmpeg(progress_cb)
    if name in ("yt_dlp", "yt-dlp", "ytdlp"):
        return _install_ytdlp(progress_cb)
    if name == "deno":
        return _install_deno(progress_cb)
    raise ValueError(f"지원하지 않는 엔진 이름입니다: {engine_name}")


def update_yt_dlp() -> str:
    bin_yt = BIN_DIR / _exe_name("yt-dlp")
    if bin_yt.exists():
        proc = subprocess.run(
            [str(bin_yt), "-U"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=120,
            **subprocess_kwargs(),
        )
        out = (proc.stdout + "\n" + proc.stderr).strip()
        if proc.returncode != 0:
            raise RuntimeError(out[-300:] or "yt-dlp 업데이트 실패")
        return out[-300:] or "yt-dlp 최신 업데이트 완료"

    if IS_FROZEN:
        _install_ytdlp()
        return "yt-dlp 최신 바이너리 업데이트 완료"

    external = find_binary("yt-dlp")
    if external:
        try:
            proc = subprocess.run(
                [external, "-U"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=120,
                **subprocess_kwargs(),
            )
            out = (proc.stdout + "\n" + proc.stderr).strip()
            if proc.returncode == 0:
                return out[-300:] or "yt-dlp 최신 업데이트 완료"
            if "permission" in out.lower() or "read-only" in out.lower() or "denied" in out.lower():
                _install_ytdlp()
                return "yt-dlp 최신 바이너리 업데이트 완료"
            raise RuntimeError(out[-300:] or "yt-dlp 업데이트 실패")
        except PermissionError:
            _install_ytdlp()
            return "yt-dlp 최신 바이너리 업데이트 완료"

    # Fallback: upgrade Python package
    proc = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        timeout=120,
        **subprocess_kwargs(),
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout)[-300:] or "yt-dlp pip 업데이트 실패")
    return "Python yt-dlp 패키지 최신 업데이트 완료"


def install_korean_font_pack(progress_cb: ProgressCB = None) -> List[str]:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    items = [
        (
            "Pretendard-Bold.otf",
            "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Bold.otf",
        ),
        (
            "Pretendard-Regular.otf",
            "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Regular.otf",
        ),
        (
            "Pretendard-ExtraBold.otf",
            "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-ExtraBold.otf",
        ),
    ]
    installed = []
    for i, (fname, url) in enumerate(items):
        dest = FONTS_DIR / fname
        base_pct = (i / len(items)) * 100.0
        def _sub_cb(p: float, msg: str, bp: float = base_pct):
            if progress_cb:
                progress_cb(bp + p / len(items), msg)
        _download_file(url, dest, _sub_cb, f"폰트 다운로드: {fname}")
        installed.append(fname)
    if progress_cb:
        progress_cb(100.0, f"한글 무료 폰트 {len(installed)}종 설치 완료")
    return installed


def open_folder_in_os(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    system = platform.system()
    if system == "Windows":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif system == "Darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])

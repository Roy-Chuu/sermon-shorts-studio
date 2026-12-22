#!/usr/bin/env python3
"""
Desktop launcher for Sermon Shorts Studio v4.
Safe for PyInstaller --noconsole / --windowed builds:
- Supports --run-ytdlp, --smoke-test, --no-browser, and --port <N>
- Guards missing stdout/stderr streams
- Switches cwd to writable DATA_DIR when frozen (macOS Finder launches from /)
- Checks if an instance is already running (avoids duplicate servers)
- Picks an open local port starting at 8000
- Waits until /api/health responds before opening the browser
- Logs unexpected frozen startup crashes to USER_CONFIG_DIR/launcher.log
"""

from __future__ import annotations

import io
import json
import os
import socket
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser


def _guard_streams() -> None:
    if sys.stdout is None:
        sys.stdout = io.StringIO()
    if sys.stderr is None:
        sys.stderr = io.StringIO()


def _is_our_server(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=0.8) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            return "Sermon Shorts Studio" in body
    except Exception:
        return False


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def find_or_reuse_port(start_port: int = 8000, max_tries: int = 20) -> tuple[int, bool]:
    """Returns (port, already_running)."""
    for p in range(start_port, start_port + max_tries):
        if _is_our_server(p):
            return p, True
        if _port_free(p):
            return p, False
    return start_port, False


def _wait_and_open(url: str, timeout_sec: float = 18.0) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url + "/api/health", timeout=0.8) as resp:
                if resp.status == 200:
                    break
        except Exception:
            time.sleep(0.25)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def _parse_args(argv: list[str]) -> tuple[bool, bool, int]:
    smoke_test = False
    no_browser = False
    port = 8000
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--smoke-test":
            smoke_test = True
        elif arg == "--no-browser":
            no_browser = True
        elif arg == "--port" and i + 1 < len(argv):
            try:
                port = int(argv[i + 1])
            except ValueError:
                pass
            i += 1
        elif arg.startswith("--port="):
            try:
                port = int(arg.split("=", 1)[1])
            except ValueError:
                pass
        i += 1
    return smoke_test, no_browser, port


def _run_smoke_test() -> int:
    _guard_streams()
    from bin_manager import (
        find_binary,
        get_engine_status,
        get_ffmpeg_bin,
        get_ytdlp_cmd_prefix,
        subprocess_kwargs,
    )
    from config_manager import BGM_DIR, STATIC_DIR, ensure_dirs

    ensure_dirs()
    engines = get_engine_status()
    bgm_files = sorted(p.name for p in BGM_DIR.glob("*.mp3")) if BGM_DIR.exists() else []
    static_ok = (STATIC_DIR / "index.html").is_file()

    checks = {
        "static_index": static_ok,
        "bgm_count": len(bgm_files),
        "bgm_ok": len(bgm_files) >= 12,
        "ffmpeg_available": bool(engines["ffmpeg"]["available"]),
        "ffprobe_available": bool(engines["ffprobe"]["available"]),
        "yt_dlp_available": bool(engines["yt_dlp"]["available"]),
        "deno_available": bool(engines["deno"]["available"]),
        "fonts_available": bool(engines["fonts"]["available"]),
        "fonts_count": int(engines["fonts"]["count"]),
        "ffmpeg_exec_ok": False,
        "yt_dlp_exec_ok": False,
        "deno_exec_ok": False,
        "ffmpeg_bin": find_binary("ffmpeg") or "",
        "ffprobe_bin": find_binary("ffprobe") or "",
        "yt_dlp_bin": find_binary("yt-dlp") or "",
        "deno_bin": find_binary("deno") or "",
    }

    try:
        proc = subprocess.run(
            [get_ffmpeg_bin(), "-version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=15,
            **subprocess_kwargs(),
        )
        checks["ffmpeg_exec_ok"] = proc.returncode == 0
        if proc.stdout:
            checks["ffmpeg_version"] = proc.stdout.splitlines()[0][:120]
        if proc.returncode != 0:
            checks["ffmpeg_rc"] = proc.returncode
            checks["ffmpeg_stderr"] = (proc.stderr or "")[-300:]
    except Exception as exc:
        checks["ffmpeg_error"] = str(exc)

    try:
        proc = subprocess.run(
            get_ytdlp_cmd_prefix() + ["--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=20,
            **subprocess_kwargs(),
        )
        checks["yt_dlp_exec_ok"] = proc.returncode == 0
        if proc.stdout:
            checks["yt_dlp_version"] = proc.stdout.splitlines()[0][:120]
        if proc.returncode != 0:
            checks["yt_dlp_rc"] = proc.returncode
            checks["yt_dlp_stderr"] = (proc.stderr or "")[-300:]
    except Exception as exc:
        checks["yt_dlp_error"] = str(exc)

    deno_bin = find_binary("deno")
    if deno_bin:
        try:
            proc = subprocess.run(
                [deno_bin, "--version"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=15,
                **subprocess_kwargs(),
            )
            checks["deno_exec_ok"] = proc.returncode == 0
            if proc.stdout:
                checks["deno_version"] = proc.stdout.splitlines()[0][:120]
            if proc.returncode != 0:
                checks["deno_rc"] = proc.returncode
                checks["deno_stderr"] = (proc.stderr or "")[-300:]
        except Exception as exc:
            checks["deno_error"] = str(exc)

    ok = all([
        checks["static_index"],
        checks["bgm_ok"],
        checks["ffmpeg_available"],
        checks["ffprobe_available"],
        checks["yt_dlp_available"],
        checks["deno_available"],
        checks["fonts_available"],
        checks["ffmpeg_exec_ok"],
        checks["yt_dlp_exec_ok"],
        checks["deno_exec_ok"],
    ])
    checks["ok"] = ok
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    return 0 if ok else 1


def main() -> None:
    if len(sys.argv) >= 2 and sys.argv[1] == "--run-ytdlp":
        import yt_dlp

        raise SystemExit(yt_dlp.main(sys.argv[2:]))

    smoke_test, no_browser, requested_port = _parse_args(sys.argv[1:])
    if smoke_test:
        raise SystemExit(_run_smoke_test())

    _guard_streams()
    from config_manager import DATA_DIR, IS_FROZEN, USER_CONFIG_DIR, ensure_dirs

    try:
        ensure_dirs()
        if IS_FROZEN:
            os.chdir(str(DATA_DIR))

        if no_browser and requested_port != 8000:
            port, already_running = requested_port, False
        else:
            port, already_running = find_or_reuse_port(requested_port)
        url = f"http://127.0.0.1:{port}"

        if already_running:
            print(f"이미 실행 중인 설교 숏츠 스튜디오를 엽니다: {url}")
            if not no_browser:
                webbrowser.open(url)
            return

        print(f"설교 숏츠 스튜디오 v4 서버 시작 중... ({url})")
        if not no_browser:
            threading.Thread(target=_wait_and_open, args=(url,), daemon=True).start()

        import uvicorn
        from app import app

        uvicorn.run(
            app,
            host="127.0.0.1",
            port=port,
            log_level="warning",
            log_config=None,
        )
    except Exception:
        if IS_FROZEN:
            try:
                USER_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
                with open(USER_CONFIG_DIR / "launcher.log", "a", encoding="utf-8") as log_f:
                    log_f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Startup error:\n")
                    log_f.write(traceback.format_exc())
            except Exception:
                pass
        raise


if __name__ == "__main__":
    main()

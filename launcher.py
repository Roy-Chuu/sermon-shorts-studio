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
import platform
import shutil
import signal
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


def _probe_our_server(port: int) -> dict | None:
    """Return health metadata dict if our server responds on port, else None."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.0) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            if "Sermon Shorts Studio" not in body:
                return None
            try:
                data = json.loads(body)
            except Exception:
                data = {}
            pid_val = data.get("pid")
            return {
                "version": str(data.get("version") or "").strip(),
                "pid": pid_val if isinstance(pid_val, int) else None,
                "exe": str(data.get("exe") or "").strip(),
            }
    except Exception:
        return None


def _is_our_server(port: int) -> bool:
    return _probe_our_server(port) is not None


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def _find_listening_pids(port: int) -> list[int]:
    """Best-effort lookup of PIDs listening on the given TCP port."""
    my_pid = os.getpid()
    pids: list[int] = []
    try:
        if platform.system() == "Windows":
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            proc = subprocess.run(
                ["netstat", "-ano", "-p", "tcp"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=3,
                creationflags=creationflags,
            )
            tokens = (f"127.0.0.1:{port}", f"0.0.0.0:{port}", f"[::1]:{port}")
            for line in (proc.stdout or "").splitlines():
                upper = line.upper()
                if "LISTENING" not in upper:
                    continue
                if any(tok in line for tok in tokens):
                    parts = line.split()
                    if parts and parts[-1].isdigit():
                        pid = int(parts[-1])
                        if pid > 1 and pid != my_pid and pid not in pids:
                            pids.append(pid)
        else:
            lsof_bin = shutil.which("lsof") or ("/usr/sbin/lsof" if os.path.exists("/usr/sbin/lsof") else None)
            if lsof_bin:
                proc = subprocess.run(
                    [lsof_bin, "-ti", f"tcp:{port}", "-sTCP:LISTEN"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="ignore",
                    timeout=3,
                )
                for line in (proc.stdout or "").splitlines():
                    line = line.strip()
                    if line.isdigit():
                        pid = int(line)
                        if pid > 1 and pid != my_pid and pid not in pids:
                            pids.append(pid)
    except Exception:
        return []
    return pids


def _stop_stale_server(port: int, info: dict | None = None, timeout_sec: float = 4.5) -> bool:
    """Gracefully stop a stale Sermon Shorts Studio server, escalating to kill if needed."""
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/shutdown",
            data=b"",
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=1.5):
            pass
    except Exception:
        pass

    grace_deadline = time.time() + min(2.5, timeout_sec)
    while time.time() < grace_deadline:
        if _port_free(port):
            return True
        time.sleep(0.15)

    my_pid = os.getpid()
    pids: list[int] = []
    if info and isinstance(info.get("pid"), int):
        p_id = info["pid"]
        if p_id > 1 and p_id != my_pid:
            pids.append(p_id)
    for p_id in _find_listening_pids(port):
        if p_id not in pids:
            pids.append(p_id)

    if platform.system() == "Windows":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        for pid in pids:
            try:
                subprocess.run(
                    ["taskkill", "/PID", str(pid), "/T", "/F"],
                    capture_output=True,
                    timeout=3,
                    creationflags=creationflags,
                )
            except Exception:
                pass
        end_deadline = time.time() + 1.5
        while time.time() < end_deadline:
            if _port_free(port):
                return True
            time.sleep(0.15)
    else:
        for pid in pids:
            try:
                os.kill(pid, signal.SIGTERM)
            except Exception:
                pass
        term_deadline = time.time() + 1.2
        while time.time() < term_deadline:
            if _port_free(port):
                return True
            time.sleep(0.15)

        sigkill = getattr(signal, "SIGKILL", None)
        if sigkill is not None:
            for pid in pids:
                try:
                    os.kill(pid, sigkill)
                except Exception:
                    pass
            kill_deadline = time.time() + 0.8
            while time.time() < kill_deadline:
                if _port_free(port):
                    return True
                time.sleep(0.15)

    return _port_free(port)


def _is_compatible_running_server(
    info: dict,
    expected_version: str,
    is_frozen: bool,
    current_exe: str,
) -> bool:
    """Return True only if the running server matches version and has a live matching binary."""
    if expected_version and info.get("version") != expected_version:
        return False
    old_exe = (info.get("exe") or "").strip()
    if old_exe and not os.path.exists(old_exe):
        return False
    if is_frozen and old_exe and current_exe:
        try:
            if os.path.realpath(old_exe) != os.path.realpath(current_exe):
                return False
        except Exception:
            return False
    return True


def find_or_reuse_port(
    start_port: int = 8000,
    max_tries: int = 20,
    expected_version: str | None = None,
) -> tuple[int, bool]:
    """Returns (port, already_running). Stops stale/mismatched servers instead of reusing them."""
    if expected_version is None:
        from config_manager import APP_VERSION

        expected_version = APP_VERSION
    is_frozen = bool(getattr(sys, "frozen", False))
    current_exe = sys.executable

    for p in range(start_port, start_port + max_tries):
        info = _probe_our_server(p)
        if info is not None:
            if _is_compatible_running_server(info, expected_version, is_frozen, current_exe):
                return p, True
            print(
                f"구버전 또는 경로가 변경된 서버 감지(v{info.get('version') or '?'}) "
                f"-> 종료 후 v{expected_version} 시작..."
            )
            if _stop_stale_server(p, info):
                return p, False
            continue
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
    from config_manager import APP_VERSION, DATA_DIR, IS_FROZEN, USER_CONFIG_DIR, ensure_dirs

    try:
        ensure_dirs()
        if IS_FROZEN:
            os.chdir(str(DATA_DIR))

        if no_browser and requested_port != 8000:
            port, already_running = requested_port, False
        else:
            port, already_running = find_or_reuse_port(requested_port, expected_version=APP_VERSION)
        url = f"http://127.0.0.1:{port}"

        if already_running:
            print(f"이미 실행 중인 설교 숏츠 스튜디오를 엽니다: {url}")
            if not no_browser:
                webbrowser.open(url)
            return

        print(f"설교 숏츠 스튜디오 v{APP_VERSION} 서버 시작 중... ({url})")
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

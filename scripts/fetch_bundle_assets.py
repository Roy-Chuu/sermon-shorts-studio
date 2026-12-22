#!/usr/bin/env python3
"""
Fetch platform-native binaries and Pretendard Korean fonts for desktop installer bundling.
Outputs to:
  bundle_assets/bin/   (ffmpeg, ffprobe, yt-dlp, deno)
  bundle_assets/fonts/ (Pretendard-Regular.otf, Pretendard-Bold.otf, Pretendard-ExtraBold.otf)
"""

from __future__ import annotations

import argparse
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN_OUT = ROOT / "bundle_assets" / "bin"
FONTS_OUT = ROOT / "bundle_assets" / "fonts"

FONT_URLS = [
    (
        "Pretendard-Regular.otf",
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Regular.otf",
    ),
    (
        "Pretendard-Bold.otf",
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-Bold.otf",
    ),
    (
        "Pretendard-ExtraBold.otf",
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/static/Pretendard-ExtraBold.otf",
    ),
]


def _download_with_retry(url: str, dest: Path, retries: int = 3) -> None:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            print(f"  [GET {attempt}/{retries}] {url}")
            req = urllib.request.Request(url, headers={"User-Agent": "SermonShortsStudio-Builder/4.0"})
            with urllib.request.urlopen(req, timeout=180) as resp:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with open(dest, "wb") as f:
                    shutil.copyfileobj(resp, f, length=1024 * 256)
            size_mb = dest.stat().st_size / (1024 * 1024)
            if dest.stat().st_size < 1024:
                raise RuntimeError(f"Downloaded file unexpectedly small ({dest.stat().st_size} bytes)")
            print(f"  [OK] {dest.name} ({size_mb:.1f} MB)")
            return
        except Exception as exc:
            last_err = exc
            wait = 2 ** attempt
            print(f"  [WARN] attempt {attempt} failed: {exc}; retrying in {wait}s...")
            time.sleep(wait)
    raise RuntimeError(f"Failed to download {url}: {last_err}")


def _chmod_exec(path: Path) -> None:
    if platform.system() != "Windows" and path.exists():
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _need(path: Path, force: bool) -> bool:
    return force or not (path.exists() and path.stat().st_size > 1024)


def fetch_fonts(force: bool = False) -> None:
    FONTS_OUT.mkdir(parents=True, exist_ok=True)
    for fname, url in FONT_URLS:
        dst = FONTS_OUT / fname
        if _need(dst, force):
            _download_with_retry(url, dst)
        else:
            print(f"  [SKIP] {fname} already present")


def fetch_windows(force: bool = False) -> None:
    BIN_OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ss_bundle_win_") as td:
        tmp = Path(td)
        ff = BIN_OUT / "ffmpeg.exe"
        fp = BIN_OUT / "ffprobe.exe"
        if _need(ff, force) or _need(fp, force):
            arc = tmp / "ffmpeg.zip"
            _download_with_retry("https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip", arc)
            with zipfile.ZipFile(arc, "r") as zf:
                for member in zf.namelist():
                    base = Path(member).name.lower()
                    if base in ("ffmpeg.exe", "ffprobe.exe"):
                        with zf.open(member) as src, open(BIN_OUT / base, "wb") as dst:
                            shutil.copyfileobj(src, dst)
        else:
            print("  [SKIP] ffmpeg.exe / ffprobe.exe already present")

        yt = BIN_OUT / "yt-dlp.exe"
        if _need(yt, force):
            _download_with_retry("https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe", yt)
        else:
            print("  [SKIP] yt-dlp.exe already present")

        deno = BIN_OUT / "deno.exe"
        if _need(deno, force):
            arc = tmp / "deno.zip"
            _download_with_retry(
                "https://github.com/denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip",
                arc,
            )
            with zipfile.ZipFile(arc, "r") as zf:
                with zf.open("deno.exe") as src, open(deno, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        else:
            print("  [SKIP] deno.exe already present")


def fetch_macos(arch: str, force: bool = False) -> None:
    BIN_OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ss_bundle_mac_") as td:
        tmp = Path(td)
        for tool in ("ffmpeg", "ffprobe"):
            out = BIN_OUT / tool
            if _need(out, force):
                arc = tmp / f"{tool}.zip"
                primary = f"https://ffmpeg.martin-riedl.de/redirect/latest/macos/{arch}/release/{tool}.zip"
                try:
                    _download_with_retry(primary, arc)
                except Exception:
                    if arch != "amd64":
                        raise
                    print(f"  [WARN] martin-riedl.de failed for amd64 {tool}; trying evermeet.cx fallback")
                    _download_with_retry(f"https://evermeet.cx/ffmpeg/getrelease/{tool}/zip", arc)
                with zipfile.ZipFile(arc, "r") as zf:
                    extracted = False
                    for member in zf.namelist():
                        if Path(member).name == tool:
                            with zf.open(member) as src, open(out, "wb") as dst:
                                shutil.copyfileobj(src, dst)
                            extracted = True
                            break
                    if not extracted:
                        raise RuntimeError(f"Could not find {tool} inside downloaded archive")
                _chmod_exec(out)
            else:
                print(f"  [SKIP] {tool} already present")

        yt = BIN_OUT / "yt-dlp"
        if _need(yt, force):
            _download_with_retry("https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_macos", yt)
            _chmod_exec(yt)
        else:
            print("  [SKIP] yt-dlp already present")

        deno = BIN_OUT / "deno"
        if _need(deno, force):
            target = "aarch64-apple-darwin" if arch == "arm64" else "x86_64-apple-darwin"
            arc = tmp / "deno.zip"
            _download_with_retry(
                f"https://github.com/denoland/deno/releases/latest/download/deno-{target}.zip",
                arc,
            )
            with zipfile.ZipFile(arc, "r") as zf:
                with zf.open("deno") as src, open(deno, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            _chmod_exec(deno)
        else:
            print("  [SKIP] deno already present")

    # Verify Mach-O architectures match expected runner arch
    expected_token = "arm64" if arch == "arm64" else "x86_64"
    for name in ("ffmpeg", "ffprobe", "deno"):
        bin_path = BIN_OUT / name
        desc = subprocess.check_output(["file", str(bin_path)], text=True).strip()
        print(f"  [ARCH] {desc}")
        if expected_token not in desc:
            raise RuntimeError(f"Architecture mismatch for {name}: expected {expected_token}, got: {desc}")


def fetch_linux(arch: str, force: bool = False) -> None:
    BIN_OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ss_bundle_linux_") as td:
        tmp = Path(td)
        ff = BIN_OUT / "ffmpeg"
        fp = BIN_OUT / "ffprobe"
        if _need(ff, force) or _need(fp, force):
            arc = tmp / "ffmpeg.tar.xz"
            url_arch = "arm64" if arch == "arm64" else "amd64"
            _download_with_retry(
                f"https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-{url_arch}-static.tar.xz",
                arc,
            )
            with tarfile.open(arc, "r:xz") as tf:
                for m in tf.getmembers():
                    base = Path(m.name).name
                    if base in ("ffmpeg", "ffprobe") and m.isfile():
                        src = tf.extractfile(m)
                        if src:
                            out = BIN_OUT / base
                            with src, open(out, "wb") as dst:
                                shutil.copyfileobj(src, dst)
                            _chmod_exec(out)
        yt = BIN_OUT / "yt-dlp"
        if _need(yt, force):
            _download_with_retry("https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp", yt)
            _chmod_exec(yt)
        deno = BIN_OUT / "deno"
        if _need(deno, force):
            target = "aarch64-unknown-linux-gnu" if arch == "arm64" else "x86_64-unknown-linux-gnu"
            arc = tmp / "deno.zip"
            _download_with_retry(
                f"https://github.com/denoland/deno/releases/latest/download/deno-{target}.zip",
                arc,
            )
            with zipfile.ZipFile(arc, "r") as zf:
                with zf.open("deno") as src, open(deno, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            _chmod_exec(deno)


def verify_executables() -> None:
    is_win = platform.system() == "Windows"
    checks = [
        ("ffmpeg.exe" if is_win else "ffmpeg", "-version"),
        ("ffprobe.exe" if is_win else "ffprobe", "-version"),
        ("yt-dlp.exe" if is_win else "yt-dlp", "--version"),
        ("deno.exe" if is_win else "deno", "--version"),
    ]
    for fname, flag in checks:
        path = BIN_OUT / fname
        if not path.exists():
            raise RuntimeError(f"Missing bundled binary: {path}")
        proc = subprocess.run(
            [str(path), flag],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=25,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"{fname} {flag} failed (rc={proc.returncode}): {proc.stderr[-300:]}")
        first = (proc.stdout or proc.stderr or "").strip().splitlines()[0]
        print(f"  [VER] {fname}: {first[:100]}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arch", choices=["arm64", "amd64"], default="", help="Override macOS/Linux architecture")
    parser.add_argument("--force", action="store_true", help="Re-download even if files already exist")
    parser.add_argument("--skip-verify", action="store_true", help="Skip running --version checks")
    args = parser.parse_args()

    system = platform.system()
    detected_arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "amd64"
    arch = args.arch or detected_arch

    print(f"=== Fetching bundle assets for {system} ({arch}) ===")
    fetch_fonts(force=args.force)
    if system == "Windows":
        fetch_windows(force=args.force)
    elif system == "Darwin":
        fetch_macos(arch=arch, force=args.force)
    else:
        fetch_linux(arch=arch, force=args.force)

    if not args.skip_verify:
        verify_executables()
    print("=== Bundle assets ready! ===")


if __name__ == "__main__":
    main()

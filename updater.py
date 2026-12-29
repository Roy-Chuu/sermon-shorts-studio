"""
In-app update checker and installer downloader for Sermon Shorts Studio.
Checks GitHub Releases API (latest release), selects the matching OS/architecture asset,
validates download domains, streams to UPDATES_DIR with progress callbacks, and opens
the platform installer cleanly.
"""

from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import urlparse

from config_manager import APP_VERSION, GITHUB_REPO, IS_FROZEN, UPDATES_DIR

ProgressCB = Optional[Callable[[float, str], None]]

ALLOWED_DOWNLOAD_HOSTS = (
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
)


def parse_semver(ver: str) -> Tuple[int, int, int]:
    """Parse version strings like 'v4.1.0', '4.1', '4.1.0-beta.1' into (major, minor, patch)."""
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", str(ver or "").strip())
    if not m:
        return (0, 0, 0)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))


def is_newer_version(latest: str, current: str = APP_VERSION) -> bool:
    return parse_semver(latest) > parse_semver(current)


def select_release_asset(
    assets: List[dict],
    system: Optional[str] = None,
    machine: Optional[str] = None,
) -> Optional[dict]:
    """Select the installer asset matching the given OS and CPU architecture."""
    sys_name = (system or platform.system()).strip()
    mach = (machine or platform.machine()).strip().lower()
    if not assets:
        return None

    def _name(a: dict) -> str:
        return str(a.get("name") or "")

    def _url(a: dict) -> str:
        return str(a.get("browser_download_url") or "")

    valid = [a for a in assets if isinstance(a, dict) and _name(a) and _url(a)]
    if not valid:
        return None

    if sys_name == "Windows":
        for a in valid:
            n = _name(a).lower()
            if n.endswith(".exe") and "windows_setup" in n:
                return a
        for a in valid:
            if _name(a).lower().endswith(".exe"):
                return a
        return None

    if sys_name == "Darwin":
        is_arm = mach in {"arm64", "aarch64"}
        preferred_token = "applesilicon_arm64" if is_arm else "intel_x86_64"
        for a in valid:
            n = _name(a).lower()
            if n.endswith(".dmg") and preferred_token in n:
                return a
        for a in valid:
            if _name(a).lower().endswith(".dmg"):
                return a
        return None

    return None


def _is_allowed_asset_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
    except Exception:
        return False
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    if host == "github.com":
        return parsed.path.startswith(f"/{GITHUB_REPO}/")
    return host in ALLOWED_DOWNLOAD_HOSTS


def check_for_updates(timeout: float = 8.0) -> Dict[str, Any]:
    """Query GitHub latest release and compare with APP_VERSION."""
    sys_name = platform.system()
    mach = platform.machine()
    fallback_url = f"https://github.com/{GITHUB_REPO}/releases"
    base_res: Dict[str, Any] = {
        "ok": False,
        "current_version": APP_VERSION,
        "latest_version": APP_VERSION,
        "tag_name": f"v{APP_VERSION}",
        "update_available": False,
        "release_name": "",
        "release_notes": "",
        "release_url": fallback_url,
        "published_at": "",
        "asset_name": None,
        "asset_url": None,
        "asset_size_mb": None,
        "is_frozen": IS_FROZEN,
        "platform": sys_name,
        "arch": mach,
        "message": "",
    }

    api_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
    req = urllib.request.Request(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"SermonShortsStudio/{APP_VERSION}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            base_res["message"] = "아직 등록된 GitHub 릴리즈가 없습니다."
        elif exc.code == 403:
            base_res["message"] = "GitHub API 요청 한도에 잠시 걸렸습니다. 잠시 후 다시 시도해 주세요."
        else:
            base_res["message"] = f"업데이트 서버 응답 오류 (HTTP {exc.code})"
        return base_res
    except Exception as exc:
        base_res["message"] = f"업데이트 확인 실패 (네트워크 상태 확인): {exc}"
        return base_res

    tag = str(data.get("tag_name") or "").strip()
    latest_ver = tag.lstrip("vV") or APP_VERSION
    update_avail = is_newer_version(latest_ver, APP_VERSION)
    asset = select_release_asset(data.get("assets") or [], sys_name, mach)

    size_mb = None
    if asset and asset.get("size"):
        try:
            size_mb = round(int(asset["size"]) / (1024 * 1024), 1)
        except Exception:
            size_mb = None

    notes = str(data.get("body") or "").strip()
    if len(notes) > 2800:
        notes = notes[:2800].rstrip() + "\n..."

    base_res.update({
        "ok": True,
        "latest_version": latest_ver,
        "tag_name": tag or f"v{latest_ver}",
        "update_available": update_avail,
        "release_name": str(data.get("name") or tag),
        "release_notes": notes,
        "release_url": str(data.get("html_url") or fallback_url),
        "published_at": str(data.get("published_at") or ""),
        "asset_name": str(asset.get("name")) if asset else None,
        "asset_url": str(asset.get("browser_download_url")) if asset else None,
        "asset_size_mb": size_mb,
        "message": (
            f"새 버전 v{latest_ver}이 출시되었습니다!"
            if update_avail
            else f"현재 최신 버전(v{APP_VERSION})을 사용 중입니다."
        ),
    })
    return base_res


def download_and_launch_update(
    asset_url: str,
    asset_name: str,
    progress_cb: ProgressCB = None,
) -> Dict[str, Any]:
    """Download an official release installer and launch it for the current OS."""
    url = (asset_url or "").strip()
    if not _is_allowed_asset_url(url):
        raise RuntimeError("허용되지 않은 다운로드 주소입니다. 공식 GitHub Releases에서 받아 주세요.")

    raw_name = Path(asset_name or "installer").name
    safe_name = re.sub(r"[^\w.\-]+", "_", raw_name).strip("._") or "SermonShortsStudio_Update"
    UPDATES_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPDATES_DIR / safe_name
    tmp = UPDATES_DIR / f".{safe_name}.tmp"

    if progress_cb:
        progress_cb(3.0, f"{safe_name} 다운로드 연결 중...")

    req = urllib.request.Request(url, headers={"User-Agent": f"SermonShortsStudio/{APP_VERSION}"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            final_url = resp.geturl()
            if final_url and not _is_allowed_asset_url(final_url):
                raise RuntimeError("리다이렉트된 다운로드 주소가 허용되지 않습니다.")
            total = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            last_pct = -1.0
            with open(tmp, "wb") as out_f:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out_f.write(chunk)
                    downloaded += len(chunk)
                    if progress_cb:
                        if total > 0:
                            pct = 5.0 + (downloaded / total) * 88.0
                            if pct - last_pct >= 1.0 or downloaded == total:
                                last_pct = pct
                                progress_cb(
                                    min(93.0, pct),
                                    f"다운로드 중... {downloaded / (1024 * 1024):.1f} / {total / (1024 * 1024):.1f} MB",
                                )
                        else:
                            progress_cb(50.0, f"다운로드 중... {downloaded / (1024 * 1024):.1f} MB")

        if not tmp.exists() or tmp.stat().st_size < 1024 * 100:
            raise RuntimeError("다운로드된 설치 파일 크기가 비정상적입니다.")
        tmp.replace(dest)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    if progress_cb:
        progress_cb(96.0, "설치 파일 실행 준비 중...")

    sys_name = platform.system()
    if sys_name == "Windows" and dest.suffix.lower() == ".exe":
        try:
            os.startfile(str(dest))  # type: ignore[attr-defined]
        except Exception:
            subprocess.Popen([str(dest)], close_fds=True)
        return {
            "action": "installer_launched",
            "should_shutdown": True,
            "path": str(dest),
            "message": "설치 마법사를 실행했습니다. 잠시 후 현재 프로그램이 종료되며 설치가 진행됩니다.",
        }

    if sys_name == "Darwin" and dest.suffix.lower() == ".dmg":
        subprocess.Popen(["open", str(dest)])
        return {
            "action": "dmg_opened",
            "should_shutdown": True,
            "path": str(dest),
            "message": "DMG 설치 창을 열었습니다! 잠시 후 현재 구버전 서버가 안전하게 종료됩니다. 창에서 SermonShortsStudio.app을 Applications 폴더로 드래그(대치)한 뒤 새로 실행해 주세요.",
        }

    return {
        "action": "downloaded",
        "should_shutdown": False,
        "path": str(dest),
        "message": f"업데이트 파일이 저장되었습니다: {dest}",
    }

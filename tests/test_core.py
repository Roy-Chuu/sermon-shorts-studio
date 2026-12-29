import base64
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app as app_module
from config_manager import BGM_DIR, JOBS_DIR, OUTPUTS_DIR, safe_resolve
from stt_ai import build_timed_captions, extract_youtube_id
from video_engine import (
    RenderRequest,
    SubtitleLine,
    detect_hw_encoders,
    format_ass_time,
    probe_duration,
    recommend_bgm_volume_for_loudnorm,
    render_short_video,
    wrap_korean_ass,
)


def _make_png_data_url(width: int, height: int, rgba=(0, 0, 0, 0), draw_split=False, draw_outro=False) -> str:
    img = Image.new("RGBA", (width, height), rgba)
    dr = ImageDraw.Draw(img)
    if draw_split:
        top_h = int(height * 0.19)
        bot_h = int(height * 0.17)
        dr.rectangle([0, 0, width, top_h], fill=(239, 236, 230, 255))
        dr.rectangle([0, height - bot_h, width, height], fill=(46, 74, 114, 255))
        dr.rectangle([60, 240, 320, 286], fill=(243, 200, 75, 255))
    elif draw_outro:
        dr.rectangle([0, 0, width, height], fill=(30, 45, 68, 255))
        dr.ellipse([440, 700, 640, 900], fill=(243, 200, 75, 255))
    else:
        dr.rectangle([80, 120, width - 80, 260], fill=(217, 93, 72, 220))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def test_format_ass_time_rollover():
    assert format_ass_time(0) == "0:00:00.00"
    assert format_ass_time(59.996) == "0:01:00.00"
    assert format_ass_time(3599.999) == "1:00:00.00"
    assert format_ass_time(-5.2) == "0:00:00.00"
    assert format_ass_time(61.234) == "0:01:01.23"


def test_wrap_korean_ass_never_truncates():
    long_text = (
        "여러분 뭐 붙잡고 계세요 근데 다 이것만은 못해요 아니 비교조차 불가능해요 "
        "우리가 붙잡아야 할 것은 변함없으신 하나님의 말씀인 줄 믿습니다 끝까지 함께 갑시다"
    )
    wrapped = wrap_korean_ass(long_text, max_chars=16)
    restored = wrapped.replace("\\N", " ")
    assert "변함없으신" in restored
    assert "끝까지 함께 갑시다" in restored
    assert wrapped.count("\\N") >= 4


def test_build_timed_captions_zero_word_loss():
    # Use real 133-char utterance style from sermon job
    long_seg = [
        {
            "start": 375.34,
            "end": 395.07,
            "text": (
                "기다림의 힘든 이유는 무엇이냐면 그것이 우리가 혹 기다린다 할지라도 이루어진다는 보장이 없기 때문이죠. "
                "그러나 오늘 우리가 함께 살펴볼 본문에서 그 기다림의 모범이 되는 사람 사가랴와 엘리사벳이 나옵니다. "
                "우리가 붙잡아야 할 것은 변함없으신 하나님의 말씀인 줄 믿습니다."
            ),
        }
    ]
    caps = build_timed_captions(segments=long_seg, max_chars=18, max_lines=2, max_dur=4.2)
    assert len(caps) >= 3
    joined = " ".join(c["text"] for c in caps)
    assert "보장이 없기 때문이죠." in joined
    assert "사가랴와 엘리사벳이" in joined
    assert "변함없으신 하나님의 말씀인 줄 믿습니다." in joined
    for c in caps:
        assert c["end"] > c["start"]

    # Word-level grouping check
    words = [{"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35} for i, w in enumerate(long_seg[0]["text"].split())]
    wcaps = build_timed_captions(words=words, max_chars=18, max_lines=2, max_dur=4.2)
    assert len(wcaps) >= 4
    wjoined = " ".join(c["text"] for c in wcaps)
    assert wjoined == long_seg[0]["text"]


def test_extract_youtube_id():
    assert extract_youtube_id("https://www.youtube.com/watch?v=J0ybARReDKo") == "J0ybARReDKo"
    assert extract_youtube_id("https://youtu.be/J0ybARReDKo?si=3G3Qnnv16xCEIPep") == "J0ybARReDKo"
    assert extract_youtube_id("https://www.youtube.com/shorts/UUW__JFBZnM") == "UUW__JFBZnM"
    assert extract_youtube_id("https://example.com/not-youtube") is None


def test_safe_resolve_blocks_traversal():
    with pytest.raises(HTTPException):
        safe_resolve(BGM_DIR, "../.env")
    with pytest.raises(HTTPException):
        safe_resolve(BGM_DIR, "..\\config.json")
    with pytest.raises(HTTPException):
        safe_resolve(JOBS_DIR, "abc/../../etc/passwd")
    assert safe_resolve(BGM_DIR, "catalog.json") == (BGM_DIR / "catalog.json").resolve()


def test_hw_encoder_real_probe():
    encs = detect_hw_encoders(force_refresh=True)
    assert "cpu" in encs
    assert len(encs) >= 1


def test_bgm_catalog_and_loudnorm_recommendation():
    cat = json.loads((BGM_DIR / "catalog.json").read_text(encoding="utf-8"))
    assert len(cat) == 12
    names = {item["filename"] for item in cat}
    assert "07_산사의_새벽_국악풍.mp3" in names
    assert "08_온_열방의_찬양_아프리칸합창.mp3" in names
    for item in cat:
        p = BGM_DIR / item["filename"]
        assert p.exists()
        assert p.stat().st_size > 100_000
    rec = recommend_bgm_volume_for_loudnorm(BGM_DIR / cat[0]["filename"], voice_loudnorm=True)
    assert 4 <= rec["recommended_volume_pct"] <= 38
    assert rec["bgm_db"] is not None


def test_api_endpoints_and_security():
    client = TestClient(app_module.app)
    health = client.get("/api/health").json()
    assert health["ok"] is True
    assert health["version"] == "4.3.3"
    assert isinstance(health.get("pid"), int) and health["pid"] > 0
    assert isinstance(health.get("exe"), str) and len(health["exe"]) > 0

    sys_info = client.get("/api/system-info").json()
    assert "encoders" in sys_info and "engines" in sys_info
    assert "encoder_diagnostics" in sys_info
    assert "install_warning" in sys_info and isinstance(sys_info["install_warning"], dict)
    assert sys_info["app_version"] == "4.3.3"

    bgm_resp = client.get("/api/bgm-list")
    bgm = bgm_resp.json()
    assert len(bgm["tracks"]) == 12
    assert "no-store" not in (bgm_resp.headers.get("cache-control") or "")

    for ui_path in ("/", "/app.js", "/styles.css"):
        r = client.get(ui_path)
        assert r.status_code == 200, f"Expected 200 for {ui_path}, got {r.status_code}"
        cc = (r.headers.get("cache-control") or "").lower()
        assert "no-store" in cc and "no-cache" in cc, f"Missing no-cache header on {ui_path}: {cc}"
        assert (r.headers.get("pragma") or "").lower() == "no-cache"

    cfg = client.get("/api/config").json()
    assert "gemini_api_key" not in cfg  # never leak raw key in GET

    # Path traversal blocked across all file endpoints
    for bad_path in (
        "/api/bgm/..%2F..%2Fetc%2Fpasswd",
        "/api/logos/..%2Fapp.py",
        "/api/media/..%2Fapp.py",
        "/api/outputs/..%2Fapp.py",
        "/api/jobs/..%2F..%2Fapp.py",
    ):
        r = client.get(bad_path)
        assert r.status_code in (400, 404), f"Expected 400/404 for {bad_path}, got {r.status_code}"

    # Verify default descriptive preset label and v4.2.0/v4.3.x UI markers
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    assert "3단 분할 클린 헤더" in html
    assert "splitCleanHeader" in js
    for marker in (
        "studioModeBar", "tab-insert", "addScriptureOverlay", "addImageOverlay",
        "fullRangeTrack", "energyWaveCanvas", "rangeHandleStart", "rangeHandleEnd", "autoApplyRecPreset",
        "v4.3.3", "./styles.css?v=4.3.3", "./app.js?v=4.3.3", "shutdownBtn", "shutdownServer", "serverStoppedOverlay",
        "installWarnBanner",
    ):
        assert marker in html, f"Missing HTML marker: {marker}"
    for marker in ("worshipLyricCinema", "eventChristmasGold", "normalizeMultilineText", "shutdownServer"):
        assert marker in js, f"Missing JS marker: {marker}"


@pytest.mark.parametrize("layout", ["crop", "blur", "split"])
def test_ffmpeg_real_render_all_layouts(layout):
    job_id = f"tst{layout[:4]}"
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    source_mp4 = job_dir / "source.mp4"
    out_name = f"pytest_{layout}.mp4"
    out_path = OUTPUTS_DIR / out_name
    thumb_path = out_path.with_suffix(".jpg")

    try:
        # Generate 4s 1920x1080 synthetic sermon test video + spoken-band tone
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=4",
                "-f", "lavfi", "-i", "sine=frequency=240:sample_rate=44100:duration=4",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                str(source_mp4),
            ],
            check=True,
        )

        overlay_png = _make_png_data_url(1080, 1920, draw_split=(layout == "split"))
        outro_png = _make_png_data_url(1080, 1920, draw_outro=True) if layout == "split" else None

        req = RenderRequest(
            job_id=job_id,
            start=0.0,
            end=4.0,
            overlay_png=overlay_png,
            outro_png=outro_png,
            layout=layout,
            quality="standard",
            encoder="cpu",
            bgm_file="01_은혜의_새벽_피아노.mp3",
            bgm_volume=0.14,
            bgm_ducking=(layout == "split"),
            outro_enabled=(layout == "split"),
            outro_duration=2.5,
            thumb_time_sec=1.2,
            thumb_clean_no_sub=(layout == "split"),
            sub_bg_mode="box" if layout == "split" else "none",
            sub_pos_y=79.0,
            subtitles=[
                SubtitleLine(start=0.2, end=2.0, text="하나님의 말씀은 영원히 서리라"),
                SubtitleLine(start=2.0, end=3.9, text="끝까지 믿음의 자리를 지키세요"),
            ],
        )

        res = render_short_video(req, output_filename=out_name)
        assert out_path.exists() and out_path.stat().st_size > 20_000
        assert thumb_path.exists() and thumb_path.stat().st_size > 5_000

        # Probe output stream dimensions, codecs, and duration
        probe = json.loads(
            subprocess.check_output(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "stream=codec_name,codec_type,width,height:format=duration",
                    "-of", "json", str(out_path),
                ],
                text=True,
            )
        )
        v_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
        a_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
        assert len(v_streams) == 1 and v_streams[0]["width"] == 1080 and v_streams[0]["height"] == 1920
        assert v_streams[0]["codec_name"] == "h264"
        assert len(a_streams) == 1 and a_streams[0]["codec_name"] == "aac"
        dur = float(probe["format"]["duration"])
        expected = 6.5 if layout == "split" else 4.0
        assert abs(dur - expected) < 0.35, f"Expected ~{expected}s got {dur:.2f}s"
    finally:
        # Clean up test artifacts
        import shutil
        shutil.rmtree(job_dir, ignore_errors=True)
        out_path.unlink(missing_ok=True)
        thumb_path.unlink(missing_ok=True)


def test_desktop_bundling_helpers(tmp_path, monkeypatch):
    import os
    import bin_manager

    # 1. subprocess_kwargs returns dict (with CREATE_NO_WINDOW only on Windows)
    kwargs = bin_manager.subprocess_kwargs()
    assert isinstance(kwargs, dict)
    if bin_manager.platform.system() == "Windows":
        assert "creationflags" in kwargs
    else:
        assert kwargs == {}

    # 2. BIN_DIR takes priority over BUNDLED_BIN_DIR in both search and PATH env
    user_bin = tmp_path / "user_bin"
    bundled_bin = tmp_path / "bundled_bin"
    user_bin.mkdir()
    bundled_bin.mkdir()
    monkeypatch.setattr(bin_manager, "BIN_DIR", user_bin)
    monkeypatch.setattr(bin_manager, "BUNDLED_BIN_DIR", bundled_bin)

    exe_name = bin_manager._exe_name("dummytool")
    bundled_file = bundled_bin / exe_name
    bundled_file.write_text("#!/bin/sh\necho bundled\n", encoding="utf-8")
    bundled_file.chmod(0o755)

    assert bin_manager.find_binary("dummytool") == str(bundled_file)

    user_file = user_bin / exe_name
    user_file.write_text("#!/bin/sh\necho user\n", encoding="utf-8")
    user_file.chmod(0o755)
    assert bin_manager.find_binary("dummytool") == str(user_file)

    env = bin_manager.build_subprocess_env()
    parts = env["PATH"].split(os.pathsep)
    assert parts[0] == str(user_bin)
    assert parts[1] == str(bundled_bin)

    # 3. Frozen yt-dlp fallback uses [sys.executable, "--run-ytdlp"] when no binary found
    monkeypatch.setattr(bin_manager, "find_binary", lambda _name: None)
    monkeypatch.setattr(bin_manager, "IS_FROZEN", True)
    assert bin_manager.get_ytdlp_cmd_prefix() == [sys.executable, "--run-ytdlp"]
    monkeypatch.setattr(bin_manager, "IS_FROZEN", False)
    assert bin_manager.get_ytdlp_cmd_prefix() == [sys.executable, "-m", "yt_dlp"]

    # 4. ensure_dirs() unpacks bundled_bin/*.gz into writable BIN_DIR with +x on POSIX
    import gzip
    import config_manager

    sample_payload = b"#!/bin/sh\necho unpacked\n" + (b"#pad\n" * 260)
    (bundled_bin / "sample.gz").write_bytes(gzip.compress(sample_payload))
    monkeypatch.setattr(config_manager, "USER_CONFIG_DIR", tmp_path / "cfg")
    monkeypatch.setattr(config_manager, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config_manager, "JOBS_DIR", tmp_path / "data" / "jobs")
    monkeypatch.setattr(config_manager, "OUTPUTS_DIR", tmp_path / "data" / "outputs")
    monkeypatch.setattr(config_manager, "BGM_DIR", tmp_path / "data" / "bgm")
    monkeypatch.setattr(config_manager, "LOGOS_DIR", tmp_path / "data" / "logos")
    monkeypatch.setattr(config_manager, "FONTS_DIR", tmp_path / "data" / "fonts")
    monkeypatch.setattr(config_manager, "BIN_DIR", user_bin)
    monkeypatch.setattr(config_manager, "BUNDLED_BIN_DIR", bundled_bin)
    monkeypatch.setattr(config_manager, "BUNDLED_FONTS_DIR", tmp_path / "no_fonts")

    config_manager.ensure_dirs()
    unpacked = user_bin / "sample"
    assert unpacked.is_file()
    assert unpacked.read_bytes() == sample_payload
    assert not (user_bin / ".sample.tmp").exists()
    if bin_manager.platform.system() != "Windows":
        assert os.access(unpacked, os.X_OK)


def test_ensure_dirs_syncs_bundled_binaries_and_install_warnings(tmp_path, monkeypatch):
    import os
    import config_manager

    user_bin = tmp_path / "user_bin"
    bundled_bin = tmp_path / "bundled_bin"
    user_bin.mkdir()
    bundled_bin.mkdir()

    # Seed bundled ffmpeg/ffprobe/deno and a user-updated yt-dlp that should be preserved
    ff_v1 = b"#!/bin/sh\necho ffmpeg-v1\n" + (b"x" * 1500)
    ff_v2 = b"#!/bin/sh\necho ffmpeg-v2-updated\n" + (b"x" * 1800)
    fp_bin = b"#!/bin/sh\necho ffprobe\n" + (b"p" * 1500)
    deno_bin = b"#!/bin/sh\necho deno\n" + (b"d" * 1500)
    yt_bundled = b"#!/bin/sh\necho yt-bundled\n" + (b"b" * 1500)
    yt_user = b"#!/bin/sh\necho yt-user-updated\n" + (b"u" * 2000)

    (bundled_bin / "ffmpeg").write_bytes(ff_v1)
    (bundled_bin / "ffprobe").write_bytes(fp_bin)
    (bundled_bin / "deno").write_bytes(deno_bin)
    (bundled_bin / "yt-dlp").write_bytes(yt_bundled)
    (user_bin / "yt-dlp").write_bytes(yt_user)

    monkeypatch.setattr(config_manager, "USER_CONFIG_DIR", tmp_path / "cfg")
    monkeypatch.setattr(config_manager, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config_manager, "JOBS_DIR", tmp_path / "data" / "jobs")
    monkeypatch.setattr(config_manager, "OUTPUTS_DIR", tmp_path / "data" / "outputs")
    monkeypatch.setattr(config_manager, "BGM_DIR", tmp_path / "data" / "bgm")
    monkeypatch.setattr(config_manager, "LOGOS_DIR", tmp_path / "data" / "logos")
    monkeypatch.setattr(config_manager, "MEDIA_DIR", tmp_path / "data" / "media")
    monkeypatch.setattr(config_manager, "FONTS_DIR", tmp_path / "data" / "fonts")
    monkeypatch.setattr(config_manager, "UPDATES_DIR", tmp_path / "data" / "updates")
    monkeypatch.setattr(config_manager, "BIN_DIR", user_bin)
    monkeypatch.setattr(config_manager, "BUNDLED_BIN_DIR", bundled_bin)
    monkeypatch.setattr(config_manager, "BUNDLED_FONTS_DIR", tmp_path / "no_fonts")

    config_manager.ensure_dirs()
    for name, expected in (("ffmpeg", ff_v1), ("ffprobe", fp_bin), ("deno", deno_bin)):
        dst = user_bin / name
        assert dst.is_file()
        assert dst.read_bytes() == expected
        assert not (user_bin / f".{name}.tmp").exists()
        if config_manager.platform.system() != "Windows":
            assert os.access(dst, os.X_OK)
    # Existing user-updated yt-dlp must NOT be overwritten
    assert (user_bin / "yt-dlp").read_bytes() == yt_user

    # When bundled ffmpeg changes size on upgrade, BIN_DIR/ffmpeg updates automatically
    (bundled_bin / "ffmpeg").write_bytes(ff_v2)
    config_manager.ensure_dirs()
    assert (user_bin / "ffmpeg").read_bytes() == ff_v2

    # Install location warnings (macOS frozen vs safe/non-frozen)
    dmg_w = config_manager.get_install_location_warning(
        exe_path="/Volumes/SermonShortsStudio v4.3.3/SermonShortsStudio.app/Contents/MacOS/SermonShortsStudio",
        system="Darwin",
        is_frozen=True,
    )
    assert dmg_w["warning"] is True and dmg_w["code"] == "macos_dmg"

    tr_w = config_manager.get_install_location_warning(
        exe_path="/private/var/folders/xx/T/AppTranslocation/ABC/d/SermonShortsStudio.app/Contents/MacOS/SermonShortsStudio",
        system="Darwin",
        is_frozen=True,
    )
    assert tr_w["warning"] is True and tr_w["code"] == "macos_translocation"

    trash_w = config_manager.get_install_location_warning(
        exe_path="/Users/test/.Trash/SermonShortsStudio.app/Contents/MacOS/SermonShortsStudio",
        system="Darwin",
        is_frozen=True,
    )
    assert trash_w["warning"] is True and trash_w["code"] == "macos_trash"

    ok_w = config_manager.get_install_location_warning(
        exe_path="/Applications/SermonShortsStudio.app/Contents/MacOS/SermonShortsStudio",
        system="Darwin",
        is_frozen=True,
    )
    assert ok_w["warning"] is False

    non_frozen_w = config_manager.get_install_location_warning(
        exe_path="/Volumes/Test/python3",
        system="Darwin",
        is_frozen=False,
    )
    assert non_frozen_w["warning"] is False

    # Friendly Korean error messages for missing ffmpeg/yt-dlp
    friendly_ff = app_module._friendly_task_error(FileNotFoundError(2, "No such file or directory", "ffmpeg"))
    assert "FFmpeg" in friendly_ff and "Applications" in friendly_ff
    friendly_yt = app_module._friendly_task_error(FileNotFoundError(2, "No such file or directory", "yt-dlp"))
    assert "yt-dlp" in friendly_yt


class _FakeModels:
    def __init__(self, handler):
        self._handler = handler
        self.calls = []

    def generate_content(self, model, contents, config):
        self.calls.append((model, config))
        return self._handler(model, contents, config)


class _FakeGeminiClient:
    def __init__(self, handler):
        self.models = _FakeModels(handler)


class _FakeResp:
    def __init__(self, text='{"ok": true}'):
        self.text = text


def test_gemini_503_retry_and_model_fallback():
    from stt_ai import _call_gemini_safe

    statuses = []
    sleeps = []

    def handler(model, contents, config):
        if model == "gemini-3.5-flash-lite":
            raise RuntimeError("503 UNAVAILABLE. This model is currently experiencing high demand.")
        if model == "gemini-3.6-flash":
            return _FakeResp('{"utterances": []}')
        raise AssertionError(f"Unexpected model {model}")

    client = _FakeGeminiClient(handler)
    resp, used_model = _call_gemini_safe(
        client,
        model="gemini-3.5-flash-lite",
        contents="hello",
        thinking_level="LOW",
        fallback_models=["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"],
        status_cb=statuses.append,
        sleep_fn=sleeps.append,
    )
    assert used_model == "gemini-3.6-flash"
    assert resp.text == '{"utterances": []}'
    # Primary tried 3 times (2 backoff sleeps), then switched to gemini-3.6-flash and succeeded
    assert [m for m, _ in client.models.calls] == [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
    ]
    assert sleeps == [3, 7]
    assert any("자동 재시도" in s for s in statuses)
    assert any("gemini-3.6-flash" in s for s in statuses)


def test_gemini_auth_error_fails_fast():
    from stt_ai import _call_gemini_safe

    sleeps = []

    def handler(model, contents, config):
        raise RuntimeError("401 API_KEY_INVALID: API key not valid")

    client = _FakeGeminiClient(handler)
    with pytest.raises(RuntimeError) as exc_info:
        _call_gemini_safe(
            client,
            model="gemini-3.5-flash-lite",
            contents="hello",
            fallback_models=["gemini-3.5-flash-lite", "gemini-3.6-flash"],
            sleep_fn=sleeps.append,
        )
    assert "API 키가 올바르지 않거나" in str(exc_info.value)
    assert len(client.models.calls) == 1
    assert sleeps == []


def test_gemini_all_503_friendly_korean_error():
    from stt_ai import _call_gemini_safe

    sleeps = []

    def handler(model, contents, config):
        raise RuntimeError("503 UNAVAILABLE. high demand")

    client = _FakeGeminiClient(handler)
    with pytest.raises(RuntimeError) as exc_info:
        _call_gemini_safe(
            client,
            model="gemini-3.5-flash-lite",
            contents="hello",
            fallback_models=["gemini-3.5-flash-lite", "gemini-3.6-flash"],
            sleep_fn=sleeps.append,
        )
    msg = str(exc_info.value)
    assert "503" in msg
    assert "Groq" in msg
    assert "gemini-3.5-flash-lite" in msg and "gemini-3.6-flash" in msg
    assert sleeps == [3, 7, 3]


def test_set_progress_preserves_percent_on_error():
    tid = "test_err_keep_pct"
    app_module.set_progress(tid, status="running", stage="3/4 음성 인식 (gemini)", percent=68.0, message="인식 중")
    app_module.set_progress(tid, status="error", stage="3/4 음성 인식 (gemini) (오류)", percent=None, message="분석 실패", error="boom")
    entry = app_module.PROGRESS[tid]
    assert entry["status"] == "error"
    assert entry["percent"] == 68.0
    assert entry["error"] == "boom"
    app_module.PROGRESS.pop(tid, None)


def test_bgm_catalog_upgrade_merge(tmp_path, monkeypatch):
    import config_manager

    bundle_dir = tmp_path / "bundle"
    bundled_bgm = bundle_dir / "bgm"
    bundled_bgm.mkdir(parents=True)
    (bundled_bgm / "01_a.mp3").write_bytes(b"a" * 1024)
    (bundled_bgm / "07_gugak.mp3").write_bytes(b"g" * 1024)
    (bundled_bgm / "catalog.json").write_text(
        json.dumps([
            {"filename": "01_a.mp3", "title": "A"},
            {"filename": "07_gugak.mp3", "title": "Gugak"},
        ], ensure_ascii=False),
        encoding="utf-8",
    )

    data_dir = tmp_path / "data"
    user_bgm = data_dir / "bgm"
    user_bgm.mkdir(parents=True)
    # Simulate v4.0.1 user having old catalog + custom entry
    (user_bgm / "01_a.mp3").write_bytes(b"old")
    (user_bgm / "custom_user.mp3").write_bytes(b"c" * 1024)
    (user_bgm / "catalog.json").write_text(
        json.dumps([
            {"filename": "01_a.mp3", "title": "Old A"},
            {"filename": "custom_user.mp3", "title": "My Custom"},
        ], ensure_ascii=False),
        encoding="utf-8",
    )

    monkeypatch.setattr(config_manager, "BUNDLE_DIR", bundle_dir)
    monkeypatch.setattr(config_manager, "USER_CONFIG_DIR", tmp_path / "cfg")
    monkeypatch.setattr(config_manager, "DATA_DIR", data_dir)
    monkeypatch.setattr(config_manager, "JOBS_DIR", data_dir / "jobs")
    monkeypatch.setattr(config_manager, "OUTPUTS_DIR", data_dir / "outputs")
    monkeypatch.setattr(config_manager, "BGM_DIR", user_bgm)
    monkeypatch.setattr(config_manager, "LOGOS_DIR", data_dir / "logos")
    monkeypatch.setattr(config_manager, "FONTS_DIR", data_dir / "fonts")
    monkeypatch.setattr(config_manager, "BIN_DIR", data_dir / "bin")
    monkeypatch.setattr(config_manager, "UPDATES_DIR", data_dir / "updates")
    monkeypatch.setattr(config_manager, "BUNDLED_BIN_DIR", tmp_path / "no_bin")
    monkeypatch.setattr(config_manager, "BUNDLED_FONTS_DIR", tmp_path / "no_fonts")

    config_manager.ensure_dirs()
    assert (user_bgm / "07_gugak.mp3").exists()
    assert (user_bgm / "01_a.mp3").read_bytes() == b"old"  # existing MP3 untouched
    merged = json.loads((user_bgm / "catalog.json").read_text(encoding="utf-8"))
    names = [x["filename"] for x in merged]
    assert names == ["01_a.mp3", "07_gugak.mp3", "custom_user.mp3"]


def test_nvenc_probe_resolution_and_refresh(monkeypatch):
    import video_engine

    seen_cmds = []

    class _FakeProc:
        def __init__(self, rc, stderr=""):
            self.returncode = rc
            self.stdout = ""
            self.stderr = stderr

    def fake_run(cmd, **kwargs):
        seen_cmds.append(cmd)
        return _FakeProc(1, "Driver does not support the required nvenc API version. Minimum required Nvidia driver: 551.76")

    monkeypatch.setattr(video_engine.subprocess, "run", fake_run)
    ok, reason = video_engine._probe_single_encoder("ffmpeg", "h264_nvenc")
    assert ok is False
    assert "640x360" in " ".join(seen_cmds[0])
    assert "128x128" not in " ".join(seen_cmds[0])
    assert "NVIDIA 그래픽 드라이버 업데이트 필요" in reason

    monkeypatch.undo()
    client = TestClient(app_module.app)
    r = client.post("/api/encoders/refresh")
    assert r.status_code == 200
    body = r.json()
    assert "encoder_diagnostics" in body
    assert any(e["id"] == "cpu" for e in body["encoders"])


@pytest.mark.parametrize(
    "o_style,o_trans",
    [
        ("gradient", "crossfade"),
        ("card", "slideup"),
        ("splitBand", "zoomin"),
        ("blurOverlay", "crossfade"),
    ],
)
def test_ffmpeg_outro_styles_and_transitions(o_style, o_trans):
    import shutil

    job_id = f"tstout_{o_style[:4]}_{o_trans[:3]}"
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    source_mp4 = job_dir / "source.mp4"
    out_name = f"pytest_{job_id}.mp4"
    out_path = OUTPUTS_DIR / out_name
    thumb_path = out_path.with_suffix(".jpg")
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=4",
                "-f", "lavfi", "-i", "sine=frequency=320:sample_rate=44100:duration=4",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                str(source_mp4),
            ],
            check=True,
        )
        overlay_png = _make_png_data_url(1080, 1920)
        if o_style == "blurOverlay":
            outro_png = _make_png_data_url(1080, 1920, rgba=(15, 23, 42, 145))
        else:
            outro_png = _make_png_data_url(1080, 1920, draw_outro=True)

        req = RenderRequest(
            job_id=job_id,
            start=0.0,
            end=4.0,
            overlay_png=overlay_png,
            outro_png=outro_png,
            layout="crop",
            quality="compact",
            encoder="cpu",
            outro_enabled=True,
            outro_duration=2.5,
            outro_style=o_style,
            outro_transition=o_trans,
            bgm_file="07_산사의_새벽_국악풍.mp3",
            bgm_volume=0.14,
            subtitles=[SubtitleLine(start=0.3, end=3.5, text="아웃트로 전환 테스트 자막")],
        )
        render_short_video(req, output_filename=out_name)
        assert out_path.exists() and out_path.stat().st_size > 20_000
        probe = json.loads(
            subprocess.check_output(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "stream=codec_name,codec_type,width,height:format=duration",
                    "-of", "json", str(out_path),
                ],
                text=True,
            )
        )
        v_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
        assert len(v_streams) == 1 and v_streams[0]["width"] == 1080 and v_streams[0]["height"] == 1920
        dur = float(probe["format"]["duration"])
        assert abs(dur - 6.5) < 0.45, f"{o_style}/{o_trans}: expected ~6.5s got {dur:.2f}s"
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)
        out_path.unlink(missing_ok=True)
        thumb_path.unlink(missing_ok=True)


def test_updater_helpers_and_api(monkeypatch, tmp_path):
    import io as _io
    import updater

    assert updater.parse_semver("v4.3.3") == (4, 3, 3)
    assert updater.parse_semver("4.4") == (4, 4, 0)
    assert updater.is_newer_version("4.4.0", "4.3.3") is True
    assert updater.is_newer_version("4.3.3", "4.3.3") is False
    assert updater.is_newer_version("4.3.2", "4.3.3") is False

    assets = [
        {"name": "SermonShortsStudio_v4.4.0_Windows_Setup.exe", "browser_download_url": "https://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/win.exe", "size": 100 * 1024 * 1024},
        {"name": "SermonShortsStudio_v4.4.0_Mac_AppleSilicon_arm64.dmg", "browser_download_url": "https://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/arm.dmg", "size": 90 * 1024 * 1024},
        {"name": "SermonShortsStudio_v4.4.0_Mac_Intel_x86_64.dmg", "browser_download_url": "https://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/intel.dmg", "size": 95 * 1024 * 1024},
    ]
    assert updater.select_release_asset(assets, "Windows", "AMD64")["name"].endswith(".exe")
    assert "AppleSilicon_arm64" in updater.select_release_asset(assets, "Darwin", "arm64")["name"]
    assert "Intel_x86_64" in updater.select_release_asset(assets, "Darwin", "x86_64")["name"]
    assert updater.select_release_asset(assets, "Linux", "x86_64") is None

    assert updater._is_allowed_asset_url("https://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/win.exe")
    assert not updater._is_allowed_asset_url("https://evil.example.com/malware.exe")
    assert not updater._is_allowed_asset_url("http://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/win.exe")

    fake_payload = json.dumps({
        "tag_name": "v4.4.0",
        "name": "v4.4.0 Release",
        "body": "테스트 릴리즈 노트",
        "html_url": "https://github.com/Roy-Chuu/sermon-shorts-studio/releases/tag/v4.4.0",
        "published_at": "2026-12-25T00:00:00Z",
        "assets": assets,
    }).encode("utf-8")

    class _FakeRespCtx(_io.BytesIO):
        def __init__(self, data: bytes, url: str = ""):
            super().__init__(data)
            self._url = url
            self.headers = {"Content-Length": str(len(data))}
        def geturl(self):
            return self._url
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False

    monkeypatch.setattr(updater.urllib.request, "urlopen", lambda req, timeout=8: _FakeRespCtx(fake_payload))
    client = TestClient(app_module.app)
    res = client.get("/api/update/check").json()
    assert res["ok"] is True
    assert res["update_available"] is True
    assert res["latest_version"] == "4.4.0"
    assert res["current_version"] == "4.3.3"

    # Verify macOS .dmg update sets should_shutdown=True so Applications overwrite won't collide
    dmg_url = "https://github.com/Roy-Chuu/sermon-shorts-studio/releases/download/v4.4.0/arm.dmg"
    dmg_bytes = b"0" * (120 * 1024)
    opened_cmds = []
    monkeypatch.setattr(updater, "UPDATES_DIR", tmp_path / "updates")
    monkeypatch.setattr(updater.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(updater.subprocess, "Popen", lambda cmd, **kw: opened_cmds.append(cmd))
    monkeypatch.setattr(updater.urllib.request, "urlopen", lambda req, timeout=180: _FakeRespCtx(dmg_bytes, dmg_url))
    dmg_res = updater.download_and_launch_update(dmg_url, "SermonShortsStudio_v4.4.0_Mac_AppleSilicon_arm64.dmg")
    assert dmg_res["action"] == "dmg_opened"
    assert dmg_res["should_shutdown"] is True
    assert opened_cmds and opened_cmds[0][0] == "open"


def test_launcher_version_aware_port_reuse(monkeypatch, tmp_path):
    import sys as _sys
    import launcher

    live_exe = tmp_path / "SermonShortsStudio"
    live_exe.write_text("#!/bin/sh\n", encoding="utf-8")
    missing_exe = tmp_path / "DeletedOldApp"

    monkeypatch.setattr(_sys, "executable", str(live_exe))
    monkeypatch.setattr(_sys, "frozen", False, raising=False)

    # 1. Matching version + existing exe -> reuse port without stopping
    stopped_calls = []
    monkeypatch.setattr(
        launcher,
        "_probe_our_server",
        lambda p: {"version": "4.3.3", "pid": 111, "exe": str(live_exe)} if p == 8000 else None,
    )
    monkeypatch.setattr(launcher, "_port_free", lambda p: p != 8000)
    monkeypatch.setattr(launcher, "_stop_stale_server", lambda p, info=None: (stopped_calls.append((p, info)), True)[1])
    assert launcher.find_or_reuse_port(8000, expected_version="4.3.3") == (8000, True)
    assert stopped_calls == []

    # 2. Mismatched old version (4.0.0 vs 4.3.3) -> stop stale server and reclaim 8000
    stopped_calls.clear()
    monkeypatch.setattr(
        launcher,
        "_probe_our_server",
        lambda p: {"version": "4.0.0", "pid": 222, "exe": str(live_exe)} if p == 8000 else None,
    )
    monkeypatch.setattr(launcher, "_stop_stale_server", lambda p, info=None: (stopped_calls.append((p, info)), True)[1])
    assert launcher.find_or_reuse_port(8000, expected_version="4.3.3") == (8000, False)
    assert len(stopped_calls) == 1 and stopped_calls[0][0] == 8000

    # 3. Mismatched old version that fails to stop -> skip 8000 and pick 8001 (never reuse stale)
    stopped_calls.clear()
    monkeypatch.setattr(launcher, "_stop_stale_server", lambda p, info=None: (stopped_calls.append((p, info)), False)[1])
    assert launcher.find_or_reuse_port(8000, expected_version="4.3.3") == (8001, False)
    assert len(stopped_calls) == 1 and stopped_calls[0][0] == 8000

    # 4. Same version but deleted exe path -> stop stale zombie and reclaim 8000
    stopped_calls.clear()
    monkeypatch.setattr(
        launcher,
        "_probe_our_server",
        lambda p: {"version": "4.3.3", "pid": 333, "exe": str(missing_exe)} if p == 8000 else None,
    )
    monkeypatch.setattr(launcher, "_stop_stale_server", lambda p, info=None: (stopped_calls.append((p, info)), True)[1])
    assert launcher.find_or_reuse_port(8000, expected_version="4.3.3") == (8000, False)
    assert len(stopped_calls) == 1 and stopped_calls[0][0] == 8000


def test_media_upload_list_delete_and_security():
    client = TestClient(app_module.app)
    img = Image.new("RGBA", (64, 64), (16, 185, 129, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    up = client.post("/api/upload-media", files={"file": ("pytest_sample.png", buf.getvalue(), "image/png")})
    assert up.status_code == 200
    body = up.json()
    fname = body["filename"]
    assert body["url"] == f"/api/media/{fname}"

    try:
        listed = client.get("/api/media").json()
        assert fname in listed["files"]

        fetched = client.get(f"/api/media/{fname}")
        assert fetched.status_code == 200
        assert fetched.content[:8] == b"\x89PNG\r\n\x1a\n"

        # Reject invalid extension
        bad_ext = client.post("/api/upload-media", files={"file": ("evil.txt", b"hi", "text/plain")})
        assert bad_ext.status_code == 400

        # Block path traversal (Starlette may normalize %2F and return 405 on DELETE)
        for bad in ("/api/media/..%2Fapp.py", "/api/media/..%5Cconfig.json"):
            assert client.get(bad).status_code in (400, 404)
            assert client.delete(bad).status_code in (400, 404, 405)
        with pytest.raises(HTTPException):
            safe_resolve(app_module.MEDIA_DIR, "../app.py")
    finally:
        d = client.delete(f"/api/media/{fname}")
        assert d.status_code == 200
        assert d.json()["ok"] is True

    assert client.get(f"/api/media/{fname}").status_code == 404


def test_direct_edit_skip_ai_upload(tmp_path):
    import shutil
    import time

    src = tmp_path / "worship_4s.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=4",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=4",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k",
            str(src),
        ],
        check=True,
    )
    client = TestClient(app_module.app)
    job_id = None
    try:
        r = client.post(
            "/api/upload-video",
            files={"file": ("worship_test.mp4", src.read_bytes(), "video/mp4")},
            data={
                "church_name": "테스트교회",
                "pastor_name": "찬양팀",
                "min_sec": "30",
                "max_sec": "60",
                "studio_mode": "worship",
                "skip_ai": "true",
            },
        )
        assert r.status_code == 200
        tid = r.json()["task_id"]

        prog = None
        for _ in range(50):
            prog = client.get(f"/api/progress/{tid}").json()
            if prog.get("status") in ("done", "error"):
                break
            time.sleep(0.1)
        assert prog is not None and prog["status"] == "done", f"Unexpected progress: {prog}"
        result = prog["result"]
        job_id = result["job_id"]
        assert result["skip_ai"] is True
        assert result["studio_mode"] == "worship"
        assert len(result["clips"]) == 1
        assert result["clips"][0]["end"] == pytest.approx(4.0, abs=0.4)
    finally:
        if job_id:
            shutil.rmtree(JOBS_DIR / job_id, ignore_errors=True)


def test_caption_ass_hides_and_splits_during_scripture_overlay(tmp_path):
    from video_engine import TimedOverlayItem, build_caption_ass

    ass_path = tmp_path / "split.ass"
    req = RenderRequest(
        job_id="unused",
        start=0.0,
        end=6.0,
        cap_on=True,
        subtitles=[SubtitleLine(start=0.0, end=6.0, text="전체 말씀 구간 테스트 자막")],
        timed_overlays=[
            TimedOverlayItem(
                id="sc1",
                kind="scripture",
                start=2.0,
                end=4.0,
                png_data=_make_png_data_url(1080, 1920, rgba=(15, 23, 42, 255)),
                layer="above_sub",
                fade_sec=0.25,
                hide_captions=True,
            )
        ],
    )
    build_caption_ass(req, ass_path)
    content = ass_path.read_text(encoding="utf-8")
    dlg_lines = [ln for ln in content.splitlines() if ln.startswith("Dialogue:")]
    assert len(dlg_lines) == 2
    assert "0:00:00.00,0:00:02.00" in dlg_lines[0]
    assert "0:00:04.00,0:00:06.00" in dlg_lines[1]


def test_ffmpeg_timed_overlays_scripture_and_image(tmp_path):
    import shutil
    from video_engine import TimedOverlayItem

    job_id = "tstovl"
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    source_mp4 = job_dir / "source.mp4"
    out_name = "pytest_timed_overlays.mp4"
    out_path = OUTPUTS_DIR / out_name
    thumb_path = out_path.with_suffix(".jpg")

    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=red:size=1920x1080:rate=30:duration=5",
                "-f", "lavfi", "-i", "sine=frequency=260:sample_rate=44100:duration=5",
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k",
                str(source_mp4),
            ],
            check=True,
        )

        # Green full-frame image overlay at [1.0, 2.4], below_sub
        green_png = _make_png_data_url(1080, 1920, rgba=(20, 200, 70, 255))
        # Deep navy scripture card at [2.8, 4.4], above_sub, hide_captions=True
        navy_png = _make_png_data_url(1080, 1920, rgba=(12, 22, 58, 255))
        outro_png = _make_png_data_url(1080, 1920, rgba=(15, 23, 42, 160))

        req = RenderRequest(
            job_id=job_id,
            start=0.0,
            end=5.0,
            overlay_png=None,
            outro_png=outro_png,
            layout="crop",
            quality="compact",
            encoder="cpu",
            outro_enabled=True,
            outro_duration=2.0,
            outro_style="blurOverlay",
            outro_transition="crossfade",
            subtitles=[SubtitleLine(start=0.1, end=4.8, text="오버레이 자막 분할 테스트")],
            timed_overlays=[
                TimedOverlayItem(
                    id="img1",
                    kind="image",
                    start=1.0,
                    end=2.4,
                    png_data=green_png,
                    layer="below_sub",
                    fade_sec=0.25,
                    hide_captions=False,
                ),
                TimedOverlayItem(
                    id="sc1",
                    kind="scripture",
                    start=2.8,
                    end=4.4,
                    png_data=navy_png,
                    layer="above_sub",
                    fade_sec=0.25,
                    hide_captions=True,
                ),
            ],
        )
        render_short_video(req, output_filename=out_name)
        assert out_path.exists() and out_path.stat().st_size > 20_000

        probe = json.loads(
            subprocess.check_output(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "stream=codec_name,codec_type,width,height:format=duration",
                    "-of", "json", str(out_path),
                ],
                text=True,
            )
        )
        v_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
        a_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
        assert len(v_streams) == 1 and v_streams[0]["width"] == 1080 and v_streams[0]["height"] == 1920
        assert v_streams[0]["codec_name"] == "h264"
        assert len(a_streams) == 1 and a_streams[0]["codec_name"] == "aac"
        dur = float(probe["format"]["duration"])
        assert abs(dur - 7.0) < 0.45, f"Expected ~7.0s got {dur:.2f}s"

        def _sample_rgb(ts: float):
            frame_png = tmp_path / f"frame_{ts}.png"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", str(ts), "-i", str(out_path),
                    "-frames:v", "1", str(frame_png),
                ],
                check=True,
            )
            im = Image.open(frame_png).convert("RGB")
            return im.getpixel((540, 300))

        r0, g0, b0 = _sample_rgb(0.4)
        assert r0 > 150 and g0 < 80 and b0 < 80, f"t=0.4s expected red base, got {(r0, g0, b0)}"
        r1, g1, b1 = _sample_rgb(1.7)
        assert g1 > 140 and r1 < 80, f"t=1.7s expected green image overlay, got {(r1, g1, b1)}"
        r2, g2, b2 = _sample_rgb(3.6)
        assert b2 > r2 and b2 > g2 and r2 < 60, f"t=3.6s expected deep-navy scripture overlay, got {(r2, g2, b2)}"
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)
        out_path.unlink(missing_ok=True)
        thumb_path.unlink(missing_ok=True)


def test_normalize_multiline_text_fixes_escaped_and_slash_n():
    from stt_ai import normalize_multiline_text

    assert normalize_multiline_text("하나님의 계획을\\n받아들이는 삶") == "하나님의 계획을\n받아들이는 삶"
    assert normalize_multiline_text("하나님의 계획을/n받아들이는 삶") == "하나님의 계획을\n받아들이는 삶"
    assert normalize_multiline_text("A<br/>B<BR>C") == "A\nB\nC"
    assert normalize_multiline_text("https://example.com/news") == "https://example.com/news"
    assert normalize_multiline_text("하나님의 계획을\\n받아들이는 삶", single_line=True) == "하나님의 계획을 받아들이는 삶"
    assert normalize_multiline_text("  첫째줄\\r\\n\\n\\n둘째줄  ") == "첫째줄\n\n둘째줄"


def test_audio_timeline_and_energy_clips_full_coverage(tmp_path):
    from media_analyzer import analyze_audio_timeline, discover_energy_clips
    from stt_ai import MODE_PRESETS_INFO

    # Build 150s synthetic event audio: quiet valleys + 3 distinct loud bursts (early 10-25s, mid 65-80s, loud noisy finale 125-145s)
    src = tmp_path / "event_150s.mp4"
    expr = (
        "0.008*sin(2*PI*220*t)"
        "+if(between(t,10,25),0.45*sin(2*PI*440*t),0)"
        "+if(between(t,65,80),0.50*sin(2*PI*520*t),0)"
        "+if(between(t,125,145),0.70*sin(2*PI*660*t)+0.25*sin(2*PI*1300*t),0)"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=black:size=320x180:rate=5:duration=150",
            "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=8000:d=150",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "64k",
            str(src),
        ],
        check=True,
    )

    tp = analyze_audio_timeline(src)
    assert tp["duration_sec"] == pytest.approx(150.0, abs=1.5)
    assert len(tp["waveform"]) >= 16
    assert all(0 <= v <= 100 for v in tp["waveform"])
    assert len(tp["acts"]) >= 2

    clips = discover_energy_clips(
        tp,
        studio_mode="event",
        min_sec=15,
        max_sec=30,
        max_clips=5,
        video_title="성탄 행사 테스트",
    )
    assert len(clips) >= 3, f"Expected >=3 clips across 150s video, got {len(clips)}: {clips}"
    assert any(c["start"] >= 110 for c in clips), f"Expected finale clip >=110s, got {[c['start'] for c in clips]}"

    valid_event_ids = {pid for pid, _lbl, _d in MODE_PRESETS_INFO["event"]}
    for c in clips:
        assert c["recommended_preset"] in valid_event_ids
        assert c["preset_label"]


def test_storyboard_sheet_generation(tmp_path):
    from media_analyzer import build_storyboard_sheets

    src = tmp_path / "story_12s.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=10:duration=12",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            str(src),
        ],
        check=True,
    )
    sheets = build_storyboard_sheets(src, [1.0, 3.5, 6.5, 9.5], tmp_path / "sheets")
    assert len(sheets) == 1
    p = sheets[0]["path"]
    assert p.exists() and p.stat().st_size > 8_000
    assert p.read_bytes()[:3] == b"\xff\xd8\xff"


def test_multimodal_director_mocked_gemini_and_preset(tmp_path, monkeypatch):
    import media_analyzer

    src = tmp_path / "mm_90s.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=5:duration=90",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=8000:duration=90",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "48k",
            str(src),
        ],
        check=True,
    )

    monkeypatch.setattr(media_analyzer, "get_gemini_client", lambda: object())
    monkeypatch.setattr(media_analyzer, "load_config", lambda: {"gemini_model": "gemini-3.5-flash-lite", "gemini_thinking_level": "LOW"})
    monkeypatch.setattr(media_analyzer, "resolve_stt_engine", lambda _cfg: "gemini")

    call_idx = {"n": 0}

    def fake_gemini_safe(client, model, contents, schema=None, thinking_level=None, status_cb=None):
        call_idx["n"] += 1
        if call_idx["n"] == 1:
            return _FakeResp(json.dumps({
                "event_date": "2026.12.20",
                "program_title": "송년 발표회",
                "scripture_or_theme": "함께 드리는 축제",
                "acts": [
                    {"start_sec": 0, "end_sec": 40, "title": "유치부 워십", "mood": "따뜻함"},
                    {"start_sec": 45, "end_sec": 90, "title": "청년부 피날레", "mood": "신남"},
                ],
                "clips": [
                    {
                        "start_sec": 5,
                        "end_sec": 35,
                        "act_name": "유치부 워십",
                        "badge": "오프닝 무대",
                        "title": "아이들의 첫 번째\\n{c}성탄 찬양{/c}",
                        "reason": "밝은 오프닝 장면",
                        "recommended_preset": "eventChristmasGold",
                        "preset_reason": "따뜻한 성탄 분위기",
                    },
                    {
                        "start_sec": 52,
                        "end_sec": 85,
                        "act_name": "청년부 피날레",
                        "badge": "청년부 특별 무대",
                        "title": "뜨거운 반전/n{c}피날레 랩 무대{/c}",
                        "reason": "가장 에너지가 폭발하는 후반 하이라이트",
                        "recommended_preset": "eventFestivalPop",
                        "preset_reason": "신나는 청년부 랩 퍼포먼스",
                    },
                ],
            }, ensure_ascii=False)), "gemini-3.5-flash-lite"
        # Simulate instrumental/silent response for clip #1, speech for clip #2
        if call_idx["n"] == 2:
            return _FakeResp(json.dumps({"utterances": []})), "gemini-3.5-flash-lite"
        return _FakeResp(json.dumps({"utterances": [{"start_sec": 1.0, "end_sec": 4.0, "text": "함께 기뻐하며 외쳐요"}]})), "gemini-3.5-flash-lite"

    monkeypatch.setattr(media_analyzer, "_call_gemini_safe", fake_gemini_safe)
    res = media_analyzer.analyze_multimodal_highlights(
        source_mp4=src,
        video_title="테스트 행사",
        studio_mode="event",
        min_sec=15,
        max_sec=40,
    )
    assert res["analysis_engine"] == "multimodal"
    assert len(res["clips"]) == 2
    assert len(res["acts"]) == 2
    assert res["timeline_profile"]["waveform"]
    assert res["clips"][0]["title"] == "아이들의 첫 번째\n{c}성탄 찬양{/c}"
    assert "\\n" not in res["clips"][0]["title"]
    assert res["clips"][1]["title"] == "뜨거운 반전\n{c}피날레 랩 무대{/c}"
    assert "/n" not in res["clips"][1]["title"]
    assert res["clips"][1]["recommended_preset"] == "eventFestivalPop"
    assert res["clips"][0]["subtitles"] == []
    assert len(res["clips"][1]["subtitles"]) == 1


def test_job_timeline_endpoint_and_direct_edit_multiclip(tmp_path):
    import shutil
    import time

    src = tmp_path / "event_up.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=10:duration=8",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=8000:duration=8",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "64k",
            str(src),
        ],
        check=True,
    )
    client = TestClient(app_module.app)
    job_id = None
    try:
        r = client.post(
            "/api/upload-video",
            files={"file": ("festival_test.mp4", src.read_bytes(), "video/mp4")},
            data={
                "church_name": "테스트교회",
                "pastor_name": "청년부",
                "min_sec": "15",
                "max_sec": "40",
                "studio_mode": "event",
                "skip_ai": "true",
            },
        )
        assert r.status_code == 200
        tid = r.json()["task_id"]
        prog = None
        for _ in range(60):
            prog = client.get(f"/api/progress/{tid}").json()
            if prog.get("status") in ("done", "error"):
                break
            time.sleep(0.1)
        assert prog is not None and prog["status"] == "done", f"Unexpected progress: {prog}"
        result = prog["result"]
        job_id = result["job_id"]
        assert result["timeline_profile"]["waveform"]
        assert result["acts"]
        assert len(result["clips"]) >= 1
        assert result["clips"][0]["recommended_preset"]

        tl = client.get(f"/api/jobs/{job_id}/timeline")
        assert tl.status_code == 200
        body = tl.json()
        assert body["waveform"]
        assert body["acts"]
        assert body["duration_sec"] == pytest.approx(8.0, abs=0.8)
    finally:
        if job_id:
            shutil.rmtree(JOBS_DIR / job_id, ignore_errors=True)


def _make_synthetic_sermon_segments(count: int = 300, seg_dur: float = 8.0):
    segs = []
    for i in range(count):
        st = round(i * seg_dur, 2)
        en = round((i + 1) * seg_dur, 2)
        segs.append({
            "id": i,
            "start": st,
            "end": en,
            "text": f"오늘 함께 나누는 {i + 1}번째 은혜의 말씀은 하나님께서 끝까지 동행하신다는 약속입니다.",
            "raw_text": f"오늘 함께 나누는 {i + 1}번째 은혜의 말씀은 하나님께서 끝까지 동행하신다는 약속입니다.",
        })
    return segs


def test_sermon_recommend_resolves_seconds_as_seg_id_without_front_collapse(monkeypatch):
    import stt_ai

    segs = _make_synthetic_sermon_segments(count=300, seg_dur=8.0)  # 0..2400s, max_id=299
    monkeypatch.setattr(stt_ai, "get_gemini_client", lambda: object())
    monkeypatch.setattr(stt_ai, "load_config", lambda: {"gemini_model": "gemini-3.5-flash-lite", "gemini_thinking_level": "LOW"})

    calls = []

    def fake_call(client, model, contents, schema=None, thinking_level=None, **kw):
        calls.append((contents, thinking_level))
        # Simulate Gemini outputting seconds (>299) instead of seg_id
        payload = {
            "sermon_date": "2026.12.27",
            "scripture": "시편 23:1-6",
            "sermon_title": "여호와는 나의 목자",
            "clips": [
                {"zone": 1, "badge": "본문 서론", "title": "두려움 없는 {c}시작{/c}", "reason": "r1", "start_seg_id": 320, "end_seg_id": 370, "recommended_preset": "splitCleanHeader"},
                {"zone": 2, "badge": "전개 1", "title": "푸른 풀밭의 {c}위로{/c}", "reason": "r2", "start_seg_id": 820, "end_seg_id": 870, "recommended_preset": "coralBadge"},
                {"zone": 3, "badge": "핵심 전개", "title": "사망의 골짜기 {c}동행{/c}", "reason": "r3", "start_seg_id": 1300, "end_seg_id": 1350, "recommended_preset": "forestSerif"},
                {"zone": 4, "badge": "클라이맥스", "title": "주의 지팡이와 {c}막대기{/c}", "reason": "r4", "start_seg_id": 1760, "end_seg_id": 1810, "recommended_preset": "yellowImpact"},
                {"zone": 5, "badge": "결론", "title": "영원한 집의 {c}소망{/c}", "reason": "r5", "start_seg_id": 2180, "end_seg_id": 2230, "recommended_preset": "navyClassic"},
            ],
            "corrections": [],
        }
        return _FakeResp(json.dumps(payload, ensure_ascii=False)), model

    monkeypatch.setattr(stt_ai, "_call_gemini_safe", fake_call)
    res = stt_ai.recommend_clips_with_gemini(
        video_title="주일 설교 테스트",
        raw_segments=segs,
        min_sec=40,
        max_sec=80,
        studio_mode="sermon",
    )
    clips = res["clips"]
    assert len(clips) == 5
    # Verify NONE collapsed to 00:00 and timestamps match approximate seconds
    assert clips[0]["start"] == pytest.approx(320.0, abs=16.0)
    assert clips[-1]["end"] > 2000.0
    assert [c["start"] for c in clips] == sorted(c["start"] for c in clips)
    # Thinking level promoted from LOW to MEDIUM for long sermons (>=80 segs)
    assert calls[0][1] == "MEDIUM"
    assert len(calls) == 1


def test_sermon_recommend_front_clustering_triggers_zoned_retry(monkeypatch):
    import stt_ai

    segs = _make_synthetic_sermon_segments(count=300, seg_dur=8.0)  # 0..2400s
    monkeypatch.setattr(stt_ai, "get_gemini_client", lambda: object())
    monkeypatch.setattr(stt_ai, "load_config", lambda: {"gemini_model": "gemini-3.5-flash-lite", "gemini_thinking_level": "LOW"})

    prompts = []

    def fake_call(client, model, contents, schema=None, thinking_level=None, **kw):
        prompts.append(contents)
        if len(prompts) == 1:
            # All 5 clips front-clustered in 0..180s (seg IDs 0..22)
            payload = {
                "sermon_date": "2026.12.27",
                "scripture": "누가복음 2:1-20",
                "sermon_title": "큰 기쁨의 소식",
                "clips": [
                    {"zone": 1, "badge": "앞1", "title": "인사 {c}하나{/c}", "reason": "r1", "start_seg_id": 0, "end_seg_id": 5},
                    {"zone": 1, "badge": "앞2", "title": "인사 {c}둘{/c}", "reason": "r2", "start_seg_id": 6, "end_seg_id": 11},
                    {"zone": 1, "badge": "앞3", "title": "인사 {c}셋{/c}", "reason": "r3", "start_seg_id": 12, "end_seg_id": 17},
                    {"zone": 1, "badge": "앞4", "title": "인사 {c}넷{/c}", "reason": "r4", "start_seg_id": 18, "end_seg_id": 23},
                    {"zone": 1, "badge": "앞5", "title": "인사 {c}다섯{/c}", "reason": "r5", "start_seg_id": 24, "end_seg_id": 29},
                ],
                "corrections": [],
            }
        else:
            # Retry properly spreads across all 5 zones
            payload = {
                "sermon_date": "2026.12.27",
                "scripture": "누가복음 2:1-20",
                "sermon_title": "큰 기쁨의 소식",
                "clips": [
                    {"zone": 1, "badge": "서론", "title": "구간1 {c}핵심{/c}", "reason": "z1", "start_seg_id": 15, "end_seg_id": 21},
                    {"zone": 2, "badge": "전개1", "title": "구간2 {c}핵심{/c}", "reason": "z2", "start_seg_id": 75, "end_seg_id": 81},
                    {"zone": 3, "badge": "중반", "title": "구간3 {c}핵심{/c}", "reason": "z3", "start_seg_id": 135, "end_seg_id": 141},
                    {"zone": 4, "badge": "중후반", "title": "구간4 {c}핵심{/c}", "reason": "z4", "start_seg_id": 195, "end_seg_id": 201},
                    {"zone": 5, "badge": "결론", "title": "구간5 {c}핵심{/c}", "reason": "z5", "start_seg_id": 255, "end_seg_id": 261},
                ],
                "corrections": [],
            }
        return _FakeResp(json.dumps(payload, ensure_ascii=False)), model

    monkeypatch.setattr(stt_ai, "_call_gemini_safe", fake_call)
    res = stt_ai.recommend_clips_with_gemini(
        video_title="성탄 주일 설교",
        raw_segments=segs,
        min_sec=40,
        max_sec=80,
        studio_mode="sermon",
    )

    assert len(prompts) == 2
    # Check 1st prompt formatting (#id [mm:ss] + 5 zone banners, no raw float seconds)
    for zn in range(1, 6):
        assert f"=== [구간 {zn}/5:" in prompts[0]
    assert "#0 [00:00]" in prompts[0]
    assert "(0.0s~8.0s)" not in prompts[0]
    # Check 2nd prompt has strict zone mandate
    assert "강제 구간 배정" in prompts[1]
    assert "구간 5/5" in prompts[1]

    clips = res["clips"]
    assert len(clips) == 5
    assert [c["start"] for c in clips] == sorted(c["start"] for c in clips)
    assert clips[-1]["end"] > 1800.0
    assert sum(1 for c in clips if c["start"] >= 900.0) >= 3
    for i in range(len(clips) - 1):
        assert not stt_ai._clips_overlap(clips[i]["start"], clips[i]["end"], clips[i + 1]["start"], clips[i + 1]["end"])


def test_sermon_recommend_deterministic_rescue_when_both_attempts_front_cluster(monkeypatch):
    import stt_ai

    segs = _make_synthetic_sermon_segments(count=300, seg_dur=8.0)  # 0..2400s
    monkeypatch.setattr(stt_ai, "get_gemini_client", lambda: object())
    monkeypatch.setattr(stt_ai, "load_config", lambda: {"gemini_model": "gemini-3.5-flash-lite", "gemini_thinking_level": "LOW"})

    def fake_always_front(client, model, contents, schema=None, thinking_level=None, **kw):
        payload = {
            "sermon_date": "2026.12.27",
            "scripture": "로마서 8:28",
            "sermon_title": "합력하여 선을 이루시는 하나님",
            "clips": [
                {"zone": 1, "badge": "앞1", "title": "서론 {c}하나{/c}", "reason": "r1", "start_seg_id": 0, "end_seg_id": 5},
                {"zone": 1, "badge": "앞2", "title": "서론 {c}둘{/c}", "reason": "r2", "start_seg_id": 6, "end_seg_id": 11},
                {"zone": 1, "badge": "앞3", "title": "서론 {c}셋{/c}", "reason": "r3", "start_seg_id": 12, "end_seg_id": 17},
                {"zone": 1, "badge": "앞4", "title": "서론 {c}넷{/c}", "reason": "r4", "start_seg_id": 1, "end_seg_id": 6},
                {"zone": 1, "badge": "앞5", "title": "서론 {c}다섯{/c}", "reason": "r5", "start_seg_id": 2, "end_seg_id": 7},
            ],
            "corrections": [],
        }
        return _FakeResp(json.dumps(payload, ensure_ascii=False)), model

    monkeypatch.setattr(stt_ai, "_call_gemini_safe", fake_always_front)
    res = stt_ai.recommend_clips_with_gemini(
        video_title="로마서 강해",
        raw_segments=segs,
        min_sec=40,
        max_sec=80,
        studio_mode="sermon",
    )
    clips = res["clips"]
    assert len(clips) == 5
    assert [c["start"] for c in clips] == sorted(c["start"] for c in clips)
    assert clips[-1]["end"] > 1800.0
    for c in clips:
        assert c["badge"]
        assert c["title"]
        assert c["subtitles"]
        assert c["recommended_preset"]
    for i in range(len(clips) - 1):
        assert not stt_ai._clips_overlap(clips[i]["start"], clips[i]["end"], clips[i + 1]["start"], clips[i + 1]["end"])


def test_reanalyze_truncated_sermon_retriggers_stt(monkeypatch):
    import shutil
    import time

    job_id = "tsttrunc"
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    try:
        (job_dir / "source.mp4").write_bytes(b"fake-mp4")
        stale_cache = job_dir / "stt_cache.json"
        stale_cache.write_text('{"chunks": {"0": []}}', encoding="utf-8")
        (job_dir / "job.json").write_text(
            json.dumps({
                "job_id": job_id,
                "video_title": "잘린 설교 테스트",
                "duration_sec": 2400.0,
                "studio_mode": "sermon",
                "segments": [
                    {"id": 0, "start": 0.0, "end": 60.0, "text": "앞부분 1"},
                    {"id": 1, "start": 60.0, "end": 180.0, "text": "앞부분 2"},
                ],
                "words": [],
                "clips": [],
            }, ensure_ascii=False),
            encoding="utf-8",
        )

        called = {"count": 0}

        def fake_extract(**kwargs):
            called["count"] += 1
            return {
                "job_id": job_id,
                "video_title": "잘린 설교 테스트",
                "duration_sec": 2400.0,
                "studio_mode": "sermon",
                "analysis_engine": "stt_ai",
                "segments": _make_synthetic_sermon_segments(count=10, seg_dur=240.0),
                "clips": [],
                "applied_corrections": 0,
            }

        monkeypatch.setattr(app_module, "_extract_audio_and_transcribe", fake_extract)
        client = TestClient(app_module.app)
        r = client.post(
            f"/api/jobs/{job_id}/reanalyze",
            json={"min_sec": 40, "max_sec": 80, "studio_mode": "sermon"},
        )
        assert r.status_code == 200
        tid = r.json()["task_id"]
        prog = None
        for _ in range(50):
            prog = client.get(f"/api/progress/{tid}").json()
            if prog.get("status") in ("done", "error"):
                break
            time.sleep(0.05)
        assert prog is not None and prog["status"] == "done", f"Unexpected progress: {prog}"
        assert called["count"] == 1
        assert not stale_cache.exists()
    finally:
        shutil.rmtree(job_dir, ignore_errors=True)







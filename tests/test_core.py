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
    assert len(cat) == 6
    for item in cat:
        p = BGM_DIR / item["filename"]
        assert p.exists()
        assert p.stat().st_size > 100_000
    rec = recommend_bgm_volume_for_loudnorm(BGM_DIR / cat[0]["filename"], voice_loudnorm=True)
    assert 4 <= rec["recommended_volume_pct"] <= 38
    assert rec["bgm_db"] is not None


def test_api_endpoints_and_security():
    client = TestClient(app_module.app)
    assert client.get("/api/health").json()["ok"] is True

    sys_info = client.get("/api/system-info").json()
    assert "encoders" in sys_info and "engines" in sys_info

    bgm = client.get("/api/bgm-list").json()
    assert len(bgm["tracks"]) == 6

    cfg = client.get("/api/config").json()
    assert "gemini_api_key" not in cfg  # never leak raw key in GET

    # Path traversal blocked across all file endpoints
    for bad_path in (
        "/api/bgm/..%2F..%2Fetc%2Fpasswd",
        "/api/logos/..%2Fapp.py",
        "/api/outputs/..%2Fapp.py",
        "/api/jobs/..%2F..%2Fapp.py",
    ):
        r = client.get(bad_path)
        assert r.status_code in (400, 404), f"Expected 400/404 for {bad_path}, got {r.status_code}"

    # Verify default descriptive preset label is present in UI
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    assert "3단 분할 클린 헤더" in html
    assert "splitCleanHeader" in js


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




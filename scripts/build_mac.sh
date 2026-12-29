#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

APP_VERSION="${APP_VERSION:-4.3.2}"
ARCH="$(uname -m)"
if [[ -z "${ARCH_LABEL:-}" ]]; then
  if [[ "$ARCH" == "arm64" ]]; then
    ARCH_LABEL="AppleSilicon_arm64"
  else
    ARCH_LABEL="Intel_x86_64"
  fi
fi

echo "=================================================="
echo "  설교 숏츠 스튜디오 v${APP_VERSION} — macOS (${ARCH_LABEL}) 빌드"
echo "=================================================="

python3 -m pip install --upgrade pip pyinstaller
python3 -m pip install -r requirements.txt

python3 scripts/fetch_bundle_assets.py

rm -rf build dist
mkdir -p build release

# Stage binaries: keep yt-dlp as opaque .gz so PyInstaller's macOS BUNDLE signing
# does not corrupt yt-dlp_macos's appended PyInstaller PKG archive on Intel x86_64.
mkdir -p build/mac_bundled_bin
cp bundle_assets/bin/ffmpeg bundle_assets/bin/ffprobe bundle_assets/bin/deno build/mac_bundled_bin/
gzip -c bundle_assets/bin/yt-dlp > build/mac_bundled_bin/yt-dlp.gz

# Generate macOS .icns icon from 1024x1024 PNG
ICONSET="build/app_icon.iconset"
mkdir -p "$ICONSET"
sips -z 16 16     assets/app_icon.png --out "$ICONSET/icon_16x16.png" >/dev/null
sips -z 32 32     assets/app_icon.png --out "$ICONSET/icon_16x16@2x.png" >/dev/null
sips -z 32 32     assets/app_icon.png --out "$ICONSET/icon_32x32.png" >/dev/null
sips -z 64 64     assets/app_icon.png --out "$ICONSET/icon_32x32@2x.png" >/dev/null
sips -z 128 128   assets/app_icon.png --out "$ICONSET/icon_128x128.png" >/dev/null
sips -z 256 256   assets/app_icon.png --out "$ICONSET/icon_128x128@2x.png" >/dev/null
sips -z 256 256   assets/app_icon.png --out "$ICONSET/icon_256x256.png" >/dev/null
sips -z 512 512   assets/app_icon.png --out "$ICONSET/icon_256x256@2x.png" >/dev/null
sips -z 512 512   assets/app_icon.png --out "$ICONSET/icon_512x512.png" >/dev/null
sips -z 1024 1024 assets/app_icon.png --out "$ICONSET/icon_512x512@2x.png" >/dev/null
iconutil -c icns "$ICONSET" -o build/app_icon.icns

pyinstaller --noconfirm --onedir --windowed --name "SermonShortsStudio" \
  --icon "build/app_icon.icns" \
  --osx-bundle-identifier "com.sermonshorts.studio" \
  --add-data "static:static" \
  --add-data "bgm:bgm" \
  --add-data "build/mac_bundled_bin:bundled_bin" \
  --add-data "bundle_assets/fonts:bundled_fonts" \
  --collect-all "google.genai" \
  --collect-all "groq" \
  --collect-submodules "uvicorn" \
  --hidden-import "multipart" \
  launcher.py

APP_PATH="dist/SermonShortsStudio.app"
APP_BIN="${APP_PATH}/Contents/MacOS/SermonShortsStudio"

# Ensure bundled binaries keep executable bits inside .app (skip *.gz data files)
find "$APP_PATH" -path "*/bundled_bin/*" -type f ! -name "*.gz" -exec chmod +x {} +

echo "=== 스모크 테스트 실행 (--smoke-test) ==="
"$APP_BIN" --smoke-test

echo "=== 라이브 HTTP 기동 테스트 (port 18765) ==="
"$APP_BIN" --no-browser --port 18765 &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true; wait "$SERVER_PID" 2>/dev/null || true' EXIT

READY=0
for i in $(seq 1 40); do
  if curl -fsS "http://127.0.0.1:18765/api/health" >/dev/null 2>&1; then
    READY=1
    break
  fi
  sleep 0.5
done
if [[ "$READY" -ne 1 ]]; then
  echo "ERROR: Server failed to respond on /api/health within 20s"
  exit 1
fi

curl -fsS "http://127.0.0.1:18765/api/health" | grep -q "Sermon Shorts Studio"
curl -fsS "http://127.0.0.1:18765/api/system-info" | grep -q "ffmpeg"
curl -fsS "http://127.0.0.1:18765/api/bgm-list" | grep -q "01_"
kill "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
trap - EXIT
echo "=== 라이브 HTTP 테스트 통과 ==="

DMG_OUT="release/SermonShortsStudio_v${APP_VERSION}_Mac_${ARCH_LABEL}.dmg"
rm -rf build/dmg_root "$DMG_OUT"
mkdir -p build/dmg_root
cp -R "$APP_PATH" build/dmg_root/
ln -s /Applications build/dmg_root/Applications

cat > "build/dmg_root/처음_실행_안내.txt" <<'EOF'
==================================================
설교 숏츠 스튜디오 v4.3.2 — macOS 설치 및 처음 실행 안내
==================================================

1. 설치 방법
   - 이 창의 [SermonShortsStudio.app] 아이콘을 [Applications] 폴더로 끌어다 놓으세요.
   - 이후 런치패드 또는 응용 프로그램 폴더에서 [SermonShortsStudio]를 실행하세요.
   - 기존 버전이 실행 중이라면 새 버전을 켜면 자동으로 구버전을 종료하고 최신 버전으로 전환됩니다. (또는 상단 [⏹ 종료] 버튼으로 수동 종료 가능)

2. "확인되지 않은 개발자" / "열 수 없음" 경고가 뜰 때 (macOS Sequoia / 26 포함)
   - 무료 공개 앱이라 Apple 유료 코드 서명이 없어 최초 1회 보안 확인이 뜹니다.
   - 해결 방법:
     ① 경고 창에서 [완료] 또는 [확인]을 눌러 닫습니다.
     ② [시스템 설정] → [개인정보 보호 및 보안]으로 이동해 아래로 스크롤합니다.
     ③ "SermonShortsStudio이(가) 차단됨" 옆의 [그래도 열기] 버튼을 클릭하고 암호를 입력합니다.
     (또는 터미널에 `xattr -dr com.apple.quarantine /Applications/SermonShortsStudio.app` 입력)

3. 무료 AI API 키 1개로 바로 시작하기
   - 앱이 열리면 자동으로 뜨는 [⚙ API 키·엔진 설정] 창에서
     Google AI Studio(https://aistudio.google.com/apikey)에서 무료 발급한
     Gemini API 키(AIza...) 하나만 붙여넣고 [연결 테스트] → [저장]하면 바로 사용할 수 있습니다.
   - FFmpeg, FFprobe, yt-dlp, Deno, Pretendard 한글 폰트, 다양한 장르 BGM 12곡은 모두 기본 내장되어 있습니다!
EOF

for attempt in 1 2 3 4 5; do
  if hdiutil create -volname "SermonShortsStudio v${APP_VERSION}" \
    -srcfolder build/dmg_root \
    -ov -format UDZO \
    "$DMG_OUT"; then
    break
  fi
  if [[ "$attempt" -eq 5 ]]; then
    echo "ERROR: hdiutil create failed after 5 attempts"
    exit 1
  fi
  echo "hdiutil busy (attempt $attempt/5), retrying in 3s..."
  sleep 3
done

ls -lh "$DMG_OUT"
echo "완료: $DMG_OUT"

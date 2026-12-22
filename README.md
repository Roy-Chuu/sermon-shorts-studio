# 설교 숏츠 스튜디오 v4

유튜브 설교 링크(또는 로컬 MP4)에서 은혜로운 핵심 5구간을 AI로 추천하고, **1080×1920 세로 숏츠(MP4) + 클린 썸네일(JPG)**을 직접 편집·제작할 수 있는 올인원 스튜디오입니다.

---

## ⬇️ 바로 설치하기 (코딩 · 파이썬 설치 불필요)

👉 **[최신 설치 파일 다운로드 (GitHub Releases)](https://github.com/Roy-Chuu/sermon-shorts-studio/releases/latest)**

모든 설치 파일에는 **FFmpeg · FFprobe · yt-dlp · Deno · Pretendard 한글 폰트 · 저작권 프리 워십 BGM 6곡**이 기본 내장되어 있어, 설치 후 **무료 Gemini API 키 1개**만 넣으면 바로 쓸 수 있습니다.

| 운영체제 | 내려받을 파일 | 대상 기기 |
| --- | --- | --- |
| **Windows** | `SermonShortsStudio_v4.0.1_Windows_Setup.exe` | Windows 10 / 11 (64-bit) |
| **macOS (최신 맥)** | `SermonShortsStudio_v4.0.1_Mac_AppleSilicon_arm64.dmg` | M1 · M2 · M3 · M4 등 Apple Silicon Mac |
| **macOS (구형 인텔 맥)** | `SermonShortsStudio_v4.0.1_Mac_Intel_x86_64.dmg` | 2020년 이전 Intel 프로세서 Mac |

> **내 Mac 확인법**: 화면 왼쪽 위 ** → 이 Mac에 관하여**에서 **칩(Apple M1~M4)**이면 `AppleSilicon_arm64.dmg`, **프로세서(Intel)**이면 `Intel_x86_64.dmg`를 선택하세요.

### 최초 실행 시 보안 경고 안내 (무료 배포 · 유료 코드 서명 없음)
- **Windows (SmartScreen)**: 파란색 *"Windows의 PC 보호"* 창이 뜨면 **추가 정보 → 실행**을 클릭하세요.
- **macOS (Sequoia / 26 포함 Gatekeeper)**:
  1. `.dmg`를 열고 `SermonShortsStudio.app`을 `Applications` 폴더로 끌어다 놓습니다.
  2. 처음 실행 시 *"확인되지 않은 개발자"* / *"열 수 없음"* 경고가 뜨면 창을 닫은 뒤, **시스템 설정 → 개인정보 보호 및 보안** 아래쪽의 **"SermonShortsStudio이(가) 차단됨"** 옆 **[그래도 열기]**를 눌러 암호를 입력하세요.
  3. (대안) 터미널에서 `xattr -dr com.apple.quarantine /Applications/SermonShortsStudio.app`

---

## ✨ v4 핵심 기능

1. **높은 자유도의 Canvas WYSIWYG 다크 스튜디오 UI**
   - `1080×1920` 실시간 캔버스 + 투명 PNG 오버레이 합성으로 **미리보기와 결과물이 100% 일치**
   - **14종 상업적 무료 한글 웹폰트** (프리텐다드, 페이퍼로지, 지마켓산스, 스위트, 검은고딕, 본명조, 마루부리 등)
   - 메인 타이틀 **인라인 부분 강조 툴바** (`{c}`, `{#색상}`, `{big}`, `{sm}`, `{s}`, `{ds}` 이중취소선, `{hl}` 형광펜, `{box}` 반전박스)
   - 캔버스 요소 **직접 마우스/터치 드래그 이동**, 중앙 자석 스냅 가이드, 픽셀 미세 이동 패드
   - **유튜브 숏츠 UI 안전영역 가이드** (우측 버튼 & 하단 채널명 겹침 방지)
   - `Ctrl+Z` / `Ctrl+Y` 실행취소·다시실행(한글 자판 대응), 나만의 스타일 프리셋 저장·백업·복원

2. **8종 기본 스타일 프리셋 (문구·자막 유지, 디자인만 즉시 전환)**
   - **`3단 분할 클린 헤더`** *(기본값)*: 은은한 종이/스톤 질감의 밝은 상단 헤더 + 투톤 강조 타이틀(스틸블루·앰버 + 화이트 외곽선) + 좌측 노란 본문 박스 + 중앙 설교 영상 창 + 하단 딥 네이비 바 + 깔끔한 다크 박스 자막
   - `코랄 뱃지 클래식`, `로즈 에디토리얼`, `감성 명조 묵상형`, `딥 네이비 밴드`, `옐로우 임팩트`, `16:9 블러 액자`, `모던 화이트 미니멀`

3. **직접 작곡한 저작권 프리 워십 BGM 6곡 기본 내장 (`bgm/`)**
   - 모든 곡은 **설교 음성 대역(2.2kHz)을 살짝 비워 둔 전용 마스터링(-18 LUFS / -2dB TP)** 처리
   - `01_은혜의_새벽_피아노.mp3` (묵상·위로·새벽기도, 64 BPM)
   - `02_깊은_기도_앰비언트.mp3` (기도·경배·부드러운 말씀, 58 BPM)
   - `03_소망의_아침_스트링피아노.mp3` (소망·축복·감사, 70 BPM)
   - `04_십자가_묵상_첼로피아노.mp3` (회개·고난·십자가 묵상, 62 BPM)
   - `05_말씀의_확신_시네마틱.mp3` (선포·도전·클라이맥스, 74 BPM)
   - `06_평안한_동행_워십EP.mp3` (청년부·일상 묵상·공감, 68 BPM)
   - 앱 내 **[♪ BGM 단독 듣기]**, **[-16 LUFS 기준 자동 볼륨 추천]**, **오디오 덕킹**, **내 BGM 업로드** 지원

4. **초보자를 위한 1키 / 2키 선택형 API 설정 마법사**
   - **간편 시작 (API 키 1개 — Gemini만)**: [Google AI Studio](https://aistudio.google.com/apikey)에서 무료 발급 (카드 불필요). 5분 청크 음성 인식 + 하이라이트 추천 + 교정까지 키 하나로 해결!
   - **초고속 정밀 모드 (API 키 2개 — Gemini + Groq)**: 1시간 설교를 약 20~30초 만에 단어별(`0.05s`) 초정밀 자막 추출 (2시간 이상 대예배도 자동 분할 처리).
   - **오프라인 로컬 Whisper**도 선택 가능 (`faster-whisper` 설치 시).
   - 앱 내부 **[⚙ API 키·엔진 설정]** 모달에서 발급 바로가기, 3단계 가이드, 무료 연결 테스트, `yt-dlp` 최신 업데이트 지원.

5. **백엔드 안정성 · 보안 · 품질 전면 개선**
   - **자막 뒷부분 증발 버그 완벽 해결**: 단어별 타임스탬프 기반 1~2줄 자연 분할 (`lines[:3]` 절단 제거)
   - **토큰 60~80% 절감 + 교정본 유지**: Gemini가 세그먼트 ID 범위 + 오타가 있는 줄만 선별 교정(`corrections`)하여 반환, **[구간 자막 불러오기]**를 눌러도 교정본 유지
   - **실측 1프레임 GPU 인코더 감지**: 실제 작동하는 NVENC/QSV/AMF/VideoToolbox만 노출
   - **단일 패스 통합 렌더링**: 오버레이 PNG + 자막 ASS + 아웃트로 PNG + 끝까지 끊김 없는 BGM + 비트레이트 상한 화질 프리셋
   - **동일 유튜브 영상 캐시 재사용** + **[AI 재추천]** + **로컬 MP4 직접 업로드** + 작업/결과물 삭제
   - **보안 강화**: 경로 탐색(Path Traversal) 완전 차단, 프론트엔드 전체 HTML 이스케이프(XSS 방지), API 키는 OS 사용자 폴더(`config.json`)에 영구 분리 저장
   - **커스텀/클린 썸네일**: 원하는 재생 프레임을 썸네일로 지정, 자막 없는 클린 썸네일 추출 가능

---

## 🛠️ 개발자용: 소스에서 직접 실행 / 빌드

### 로컬 실행
- **Windows**: `run.bat` 더블클릭
- **macOS / Linux**: `chmod +x run.sh && ./run.sh`

### 설치 파일 직접 빌드
- **Windows**: `scripts\build_win.bat` (Inno Setup 6 설치 시 `release\SermonShortsStudio_v4.0.1_Windows_Setup.exe` 생성)
- **macOS**: `chmod +x scripts/build_mac.sh && ./scripts/build_mac.sh`
- **GitHub Actions 자동 빌드**: GitHub **Actions → Build Windows & macOS Installers → Run workflow** 또는 `git tag v4.0.1 && git push origin v4.0.1`

---

## 🔐 보안 · 라이선스 안내
- 실제 API 키가 담긴 `.env`나 `config.json` 파일은 절대 GitHub나 공개 폴더에 올리지 마세요.
- 본 프로그램은 [MIT License](LICENSE)로 배포되며, 함께 내장된 오픈소스(FFmpeg, yt-dlp, Deno, Pretendard) 고지는 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)를 참고하세요.

## 📁 영구 데이터 저장 위치 (앱 업데이트 시 유지)
- **Windows**: `%LOCALAPPDATA%\SermonShortsStudio\`
- **macOS**: `~/Library/Application Support/SermonShortsStudio/`
- **Linux**: `~/.local/share/SermonShortsStudio/`

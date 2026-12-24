@echo off
chcp 65001 >nul
cd /d "%~dp0\.."

echo ==================================================
echo   설교 숏츠 스튜디오 v4.3.0 — Windows 빌드 스크립트
echo ==================================================

python -m pip install --upgrade pip pyinstaller
if errorlevel 1 exit /b 1
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

python scripts\fetch_bundle_assets.py
if errorlevel 1 exit /b 1

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if not exist release mkdir release

pyinstaller --noconfirm --onedir --noconsole --name "SermonShortsStudio" ^
  --icon "assets\app_icon.ico" ^
  --add-data "static;static" ^
  --add-data "bgm;bgm" ^
  --add-data "bundle_assets\bin;bundled_bin" ^
  --add-data "bundle_assets\fonts;bundled_fonts" ^
  --collect-all "google.genai" ^
  --collect-all "groq" ^
  --collect-submodules "uvicorn" ^
  --hidden-import "multipart" ^
  launcher.py
if errorlevel 1 exit /b 1

echo 스모크 테스트 실행 중...
dist\SermonShortsStudio\SermonShortsStudio.exe --smoke-test
if errorlevel 1 exit /b 1

where iscc >nul 2>&1
if not errorlevel 1 (
  echo Inno Setup 6으로 설치 마법사(.exe) 생성 중...
  iscc "scripts\installer_win.iss"
  if errorlevel 1 exit /b 1
  echo 완료: release\SermonShortsStudio_v4.3.0_Windows_Setup.exe
) else (
  echo [안내] Inno Setup 6이 없어 포터블 폴더로 생성되었습니다: dist\SermonShortsStudio\
)

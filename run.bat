@echo off
chcp 65001 >nul
title 설교 숏츠 스튜디오 v4
cd /d "%~dp0"

echo ==================================================
echo   설교 숏츠 스튜디오 v4 자동 실행기 (Windows)
echo ==================================================
echo.

REM 1. Python 확인
set "PY_CMD="
where py >nul 2>&1 && (
  py -3.12 --version >nul 2>&1 && set "PY_CMD=py -3.12"
)
if "%PY_CMD%"=="" (
  where python >nul 2>&1 && set "PY_CMD=python"
)
if "%PY_CMD%"=="" (
  echo [안내] Python 3.12를 설치합니다...
  winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
  echo 설치 후 이 창을 닫고 run.bat을 다시 실행해 주세요.
  pause
  exit /b
)

REM 2. 가상환경 생성
if not exist ".venv" (
  echo [준비] 전용 가상환경(.venv)을 만드는 중...
  %PY_CMD% -m venv .venv
)
call ".venv\Scripts\activate.bat"

REM 3. requirements.txt 변경 시에만 패키지 설치 (빠른 재실행)
set "HASH_FILE=.venv\.req_hash"
for /f %%H in ('certutil -hashfile requirements.txt SHA256 ^| findstr /v "SHA256" ^| findstr /v "CertUtil"') do set "CUR_HASH=%%H"
set "OLD_HASH="
if exist "%HASH_FILE%" set /p OLD_HASH=<"%HASH_FILE%"

if not "%CUR_HASH%"=="%OLD_HASH%" (
  echo [준비] 필요한 패키지를 설치/업데이트하는 중...
  python -m pip install -q --upgrade pip
  python -m pip install -q -r requirements.txt
  echo %CUR_HASH%>"%HASH_FILE%"
)

echo.
echo 서버가 준비되면 브라우저가 자동으로 열립니다...
echo (FFmpeg · API 키는 앱 안 [설정] 화면에서 원클릭으로 설정할 수 있습니다!)
echo (종료하려면 이 창을 닫거나 Ctrl+C를 누르세요)
echo.
python launcher.py
pause

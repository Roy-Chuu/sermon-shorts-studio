#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PY_BIN="${PYTHON:-python3}"
if ! command -v "$PY_BIN" >/dev/null 2>&1; then
  echo "[오류] python3를 찾을 수 없습니다. https://www.python.org/downloads/ 에서 설치해 주세요."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "[준비] 전용 가상환경(.venv)을 만드는 중..."
  "$PY_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
source ".venv/bin/activate"

CUR_HASH="$(shasum -a 256 requirements.txt 2>/dev/null || sha256sum requirements.txt | awk '{print $1}')"
CUR_HASH="$(echo "$CUR_HASH" | awk '{print $1}')"
OLD_HASH="$(cat .venv/.req_hash 2>/dev/null || true)"

if [ "$CUR_HASH" != "$OLD_HASH" ]; then
  echo "[준비] 필요한 패키지를 설치/업데이트하는 중..."
  python -m pip install -q --upgrade pip
  python -m pip install -q -r requirements.txt
  echo "$CUR_HASH" > .venv/.req_hash
fi

echo "설교 숏츠 스튜디오 v4를 시작합니다..."
exec python launcher.py

#!/usr/bin/env bash
set -euo pipefail

# 로컬에 이미 존재하는 Phase 4 산출물(phase4_data/)을 data/로 복사합니다.
# 주의: data/raw, data/processed의 대용량 파일은 GitHub에 커밋하지 않습니다(.gitignore).

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

SRC_RAW="${ROOT_DIR}/phase4_data/raw"
SRC_PROCESSED="${ROOT_DIR}/phase4_data/processed"

DST_RAW="${ROOT_DIR}/data/raw"
DST_PROCESSED="${ROOT_DIR}/data/processed"

mkdir -p "${DST_RAW}" "${DST_PROCESSED}"

if [[ ! -d "${SRC_RAW}" || ! -d "${SRC_PROCESSED}" ]]; then
  echo "[ERROR] phase4_data/raw 또는 phase4_data/processed가 없습니다."
  echo "        먼저 Phase 4 전처리 산출물을 준비하거나, scripts/repro/01_fetch_petitions_raw.py + 02_preprocess_petitions.py를 실행하세요."
  exit 1
fi

echo "[INFO] Copying raw..."
rsync -av --progress "${SRC_RAW}/" "${DST_RAW}/"

echo "[INFO] Copying processed..."
rsync -av --progress "${SRC_PROCESSED}/" "${DST_PROCESSED}/"

echo "[OK] Copied."
echo "[NOTE] GitHub 공개 시 data/raw, data/processed는 커밋 금지(.gitignore)."


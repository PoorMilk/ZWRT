#!/usr/bin/env bash
set -euo pipefail

# Stage compiled firmware images as flat, fixed-name files per device (+ Wi-Fi driver variant):
#   zwrt-<slug>[-mt76]-sysupgrade.bin / zwrt-<slug>[-mt76]-initramfs.itb
#
# Usage:
#   collect-artifacts.sh <zwrt_dir> <out_dir> <job_id> <profiles_csv> <wifi_mode> <zwrt_sha> <kernel_ver>

ZWRT_DIR="${1:?Missing zwrt_dir}"
OUT_DIR="${2:?Missing out_dir}"
JOB_ID="${3:?Missing job_id}"
PROFILES_CSV="${4:?Missing profiles_csv}"
WIFI_MODE="${5:?Missing wifi_mode}"
ZWRT_SHA="${6:?Missing zwrt_sha}"
KERNEL_VER="${7:?Missing kernel_ver}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

python3 "${SCRIPT_DIR}/pack-firmware.py" \
  --zwrt-dir "$ZWRT_DIR" \
  --out-dir "$OUT_DIR" \
  --devices "${REPO_ROOT}/configs/devices.json" \
  --job-id "$JOB_ID" \
  --profiles "$PROFILES_CSV" \
  --wifi "$WIFI_MODE" \
  --zwrt-sha "$ZWRT_SHA" \
  --kernel-ver "$KERNEL_VER"

echo "=== Output bundles for job '${JOB_ID}' ==="
ls -lh "$OUT_DIR"

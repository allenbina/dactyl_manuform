#!/usr/bin/env bash
# Build both UF2s in Docker. Source and object files live in the vial-qmk-src volume.
# Usage (Git Bash, Docker Desktop running): tools/build.sh
set -euo pipefail
export MSYS_NO_PATHCONV=1
repo="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"

docker run --rm -v vial-qmk-src:/src -v "$repo:/repo" ghcr.io/qmk/qmk_cli:latest bash -c '
set -euo pipefail
git config --global --add safe.directory "*"
if [ ! -d /src/vial-qmk/.git ]; then
    git clone -q --depth 1 https://github.com/vial-kb/vial-qmk.git /src/vial-qmk
fi
cd /src/vial-qmk
git submodule update --init --depth 1 lib/chibios lib/chibios-contrib lib/pico-sdk lib/printf
rm -rf keyboards/dactyl_manuform_custom
cp -r /repo/vial_qmk_firmware/keyboards/dactyl_manuform_custom keyboards/
for side in left right; do
    rm -rf .build
    make -j"$(nproc)" dactyl_manuform_custom:vial EXTRAFLAGS=-DINIT_EE_HANDS_${side^^}
    cp .build/dactyl_manuform_custom_vial.uf2 /repo/dactyl_manuform_custom_vial_${side}.uf2
done
'

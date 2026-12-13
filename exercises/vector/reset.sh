#!/usr/bin/env bash
# Reset the personal workspace: wipe work/, copy fresh problems + CMake files,
# and configure the build under work/build.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$ROOT/work"
PROBLEMS="$ROOT/problems"

mkdir -p "$WORK"

# Keep work/.gitignore so personal solutions stay untracked.
find "$WORK" -mindepth 1 -maxdepth 1 ! -name '.gitignore' -exec rm -rf {} +

# Copy exercise skeletons and the work CMake project.
cp -a "$PROBLEMS"/. "$WORK"/

cmake -S "$WORK" -B "$WORK/build" -DCMAKE_BUILD_TYPE=Debug

printf '\nWorkspace reset.\n'
printf 'Build:\n  cmake --build %s/build -j\n' "$WORK"
printf 'Test:\n  ctest --test-dir %s/build --output-on-failure\n' "$WORK"

#!/usr/bin/env bash
# Build and run all reference solutions with sanitizers.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CXX="${CXX:-g++}"
OUT="${TMPDIR:-/tmp}/vector-exercise-solutions"
mkdir -p "$OUT"

for src in "$ROOT"/solutions/*.cpp; do
    name="$(basename "$src" .cpp)"
    echo "== $name =="
    "$CXX" -std=c++20 -Wall -Wextra -Wpedantic -Werror \
        -fsanitize=address,undefined "$src" -o "$OUT/$name"
    "$OUT/$name"
done

echo "all solutions passed"

#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for source in tests/test_drive.cpp examples/replay.cpp; do
    "${CXX:-c++}" -std=c++17 -Wall -Wextra -Wpedantic -Werror -Iinclude "$source" -o "$tmp/program"
    "$tmp/program"
done

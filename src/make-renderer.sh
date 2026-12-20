#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
xcrun clang++ -std=c++20 -O3 -fobjc-arc -Wno-deprecated-declarations -Wno-unqualified-std-cast-call -framework Foundation -framework Metal src/frame.mm -o build/render

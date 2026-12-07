#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.." 
mkdir -p build
g++ -std=c++17 -Wall -Wextra -Wshadow -O2 -shared -fPIC -I sim sim/capi.cxx -o build/libreactor.so
echo "built build/libreactor.so"
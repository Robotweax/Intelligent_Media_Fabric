#!/usr/bin/env bash
# All live SRT jobs consume the installed ABI and run the complete Telemetry suite.
set -euo pipefail

prefix="$SRT_BUILD/stage"
cmake -S "$SRT_SOURCE" -B "$SRT_BUILD" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$prefix" \
  -DCMAKE_INSTALL_LIBDIR=lib \
  -DBUILD_SHARED_LIBS=ON \
  -DROBOTWEAX_SRT_CRYPTO_BACKEND=openssl \
  -DROBOTWEAX_SRT_ENABLE_PQC=OFF \
  -DROBOTWEAX_SRT_BUILD_TESTS=OFF \
  -DROBOTWEAX_SRT_BUILD_BENCHMARKS=OFF \
  -DROBOTWEAX_SRT_BUILD_TOOLS=OFF
cmake --build "$SRT_BUILD" --parallel --target robotweax_srt
cmake --install "$SRT_BUILD"

library="$prefix/lib/librobotweax-srt.so"
test "$(pkg-config --modversion "$prefix/lib/pkgconfig/robotweax-srt.pc")" = 1.0.1
test "$library" -ef "$library.1.0.1"
test "$library.1" -ef "$library"

cmake -S "$TELEMETRY_SOURCE" -B "$TELEMETRY_BUILD" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DROBOTWEAX_SRT_TELEMETRY_BUILD_TESTS=ON \
  -DROBOTWEAX_SRT_TELEMETRY_BUILD_PUBLIC_SRT_ADAPTER=ON \
  -DROBOTWEAX_SRT_TELEMETRY_SRT_INCLUDE_DIR="$prefix/include/robotweax-srt" \
  -DROBOTWEAX_SRT_TELEMETRY_SRT_LIBRARY="$library" \
  -DROBOTWEAX_SRT_TELEMETRY_RUNTIME_TEST_PROVIDER=robotweax-srt
cmake --build "$TELEMETRY_BUILD" --parallel
export LD_LIBRARY_PATH="$prefix/lib"
peer="$TELEMETRY_BUILD/robotweax_srt_telemetry_public_srt_incident_peer"
resolved="$(ldd "$peer" | awk '$1 == "librobotweax-srt.so.1" {print $3}')"
test "$resolved" -ef "$library"
ctest --test-dir "$TELEMETRY_BUILD" --output-on-failure

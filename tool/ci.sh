#!/usr/bin/env bash
# Every check that must pass before a change is done (doc 08 §7).
# The Dart simulation is the reference the Godot game is checked against.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"

cd "$root/packages/sim_core"
dart pub get >/dev/null
dart format --set-exit-if-changed .
dart analyze --fatal-infos
dart test

# The game ships its own copy of the content; it must match the reference.
diff -r "$root/packages/sim_core/data" "$root/game/data" -x '*.import'
echo "All checks passed."

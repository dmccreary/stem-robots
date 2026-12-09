#!/usr/bin/env bash
# Upload the whole RPM Lab kit onto the Pico's flash filesystem:
# the GC9A01 display driver and fonts in lib/, config.py, and every
# numbered lesson script.
#
# This kit deliberately ships no main.py: the final program
# (09-rpm-gauge.py) spins a motor, so it should only run when a student
# starts it on purpose.
set -e

# "auto" finds the first connected Pico. Set PORT=/dev/cu.usbmodemXXXX to pick one.
PORT=${PORT:-auto}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Uploading to $PORT ..."

mpremote connect "$PORT" fs mkdir :lib >/dev/null 2>&1 || true
for f in "$SCRIPT_DIR"/lib/*.py; do
    name="$(basename "$f")"
    echo "  lib/$name"
    mpremote connect "$PORT" fs cp "$f" ":lib/$name"
done

echo "  config.py"
mpremote connect "$PORT" fs cp "$SCRIPT_DIR/config.py" :config.py

for f in "$SCRIPT_DIR"/[0-9][0-9]-*.py; do
    name="$(basename "$f")"
    echo "  $name"
    mpremote connect "$PORT" fs cp "$f" ":$name"
done

echo
echo "Done. Files now on device:"
mpremote connect "$PORT" fs ls

#!/usr/bin/env bash
# Upload the whole RPM Lab kit onto the Pico's flash filesystem:
# the GC9A01 display driver and fonts in lib/, config.py, and every
# numbered lesson script, plus main.py.
#
# main.py starts demo mode at power-up: it runs 10-pot-speed-display.py,
# so the pot sets the motor speed and the display shows power and RPM.
set -e

# "auto" finds the first connected Pico. Set PORT=/dev/cu.usbmodemXXXX to pick one.
PORT=${PORT:-auto}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# mpremote's "auto" skips a port another program has open and then just says
# "no device found". Thonny is the usual culprit, so check for it first.
if command -v lsof >/dev/null 2>&1; then
    holder=$(lsof -c Python -c Thonny /dev/cu.usbmodem* /dev/ttyACM* 2>/dev/null | awk 'NR>1 {print $2; exit}')
    if [ -n "$holder" ] && ps -o command= -p "$holder" | grep -qi thonny; then
        echo "Thonny is holding the Pico's port. Quit Thonny (Cmd+Q / File > Exit) and run this again."
        exit 1
    fi
fi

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

echo "  main.py (demo mode at power-up)"
mpremote connect "$PORT" fs cp "$SCRIPT_DIR/main.py" :main.py

echo
echo "Done. Files now on device:"
mpremote connect "$PORT" fs ls

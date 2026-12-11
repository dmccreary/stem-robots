#!/usr/bin/env bash
# Upload the whole Thinking Spot Robot kit onto the Maker Pi RP2040's flash
# filesystem: the VL53L0X, NeoPixel and SSD1306 drivers in lib/, config.py,
# every program in this folder, and main.py.
#
# main.py runs at power-up: the robot waits in standby showing the logo and
# the distance, then starts collision avoidance when you hold a hand closer
# than 10 cm to the sensor. Put the robot on the floor before you power it.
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

# This kit's programs aren't numbered yet, so upload every one of them.
# main.py goes last, so the robot never boots into a main.py whose
# config.py or drivers haven't arrived yet.
for f in "$SCRIPT_DIR"/*.py; do
    name="$(basename "$f")"
    [ "$name" = "config.py" ] && continue
    [ "$name" = "main.py" ] && continue
    echo "  $name"
    mpremote connect "$PORT" fs cp "$f" ":$name"
done

echo "  main.py (standby + wave-to-start at power-up)"
mpremote connect "$PORT" fs cp "$SCRIPT_DIR/main.py" :main.py

echo
echo "Done. Files now on device:"
mpremote connect "$PORT" fs ls
mpremote connect "$PORT" fs ls :lib

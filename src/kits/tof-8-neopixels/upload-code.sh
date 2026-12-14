#!/usr/bin/env bash
# Upload the whole Time-of-Flight NeoPixel kit onto the Pico's flash
# filesystem: the VL53L0X driver in lib/, config.py, every numbered
# program, and main.py.
#
# main.py runs by itself at power-up. It starts the hands-free demo in
# 10-demo.py, which cycles through all eight display modes.
#
# It never touches calibration.json on the Pico. That file holds YOUR
# sensor's zero point (written by 07-calibrate-tof-sensor.py), so it
# survives every re-upload.
set -e

# macOS gives the Pico a different port name for each USB jack
# (/dev/cu.usbmodem101, ...14101, ...14401 and so on), so find it instead of
# hard-coding it. To pick one yourself:  PORT=/dev/cu.usbmodemXXXX ./upload-code.sh
if [ -z "$PORT" ]; then
    PORT="$(ls /dev/cu.usbmodem* /dev/ttyACM* 2>/dev/null | head -n 1)"
fi

if [ -z "$PORT" ] || [ ! -e "$PORT" ]; then
    echo "No Pico found."
    echo "Plug the Pico into USB, then check that it shows up:"
    echo "    ls /dev/cu.usbmodem*"
    exit 1
fi

# Only one program can use the Pico's port at a time. Thonny is the usual
# program holding it, so check for it before mpremote gives a confusing error.
if command -v lsof >/dev/null 2>&1; then
    holder=$(lsof "$PORT" 2>/dev/null | awk 'NR>1 {print $2; exit}')
    if [ -n "$holder" ]; then
        if ps -o command= -p "$holder" | grep -qi thonny; then
            echo "Thonny is using the Pico's port. Quit Thonny (Cmd+Q / File > Exit) and run this again."
        else
            echo "Another program (process $holder) is using $PORT. Close it and run this again."
        fi
        exit 1
    fi
fi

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

# main.py goes last, so the Pico never boots into a main.py whose
# config.py or driver hasn't arrived yet.
echo "  main.py (starts the hands-free demo at power-up)"
mpremote connect "$PORT" fs cp "$SCRIPT_DIR/main.py" :main.py

echo
echo "Done. Files now on the Pico:"
mpremote connect "$PORT" fs ls
mpremote connect "$PORT" fs ls :lib

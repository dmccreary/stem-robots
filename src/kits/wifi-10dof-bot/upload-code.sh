#!/usr/bin/env bash
# Upload the WiFi 10-DOF Bot code to the Pico W.
# Override the port with:  PORT=/dev/... ./upload-code.sh
set -e

PORT="${PORT:-$(ls /dev/cu.usbmodem* 2>/dev/null | head -n 1)}"
if [ -z "$PORT" ] || [ ! -e "$PORT" ]; then
    echo "No Pico found. Plug it in, then check: ls /dev/cu.usbmodem*"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_DIR="$SCRIPT_DIR/../../lib"

echo "Uploading to $PORT ..."
mpremote connect "$PORT" fs mkdir :lib >/dev/null 2>&1 || true
for name in ssd1306.py l3gd20.py lsm303dlhc.py bmp180.py VL53L0X.py; do
    mpremote connect "$PORT" fs cp "$LIB_DIR/$name" ":lib/$name"
done
for name in config.py robot.py secrets_template.py main.py; do
    mpremote connect "$PORT" fs cp "$SCRIPT_DIR/$name" ":$name"
done
for f in "$SCRIPT_DIR"/[0-9][0-9]*-*.py; do
    mpremote connect "$PORT" fs cp "$f" ":$(basename "$f")"
done
# Only send secrets.py if you made one here; otherwise the board keeps its own.
if [ -f "$SCRIPT_DIR/secrets.py" ]; then
    mpremote connect "$PORT" fs cp "$SCRIPT_DIR/secrets.py" :secrets.py
fi
echo "Done. Press reset, or run: mpremote connect $PORT run main.py"

# Lesson 13: show the sensor readings on a web page served by the Pico W.
# First copy secrets_template.py to secrets.py and add your Wi-Fi details.
NAME = "13-web-dashboard.py"
VERSION = "1.1"
print("{} v{}".format(NAME, VERSION))

import network
import socket
import time
import config
import secrets
from robot import Sensors, temperature_text

sensors = Sensors()
oled = config.init_display()


def show(line1, line2=""):
    print(line1, line2)
    oled.fill(0)
    oled.text(line1, 0, 16)
    oled.text(line2, 0, 32)
    oled.show()


show("Connecting to", "Wi-Fi...")
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.wifi_ssid, secrets.wifi_pass)
for i in range(30):          # wait up to 30 seconds
    if wlan.isconnected():
        break
    time.sleep(1)
if not wlan.isconnected():
    show("Wi-Fi failed", "check secrets.py")
    raise SystemExit

address = wlan.ifconfig()[0]
server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(1)
show("Browse to:", address)

# The browser reloads this page every 2 seconds.
PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta http-equiv="refresh" content="2">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>10-DOF Bot</title></head><body style="font-family:sans-serif">
<h1>WiFi 10-DOF Bot</h1><table>{}</table></body></html>"""

try:
    while True:
        client, _ = server.accept()
        try:
            client.settimeout(2)
            client.recv(1024)
            rows = "".join("<tr><td>{}</td><td>{}</td></tr>".format(
                               k, temperature_text(v) if k == "temperature"
                               else "{:.1f}".format(v))
                           for k, v in sensors.read().items())
            client.send("HTTP/1.0 200 OK\r\nContent-Type: text/html\r\n\r\n")
            client.sendall(PAGE.format(rows))
        except OSError as error:
            print("Browser error:", error)
        finally:
            client.close()
except KeyboardInterrupt:
    print("Stopped")
finally:
    server.close()

# WiFi 10-DOF Bot

A Raspberry Pi Pico W on a Cytron Robo Pico board, with a 128x64 OLED display
and a 10-DOF sensor. Student guide: `docs/kits/wifi-10dof-bot/index.md`.

## Wiring

| Part | Pin on part | Robo Pico pin |
|------|-------------|---------------|
| Display | SCL / SDA / RES / DC / CS | GP2 / GP3 / GP4 / GP5 / GP6 |
| Display | GND | GND |
| 10-DOF sensor | SDA / SCL | GP16 / GP17 (Grove 4) |

## Files

| File | What it teaches |
|------|-----------------|
| `01-probe.py` | Finding and identifying I2C devices |
| `02-display-test.py` | Drawing on the OLED |
| `03-sensor-stream.py` | Reading the sensor |
| `04-display-sensors.py` | Showing readings on the display |
| `05-motor-test.py` | Driving the motors (press GP20 to start) |
| `06-turn-90-degrees.py` | Feedback control with the gyroscope (press GP20) |
| `07-web-dashboard.py` | A web page served over Wi-Fi |
| `main.py` | Level and compass screen that runs at power-up |
| `robot.py`, `config.py` | Shared code and pin settings |

Upload everything with `./upload-code.sh`. For Wi-Fi, copy
`secrets_template.py` to `secrets.py` and edit it.

## For Instructors and Mentors

- **Screen stays blank:** unplug USB and switch off the battery for 10 seconds,
  then power up again. If it is still blank, reseat the display wires,
  including the power wire.
- **`ENODEV` or `EIO` sensor errors:** check the Grove 4 cable. Also keep
  `MISO_PIN` in `config.py`. Without it, the display takes over GP16, the
  sensor data line.
- **Wi-Fi fails:** the Pico W only joins 2.4 GHz networks. Check the name and
  password in `secrets.py`. School networks with a sign-in page will not work.
- **Turn rate is not zero when still:** this is normal gyroscope bias.
  Lesson 6 measures and subtracts it.
- **Heading looks wrong:** it is not calibrated or tilt-corrected. Motors and
  steel nearby bend the reading.
- **Level dot or turns go the wrong way:** the results depend on how the sensor
  is mounted. Mount it flat, component side up.
- **Motors do not move:** USB power is not enough. Switch on the motor battery.

# Lab 7: Calibrate the Sensor

!!! mascot-welcome "Welcome back, engineer!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    In Lab 6 we saw that a touching finger reads about 26 mm, not 0.
    Let's fix that for good! We'll measure our own sensor's zero point
    and save it right on the Pico.

**Calibration** means measuring how a sensor is off, so a program can
correct for it. Our sensor's **zero point** is the reading it gives
with a finger touching it. Every program after this one subtracts the
zero point from each reading, so touching really means 0 mm.

## What You Need

- The VL53L0X sensor and the NeoPixel strip, both working
- One finger

## What You'll Learn

- What a sensor's zero point is and why every sensor's is different
- How **averaging** a few readings smooths out noise
- How to save a number in a file on the Pico's flash memory

## Step-by-Step

### Step 1: Calibrate

Open `07-calibrate-tof-sensor.py` and press **Run**. A blue bar starts
to fill the strip. You have 10 seconds, until the bar is full.

1. Hold a finger about 10 cm above the sensor.
2. Slowly lower it until it touches the sensor.
3. Keep touching until the bar is full.

The strip flashes **green** when it saves your zero point. It flashes
**red** if your finger never got close enough. If you see red, just run
it again.

### Step 2: Smooth Out the Noise

A single reading can jump around by a few millimeters. If we kept the
very smallest single reading, one unlucky jump could fool us. So the
program averages the last 4 readings and keeps the smallest *average*:

```python
recent.append(raw)
if len(recent) > READINGS_TO_AVERAGE:
    recent.pop(0)   # forget the oldest reading
if len(recent) == READINGS_TO_AVERAGE:
    average = sum(recent) // READINGS_TO_AVERAGE
    if average < smallest:
        smallest = average
```

The list `recent` always holds the 4 newest readings. When a new one
arrives, the oldest one is dropped.

!!! mascot-thinking "Why not just use one reading?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Imagine you measure your height once, but you happened to be
    slouching. Measuring a few times and averaging gives a truer answer.
    Sensors are the same: one reading can be a little off, but the
    average of four is steadier.

### Step 3: Save the Zero Point

```python
with open(config.TOF_CALIBRATION_FILE, "w") as f:
    json.dump({"zero_distance": zero_point}, f)
```

This writes a file called `calibration.json` onto the Pico's **flash
memory**, the storage that keeps your files even when the power is
off. Inside, the file looks like this:

```json
{"zero_distance": 26}
```

**JSON** is a simple text format for saving data. The next labs open
this file and read your zero point back.

!!! mascot-tip "Calibrate once, keep it forever"
    ![Sparky with a tip](../../img/mascot/tip.png){ class="mascot-admonition-img" }
    `upload-code.sh` never touches `calibration.json`, so uploading new
    code won't erase your calibration. You only need to run this lab
    again if you swap in a different sensor.

## Try It Yourself

- Run the calibration twice. Do you get the same zero point both times?
- Run Lab 6 again and compare its lowest reading with your saved zero
  point. How close are they?

## Check Your Understanding

1. What is a sensor's zero point?
2. Why does the program average 4 readings instead of keeping the
   smallest single reading?
3. Where does the program save the zero point, and why doesn't it
   disappear when you unplug the Pico?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/07-calibrate-tof-sensor.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/07-calibrate-tof-sensor.py).

!!! mascot-celebration "Your sensor is calibrated!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You measured your own sensor's error and saved a fix for it. That's
    exactly what engineers do with every real sensor. Now touching means
    zero, and we're ready to show distance with light!

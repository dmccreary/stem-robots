# Lab 2: Find the Sensor

!!! mascot-welcome "Welcome back, engineer!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Real engineers test their wiring before they write the big program.
    In this lab, we run a probe that checks the distance sensor step by
    step and tells us exactly what to fix.

A **probe** is a program that tests hardware instead of doing a job.
This one checks the two I2C wires, looks for the sensor on the bus,
reads the sensor's ID number, and takes one distance reading.

## What You Need

- The VL53L0X sensor wired to the Pico (see the
  [wiring table](index.md#vl53l0x-distance-sensor))
- The kit uploaded to the Pico with `upload-code.sh`

## What You'll Learn

- What an **I2C address** is
- How an **I2C scan** finds every chip on the bus
- How a chip's **ID register** proves what kind of chip it is

## Step-by-Step

### Step 1: Run the Probe

Open `02-probe.py` and press **Run**. The probe prints its checks in
sections. When everything is wired correctly, the end looks like this:

```text
Scan I2C bus 0: SDA = GP12, SCL = GP13
==================================================
Found: 0x29 (41)
OK: the VL53L0X answers at 0x29

==================================================
Chip ID
==================================================
Model ID: 0xEE (a VL53L0X says 0xEE)
Revision: 0x10
OK: this is a VL53L0X

==================================================
One distance reading
==================================================
Raw distance: 8190 mm
(That means nothing is in front of the sensor.)
OK: the sensor is measuring. Next, try 03-buttons-test.py.
```

### Step 2: Understand the Scan

Every chip on an I2C bus has an **address**, a number that works like a
house number on a street. The Pico calls out each address, one at a
time, and lists every chip that answers. A VL53L0X always starts at
address `0x29`, which is 41 in our usual numbers.

```python
i2c = I2C(config.I2C_BUS, sda=Pin(config.I2C_SDA_PIN),
          scl=Pin(config.I2C_SCL_PIN), freq=100000)
found = i2c.scan()   # a list of every address that answered
```

### Step 3: Understand the ID Check

Finding *something* at `0x29` isn't proof that it's our sensor. So the
probe reads a **register**, a small numbered memory slot inside the
chip. Every VL53L0X stores the number `0xEE` in register `0xC0`.

```python
model = i2c.readfrom_mem(config.TOF_I2C_ADDRESS, MODEL_ID_REGISTER, 1)[0]
```

If the answer is `0xEE`, we know for sure the right chip is on the bus.

!!! mascot-thinking "What if the wires are swapped?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    The Pico's I2C hardware can only use GP12 for data and GP13 for
    clock. If the sensor doesn't answer, the probe scans again with the
    two wires' jobs swapped, using a software I2C bus. If the sensor
    answers that time, the probe tells you which wire to move.

### Step 4: Read What the Probe Tells You

If something is wrong, the last section explains it. Here are the
messages you might see:

| Message | What it means |
|---|---|
| a wire is stuck at 0 | A wire is touching GND, or the sensor has no power |
| SDA and SCL wires are swapped | Swap the two wires on the breadboard |
| Something answers, but not at 0x29 | A different chip is on the bus, maybe the wrong sensor |
| No device answered | Check power, ground, and that each wire is pushed all the way in |

## Try It Yourself

- Hold your hand over the sensor and run the probe again. Does the
  one distance reading change?
- Unplug the sensor's SDA wire and run the probe. Which message do you
  get? Then plug it back in.

## Check Your Understanding

1. What is an I2C address? What address does the VL53L0X use?
2. Why does the probe read the model ID register after the scan?
3. What does the probe do if the sensor doesn't answer at first?

## Full Code

The complete program is
[`src/kits/tof-8-neopixels/02-probe.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/tof-8-neopixels/02-probe.py).

!!! mascot-celebration "Sensor found!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You just ran the same kind of test real engineers use when they
    bring up a new circuit board. The sensor is wired, powered, and
    talking. Next up: the buttons!

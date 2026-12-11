# Thinking Spot Bot

A robot that sees with a laser, lights up in color, beeps when it turns,
and shows its thoughts on a tiny screen. In eight short labs, we test
every part of it, one at a time, and then put them all together.

!!! mascot-welcome "Welcome, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    This robot is my cousin! We'll blink its lights, spin its wheels, make
    it sing, and teach it to steer around things on its own.
    Computational thinking is YOUR superpower — let's activate it!

## Summary

The Thinking Spot Bot is a two-wheeled robot built on the Cytron Maker Pi
RP2040 board. It has two motors, two color lights called NeoPixels, a
speaker, five blue status lights, a laser distance sensor, and a small
black-and-white screen. Each lab tests one of those parts with a short
program you type into Thonny. In the last two labs, we combine them into
a robot that waits for you to wave, then drives around without bumping
into things.

## Concepts Covered

This kit covers these concepts:

1. Digital output: turning lights on and off
2. Pulse-width modulation (PWM) for motor power and sound pitch
3. Driving a motor forward and in reverse, and turning by spinning the wheels opposite ways
4. Mixing colors from red, green, and blue light
5. Pitch and frequency
6. The I2C bus and a time-of-flight distance sensor
7. Calibrating a sensor by finding its zero point
8. Drawing text, shapes, and pictures on an OLED screen
9. Collision avoidance: using a sensor to make driving decisions
10. Program state: a robot that remembers whether it is waiting or driving

## Prerequisites

These labs build on the
[Learning MicroPython](https://dmccreary.github.io/learning-micropython/)
course. You'll use ideas from these chapters:

- [Collections, Control Flow, Functions, and Error Handling](https://dmccreary.github.io/learning-micropython/chapters/02-control-flow-functions/) — lists, loops, functions, and `try`
- [MicroPython Environment and Development Tools](https://dmccreary.github.io/learning-micropython/chapters/03-micropython-environment/) — running programs from Thonny
- [Analog Signals, ADC, and Pulse-Width Modulation](https://dmccreary.github.io/learning-micropython/chapters/07-analog-adc-pwm/) — PWM and `duty_u16()`
- [Communication Protocols: I2C, SPI, and UART](https://dmccreary.github.io/learning-micropython/chapters/08-communication-protocols/) — how the sensor and screen talk to the board
- [NeoPixels and Non-Graphical Displays](https://dmccreary.github.io/learning-micropython/chapters/14-neopixels-displays/) — NeoPixel colors
- [OLED Display Setup and Configuration](https://dmccreary.github.io/learning-micropython/chapters/15-oled-setup/) — drawing on a small screen
- [Sound, Music, and Audio Generation](https://dmccreary.github.io/learning-micropython/chapters/18-sound-music-audio/) — playing notes

## Meet Your Robot

<!-- PHOTO NEEDED (Dan): the assembled Thinking Spot Bot from the front,
     showing the OLED screen, the distance sensor, and the Maker Pi board. -->

Every part of the robot connects to a numbered pin on the board. We call
these pins **GPIO** pins, short for General-Purpose Input/Output. You
never have to remember the numbers, though. They are all stored in one
file on the robot called `config.py`, and every program reads them from
there.

| Part | What it does | Pins |
|------|--------------|------|
| Cytron Maker Pi RP2040 board | The robot's brain. It also has the motor driver, NeoPixels, speaker, and blue lights built in. | — |
| Right motor (connector M1) | Turns the right wheel | GP8 forward, GP9 reverse |
| Left motor (connector M2) | Turns the left wheel | GP11 forward, GP10 reverse |
| 2 NeoPixels (on the board) | Show the robot's mood in color | GP18 |
| Speaker (on the board) | Beeps and plays notes | GP22 |
| 5 blue LEDs (on the board) | Simple on/off status lights | GP6, GP7, GP26, GP27, GP28 |
| VL53L0X distance sensor | Measures how far away things are, using a tiny laser | GP16 and GP17 (I2C) |
| 128×64 OLED screen | Shows words, numbers, and pictures | GP0, GP1, GP2, GP3, GP5 (SPI) |

When you power the robot on, its screen shows The Thinking Spot logo,
and the robot waits for you to wave at it:

![The OLED screen at power-up, showing The Thinking Spot logo, the words The Thinking Spot, and Standby with a distance](img/standby.png)
*The robot's screen while it waits. This picture was made by running
the robot's real program in a simulator.*

## Getting Ready

Before Lab 1, make sure of these three things:

1. **Thonny can talk to the robot.** Plug the robot into your computer with
   a USB cable, open Thonny, and pick **MicroPython (Raspberry Pi Pico)** in
   the bottom-right corner. You should see the `>>>` prompt.
2. **The kit's files are on the robot.** Click **View → Files** in Thonny.
   The robot's side should list `config.py`, `logo.py`, and a `lib`
   folder. If it doesn't, ask your teacher to run the kit's upload script.
3. **The robot can't drive off the table.** Some labs spin the wheels. Set
   the robot on a book or box so its wheels hang in the air.

!!! mascot-warning "I start driving when you wave!"
    ![Sparky warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    When the robot powers on, it runs a program called `main.py`. A hand
    closer than 10 cm in front of my sensor tells me to GO. Put me on the
    floor before you switch me on, and I'll wait politely until you wave.

## The Labs

Do the labs in order. Each one tests a single part, so if something
doesn't work, you'll know exactly where to look.

| Lab | What you'll do |
|-----|----------------|
| [Lab 1: Blink the Blue Lights](01-blue-leds.md) | Turn the board's blue LEDs on and off, then make a light chase back and forth |
| [Lab 2: Test the Motors](02-motors.md) | Spin each wheel forward and backward, and check the wiring |
| [Lab 3: Light Up the NeoPixels](03-neopixels.md) | Mix any color from red, green, and blue |
| [Lab 4: Make Some Sounds](04-sounds.md) | Play notes, chimes, and a different sound for each robot action |
| [Lab 5: Measure Distance](05-distance-sensor.md) | Read the laser distance sensor and calibrate it |
| [Lab 6: Draw on the Screen](06-display.md) | Write words, draw a distance bar, and show the logo |
| [Lab 7: Avoid Collisions](07-collision-avoidance.md) | Combine the sensor, motors, lights, and sound into a robot that steers around things |
| [Lab 8: Wave to Start](08-wave-to-start.md) | Explore the robot's full program, with a waiting screen and wave-to-start |

## Key Takeaways

- Every part of the robot is controlled by a pin, and `config.py` keeps all
  the pin numbers in one place.
- Testing one part at a time makes problems easy to find.
- A robot program is a loop: read the sensor, decide, act, and repeat.

!!! mascot-celebration "Let's build!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You've met every part of this robot. Eight labs from now, it will wait
    for your wave, light up green, and drive around the room on its own.
    Let's make it roll!

## References

- [Cytron Maker Pi RP2040](https://www.cytron.io/p-maker-pi-rp2040-simplifying-robotics-with-raspberry-pi-rp2040) — the robot's board
- [VL53L0X time-of-flight sensor](https://www.st.com/en/imaging-and-photonics-solutions/vl53l0x.html) — the distance sensor's maker
- [MicroPython `framebuf` module](https://docs.micropython.org/en/latest/library/framebuf.html) — drawing on the screen
- [MicroPython `neopixel` module](https://docs.micropython.org/en/latest/library/neopixel.html) — NeoPixel colors
- [MicroPython `machine.PWM`](https://docs.micropython.org/en/latest/library/machine.PWM.html) — motor power and sound
- [Kit source code on GitHub](https://github.com/dmccreary/stem-robots/tree/main/src/kits/thinking-spot-bot) — every program for this robot

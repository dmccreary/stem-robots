#!/usr/bin/env python3
"""Render the wiring schematic for the Time-of-Flight NeoPixel kit.

Prompt:
    Draw how a Raspberry Pi Pico connects to a VL53L0X time-of-flight
    distance sensor, two momentary push buttons, and an 8-pixel NeoPixel
    strip. Inputs sit on the left, the Pico in the middle, and the output
    strip on the right.

    U1, the Raspberry Pi Pico, is a box with these pins, each labelled with
    its GPIO name and physical pin number: GP12 (16), GP13 (17), GP14 (19)
    and GP15 (20) down its left side, top to bottom; GP0 (1) on its right
    side; 3V3 OUT (36) and VBUS (40) on top; GND on the bottom.

    U2, the VL53L0X distance sensor breakout, sits at the far left with SDA
    and SCL on its right side, VIN on top and GND on the bottom. SDA runs
    straight right to GP12 and SCL straight right to GP13. VIN is powered
    from the Pico's 3V3 OUT pin by a wire that leaves the top of the Pico
    and runs left above the circuit. U2 GND goes to ground.

    Two normally-open push buttons sit between the sensor and the Pico.
    SW1 (NEXT) connects GP14 to ground; SW2 (PREVIOUS) connects GP15 to
    ground. Each button is drawn vertically, with the pin above it and the
    ground symbol below it. The Pico's internal pull-up resistors are used,
    so no external resistors are drawn; a note says so.

    U3, the NeoPixel strip of 8 pixels, sits at the right with DIN on its
    left side, +5V on top and GND on the bottom. GP0 runs straight right to
    DIN. +5V is powered from the Pico's VBUS pin (5 V from USB) by a wire
    that leaves the top of the Pico and runs right above the circuit. U3
    GND goes to ground. The Pico's GND pin goes to ground.

Topology:
    SDA: U2.SDA - U1.GP12
    SCL: U2.SCL - U1.GP13
    NEXT: U1.GP14 - SW1.1 ; SW1.2 - GND
    PREV: U1.GP15 - SW2.1 ; SW2.2 - GND
    DATA: U1.GP0 - U3.DIN
    3V3: U1.3V3_OUT - U2.VIN
    5V: U1.VBUS - U3.+5V
    GND: U1.GND - U2.GND - U3.GND - SW1.2 - SW2.2   (drawn as ground symbols)

Assumptions:
    The sensor breakout and the strip are drawn as black boxes. The
    breakout's own regulator and I2C pull-up resistors, and the strip's
    pixel chain, are on those boards and are not drawn.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import schemdraw
import schemdraw.elements as elm

schemdraw.use("matplotlib")

PIN_SPACING = 1.2   # the same spacing on every box keeps straight wires straight


def build_drawing() -> schemdraw.Drawing:
    drawing = schemdraw.Drawing(show=False)
    drawing.config(unit=2.5, fontsize=11, lw=1.8)

    # ---- U1: the Pico ---------------------------------------------------
    # Left-side pins stack from the bottom up, so GP15 is listed first.
    pico = drawing.add(
        elm.Ic(
            pins=[
                elm.IcPin(name="GP15", pin="20", side="left"),
                elm.IcPin(name="GP14", pin="19", side="left"),
                elm.IcPin(name="GP13", pin="17", side="left"),
                elm.IcPin(name="GP12", pin="16", side="left"),
                elm.IcPin(name="GP0", pin="1", side="right", slot="4/4"),
                elm.IcPin(name="3V3 OUT", pin="36", side="top", slot="1/4",
                          anchorname="V3V3"),
                elm.IcPin(name="VBUS", pin="40", side="top", slot="4/4"),
                elm.IcPin(name="GND", side="bottom"),
            ],
            size=(7.0, 6.0),
            pinspacing=PIN_SPACING,
            label="U1\nRaspberry Pi\nPico",
        ).at((0, 0))
    )
    gp12, gp13 = pico.absanchors["GP12"], pico.absanchors["GP13"]
    gp14, gp15 = pico.absanchors["GP14"], pico.absanchors["GP15"]
    assert gp12[1] > gp13[1] > gp14[1] > gp15[1], "left pins must run GP12..GP15 top to bottom"
    assert pico.absanchors["V3V3"][0] < pico.absanchors["VBUS"][0], "3V3 OUT must sit left of VBUS"

    drawing += elm.Line().down().length(0.6).at(pico.absanchors["GND"])
    drawing += elm.Ground()

    # ---- SW1 and SW2: the mode buttons, each from its pin to ground --------
    # SW2 sits closer to the Pico than SW1, so SW1's longer wire runs above
    # SW2's column and the two never cross.
    sw2_x = gp15[0] - 3.0
    sw1_x = gp15[0] - 5.6
    ground_y = gp15[1] - 3.0

    drawing += elm.Line().left().at(gp15).tox(sw2_x)
    sw2 = drawing.add(elm.Button().down().at((sw2_x, gp15[1])).toy(ground_y + 0.6))
    drawing += elm.Line().down().at(sw2.end).length(0.6)
    drawing += elm.Ground()

    drawing += elm.Line().left().at(gp14).tox(sw1_x)
    sw1 = drawing.add(elm.Button().down().at((sw1_x, gp14[1])).toy(ground_y + 0.6))
    drawing += elm.Line().down().at(sw1.end).length(0.6)
    drawing += elm.Ground()
    assert sw1.start[1] > sw1.end[1] and sw2.start[1] > sw2.end[1], "buttons must run top to bottom"

    # Label the buttons beside their symbols (offset across the symbol)
    sw1_mid = (sw1.start[1] + sw1.end[1]) / 2
    sw2_mid = (sw2.start[1] + sw2.end[1]) / 2
    drawing += elm.Label().at((sw1_x - 1.1, sw1_mid)).label("SW1\nNEXT")
    drawing += elm.Label().at((sw2_x + 1.35, sw2_mid)).label("SW2\nPREVIOUS")

    drawing += elm.Label().at(((sw1_x + sw2_x) / 2, ground_y - 1.6)).label(
        "GP14 and GP15 use the Pico's\ninternal pull-up resistors", color="dimgray"
    )

    # ---- U2: the VL53L0X sensor, wired straight across to GP12/GP13 ------
    # Right-side pins also stack from the bottom up: SCL first, then SDA.
    sensor_x = sw1_x - 3.0
    sensor = drawing.add(
        elm.Ic(
            pins=[
                elm.IcPin(name="SCL", side="right"),
                elm.IcPin(name="SDA", side="right"),
                elm.IcPin(name="VIN", side="top"),
                elm.IcPin(name="GND", side="bottom"),
            ],
            size=(4.4, 3.6),
            pinspacing=PIN_SPACING,
            label="U2\nVL53L0X\ndistance\nsensor",
        # .right() is required: without it the box inherits the .down() of
        # the ground lead drawn just before it and comes out rotated.
        ).right().at((sensor_x, gp12[1])).anchor("SDA")
    )
    sda, scl = sensor.absanchors["SDA"], sensor.absanchors["SCL"]
    assert abs(sda[1] - gp12[1]) < 1e-6 and abs(scl[1] - gp13[1]) < 1e-6, \
        "SDA and SCL must line up with GP12 and GP13"

    drawing += elm.Line().right().at(sda).tox(gp12[0]).label("SDA", loc="top")
    drawing += elm.Line().right().at(scl).tox(gp13[0]).label("SCL", loc="bottom")

    drawing += elm.Line().down().length(0.6).at(sensor.absanchors["GND"])
    drawing += elm.Ground()

    # ---- 3.3 V rail: Pico 3V3 OUT up and left to the sensor's VIN ---------
    rail_y = pico.absanchors["V3V3"][1] + 1.4
    drawing += elm.Line().up().at(pico.absanchors["V3V3"]).toy(rail_y)
    drawing += elm.Line().left().tox(sensor.absanchors["VIN"][0]).label("3.3 V", loc="top")
    drawing += elm.Line().down().toy(sensor.absanchors["VIN"][1])

    # ---- U3: the NeoPixel strip on GP0, powered from VBUS ---------------
    strip = drawing.add(
        elm.Ic(
            pins=[
                elm.IcPin(name="DIN", side="left"),
                elm.IcPin(name="+5V", side="top"),
                elm.IcPin(name="GND", side="bottom"),
            ],
            size=(4.6, 3.0),
            pinspacing=PIN_SPACING,
            label="U3\nNeoPixel\nstrip\n(8 pixels)",
        ).right().at((pico.absanchors["GP0"][0] + 3.0, pico.absanchors["GP0"][1])).anchor("DIN")
    )
    assert abs(strip.absanchors["DIN"][1] - pico.absanchors["GP0"][1]) < 1e-6
    drawing += elm.Line().right().at(pico.absanchors["GP0"]).tox(
        strip.absanchors["DIN"][0]).label("data", loc="top")

    drawing += elm.Line().up().at(pico.absanchors["VBUS"]).toy(rail_y)
    drawing += elm.Line().right().tox(strip.absanchors["+5V"][0]).label("5 V from USB", loc="top")
    drawing += elm.Line().down().toy(strip.absanchors["+5V"][1])

    drawing += elm.Line().down().length(0.6).at(strip.absanchors["GND"])
    drawing += elm.Ground()

    return drawing


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Output .svg or .png path")
    args = parser.parse_args()
    if args.output.suffix.lower() not in {".svg", ".png"}:
        parser.error("output must end in .svg or .png")
    args.output.parent.mkdir(parents=True, exist_ok=True)

    drawing = build_drawing()
    drawing.save(
        args.output,
        transparent=args.output.suffix.lower() == ".svg",
        dpi=180,
    )


if __name__ == "__main__":
    main()

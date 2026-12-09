# main.py -- runs automatically every time the Pico powers up.
#
# The RPM Lab kit starts in demo mode: it runs 10-pot-speed-display.py, so
# turning the pot spins the motor and the round display shows the power
# and the RPM. Turn the pot to zero first if you don't want the wheel to
# move at power-up.
#
# To stop the demo and run your own lessons, press Stop (or Ctrl+C) in
# Thonny. The motor stops and the display clears. To turn demo mode off
# for good, delete main.py from the Pico.
#
# This file just runs the lesson file, so there is only one copy of the
# demo code to keep up to date.

exec(open("10-pot-speed-display.py").read())

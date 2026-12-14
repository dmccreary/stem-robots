# main.py
#
# The Pico runs main.py by itself every time it gets power. This one starts
# the hands-free demo in 10-demo.py, so the strip cycles through all eight
# display modes with no computer attached.
#
# The demo's code lives only in 10-demo.py, so there is one copy to edit.
# This line reads that file and runs it, just as if it were in main.py.
#
# For a calmer display that waits quietly until a hand comes near, use
# 11-table-display.py instead:
#     mpremote cp 11-table-display.py :main.py

exec(open("10-demo.py").read())

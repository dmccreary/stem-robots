#!/usr/bin/env python3
"""Check the simulator against screens read off the real Thinking Spot Bot.

fixtures/thinking-spot-bot-screens.txt holds six screens a real robot drew,
read back byte for byte from its display buffer. This script runs the same
programs in the simulator and checks that every one of those screens comes
out identical. If it fails, the simulator's pictures can't be trusted.

    python3 checks/check_against_robot.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from ssd1306_sim import runner  # noqa: E402

KIT = HERE.parents[2] / "kits" / "thinking-spot-bot"

# fixture name -> (program, how to run it, what the robot showed)
CASES = {
    "Logo": ("display-thinking-spot-logo-64x64.py", {}, "the logo screen"),
    "Standby": ("main.py", {"distances": [300, 160, "ERR"]}, "Standby, 23 cm"),
    "Driving": ("main.py", {"distances": [300, 160, "ERR"]}, "Driving, 9 cm"),
    "Sensor": ("main.py", {"distances": [300, 160, "ERR"]}, "Sensor error while driving"),
    "Stopped": ("main.py", {"distances": [300, 160, "ERR"]}, "Stopped, after Stop is pressed"),
    "NoSensor": ("main.py", {"sensor_missing": True}, "Sensor error at power-up"),
}


def main():
    fixtures = {}
    for line in (HERE / "fixtures" / "thinking-spot-bot-screens.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            name, hexdata = line.split()
            fixtures[name] = bytes.fromhex(hexdata)

    runner.use_kit(KIT)
    failed = 0
    for name, (program, how, what) in CASES.items():
        result = runner.run_program(program, **how)
        drawn = [data for _, data in result.screens()]
        if fixtures[name] in drawn:
            print(f"PASS  {name:9s} {what}")
        else:
            failed += 1
            best = min(drawn, key=lambda d: sum(a != b for a, b in zip(d, fixtures[name])))
            diff = sum(bin(a ^ b).count("1") for a, b in zip(best, fixtures[name]))
            print(f"FAIL  {name:9s} {what}: closest screen is {diff} pixels off")
    print("all screens match the robot" if not failed else f"{failed} screens differ")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

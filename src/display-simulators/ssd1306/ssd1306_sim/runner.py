"""Run one of a kit's programs in the simulator and collect its screens."""

import contextlib
import io
import random
import sys
from pathlib import Path

from . import hardware, state

KIT = None


class Result:
    def __init__(self, frames, size, output, ended):
        self.frames = frames        # every (ms, bytes) the driver sent
        self.size = size            # (width, height) of the display
        self.output = output        # everything the program printed
        self.ended = ended          # how it ended, e.g. "finished", "Stop pressed"

    def screens(self):
        """The frames with repeats removed: each time the screen changed."""
        out = []
        for ms, data in self.frames:
            if not out or out[-1][1] != data:
                out.append((ms, data))
        return out

    def at(self, ms):
        """The screen showing at fake time ms (the last frame sent by then)."""
        shown = None
        for t, data in self.frames:
            if t > ms:
                break
            shown = data
        return shown


def use_kit(path):
    """Run programs from this kit folder, using its config.py and lib/."""
    global KIT
    KIT = Path(path).resolve()
    if not (KIT / "config.py").exists():
        raise SystemExit(f"{KIT} has no config.py -- is it a kit folder?")
    for p in (KIT / "lib", KIT):
        if str(p) in sys.path:
            sys.path.remove(str(p))
        sys.path.insert(0, str(p))


def _forget_kit_modules():
    # Each run starts fresh: drop config, logo, lib/ssd1306 ... from the last one.
    for name, module in list(sys.modules.items()):
        f = getattr(module, "__file__", None)
        if f and KIT and Path(f).resolve().is_relative_to(KIT):
            del sys.modules[name]


def run_program(program, distances=None, limit_ms=120_000,
                sensor_missing=False, seed=1, echo=False):
    """Run a program file to its end (or limit_ms of fake time).

    program    a file in the kit folder, or a path to any .py file
    distances  readings in millimeters for the fake distance sensor, in
               order; "ERR" for a failed read. When they run out, the
               simulator presses Stop. None: the sensor sees nothing.
    """
    if KIT is None:
        raise RuntimeError("call use_kit() first")
    hardware.install()
    state.reset()
    state.limit = limit_ms
    state.sensor_missing = sensor_missing
    if distances is not None:
        state.distances = list(distances)
        state.distances_given = True
    random.seed(seed)       # the robot's random turns come out the same every run
    _forget_kit_modules()

    path = Path(program)
    if not path.is_absolute() and not path.exists():
        path = KIT / program
    source = path.read_text()
    namespace = {"__name__": "__main__", "__file__": str(path)}
    printed = io.StringIO()
    ended = "finished"
    with contextlib.redirect_stdout(sys.stdout if echo else printed):
        try:
            exec(compile(source, str(path), "exec"), namespace)
        except hardware.Stop:
            ended = f"time limit ({limit_ms} ms)"
        except KeyboardInterrupt:
            ended = "Stop pressed"
        except SystemExit:
            ended = "sys.exit()"
    return Result(state.frames, state.display_size, printed.getvalue(), ended)

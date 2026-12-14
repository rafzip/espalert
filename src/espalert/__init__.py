"""Deploy ESPalert firmware to a board with mpremote.

Every subfolder of firmware/ that holds a main.py becomes a flag:
firmware/led/main.py -> --led, firmware/button/main.py -> --button.
The shared .py files at the top of firmware/ are copied too.
"""

import argparse
import subprocess
import sys
from pathlib import Path

FIRMWARE = Path(__file__).resolve().parents[2] / "firmware"


def targets() -> dict[str, Path]:
    return {
        d.name: d
        for d in sorted(FIRMWARE.iterdir())
        if d.is_dir() and (d / "main.py").is_file()
    }


def main() -> None:
    found = targets()
    parser = argparse.ArgumentParser(
        prog="espalert", description="Copy firmware to a board and reset it."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    for name, d in found.items():
        group.add_argument(
            f"--{name}",
            dest="target",
            action="store_const",
            const=name,
            help=f"deploy firmware/{name}/",
        )
    parser.add_argument(
        "-p", "--port", help="serial port, e.g. COM5 (default: auto-detect)"
    )
    parser.add_argument(
        "--no-reset", action="store_true", help="don't reset the board afterwards"
    )
    args = parser.parse_args()

    shared = sorted(FIRMWARE.glob("*.py"))
    board = sorted(found[args.target].glob("*.py"))

    cmd = [sys.executable, "-m", "mpremote"]
    if args.port:
        cmd += ["connect", args.port]
    for i, f in enumerate(shared + board):
        if i:
            cmd.append("+")
        cmd += ["cp", str(f), f":{f.name}"]
    if not args.no_reset:
        cmd += ["+", "reset"]

    print(f"deploying {args.target}: " + ", ".join(f.name for f in shared + board))
    sys.exit(subprocess.call(cmd))

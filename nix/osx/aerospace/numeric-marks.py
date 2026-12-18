"""Keep scratchpad slots usable after a marked AeroSpace window closes."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

SLOTS = tuple("12345789")
WINDOW_FORMAT = "%{window-id}%{app-bundle-id}%{window-title}"


def windows(run, scope):
    return json.loads(run("aerospace", "list-windows", scope, "--json", "--format", WINDOW_FORMAT))


def select_window(saved, candidates):
    same_app = [win for win in candidates if win["app-bundle-id"] == saved["app-bundle-id"]]
    original_id = saved["window-id"]
    if any(win["window-id"] == original_id for win in same_app):
        return original_id

    if not saved["app-bundle-id"]:
        return None

    if len(same_app) == 1:
        return same_app[0]["window-id"]

    title = saved["window-title"]
    same_title = [win for win in same_app if title and win["window-title"] == title]
    if len(same_title) == 1:
        return same_title[0]["window-id"]

    return None


def load(state, slot):
    try:
        return json.loads((state / f"{slot}.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def save(state, slot, window):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = NamedTemporaryFile(mode="w", encoding="utf-8", dir=state, delete=False)
    temp_path = Path(file.name)
    try:
        with file:
            json.dump(window, file)
        temp_path.replace(state / f"{slot}.json")
    finally:
        temp_path.unlink(missing_ok=True)


def mark(run, state, name, window):
    run("aerospace-marks", "mark", "--window-id", str(window["window-id"]), "--", name)
    if name in SLOTS:
        save(state, name, window)


def show(run, state, slot):
    saved = load(state, slot)
    if saved is None:
        window_id = int(run("aerospace-marks", "get", slot, "-i"))
    else:
        window_id = select_window(saved, windows(run, "--all"))
        if window_id is None:
            raise LookupError(f"no unique window for slot {slot}; reopen the app or mark again")

    run("aerospace-scratchpad", "show", ".", "-F", f"window-id=^{window_id}$")


def run_command(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, text=True, timeout=5).stdout


def prompt():
    dialog = '''try
    return text returned of (display dialog "mark" default answer "")
on error number -128
    return ""
end try'''
    return subprocess.run(
        ["/usr/bin/osascript", "-e", dialog], check=True, capture_output=True, text=True
    ).stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("mark").add_argument("name", nargs="?")
    commands.add_parser("show").add_argument("slot", choices=SLOTS)
    args = parser.parse_args()

    home_state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    state = home_state / "aerospace-numeric-marks"
    try:
        if args.command == "show":
            show(run_command, state, args.slot)
            return 0

        focused = windows(run_command, "--focused")
        if not focused:
            raise LookupError("no focused window to mark")
        name = args.name if args.name is not None else prompt()
        if name:
            mark(run_command, state, name, focused[0])
        return 0
    except (LookupError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"aerospace-numeric-marks: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

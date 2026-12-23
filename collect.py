import pathlib, sys
import serial

port, board = sys.argv[1], sys.argv[2]     # e.g. COM5 A   or   /dev/ttyUSB0 A
out = pathlib.Path("data") / board
out.mkdir(parents=True, exist_ok=True)
n = len(list(out.glob("read_*.txt")))

with serial.Serial(port, 115200, timeout=5) as s:
    lines, started = [], False
    while True:
        line = s.readline().decode(errors="ignore").strip()
        if not line:
            sys.exit("Timed out. Unplug, wait 10 s, replug, and run again.")
        if line == "BEGIN":
            started, lines = True, []
        elif line == "END" and started:
            break
        elif started:
            lines.append(line)

hexstr = "".join(lines)
if len(hexstr) != 2048:
    sys.exit(f"Bad read ({len(hexstr)} chars); not saved.")
(out / f"read_{n:03d}.txt").write_text(hexstr)
print(f"Saved board {board} read #{n}")
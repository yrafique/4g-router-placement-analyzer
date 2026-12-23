"""Run the two real scripts on the included measurements and keep what they print in docs/terminal.json.

wifi_cell_stability_test.sh needs a 4G router and nine minutes, so its ping, curl, nslookup and clock are
replaced here by stand-ins that repeat the answers in one recorded log. Everything else is the real script.
Run from the repo root (macOS, needs requirements.txt):  python3 docs/replay.py
"""
import csv
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUN, ROOM = "20251221_163150", "Bedroom A Window (Retest)"
AWKWARD = 'Bedroom A, by the "big" window'      # a comma and quotes, which CSV has to escape

STAND_IN = r'''#!{python}
import json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
name, args, log = pathlib.Path(sys.argv[0]).name, sys.argv[1:], (here / "log.txt").read_text()
if name == "hostname":
    print("Mac")
elif name == "ping" and "-W" not in args:      # -W is only used by the script's connectivity check
    print(log.split("Command: ping " + " ".join(args) + "\n")[1].split("=\n", 1)[1].split("\n\n\n")[0])
elif name == "curl":
    block = log.split("URL: " + args[-1] + "\n")[1].split("Speed Test:")[0]
    if "Downloaded:" not in block:
        sys.exit(28)
    words = block.split("Downloaded: ")[1].split()
    print(words[0], words[3].rstrip("s"), end="")
elif name == "python3":                        # the script times each DNS lookup with two clock readings
    clock = here / "clock.json"
    left = json.loads(clock.read_text())
    print(left.pop(0))
    clock.write_text(json.dumps(left))
'''


def plain(text):
    return re.sub(r"\x1b\[[0-9;]*m", "", text).splitlines()


def rows(folder, table):
    with open(folder / "net_tests" / table, newline="") as f:
        return [r for r in csv.DictReader(f)]


def measure(folder, room=ROOM):
    """One room's test, replayed under a name. Returns its output and checks its CSV rows against the recorded ones."""
    tools = folder / "tools"
    tools.mkdir()
    shutil.copy(next((ROOT / "net_tests").glob(f"*__{RUN}.txt")), tools / "log.txt")
    dns = [int(r["query_time_ms"]) for r in rows(ROOT, "dns_results.csv") if r["location"] == ROOM]
    (tools / "clock.json").write_text(json.dumps([t for ms in dns for t in (0, ms)]))
    for name in ("ping", "curl", "nslookup", "hostname", "python3"):
        (tools / name).write_text(STAND_IN.replace("{python}", sys.executable))
        (tools / name).chmod(0o755)
    shutil.copy(ROOT / "wifi_cell_stability_test.sh", folder)
    out = subprocess.run(["bash", "wifi_cell_stability_test.sh"], input=room + "\n", text=True, cwd=folder, check=True,
                         capture_output=True, env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}"}).stdout
    for table in ("ping_results.csv", "speed_results.csv", "dns_results.csv"):
        old = [{**r, "timestamp": "", "location": room} for r in rows(ROOT, table) if r["location"] == ROOM]
        assert old == [{**r, "timestamp": ""} for r in rows(folder, table)], table
    lines = plain(out)
    assert not any("\\033" in line for line in lines), "a colour code is printed as text"
    assert [line for line in lines if line.startswith("[")][-1].startswith("[100%]"), "the progress bar stops early"
    return lines


def score(folder):
    """plot_results.py on a copy of the included measurements."""
    shutil.copytree(ROOT / "net_tests", folder / "net_tests")
    shutil.copy(ROOT / "plot_results.py", folder)
    return plain(subprocess.run([sys.executable, "-W", "ignore", "plot_results.py"], text=True, cwd=folder, check=True, capture_output=True).stdout)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, tempfile.TemporaryDirectory() as c:
        result = {
            "measured_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "source": f"docs/replay.py: the real scripts, fed with net_tests/ (measured 2025-12-21); test replayed from run {RUN}",
            "conditions": "ping, curl, nslookup and the DNS clock are stand-ins that repeat the recorded log",
            "wifi_cell_stability_test.sh": measure(pathlib.Path(a)),
            "plot_results.py": score(pathlib.Path(b)),
        }
        def summary(lines):
            return lines[[line.startswith("===") for line in lines].index(True) + 1:]
        assert summary(measure(pathlib.Path(c), AWKWARD)) == summary(result["wifi_cell_stability_test.sh"]), "summary"
    (ROOT / "docs" / "terminal.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print("replayed rows match the recorded ones, also for a room called", AWKWARD)

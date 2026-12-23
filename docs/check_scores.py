"""Check how plot_results.py scores failed tests, and that the five included scores have not moved.

Run from the repo root (needs requirements.txt):  python3 docs/check_scores.py
"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
import plot_results as pr

SPOT = "Bedroom B"
PARTS = {"latency": ("ping", "avg_ms"), "jitter": ("ping", "stddev_ms"), "packet_loss": ("ping", "packet_loss_pct"),
         "speed": ("speed", "speed_mbps"), "dns": ("dns", "query_time_ms")}


def score(change=lambda data: None):
    data = pr.load_data()
    change(data)
    return pr.calculate_location_scores(data, pr.get_locations(data))


included = {spot: round(s["overall"], 1) for spot, s in score().items()}
assert included == {"Bedroom A Window (Retest)": 85.0, "Bedroom A Near Window": 74.4, "Bedroom A Near Outlet": 64.9,
                    "Living Room Near Outlet": 56.2, "Bedroom B": 53.0}, included
print("included scores:", included)

for part, (table, column) in PARTS.items():
    def fail(data):
        data[table].loc[data[table]["location"] == SPOT, column] = float("nan")
    failed = score(fail)[SPOT]
    assert failed[part] == 0 and failed["overall"] < included[SPOT] + 0.05, (part, failed)
    print(f"every {part} value NA: that part scores 0, total {failed['overall']:.1f}")

def no_rows(data):
    data["speed"] = data["speed"][data["speed"]["location"] != SPOT]
left_out = score(no_rows)[SPOT]
assert "speed" not in left_out and left_out["overall"] > included[SPOT], left_out
print(f"no speed rows at all: the weight is left out, total {left_out['overall']:.1f}")

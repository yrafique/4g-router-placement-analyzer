"""Check how plot_results.py scores failed tests, and that the five included scores have not moved.

Run from the repo root (needs requirements.txt):  python3 docs/check_scores.py
"""
import os
import pathlib
import sys
import tempfile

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

with tempfile.TemporaryDirectory() as tmp:
    pr.SPEED_CSV = os.path.join(tmp, "speed.csv")
    pathlib.Path(pr.SPEED_CSV).write_text(
        "timestamp,location,server,file_size_bytes,download_time_sec,speed_mbps\n"
        "1,Kitchen, left, top,Old,1,2,30\n"            # written before names were quoted
        '2,"Hall, ""big"" side",New,1,2,40\n'
        "3,Attic,Plain,1,2,NA\n")
    speed = pr.load_data()["speed"]
    assert speed["location"].tolist() == ["Kitchen, left, top", 'Hall, "big" side', "Attic"], speed
    assert speed["speed_mbps"].tolist()[:2] == [30, 40] and speed["speed_mbps"].isna()[2], speed
    pr.SPEED_CSV = os.path.join(pr.OUTPUT_DIR, "speed_results.csv")
print("commas and quotes in a location name: read correctly, quoted or not")

def no_rows(data):
    data["speed"] = data["speed"][data["speed"]["location"] != SPOT]
left_out = score(no_rows)[SPOT]
assert "speed" not in left_out and left_out["overall"] > included[SPOT], left_out
print(f"no speed rows at all: the weight is left out, total {left_out['overall']:.1f}")

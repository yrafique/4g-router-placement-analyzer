<h1>
<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/hero-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
  <img src="docs/assets/hero-light.svg" width="100%" alt="4G router placement analyzer. Test each room. Keep the best one. A cutaway house whose rooms fill up to their score out of 100: living room 56, Bedroom B 53 and Bedroom A 85. Bedroom A was tested three times: 65 by the outlet, 74 by the window, and 85 by the window again, where the router stays.">
</picture>
</h1>

A 4G router can be fast by one window and unusable for calls in the next room, and signal bars do not tell you which. Carry it to each spot, run one script for about nine minutes, and get a score out of 100 built from latency, packet loss, speed, jitter and DNS.

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-1A7F93" alt="Licence: MIT"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3-555" alt="Python 3"></a>
  <img src="https://img.shields.io/badge/runs_on-macOS-555" alt="Runs on macOS">
</p>

[See it](#see-it) · [Architecture](#architecture) · [Under the hood](#under-the-hood) · [Quick start](#quick-start)

## See it

**The living room was not slow. It was unsteady.** It downloaded at 55 Mbps, but 40 of its 900 pings took over 300 ms and the worst took 2.9 seconds, which is what makes a call stutter.

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/traces-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/traces-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traces-dark.svg">
  <img src="docs/assets/traces-light.svg" width="100%" alt="Every ping, spot by spot. Latency of about 900 pings at each tested spot, best score first. Bedroom A, window again: score 85, worst 96 ms. Bedroom A, window: score 74, worst 180 ms. Bedroom A, outlet: score 65, worst 288 ms. Living room: score 56, 40 pings over 300 ms, worst 2.9 seconds. Bedroom B: score 53, 38 pings over 300 ms, worst 1.3 seconds.">
</picture></p>

<sub>Real measurements from one home, included in <a href="net_tests"><code>net_tests/</code></a> so that the charts can be rebuilt. Room names are generic, and the house at the top is an illustration.</sub>

**Unsteady rooms lose their jitter points.** The living room and Bedroom B got none of the 15.

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/points-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/points-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/points-dark.svg">
  <img src="docs/assets/points-light.svg" width="100%" alt="Points for each part of the score. Bedroom A, window again: latency 20 of 25, packet loss 25 of 25, speed 21 of 25, jitter 13 of 15, DNS 5 of 10, total 85. Bedroom A, window: 19, 23, 14, 12, 5, total 74. Bedroom A, outlet: 18, 24, 9, 10, 5, total 65. Living room: 11, 25, 14, 0, 6, total 56. Bedroom B: 17, 24, 7, 0, 5, total 53.">
</picture></p>

| Spot | Score | Latency, ms | Jitter, ms | Loss, % | Mbps |
|---|---|---|---|---|---|
| **Bedroom A, window again** | **85.0** | 59.6 | 5.7 | 0 | 85.2 |
| Bedroom A, window | 74.4 | 65.9 | 8.6 | 0.73 | 56.6 |
| Bedroom A, outlet | 64.9 | 78.9 | 17.6 | 0.53 | 36.6 |
| Living room, outlet | 56.2 | 128.8 | 78.3 | 0 | 54.7 |
| Bedroom B | 53.0 | 81.7 | 59.1 | 0.33 | 26.5 |

**The answer, in the terminal.** This is what `plot_results.py` prints for those five tests.

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/terminal-ranking-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/terminal-ranking-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-ranking-dark.svg">
  <img src="docs/assets/terminal-ranking-light.svg" width="100%" alt="Terminal output of plot_results.py: Bedroom A Window (Retest) 85.0, Bedroom A Near Window 74.4, Bedroom A Near Outlet 64.9, Living Room Near Outlet 56.2, Bedroom B 53.0. Recommended location: Bedroom A Window (Retest).">
</picture></p>

**The charts it draws.** The same script also writes a chart for each spot, a ranking and this comparison.

<p align="center"><a href="net_tests/graphs/comparison.png"><img src="docs/assets/comparison-framed.png" width="100%" alt="Four bar charts made by plot_results.py from the included measurements: average latency, packet loss, average download speed and jitter for the five runs. The second run by the Bedroom A window is best or joint best in all four."></a></p>

<sub>Unedited output of <code>plot_results.py</code> on the included measurements. Select it for full size.</sub>

## Architecture

A shell script measures, CSV files store, and a Python script scores. Nothing runs in the background, and the measurements stay in files on your Mac.

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/architecture-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/architecture-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" width="100%" alt="wifi_cell_stability_test.sh runs three probes through the 4G router to public servers: ping sends 900 ICMP echoes to 1.1.1.1 and 8.8.8.8, curl times three HTTPS downloads from speed.cloudflare.com and speed.hetzner.de, and nslookup makes three DNS lookups at 1.1.1.1, 8.8.8.8 and 9.9.9.9. Each test adds a row to a CSV file in net_tests, plus one raw log per run. plot_results.py reads the files with pandas, scores each location and draws PNG charts with matplotlib.">
</picture></p>

### One room's test

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/flow-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/flow-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/flow-dark.svg">
  <img src="docs/assets/flow-light.svg" width="100%" alt="Flow chart. Name the spot; an empty name stops the script. Ping 1.1.1.1 once; no answer stops the script. Create the CSV files if they are missing. Then run 12 probes: six ping runs, three downloads and three DNS lookups. A probe with an answer saves its value; one without saves NA, and the test goes on. After the last probe, print the summary. For another spot, move the router and start again; otherwise run plot_results.py.">
</picture></p>

A failed probe is recorded, not hidden. In this test one download server did not answer, and the script carried on:

<p align="center"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/terminal-test-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/terminal-test-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/terminal-test-dark.svg">
  <img src="docs/assets/terminal-test-light.svg" width="100%" alt="Terminal output of wifi_cell_stability_test.sh: ping test 1 of 6 with 0.0% loss, 62.721 ms average and 6.548 ms jitter; a 25 MB download at 83.44 Mbps; a Hetzner download that failed with a connection error; and DNS lookups of 151, 252 and 122 ms.">
</picture></p>

<sub>A replay: the real script, with <code>ping</code>, <code>curl</code> and <code>nslookup</code> answering from the log of a recorded test. See <a href="docs/replay.py"><code>replay.py</code></a>.</sub>

## Under the hood

### The score

Each part becomes a mark from 0 to 100, then the marks are averaged by weight. The formulas are in [`calculate_location_scores()`](plot_results.py#L99-L170).

| Part | Weight | Mark out of 100 |
|---|---|---|
| Latency | 25% | 100, less 0.5 for each ms above 20 |
| Packet loss | 25% | 100, less 10 for each 1% lost |
| Download speed | 25% | the speed in Mbps, up to 100 |
| Jitter | 15% | 100, less 2 for each ms |
| DNS | 10% | 100, less 0.3 for each ms above 20 |

```python
weights = {
    'latency': 0.25,
    'jitter': 0.15,
    'packet_loss': 0.25,
    'speed': 0.25,
    'dns': 0.10
}
```

If every test of a kind failed, that part scores 0. If a kind of test has no rows at all, its weight is left out and the others are scaled up. Jitter is the standard deviation that `ping` reports.

### The six ping runs

One ping run can look fine and miss the problem, so the script varies the target, the packet size and the pace ([`wifi_cell_stability_test.sh:385`](wifi_cell_stability_test.sh#L385-L401)).

| Run | Target | Pings | Data, bytes | Gap |
|---|---|---|---|---|
| Baseline | 1.1.1.1 and 8.8.8.8 | 100 each | 56 | 1 s |
| Medium packets | 1.1.1.1 | 100 | 512 | 1 s |
| Large packets | 1.1.1.1 | 100 | 1,400 | 1 s |
| Rapid | 1.1.1.1 and 8.8.8.8 | 250 each | 56 | 0.2 s |

<details>
<summary><b>What each tool does here, and why</b></summary>

<br>

| Tool | Job | Why this one |
|---|---|---|
| `ping` | Latency, loss and jitter over ICMP | Already on every Mac, and its summary line has all three |
| `curl` | Times each download and throws the data away | Reports exact bytes and seconds with `-w` |
| `nslookup` | Asks one named DNS server directly | Avoids the Mac's own DNS settings |
| `bc` | Decimal arithmetic | Bash only has whole numbers |
| [pandas](https://pandas.pydata.org) | Reads the CSV files, turns `NA` into missing values | Averages then skip failed tests |
| [NumPy](https://numpy.org) | Bar positions and error bars | Used by the charts only |
| [Matplotlib](https://matplotlib.org) | Draws the PNG charts | Runs without a browser or a server |

The test script needs no installation. Only the charts need the three Python packages.

</details>

<details>
<summary><b>Reading the ping output safely</b></summary>

<br>

[`parse_ping_stats()`](wifi_cell_stability_test.sh#L123-L153) picks the numbers out of the last lines that macOS `ping` prints. Every value starts as `NA` and is only replaced if the line has the expected shape, so a dropped connection gives a gap in the data and not a wrong number:

```bash
if [[ ! "$packet_loss" =~ ^[0-9.]+$ ]]; then
    packet_loss="NA"
fi
```

</details>

<details>
<summary><b>Check that the best spot stays good</b></summary>

<br>

`python3 download_variability_test.py` downloads without a break for two minutes and plots the speed. A line that averages well can still collapse for seconds at a time.

<p align="center"><img src="docs/assets/variability-framed.png" width="100%" alt="Download speed over 120 seconds by the Bedroom A window: average 73.0 Mbps, highest 107.1, lowest 27.2."></p>

<sub>Two minutes by the Bedroom A window: 73 Mbps on average, between 27 and 107. At that speed the test downloads about 1 GB.</sub>

</details>

## Quick start

You need macOS and Python 3. See the charts from the included measurements first:

```bash
git clone https://github.com/yrafique/4g-router-placement-analyzer.git
cd 4g-router-placement-analyzer
pip3 install -r requirements.txt
python3 plot_results.py
```

Then measure your own home. Move the examples aside, so that they are not ranked with your rooms:

```bash
mv net_tests net_tests_example
./wifi_cell_stability_test.sh       # asks for a name; repeat at each spot
python3 plot_results.py             # charts and ranking in net_tests/graphs/
```

### Checks

There is no unit test suite. Three scripts check the parts that matter:

- [`docs/check_scores.py`](docs/check_scores.py) fails every test of each kind in turn, and expects a 0 for that part. It also checks that the five included scores have not moved, and that files with commas in a room name load correctly. The last run passed.
- [`docs/replay.py`](docs/replay.py) runs the real test script against a recorded log and stops unless all 12 new CSV rows match the recorded ones, also for a room name with a comma and quotes in it. The last run passed.
- [`docs/assets/build_assets.py`](docs/assets/build_assets.py) works out the five scores a second time and stops if any differs from what `plot_results.py` printed. The last run passed.

## Design decisions and limits

- **It scores calls, not downloads.** Latency, loss and jitter make up 65% of the score, because they decide whether a call works.
- **Small differences mean nothing.** The same window scored 74 and then 85 about half an hour later. Treat a gap of about ten points as a tie, and test the best spots twice.
- **Speed comes from two downloads.** The script also tries a third, 100 MB file, but that server failed in every included run. Failed downloads are left out of the average.
- **DNS times are high for everyone.** They include starting the lookup tool, so use them to compare spots, not to judge a DNS server.
- **macOS only.** The script reads the output of the macOS `ping`. Its raw logs contain your Mac's hostname, so remove that line before you share one.

## Layout

```
wifi_cell_stability_test.sh     measures one spot
plot_results.py                 scores every spot and draws the charts
download_variability_test.py    two-minute speed test
net_tests/                      measurements: CSV files, raw logs, graphs/
docs/check_scores.py            checks how failed tests are scored
docs/replay.py                  replays a recorded test; output in docs/terminal.json
docs/assets/                    README images and the scripts that draw them
```

## Licence

[MIT](LICENSE)

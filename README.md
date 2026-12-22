<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
    <img src="docs/assets/hero-light.svg" width="720" alt="Router Placement Analyzer. Test each spot. Keep the best one. An illustrated floor plan with a router moving between four spots: the living room scores 56, Bedroom A by the outlet 65, Bedroom B 53, and Bedroom A by the window 85, where the router stays.">
  </picture>
</h1>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-1A7F93" alt="Licence: MIT"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/Python-3-555" alt="Python 3"></a>
  <img src="https://img.shields.io/badge/runs_on-macOS-555" alt="Runs on macOS">
</p>

A 4G router can be fast by one window and unusable for calls in the next room, and signal bars do not tell you which.
This toolkit does: carry the router to each spot, run one script for about nine minutes, and get a score out of 100
built from latency, packet loss, speed, jitter and DNS.

## What it found

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/traces-dark.svg">
    <img src="docs/assets/traces-light.svg" width="640" alt="Every ping, spot by spot. Latency of about 900 pings at each tested spot, best score first. Bedroom A, window again: score 85, 0 pings over 300 ms, worst 96 ms. Bedroom A, window: score 74, 0 pings over 300 ms, worst 180 ms. Bedroom A, outlet: score 65, 0 pings over 300 ms, worst 288 ms. Living room: score 56, 40 pings over 300 ms, worst 2853 ms. Bedroom B: score 53, 38 pings over 300 ms, worst 1316 ms.">
  </picture>
</p>

These are real measurements from one home, included in [`net_tests/`](net_tests) so the charts can be rebuilt. Room
names are generic. The living room was not slow, at 55 Mbps, but 40 of its
900 pings took over 300 ms and the worst took 2.9 seconds, which is what makes a call stutter.

| Spot | Score | Latency, ms | Jitter, ms | Loss, % | Mbps |
|---|---|---|---|---|---|
| **Bedroom A, window again** | **85.0** | 59.6 | 5.7 | 0 | 85.2 |
| Bedroom A, window | 74.4 | 65.9 | 8.6 | 0.73 | 56.6 |
| Bedroom A, outlet | 64.9 | 78.9 | 17.6 | 0.53 | 36.6 |
| Living room, outlet | 56.2 | 128.8 | 78.3 | 0 | 54.7 |
| Bedroom B | 53.0 | 81.7 | 59.1 | 0.33 | 26.5 |

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
    <img src="docs/assets/architecture-light.svg" width="640" alt="wifi_cell_stability_test.sh runs once per spot for about nine minutes: 900 pings, three downloads and three DNS lookups. It appends to three CSV files in net_tests and writes one raw log per run. plot_results.py turns them into one score out of 100, weighted latency 25, loss 25, speed 25, jitter 15 and DNS 10, and writes a chart per spot, a comparison and a ranking.">
  </picture>
</p>

| Part of the score | Weight | Measured with |
|---|---|---|
| Latency | 25% | 900 pings in six runs, to Cloudflare and Google, with small, medium and large packets |
| Packet loss | 25% | the same pings |
| Download speed | 25% | timed downloads |
| Jitter | 15% | standard deviation of the ping times |
| DNS | 10% | one lookup each at Cloudflare, Google and Quad9 |

## Quick start

You need macOS and Python 3. See the charts from the included measurements first:

```bash
git clone https://github.com/yrafique/Network-Tools-Router-Placement-Analyzer.git
cd Network-Tools-Router-Placement-Analyzer
pip3 install -r requirements.txt
python3 plot_results.py
```

Then measure your own home. Move the examples aside, so that they are not ranked with your rooms:

```bash
mv net_tests net_tests_example
./wifi_cell_stability_test.sh       # asks for a name; repeat at each spot
python3 plot_results.py             # charts and ranking in net_tests/graphs/
```

<p align="center"><img src="net_tests/graphs/comparison.png" width="100%" alt="Four bar charts made by plot_results.py from the included measurements: average latency, packet loss, average download speed and jitter for the five runs. The second run by the Bedroom A window is best or joint best in all four."></p>
<p align="center"><sub>Output of <code>plot_results.py</code> on the included measurements.</sub></p>

### Check that the best spot stays good

`python3 download_variability_test.py` downloads without a break for two minutes and plots the speed. A line that
averages well can still collapse for seconds at a time.

<p align="center"><img src="docs/assets/variability.png" width="100%" alt="Download speed over 120 seconds by the Bedroom A window: average 73.0 Mbps, highest 107.1, lowest 27.2."></p>
<p align="center"><sub>Two minutes by the Bedroom A window: 73 Mbps on average, between 27 and 107. At that speed the test downloads about 1 GB.</sub></p>

## Design decisions and limits

- **It scores calls, not downloads.** Latency, loss and jitter make up 65% of the score, because they decide whether
  a call works.
- **Small differences mean nothing.** The same window scored 74 and then 85 about half an hour later. Treat a gap of
  about ten points as a tie, and test the best spots twice.
- **Speed comes from two downloads.** The script also tries a third, 100 MB file, but that server failed in every
  included run. Failed downloads are left out of the average.
- **DNS times are high for everyone.** They include starting the lookup tool, so use them to compare spots, not to
  judge a DNS server.
- **macOS only.** The script reads the output of the macOS `ping`. Its raw logs contain your Mac's hostname, so remove
  that line before you share one.

## Layout

```
wifi_cell_stability_test.sh     measures one spot
plot_results.py                 scores every spot and draws the charts
download_variability_test.py    two-minute speed test
net_tests/                      measurements: CSV files, raw logs, graphs/
docs/assets/                    README images and build_assets.py, which draws them from net_tests/
```

## Licence

[MIT](LICENSE)

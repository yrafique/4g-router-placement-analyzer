# 4G Router Placement Network Test Suite

A comprehensive network testing toolkit for finding the optimal placement location for your 4G router based on stability, latency, and download speed measurements.

## Quick Start

```bash
# 1. Run test at each location (~10 min per location)
./wifi_cell_stability_test.sh

# 2. After testing all locations, generate comparison charts
python3 plot_results.py

# 3. (Optional) Run download variability test at best location
python3 download_variability_test.py
```

## Files

| File | Description |
|------|-------------|
| `wifi_cell_stability_test.sh` | Main test script - runs ping, speed, and DNS tests |
| `plot_results.py` | Generates comparison charts across all tested locations |
| `download_variability_test.py` | 120-second download test showing speed stability |
| `requirements.txt` | Python dependencies |

## Test Suite Details

### wifi_cell_stability_test.sh
Runs a comprehensive ~10 minute test including:
- **6 Ping Tests**: Baseline, payload variants (512B, 1400B), rapid-fire stress tests
- **3 Speed Tests**: Cloudflare 10MB, 25MB, Hetzner 100MB
- **3 DNS Tests**: Cloudflare (1.1.1.1), Google (8.8.8.8), Quad9 (9.9.9.9)

### plot_results.py
Generates visualizations:
- Per-location summary graphs
- Cross-location comparison charts
- Overall ranking with network quality scores

### download_variability_test.py
Measures speed consistency over 120 seconds:
- Max/Min/Average speeds
- Variability percentage
- Assessment for video/audio call suitability

## Output Structure

```
TestConnection/
├── wifi_cell_stability_test.sh
├── plot_results.py
├── download_variability_test.py
├── requirements.txt
├── README.md
└── net_tests/
    ├── ping_results.csv          # All ping test data
    ├── speed_results.csv         # All speed test data
    ├── dns_results.csv           # All DNS test data
    ├── <location>__<timestamp>.txt   # Raw logs per test
    └── graphs/
        ├── comparison.png        # Cross-location comparison
        ├── ranking.png           # Final rankings
        ├── <location>_summary.png    # Per-location details
        └── download_variability_latest.png
```

## Test Results Summary

### Locations Tested
1. Living Room Near Outlet
2. Yousefs Room Near Outlet
3. Yousefs Room Near Window
4. Moms Room
5. Yousefs Room Window (Retest)

### Final Rankings

| Rank | Location | Score | Latency | Speed | Jitter |
|------|----------|-------|---------|-------|--------|
| 1 | Yousefs Room Window (Retest) | 85.0/100 | 59.6ms | 85.2 Mbps | 5.7ms |
| 2 | Yousefs Room Near Window | 74.4/100 | 65.9ms | 56.6 Mbps | 8.6ms |
| 3 | Yousefs Room Near Outlet | 64.9/100 | 78.9ms | 36.6 Mbps | 17.6ms |
| 4 | Living Room Near Outlet | 56.2/100 | 128.8ms | 54.7 Mbps | 78.3ms |
| 5 | Moms Room | 53.0/100 | 81.7ms | 26.5 Mbps | 59.1ms |

### Recommendation
**Yousefs Room Near Window** - Best for video/audio calls due to:
- Lowest jitter (5.7ms) - smooth audio
- Fastest speeds (85 Mbps)
- Zero packet loss
- Lowest latency (59.6ms)

## Requirements

- macOS (uses native `ping` command)
- Python 3.x
- Python packages: `pandas`, `numpy`, `matplotlib`

```bash
pip3 install pandas numpy matplotlib
```

## Key Metrics Explained

| Metric | Ideal Value | Impact on Calls |
|--------|-------------|-----------------|
| **Jitter** | <30ms | Low = smooth audio, no stuttering |
| **Latency** | <100ms | Low = natural conversation flow |
| **Packet Loss** | <1% | Low = no dropped frames/audio |
| **Speed** | >10 Mbps | Higher = better video quality |
| **Variability** | <35% | Low = consistent experience |

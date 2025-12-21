#!/usr/bin/env python3
"""
download_variability_test.py - Test download speed variability over time

Runs download tests for 120 seconds and plots:
- Speed over time
- Max, Min, Average lines
- Variability analysis

Usage:
    python3 download_variability_test.py
"""

import os
import sys
import time
import subprocess
import statistics
from datetime import datetime

try:
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("Error: matplotlib and numpy required")
    print("Install with: pip3 install matplotlib numpy")
    sys.exit(1)

# Configuration
TEST_DURATION = 120  # seconds
OUTPUT_DIR = "net_tests/graphs"

# Test URLs - Cloudflare speed test endpoints
TEST_URLS = [
    ("https://speed.cloudflare.com/__down?bytes=5000000", "Cloudflare_5MB", 5000000),
    ("https://speed.cloudflare.com/__down?bytes=10000000", "Cloudflare_10MB", 10000000),
]


def measure_download_speed(url, expected_bytes):
    """Measure download speed using curl."""
    try:
        result = subprocess.run(
            ['curl', '-w', '%{size_download} %{time_total}', '-o', '/dev/null', '-s',
             '--connect-timeout', '5', '--max-time', '30', url],
            capture_output=True, text=True, timeout=35
        )

        if result.returncode == 0:
            parts = result.stdout.strip().split()
            if len(parts) >= 2:
                bytes_downloaded = float(parts[0])
                time_taken = float(parts[1])
                if time_taken > 0 and bytes_downloaded > 0:
                    speed_mbps = (bytes_downloaded * 8) / (time_taken * 1_000_000)
                    return speed_mbps, bytes_downloaded, time_taken
    except Exception as e:
        pass

    return None, None, None


def run_test():
    """Run the download variability test."""
    print("\n" + "="*60)
    print("  Download Speed Variability Test (120 seconds)")
    print("="*60)
    print(f"\nRunning continuous downloads for {TEST_DURATION} seconds...")
    print("This will measure speed variability over time.\n")

    results = []
    test_start = time.time()
    measurement_count = 0
    url_index = 0

    print("Progress: ", end="", flush=True)

    while time.time() - test_start < TEST_DURATION:
        elapsed = time.time() - test_start

        # Alternate between URLs
        url, name, expected = TEST_URLS[url_index % len(TEST_URLS)]
        url_index += 1

        speed, bytes_dl, duration = measure_download_speed(url, expected)

        if speed is not None:
            results.append({
                'elapsed': elapsed,
                'speed_mbps': speed,
                'source': name,
                'bytes': bytes_dl,
                'duration': duration
            })
            measurement_count += 1

            # Progress indicator
            if measurement_count % 5 == 0:
                print(f".", end="", flush=True)

    print(f" Done! ({measurement_count} measurements)\n")

    return results


def analyze_and_plot(results):
    """Analyze results and create plot."""
    if not results or len(results) < 2:
        print("Error: Not enough measurements collected")
        return None

    # Extract data
    times = [r['elapsed'] for r in results]
    speeds = [r['speed_mbps'] for r in results]

    # Calculate statistics
    avg_speed = statistics.mean(speeds)
    max_speed = max(speeds)
    min_speed = min(speeds)
    std_dev = statistics.stdev(speeds) if len(speeds) > 1 else 0
    variability_pct = (std_dev / avg_speed * 100) if avg_speed > 0 else 0

    # Create time bins for smoothed line
    bin_size = 10  # 10 second bins
    time_bins = {}
    for r in results:
        bin_idx = int(r['elapsed'] // bin_size) * bin_size
        if bin_idx not in time_bins:
            time_bins[bin_idx] = []
        time_bins[bin_idx].append(r['speed_mbps'])

    binned_times = sorted(time_bins.keys())
    binned_avg = [statistics.mean(time_bins[t]) for t in binned_times]
    binned_max = [max(time_bins[t]) for t in binned_times]
    binned_min = [min(time_bins[t]) for t in binned_times]

    # Print statistics
    print("="*60)
    print("  SPEED VARIABILITY ANALYSIS")
    print("="*60)
    print(f"\n  Total measurements: {len(results)}")
    print(f"  Test duration: {max(times):.1f} seconds\n")
    print(f"  {'Metric':<20} {'Value':>15}")
    print(f"  {'-'*35}")
    print(f"  {'Maximum Speed':<20} {max_speed:>12.2f} Mbps")
    print(f"  {'Average Speed':<20} {avg_speed:>12.2f} Mbps")
    print(f"  {'Minimum Speed':<20} {min_speed:>12.2f} Mbps")
    print(f"  {'Std Deviation':<20} {std_dev:>12.2f} Mbps")
    print(f"  {'Variability':<20} {variability_pct:>11.1f}%")
    print()

    # Create the plot
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    fig.suptitle('Download Speed Variability Test (120 seconds)\nYousefs Room Near Window',
                 fontsize=16, fontweight='bold')

    # Top plot: Individual measurements
    ax1 = axes[0]

    # Scatter plot of all measurements
    ax1.scatter(times, speeds, alpha=0.6, s=40, color='#2196F3', label='Measurements', zorder=3)

    # Add smoothed line through points
    if len(times) > 5:
        # Sort by time and apply moving average
        sorted_pairs = sorted(zip(times, speeds))
        sorted_times = [p[0] for p in sorted_pairs]
        sorted_speeds = [p[1] for p in sorted_pairs]

        window = min(5, len(sorted_speeds))
        smoothed = np.convolve(sorted_speeds, np.ones(window)/window, mode='valid')
        smooth_times = sorted_times[window-1:]
        ax1.plot(smooth_times, smoothed, color='#1976D2', linewidth=2.5, alpha=0.8,
                label='Trend (moving avg)', zorder=4)

    # Reference lines
    ax1.axhline(y=max_speed, color='#F44336', linestyle='--', linewidth=2,
               label=f'Max: {max_speed:.1f} Mbps', zorder=2)
    ax1.axhline(y=avg_speed, color='#4CAF50', linestyle='-', linewidth=2.5,
               label=f'Avg: {avg_speed:.1f} Mbps', zorder=2)
    ax1.axhline(y=min_speed, color='#FF9800', linestyle='--', linewidth=2,
               label=f'Min: {min_speed:.1f} Mbps', zorder=2)

    ax1.set_xlabel('Time (seconds)', fontsize=11)
    ax1.set_ylabel('Download Speed (Mbps)', fontsize=11)
    ax1.set_title('Individual Speed Measurements Over Time', fontsize=12, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=9)
    ax1.grid(True, alpha=0.3, zorder=1)
    ax1.set_xlim(0, TEST_DURATION)
    ax1.set_ylim(0, max_speed * 1.3)

    # Bottom plot: Binned statistics with fill
    ax2 = axes[1]

    # Fill between min and max
    ax2.fill_between(binned_times, binned_min, binned_max, alpha=0.3, color='#2196F3',
                     label='Min-Max Range', step='mid')
    ax2.step(binned_times, binned_max, color='#F44336', linewidth=2, linestyle='--',
             where='mid', label=f'Max: {max_speed:.1f} Mbps')
    ax2.step(binned_times, binned_avg, color='#4CAF50', linewidth=3,
             where='mid', label=f'Average: {avg_speed:.1f} Mbps')
    ax2.step(binned_times, binned_min, color='#FF9800', linewidth=2, linestyle='--',
             where='mid', label=f'Min: {min_speed:.1f} Mbps')

    ax2.set_xlabel('Time (seconds)', fontsize=11)
    ax2.set_ylabel('Download Speed (Mbps)', fontsize=11)
    ax2.set_title(f'Speed Statistics (10-second bins) | Variability: ±{std_dev:.1f} Mbps ({variability_pct:.1f}%)',
                 fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=10)
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(0, TEST_DURATION)
    ax2.set_ylim(0, max_speed * 1.3)

    # Add stats box
    stats_text = (f'Max: {max_speed:.1f} Mbps\n'
                  f'Avg: {avg_speed:.1f} Mbps\n'
                  f'Min: {min_speed:.1f} Mbps\n'
                  f'StdDev: {std_dev:.1f} Mbps\n'
                  f'Variability: {variability_pct:.1f}%')
    props = dict(boxstyle='round', facecolor='lightyellow', alpha=0.9, edgecolor='gray')
    ax2.text(0.02, 0.97, stats_text, transform=ax2.transAxes, fontsize=11,
             verticalalignment='top', bbox=props, fontfamily='monospace')

    plt.tight_layout()

    # Save plot
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(OUTPUT_DIR, f'download_variability_{timestamp}.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')

    # Also save as latest
    latest_path = os.path.join(OUTPUT_DIR, 'download_variability_latest.png')
    plt.savefig(latest_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()

    print(f"📊 Plot saved to: {output_path}")
    print(f"📊 Latest plot: {latest_path}\n")

    return {
        'max': max_speed,
        'avg': avg_speed,
        'min': min_speed,
        'std_dev': std_dev,
        'variability_pct': variability_pct
    }


def main():
    results = run_test()
    stats = analyze_and_plot(results)

    if stats:
        print("="*60)
        print("  ASSESSMENT FOR VIDEO/AUDIO CALLS")
        print("="*60)
        print(f"\n  Speed variability: {stats['variability_pct']:.1f}%")
        print(f"  Speed range: {stats['min']:.1f} - {stats['max']:.1f} Mbps")
        print()

        if stats['variability_pct'] < 20:
            print("  ✅ EXCELLENT - Very stable connection")
            print("     Perfect for HD video calls")
        elif stats['variability_pct'] < 35:
            print("  ✅ GOOD - Acceptable stability")
            print("     Suitable for most video calls")
        elif stats['variability_pct'] < 50:
            print("  ⚠️  FAIR - Moderate variability")
            print("     May experience occasional quality drops")
        else:
            print("  ❌ POOR - High variability")
            print("     May cause buffering and quality issues")

        print()

        if stats['min'] >= 10:
            print("  ✅ Minimum speed sufficient for HD video")
        elif stats['min'] >= 5:
            print("  ⚠️  Minimum speed OK for SD video")
        else:
            print("  ❌ Minimum speed may cause issues")

        print()


if __name__ == "__main__":
    main()

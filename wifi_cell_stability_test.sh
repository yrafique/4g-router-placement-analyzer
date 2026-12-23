#!/usr/bin/env bash
#
# wifi_cell_stability_test.sh - Comprehensive network stability test for 4G router placement
#
# Usage:
#   chmod +x wifi_cell_stability_test.sh
#   ./wifi_cell_stability_test.sh
#
# This script runs a thorough ~10 minute test including:
#   - Multiple ping tests (baseline, payload variants, rapid-fire stress tests)
#   - Download speed tests from multiple servers
#   - DNS resolution timing
#
# The script will prompt for a location name which will be used to label
# all results and plots for easy comparison across locations.
#
# After testing all locations, run: python3 plot_results.py
#

set -euo pipefail

# Configuration
OUTPUT_DIR="net_tests"
PING_CSV="${OUTPUT_DIR}/ping_results.csv"
SPEED_CSV="${OUTPUT_DIR}/speed_results.csv"
DNS_CSV="${OUTPUT_DIR}/dns_results.csv"

# Test file URLs for download speed tests
SPEED_TEST_URLS=(
    "https://speed.cloudflare.com/__down?bytes=10000000|Cloudflare_10MB|10000000"
    "https://speed.cloudflare.com/__down?bytes=25000000|Cloudflare_25MB|25000000"
    "https://speed.hetzner.de/100MB.bin|Hetzner_100MB|104857600"
)

# DNS servers to test
DNS_SERVERS=(
    "1.1.1.1|Cloudflare"
    "8.8.8.8|Google"
    "9.9.9.9|Quad9"
)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Progress tracking
TOTAL_TESTS=10  # 6 ping runs, 3 downloads, and 1 step for all DNS lookups
CURRENT_TEST=0

# Sanitize location string
sanitize_location() {
    echo "$1" | tr '[:upper:]' '[:lower:]' | tr ' ' '_' | sed 's/[^a-z0-9_-]//g'
}

# Quote a CSV value if it holds a comma or a quote
csv_field() {
    if [[ "$1" == *[,\"]* ]]; then
        printf '"%s"\n' "$(printf '%s' "$1" | sed 's/"/""/g')"
    else
        printf '%s\n' "$1"
    fi
}

# The timestamp and location that start each CSV row; the location may be quoted
ROW_START='^[^,]*,("([^"]|"")*"|[^,]*),'

# Print progress bar
print_progress() {
    local test_name="$1"
    CURRENT_TEST=$((CURRENT_TEST + 1))
    local pct=$((CURRENT_TEST * 100 / TOTAL_TESTS))
    local filled=$((pct / 5))
    local empty=$((20 - filled))

    printf "\n${BLUE}[%3d%%]${NC} " "$pct"
    printf '['
    for ((i=0; i<filled; i++)); do printf '█'; done
    for ((i=0; i<empty; i++)); do printf '░'; done
    printf '] '
    printf "${YELLOW}%s${NC}\n" "$test_name"
}

# Pre-check: verify internet connectivity
check_internet() {
    echo -e "${BLUE}Checking internet connectivity...${NC}"
    if ! ping -c 1 -W 3000 1.1.1.1 >/dev/null 2>&1; then
        echo -e "${RED}ERROR: Cannot reach 1.1.1.1${NC}"
        echo ""
        echo "Possible issues:"
        echo "  - Wi-Fi/Cellular is not connected"
        echo "  - Router is offline or misconfigured"
        echo "  - ISP outage"
        echo ""
        echo "Please check your network connection and try again."
        exit 1
    fi
    echo -e "${GREEN}Internet connectivity OK.${NC}"
    echo ""
}

# Initialize CSV files with headers if they don't exist
init_csv_files() {
    mkdir -p "$OUTPUT_DIR"

    if [[ ! -f "$PING_CSV" ]]; then
        echo "timestamp,location,target,test_type,count,interval,payload_bytes,packet_loss_pct,min_ms,avg_ms,max_ms,stddev_ms" > "$PING_CSV"
    fi

    if [[ ! -f "$SPEED_CSV" ]]; then
        echo "timestamp,location,server,file_size_bytes,download_time_sec,speed_mbps" > "$SPEED_CSV"
    fi

    if [[ ! -f "$DNS_CSV" ]]; then
        echo "timestamp,location,dns_server,dns_name,query_time_ms,success" > "$DNS_CSV"
    fi
}

# Parse macOS ping statistics
parse_ping_stats() {
    local ping_output="$1"

    local packet_loss
    packet_loss=$(echo "$ping_output" | grep -E 'packet loss' | sed -E 's/.*[[:space:]]([0-9.]+)%[[:space:]]*packet loss.*/\1/' 2>/dev/null || echo "NA")

    local rtt_line
    rtt_line=$(echo "$ping_output" | grep -E 'round-trip|rtt' || echo "")

    local min_ms="NA"
    local avg_ms="NA"
    local max_ms="NA"
    local stddev_ms="NA"

    if [[ -n "$rtt_line" ]]; then
        local stats
        stats=$(echo "$rtt_line" | sed -E 's/.*= ([0-9.]+)\/([0-9.]+)\/([0-9.]+)\/([0-9.]+) ms.*/\1 \2 \3 \4/' 2>/dev/null || echo "")
        if [[ -n "$stats" && "$stats" != "$rtt_line" ]]; then
            min_ms=$(echo "$stats" | awk '{print $1}')
            avg_ms=$(echo "$stats" | awk '{print $2}')
            max_ms=$(echo "$stats" | awk '{print $3}')
            stddev_ms=$(echo "$stats" | awk '{print $4}')
        fi
    fi

    if [[ ! "$packet_loss" =~ ^[0-9.]+$ ]]; then
        packet_loss="NA"
    fi

    echo "${packet_loss}|${min_ms}|${avg_ms}|${max_ms}|${stddev_ms}"
}

# Run a single ping test
run_ping_test() {
    local target="$1"
    local count="$2"
    local interval="$3"
    local payload="$4"
    local test_type="$5"
    local results_file="$6"
    local timestamp="$7"
    local location="$8"

    local ping_args=("-c" "$count")

    if [[ "$interval" != "1" ]]; then
        ping_args+=("-i" "$interval")
    fi

    if [[ "$payload" != "56" ]]; then
        ping_args+=("-s" "$payload")
    fi

    ping_args+=("$target")

    local cmd_str="ping ${ping_args[*]}"

    echo "  Command: $cmd_str"
    echo "" >> "$results_file"
    echo "========================================" >> "$results_file"
    echo "Test: $test_type" >> "$results_file"
    echo "Command: $cmd_str" >> "$results_file"
    echo "Started: $(date '+%Y-%m-%d %H:%M:%S')" >> "$results_file"
    echo "========================================" >> "$results_file"

    local ping_output
    if ping_output=$(ping "${ping_args[@]}" 2>&1); then
        :
    fi

    echo "$ping_output" >> "$results_file"
    echo "" >> "$results_file"

    local stats
    stats=$(parse_ping_stats "$ping_output")

    local packet_loss min_ms avg_ms max_ms stddev_ms
    IFS='|' read -r packet_loss min_ms avg_ms max_ms stddev_ms <<< "$stats"

    # Append to CSV
    echo "${timestamp},$(csv_field "$location"),${target},${test_type},${count},${interval},${payload},${packet_loss},${min_ms},${avg_ms},${max_ms},${stddev_ms}" >> "$PING_CSV"

    # Display result with color coding
    if [[ "$packet_loss" != "NA" && "$avg_ms" != "NA" ]]; then
        local loss_color="$GREEN"
        if (( $(echo "$packet_loss > 5" | bc -l 2>/dev/null || echo 0) )); then
            loss_color="$RED"
        elif (( $(echo "$packet_loss > 0" | bc -l 2>/dev/null || echo 0) )); then
            loss_color="$YELLOW"
        fi
        echo -e "  Result: ${loss_color}Loss: ${packet_loss}%${NC}, Avg: ${avg_ms}ms, Jitter: ${stddev_ms}ms"
    else
        echo -e "  Result: ${RED}Could not parse results${NC}"
    fi
}

# Run download speed test
run_speed_test() {
    local url="$1"
    local server_name="$2"
    local expected_size="$3"
    local results_file="$4"
    local timestamp="$5"
    local location="$6"

    echo "  Downloading from: $server_name"
    echo "" >> "$results_file"
    echo "========================================" >> "$results_file"
    echo "Speed Test: $server_name" >> "$results_file"
    echo "URL: $url" >> "$results_file"
    echo "Expected size: $expected_size bytes" >> "$results_file"
    echo "Started: $(date '+%Y-%m-%d %H:%M:%S')" >> "$results_file"
    echo "========================================" >> "$results_file"

    local bytes duration speed_mbps

    # Download to /dev/null, capture size and time
    local curl_output
    if curl_output=$(curl -w "%{size_download} %{time_total}" -o /dev/null -s --connect-timeout 10 --max-time 180 "$url" 2>&1); then
        bytes=$(echo "$curl_output" | awk '{print $1}')
        duration=$(echo "$curl_output" | awk '{print $2}')

        if [[ -n "$bytes" && -n "$duration" && "$bytes" != "0" ]]; then
            # Calculate speed in Mbps
            speed_mbps=$(echo "scale=2; ($bytes * 8) / ($duration * 1000000)" | bc -l 2>/dev/null || echo "NA")

            echo "Downloaded: $bytes bytes in ${duration}s" >> "$results_file"
            echo "Speed: ${speed_mbps} Mbps" >> "$results_file"

            if [[ "$speed_mbps" != "NA" ]]; then
                # Color code based on speed
                local speed_color="$GREEN"
                local speed_val
                speed_val=$(echo "$speed_mbps" | cut -d. -f1)
                if [[ "$speed_val" -lt 10 ]]; then
                    speed_color="$RED"
                elif [[ "$speed_val" -lt 25 ]]; then
                    speed_color="$YELLOW"
                fi
                echo -e "  Result: ${speed_color}${speed_mbps} Mbps${NC} (${bytes} bytes in ${duration}s)"
            else
                echo -e "  Result: ${YELLOW}Downloaded but could not calculate speed${NC}"
                speed_mbps="NA"
            fi
        else
            echo -e "  Result: ${RED}Download failed or zero bytes received${NC}"
            echo "Download failed: zero bytes" >> "$results_file"
            bytes="NA"
            duration="NA"
            speed_mbps="NA"
        fi
    else
        echo -e "  Result: ${RED}Download failed (connection error)${NC}"
        echo "Download failed: connection error" >> "$results_file"
        bytes="NA"
        duration="NA"
        speed_mbps="NA"
    fi

    echo "" >> "$results_file"

    # Append to CSV
    echo "${timestamp},$(csv_field "$location"),${server_name},${bytes},${duration},${speed_mbps}" >> "$SPEED_CSV"
}

# Run DNS resolution test
run_dns_test() {
    local dns_server="$1"
    local dns_name="$2"
    local domain="$3"
    local results_file="$4"
    local timestamp="$5"
    local location="$6"

    echo "  Testing DNS: $dns_name ($dns_server)"

    local start_time end_time query_time success

    # Use python for millisecond precision timing
    start_time=$(python3 -c "import time; print(int(time.time() * 1000))")

    if nslookup "$domain" "$dns_server" >/dev/null 2>&1; then
        end_time=$(python3 -c "import time; print(int(time.time() * 1000))")
        query_time=$((end_time - start_time))
        success="true"

        # Color code DNS response time
        local dns_color="$GREEN"
        if [[ "$query_time" -gt 200 ]]; then
            dns_color="$RED"
        elif [[ "$query_time" -gt 100 ]]; then
            dns_color="$YELLOW"
        fi
        echo -e "  Result: ${dns_color}${query_time}ms${NC}"
    else
        query_time="NA"
        success="false"
        echo -e "  Result: ${RED}Failed${NC}"
    fi

    # Log to results file
    echo "DNS test: $dns_name ($dns_server) -> ${query_time}ms (success: $success)" >> "$results_file"

    # Append to CSV
    echo "${timestamp},$(csv_field "$location"),${dns_server},${dns_name},${query_time},${success}" >> "$DNS_CSV"
}

# Main script
main() {
    echo ""
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║    4G Router Placement - Comprehensive Network Test Suite    ║${NC}"
    echo -e "${CYAN}║                    (~10 minutes per location)                ║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""

    # Prompt for location - this will be used for plot labels
    echo -e "${YELLOW}Enter a descriptive location name for this test.${NC}"
    echo -e "${YELLOW}This name will be used to label results in comparison charts.${NC}"
    echo ""
    read -rp "Location name (e.g., 'Living Room Window'): " location_input

    if [[ -z "$location_input" ]]; then
        echo -e "${RED}ERROR: Location name cannot be empty.${NC}"
        exit 1
    fi

    echo ""
    echo -e "Testing location: ${GREEN}${location_input}${NC}"
    echo ""

    # Check internet
    check_internet

    # Initialize CSV files
    init_csv_files

    local timestamp
    timestamp=$(date '+%Y%m%d_%H%M%S')
    local sanitized_location
    sanitized_location=$(sanitize_location "$location_input")
    local results_file="${OUTPUT_DIR}/${sanitized_location}__${timestamp}.txt"

    # Write header to results file
    {
        echo "Comprehensive Network Stability Test Results"
        echo "============================================="
        echo "Location: $location_input"
        echo "Date: $(date '+%Y-%m-%d %H:%M:%S')"
        echo "Hostname: $(hostname)"
        echo ""
    } > "$results_file"

    echo -e "Results will be saved to: ${BLUE}$results_file${NC}"
    echo ""
    echo -e "${CYAN}Starting comprehensive tests...${NC}"

    local start_time
    start_time=$(date +%s)

    # ==================== PING TESTS ====================

    print_progress "Ping Test 1/6: Baseline to Cloudflare (1.1.1.1)"
    run_ping_test "1.1.1.1" 100 1 56 "baseline_cloudflare" "$results_file" "$timestamp" "$location_input"

    print_progress "Ping Test 2/6: Baseline to Google (8.8.8.8)"
    run_ping_test "8.8.8.8" 100 1 56 "baseline_google" "$results_file" "$timestamp" "$location_input"

    print_progress "Ping Test 3/6: Medium payload (512 bytes)"
    run_ping_test "1.1.1.1" 100 1 512 "medium_payload" "$results_file" "$timestamp" "$location_input"

    print_progress "Ping Test 4/6: Large payload (1400 bytes)"
    run_ping_test "1.1.1.1" 100 1 1400 "large_payload" "$results_file" "$timestamp" "$location_input"

    print_progress "Ping Test 5/6: Rapid-fire stress test to Cloudflare"
    run_ping_test "1.1.1.1" 250 0.2 56 "rapid_cloudflare" "$results_file" "$timestamp" "$location_input"

    print_progress "Ping Test 6/6: Rapid-fire stress test to Google"
    run_ping_test "8.8.8.8" 250 0.2 56 "rapid_google" "$results_file" "$timestamp" "$location_input"

    # ==================== SPEED TESTS ====================

    for url_info in "${SPEED_TEST_URLS[@]}"; do
        IFS='|' read -r url name size <<< "$url_info"
        print_progress "Speed Test: $name"
        run_speed_test "$url" "$name" "$size" "$results_file" "$timestamp" "$location_input"
    done

    # ==================== DNS TESTS ====================

    print_progress "DNS Resolution Tests"
    echo "" >> "$results_file"
    echo "========================================" >> "$results_file"
    echo "DNS Resolution Tests" >> "$results_file"
    echo "========================================" >> "$results_file"

    for dns_info in "${DNS_SERVERS[@]}"; do
        IFS='|' read -r server name <<< "$dns_info"
        run_dns_test "$server" "$name" "google.com" "$results_file" "$timestamp" "$location_input"
    done

    # ==================== SUMMARY ====================

    local end_time duration_min duration_sec
    end_time=$(date +%s)
    duration_sec=$((end_time - start_time))
    duration_min=$((duration_sec / 60))
    duration_sec_rem=$((duration_sec % 60))

    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                     Testing Complete!                        ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "Location tested: ${CYAN}${location_input}${NC}"
    echo -e "Duration: ${duration_min}m ${duration_sec_rem}s"
    echo ""
    echo -e "${BLUE}Files updated:${NC}"
    echo "  Full log:    $results_file"
    echo "  Ping CSV:    $PING_CSV"
    echo "  Speed CSV:   $SPEED_CSV"
    echo "  DNS CSV:     $DNS_CSV"
    echo ""

    # Show summary for this location
    echo -e "${YELLOW}=== Results Summary for: ${location_input} ===${NC}"
    echo ""
    echo -e "${CYAN}Ping Tests:${NC}"
    grep "^${timestamp}" "$PING_CSV" 2>/dev/null | sed -E "s/${ROW_START}//" | while IFS=',' read -r tgt ttype cnt intv pay loss minv avg maxv std; do
        printf "  %-20s Loss: %5s%%  Avg: %8sms  Jitter: %sms\n" "$ttype" "$loss" "$avg" "$std"
    done
    echo ""

    echo -e "${CYAN}Speed Tests:${NC}"
    grep "^${timestamp}" "$SPEED_CSV" 2>/dev/null | sed -E "s/${ROW_START}//" | while IFS=',' read -r srv size dur spd; do
        printf "  %-20s %s Mbps\n" "$srv" "$spd"
    done
    echo ""

    echo -e "${CYAN}DNS Tests:${NC}"
    grep "^${timestamp}" "$DNS_CSV" 2>/dev/null | sed -E "s/${ROW_START}//" | while IFS=',' read -r srv name qtime succ; do
        printf "  %-12s %sms\n" "$name" "$qtime"
    done
    echo ""

    # Count total locations tested
    local location_count
    location_count=$(sed -E "s/${ROW_START}.*/\1/" "$PING_CSV" 2>/dev/null | tail -n +2 | sort -u | wc -l | tr -d ' ')

    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "Total locations tested so far: ${GREEN}${location_count}${NC}"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "  1. Move router to next location and run this script again"
    echo -e "  2. After testing all locations, run: ${CYAN}python3 plot_results.py${NC}"
    echo ""
}

main "$@"

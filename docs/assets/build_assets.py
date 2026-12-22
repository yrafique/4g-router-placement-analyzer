"""Draws the README images from the measurements in net_tests/, each in a light and a dark version.

Run from the repo root: python3 docs/assets/build_assets.py   (standard library only)

Scores come from the CSV files with the same formula as plot_results.py; the traces are the ping lines
of the raw logs. The floor plan is an illustration, not a real home.
"""
import csv
import re
import statistics as st
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent
DATA = OUT.parents[1] / "net_tests"
W = 640                                     # units; text of 22 or more stays readable on a phone
SANS = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "light": dict(card="#f5f9fa", line="#cfdde1", ink="#1d2426", muted="#56646a", accent="#0f7489", soft="#d9edf1",
                  wall="#8fa3aa", warn="#b3541e", on="#ffffff"),
    "dark": dict(card="#12191c", line="#2b383d", ink="#e8eff1", muted="#9fb0b6", accent="#4cc4d9", soft="#17343b",
                 wall="#60757d", warn="#f0955c", on="#0b1214"),
}
# location in the CSVs -> short name, in the order the spots were tested
RUNS = [("Living Room Near Outlet", "Living room"), ("Bedroom A Near Outlet", "Bedroom A, outlet"),
        ("Bedroom A Near Window", "Bedroom A, window"), ("Bedroom B", "Bedroom B"),
        ("Bedroom A Window (Retest)", "Bedroom A, window again")]

ICON = ('<defs><linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2ba7bd"/>'
        '<stop offset="1" stop-color="#167c92"/></linearGradient></defs>'
        '<rect width="512" height="512" rx="115" fill="url(#tile)"/>'
        '<g fill="none" stroke="#fff" stroke-width="28" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M236 110H110v292h292V276"/><path d="M232 402v-96"/>'
        '<path d="M288 224a74 74 0 0 1 0-104M392 224a74 74 0 0 0 0-104"/></g><circle cx="340" cy="172" r="27" fill="#fff"/>')


# ------------------------------------------------------------------ data
def rows(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def score():
    """{location: metrics}, the formula of calculate_location_scores() in plot_results.py."""
    ping, speed, dns, out = rows("ping_results.csv"), rows("speed_results.csv"), rows("dns_results.csv"), {}
    for loc, _ in RUNS:
        def mean(table, col):
            return st.mean(float(r[col]) for r in table if r["location"] == loc and r[col] != "NA")
        m = dict(latency=mean(ping, "avg_ms"), jitter=mean(ping, "stddev_ms"), loss=mean(ping, "packet_loss_pct"),
                 speed=mean(speed, "speed_mbps"), dns=mean(dns, "query_time_ms"))
        m["score"] = (.25 * max(0, 100 - (m["latency"] - 20) * .5) + .15 * max(0, 100 - m["jitter"] * 2)
                      + .25 * max(0, 100 - m["loss"] * 10) + .25 * min(100, m["speed"]) + .10 * max(0, 100 - (m["dns"] - 20) * .3))
        out[loc] = m
    return out


def pings(loc):
    """Every answered ping of a run, in the order it was sent."""
    run = next(r["timestamp"] for r in rows("ping_results.csv") if r["location"] == loc)
    log = next(DATA.glob(f"*__{run}.txt"))
    return [float(v) for v in re.findall(r"icmp_seq=\d+ ttl=\d+ time=([\d.]+) ms", log.read_text())]


# ------------------------------------------------------------------ drawing
def text(t, x, y, s, size=22, fill="ink", weight=500, anchor="start", mono=False, extra=""):
    track = f' letter-spacing="{-size * .02:g}"' if size >= 30 else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{MONO if mono else SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{t[fill]}" text-anchor="{anchor}"{track}{extra}>{s}</text>')


def save(name, h, title, desc, draw, css=""):
    for mode, t in THEMES.items():
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
               f'aria-labelledby="t d">\n<title id="t">{title}</title>\n<desc id="d">{desc}</desc>\n'
               + (f"<style>{css}</style>\n" if css else "")
               + f'<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="18" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>\n'
               + draw(t) + "\n</svg>\n")
        ET.fromstring(doc)
        (OUT / f"{name}-{mode}.svg").write_text(doc, encoding="utf-8")


def router(t, cls=""):
    """Router marker centred on 0,0, with the signal it sends out."""
    arcs = "".join(f'<path d="M{-r*.7:.1f} {-r*.7:.1f}a{r} {r} 0 0 0 0 {r*1.4:.1f}M{r*.7:.1f} {-r*.7:.1f}a{r} {r} 0 0 1 0 {r*1.4:.1f}"/>' for r in (28, 41))
    return (f'<g{cls}><circle r="17" fill="{t["accent"]}"/><circle r="5.5" fill="{t["card"]}"/>'
            f'<g fill="none" stroke="{t["accent"]}" stroke-width="3.5" stroke-linecap="round">{arcs}</g></g>')


def hero(m):
    spots = dict(zip([r[0] for r in RUNS], [(150, 400), (366, 252), (545, 212), (470, 414), (545, 212)]))

    def draw(t):
        def num(loc, x, y, i):
            return text(t, x, y, f'{m[loc]["score"]:.0f}', 30, "ink", 700, "middle", extra=f' class="n n{i}"')
        wall = f'fill="none" stroke="{t["wall"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
        a, b, c, d, e = (r[0] for r in RUNS)
        room = lambda x, y, s: text(t, x, y, s, 22, "muted", 600)
        dot = lambda x, y: f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{t["muted"]}" stroke-width="3"/>'
        return "\n".join([
            f'<g transform="translate(28 30) scale({76/512:.5f})">{ICON}</g>',
            text(t, 124, 64, "Router Placement Analyzer", 32, "ink", 700),
            text(t, 124, 97, "Test each spot. Keep the best one.", 24, "muted"),
            # floor plan: outer wall with a window top right, two inner walls with door gaps
            f'<path d="M500 146H34V488H606V146H590" {wall}/>',
            f'<path d="M506 146h78" stroke="{t["accent"]}" stroke-width="4"/>',
            f'<path d="M300 146v138M300 356v132M300 330H424M496 330h110" {wall}/>',
            room(56, 186, "Living room"), room(322, 186, "Bedroom A"), room(322, 370, "Bedroom B"),
            text(t, 545, 134, "window", 22, "accent", 600, "middle"),
            dot(*spots[a]), dot(*spots[b]), dot(*spots[d]),
            num(a, 150, 456, 1), num(b, 366, 306, 2), num(d, 470, 468, 4), num(e, 545, 286, 5),
            router(t, ' class="r" transform="translate(545 212)"'),
        ])

    stops = [spots[r[0]] for r in RUNS]
    # rests at each spot, then moves on: 5 stops over 9 s, ending where the static picture is
    frames, slot = "", 100 / 5
    for i, (x, y) in enumerate(stops):
        frames += f"{i*slot:g}%,{i*slot+(slot*.62 if i < 4 else slot):g}%{{transform:translate({x}px,{y}px)}}"
    css = (f"@keyframes go{{{frames}}}@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}"
           ".r{animation:go 9s cubic-bezier(.2,.7,.2,1) .5s backwards}.n{animation:show .6s ease-out backwards}"
           + "".join(f".n{i}{{animation-delay:{.5 + (i-1)*1.8 + .5:g}s}}" for i in (1, 2, 4, 5))
           + "@media (prefers-reduced-motion:reduce){.r,.n{animation:none}}")
    g = lambda i: f'{m[RUNS[i][0]]["score"]:.0f}'
    save("hero", 520, "Router Placement Analyzer",
         f"A floor plan with a router moving from spot to spot. Each spot gets a score out of 100: living room {g(0)}, "
         f"Bedroom A by the outlet {g(1)}, Bedroom B {g(3)}, and Bedroom A by the window {g(4)}, the best, where the router stays.", draw, css)


def traces(m):
    cap, top, step, h = 300, 96, 106, 58
    order = sorted(RUNS, key=lambda r: -m[r[0]]["score"])
    data = {loc: pings(loc) for loc, _ in RUNS}

    def draw(t):
        b = [text(t, 28, 48, "Every ping, spot by spot", 26, "ink", 700), text(t, 612, 48, "score", 22, "muted", 500, "end")]
        for i, (loc, name) in enumerate(order):
            y, v = top + i * step, data[loc]
            base = y + 26 + h
            col = "accent" if i == 0 else "muted"
            pt = lambda k, ms: f"{28 + k * 508 / (len(v) - 1):.1f},{base - min(ms, cap) / cap * h:.1f}"
            b.append(text(t, 28, y + 8, name, 22, "ink", 600))
            b.append(text(t, 612, base - 12, f'{m[loc]["score"]:.0f}', 34, "accent" if i == 0 else "ink", 700, "end"))
            b.append(f'<path d="M28 {base}H536" stroke="{t["line"]}" stroke-width="1.5"/>')
            b.append(f'<polyline fill="none" stroke="{t[col]}" stroke-width="1.6" stroke-linejoin="round" points="{" ".join(pt(k, ms) for k, ms in enumerate(v))}"/>')
            over = sum(ms > cap for ms in v)
            if over:
                b.append(text(t, 536, y + 8, f"{over} over {cap} ms, worst {max(v)/1000:.1f} s", 22, "warn", 600, "end"))
        b.append(text(t, 28, top + 5 * step + 14, f"Height is latency, 0 to {cap} ms. About 900 pings a spot.", 22, "muted"))
        return "\n".join(b)
    save("traces", top + 5 * step + 40, "Every ping, spot by spot",
         "Latency of about 900 pings at each tested spot, best score first. " + " ".join(
             f'{name}: score {m[loc]["score"]:.0f}, {sum(x > cap for x in data[loc])} pings over {cap} ms, worst {max(data[loc]):.0f} ms.' for loc, name in order), draw)


def architecture():
    def draw(t):
        def box(y, h, title, lines, hub=False):
            return (f'<rect x="28" y="{y}" width="584" height="{h}" rx="16" fill="{t["soft"] if hub else t["card"]}" '
                    f'stroke="{t["accent"] if hub else t["line"]}" stroke-width="1.5"/>' + text(t, 50, y + 38, title, 22, "ink", 600, mono=True)
                    + "".join(text(t, 50, y + 72 + 29 * j, ln, 22, "muted") for j, ln in enumerate(lines)))

        def down(y0, y1):
            return (f'<path d="M320 {y0}V{y1-3}M312 {y1-11}l8 8 8-8" fill="none" stroke="{t["muted"]}" stroke-width="2.2" '
                    'stroke-linecap="round" stroke-linejoin="round"/>')
        parts, x, bar = [("latency", 25), ("loss", 25), ("speed", 25), ("jitter", 15), ("DNS", 10)], 50, []
        for i, (name, w) in enumerate(parts):
            px = w / 100 * 540
            bar.append(f'<rect x="{x:g}" y="482" width="{px-5:g}" height="42" rx="9" fill="{t["accent"]}"/>')
            bar.append(text(t, x + (px - 5) / 2, 511, str(w), 22, "on", 700, "middle"))
            bar.append(text(t, x + (px - 5) / 2, 552, name, 22, "muted", 500, "middle"))
            x += px
        return "\n".join([
            box(28, 146, "wifi_cell_stability_test.sh", ["run once per spot, about 9 minutes", "900 pings: normal, large and rapid", "3 downloads, 3 DNS lookups"]),
            down(174, 212),
            box(214, 117, "net_tests/", ["3 CSV files, one row per test", "1 raw log per run"]),
            down(331, 369),
            box(371, 206, "plot_results.py", ["one score out of 100, weighted:"], hub=True), *bar,
            down(577, 615),
            box(617, 88, "net_tests/graphs/", ["a chart per spot, a comparison, a ranking"]),
        ])
    save("architecture", 733, "How it works",
         "wifi_cell_stability_test.sh runs once per spot for about nine minutes: 900 pings, three downloads and three DNS lookups. "
         "It appends to three CSV files in net_tests and writes one raw log per run. plot_results.py turns them into one score out of 100, "
         "weighted latency 25, loss 25, speed 25, jitter 15 and DNS 10, and writes a chart per spot, a comparison and a ranking.", draw)


if __name__ == "__main__":
    metrics = score()
    (OUT / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" '
                                  'aria-labelledby="t">\n<title id="t">Router Placement Analyzer icon</title>\n' + ICON + "\n</svg>\n", encoding="utf-8")
    hero(metrics); traces(metrics); architecture()
    for loc, name in RUNS:
        print(f"{name:<24} " + "  ".join(f"{k} {v:.1f}" for k, v in metrics[loc].items()))

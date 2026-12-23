"""Draw the README pictures from net_tests/ and docs/terminal.json.  Run from the repo root: python3 docs/assets/build_assets.py

Standard library only. Scores use the formula of plot_results.py, and the build stops if they differ from
what plot_results.py printed. The house is an illustration, not the plan of a real home.
"""
import csv
import json
import re
import statistics as st

from kit import EASE, HERE, Pic, contrast, mix, save

DATA = HERE.parents[1] / "net_tests"
TERMINAL = json.loads((HERE.parent / "terminal.json").read_text())
COLOURS = {
    "light": dict(accent="#30b0c7", accent_ink="#0f6d80", on_accent="#04262d", warn="#a8480f"),
    "dark": dict(accent="#30b0c7", accent_ink="#5fcfe2", on_accent="#04262d", warn="#ffa066"),
}
# location in the CSVs -> short name, in the order the spots were tested
RUNS = [("Living Room Near Outlet", "Living room"), ("Bedroom A Near Outlet", "Bedroom A, outlet"),
        ("Bedroom A Near Window", "Bedroom A, window"), ("Bedroom B", "Bedroom B"),
        ("Bedroom A Window (Retest)", "Bedroom A, window again")]
WEIGHTS = {"latency": 25, "loss": 25, "speed": 25, "jitter": 15, "dns": 10}


# ------------------------------------------------------------------ data
def rows(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def score():
    """{location: points out of each weight}, the formula of calculate_location_scores() in plot_results.py."""
    ping, speed, dns, out = rows("ping_results.csv"), rows("speed_results.csv"), rows("dns_results.csv"), {}
    for loc, _ in RUNS:
        def mean(table, col):
            return st.mean(float(r[col]) for r in table if r["location"] == loc and r[col] != "NA")
        part = {"latency": 100 - (mean(ping, "avg_ms") - 20) * .5, "loss": 100 - mean(ping, "packet_loss_pct") * 10,
                "speed": min(100, mean(speed, "speed_mbps")), "jitter": 100 - mean(ping, "stddev_ms") * 2,
                "dns": 100 - (mean(dns, "query_time_ms") - 20) * .3}
        out[loc] = {k: max(0, part[k]) * w / 100 for k, w in WEIGHTS.items()}
        printed = next(l for l in TERMINAL["plot_results.py"] if l.startswith(f"  {loc}: "))
        assert f"{sum(out[loc].values()):.1f}/100" in printed, (printed, out[loc])
    return out


def pings(loc):
    """Every answered ping of a run, in the order it was sent."""
    run = next(r["timestamp"] for r in rows("ping_results.csv") if r["location"] == loc)
    return [float(v) for v in re.findall(r"icmp_seq=\d+ ttl=\d+ time=([\d.]+) ms", next(DATA.glob(f"*__{run}.txt")).read_text())]


POINTS = score()
SCORE = {loc: sum(p.values()) for loc, p in POINTS.items()}
BEST_FIRST = sorted(RUNS, key=lambda r: -SCORE[r[0]])


def ink_on(colour):
    return max(("#ffffff", "#04262d"), key=lambda k: contrast(k, colour))


# ------------------------------------------------------------------ hero: a house whose rooms fill to their score
def hero(p, ph, social=False):
    living, a_out, a_win, b_room, a_best = (SCORE[r[0]] for r in RUNS)
    s, ox, oy = (15.6, 176, 288) if ph else (28, 826, 226) if social else (37, 600, 434)
    full, wall = 4.0, 5.2                       # height of a score of 100, and of the back walls

    def at(x, y, z=0.0):
        return ox + (x - y) * .866 * s, oy + (x + y) * .5 * s - z * s

    def poly(pts, fill, extra=""):
        return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in (at(*q) for q in pts))}Z" fill="{fill}"{extra}/>'
    lift = lambda points: points / 100 * full * s
    slot, start, total = 1.1, .3, 5.5           # five tests, 1.1 s each, one shared clock
    pct = lambda i, part=0.0: f"{(i + part) * 20:g}%"
    done = lambda i: f"{start + (i + 1) * slot - .25:.2f}s"

    # title
    if ph:
        p.icon(22, 22, 36)
        p.text(68, 46, "4G router placement analyzer", 17, "muted", 600)
        p.text(22, 100, "Test each room.", 34, weight=700)
        p.text(22, 138, "Keep the best one.", 34, weight=700)
        p.text(22, 170, "Each room fills up to its score.", 15, "muted")
    elif social:
        p.icon(56, 60, 64)
        p.text(56, 250, "Test each room.", 56, weight=700)
        p.text(56, 318, "Keep the best one.", 56, weight=700)
        p.text(56, 372, "4G router placement analyzer", 26, "muted", 600)
    else:
        p.icon(56, 48, 52)
        p.text(124, 83, "4G router placement analyzer", 26, "muted", 600)
        p.text(54, 178, "Test each room. Keep the best one.", 66, weight=700)
        p.text(56, 224, "Nine minutes a spot.", 26, "muted")
        p.text(56, 258, "Each room fills up to its score.", 26, "muted")

    # house: shadow, slab, back walls, window
    c, line = p.c, p.c["line"]
    p.add(f'<filter id="soft" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="{s * .45:g}"/></filter>')
    p.add(poly([(0, 0, -.9), (12.4, 0, -.9), (12.4, 9.4, -.9), (0, 9.4, -.9)], "#000000", f' opacity="{c["shadow"] * 1.3:.2f}" filter="url(#soft)"'))
    e = .3
    slab, lit = mix(c["panel"], c["line"], .35), c["panel"]
    p.add(poly([(12 + e, -e, 0), (12 + e, 9 + e, 0), (12 + e, 9 + e, -.35), (12 + e, -e, -.35)], mix(slab, "#000000", .16)))
    p.add(poly([(-e, 9 + e, 0), (12 + e, 9 + e, 0), (12 + e, 9 + e, -.35), (-e, 9 + e, -.35)], mix(slab, "#000000", .07)))
    p.add(poly([(-e, -e, 0), (12 + e, -e, 0), (12 + e, 9 + e, 0), (-e, 9 + e, 0)], slab))
    p.add(poly([(0, 0, 0), (0, 9, 0), (0, 9, wall), (0, 0, wall)], mix(lit, c["line"], .22)))
    p.add(poly([(0, 0, 0), (12, 0, 0), (12, 0, wall), (0, 0, wall)], lit))
    p.add(poly([(-e, -e, wall), (12, -e, wall), (12, 0, wall), (0, 0, wall), (0, 9, wall), (-e, 9, wall)], mix(slab, "#000000" if p.theme == "light" else "#ffffff", .06 if p.theme == "light" else .1)))
    p.add(poly([(12, -e, wall), (12, 0, wall), (12, 0, 0), (12, -e, 0)], mix(slab, "#000000", .12)))
    p.add(poly([(-e, 9, wall), (0, 9, wall), (0, 9, 0), (-e, 9, 0)], mix(slab, "#000000", .05)))
    # the height of a perfect score, marked on the back walls
    (wx, wy), (vx, vy), (ux, uy) = at(0, 9, full), at(0, 0, full), at(12, 0, full)
    p.path(f"M{wx:.1f} {wy:.1f}L{vx:.1f} {vy:.1f}L{ux:.1f} {uy:.1f}", mix(c["muted"], c["panel"], .35), s * .045, f' stroke-dasharray="{s * .16:.1f} {s * .16:.1f}"')
    glass = mix(c["accent"], c["panel"], .62)
    for x0 in (6.4, 8.5):                       # the window above Bedroom A's best spot
        p.add(poly([(x0, 0, 3.66), (x0 + 1.95, 0, 3.66), (x0 + 1.95, 0, 4.8), (x0, 0, 4.8)], glass, f' stroke="{c["accent_ink"]}" stroke-width="{s * .05:g}" stroke-linejoin="round"'))

    # rooms, back to front
    g = .16
    rooms = [("living", (g, g, 5.7 - g / 2, 9 - g), living, False, [(0, 0), (1, living)]),
             ("a", (5.7 + g / 2, g, 12 - g, 4.7 - g / 2), a_best, True, None),
             ("b", (5.7 + g / 2, 4.7 + g / 2, 12 - g, 9 - g), b_room, False, None)]
    fills = {"living": [(0, living)], "a": [(1, a_out), (2, a_win), (4, a_best)], "b": [(3, b_room)]}
    css = ""
    for name, (x0, y0, x1, y1), level, best, _ in rooms:
        z = level / 100 * full
        body = c["accent"] if best else mix(c["accent"], c["card"], .52)
        top, left, right = mix(body, "#ffffff", .22 if p.theme == "light" else .1), body, mix(body, "#000000", .16)
        p.add(f'<clipPath id="c-{name}">{poly([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x1, y0, 9), (x0, y0, 9), (x0, y1, 9)], "#000")}</clipPath>')
        inner = (poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], top)
                 + poly([(x0, y1, z), (x1, y1, z), (x1, y1, 0), (x0, y1, 0)], left)
                 + poly([(x1, y0, z), (x1, y1, z), (x1, y1, 0), (x1, y0, 0)], right))
        if best and not social:                 # marks left by the two earlier tests in this room
            for v in (a_out, a_win):
                q = v / 100 * full
                (ax, ay), (bx, by) = at(x1, y0, q), at(x1, y1, q)
                inner += f'<path d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="{c["on_accent"]}" stroke-width="{s * .045:.2f}" stroke-dasharray="{s * .16:.1f} {s * .13:.1f}"/>'
        p.add(f'<g clip-path="url(#c-{name})"><g class="lv-{name}">{inner}</g></g>')
        steps, frames, now = fills[name], "", 0
        for i, v in steps:
            frames += f"{pct(i, .35)}{{transform:translateY({lift(level) - lift(now):.1f}px)}}{pct(i, 1)}{{transform:translateY({lift(level) - lift(v):.1f}px)}}"
            now = v
        frames = f"0%{{transform:translateY({lift(level):.1f}px)}}" + frames
        css += f"@keyframes f-{name}{{{frames}}}.lv-{name}{{animation:f-{name} {total}s {EASE} {start}s both}}"

    # scores, upright on the surface of each room
    def label(x, y, level, name, i, on):
        X, Y = at(x, y, level / 100 * full)
        num, small = (24, 13) if ph else (40, 20) if social else (48, 21)
        p.add(f'<g class="l" style="animation-delay:{done(i)}">')
        fg = ink_on(on)
        p.text(X, Y, f"{level:.0f}", num, fg, 700, "middle", on=on)
        p.text(X, Y + small * 1.15, name, small, fg, 600, "middle", on=on)
        p.add("</g>")
    soft = mix(mix(c["accent"], c["card"], .52), "#ffffff", .22 if p.theme == "light" else .1)
    label(2.6, 5.0, living, "Living room", 0, soft)
    label(8.9, 7.0, b_room, "Bedroom B", 3, soft)
    label(8.4, 3.0, a_best, "Bedroom A", 4, mix(c["accent"], "#ffffff", .22 if p.theme == "light" else .1))

    # the router: visits every spot, then settles on the best
    spots = [((1.5, 7.6), living), ((6.7, 3.9), a_out), ((10.4, 1.2), a_win), ((10.9, 8.2), b_room), ((10.4, 1.2), a_best)]
    hx, hy = at(*spots[-1][0], a_best / 100 * full)
    frames, prev = "", 0
    seen = {"living": 0, "a": 0, "b": 0}
    for i, ((x, y), v) in enumerate(spots):
        room = ("living", "a", "a", "b", "a")[i]
        X, Y = at(x, y)
        low, high = (X - hx, Y - lift(seen[room]) - hy), (X - hx, Y - lift(v) - hy)
        frames += f"{pct(i, 0 if i == 0 else .35)}{{transform:translate({low[0]:.1f}px,{low[1]:.1f}px)}}{pct(i, 1)}{{transform:translate({high[0]:.1f}px,{high[1]:.1f}px)}}"
        seen[room] = v
    css += f"@keyframes go{{{frames}}}.r{{animation:go {total}s {EASE} {start}s both}}@keyframes show{{from{{opacity:0}}}}.l{{animation:show .6s {EASE} both}}"
    w, d, h = .75, .5, .3                       # half width, half depth, height
    rx, ry = spots[-1][0]
    z = a_best / 100 * full
    shell = "#ffffff" if p.theme == "light" else "#e6edf3"
    aerial = "".join(f'<path d="M{at(rx + q, ry - d, z + h)[0]:.1f} {at(rx + q, ry - d, z + h)[1]:.1f}v{-s * .95:.1f}" stroke="{mix(shell, "#04262d", .55)}" stroke-width="{s * .11:.1f}" stroke-linecap="round"/>' for q in (-w + .15, w - .15))
    mx, my = at(rx, ry - d, z + h + 1.35)
    waves = "".join(f'<path d="M{mx - k * s * .72:.1f} {my + k * s * .1:.1f}a{k * s:.1f} {k * s:.1f} 0 0 1 {2 * k * s * .72:.1f} 0" fill="none" stroke="{c["accent_ink"]}" stroke-width="{s * .1:.1f}" stroke-linecap="round"/>' for k in (.5, .95))
    lx, ly = at(rx + .2, ry + d, z + h * .5)
    p.add('<g class="r">' + poly([(rx - w - .1, ry - d + .2, z), (rx + w + .25, ry - d + .2, z), (rx + w + .25, ry + d + .3, z), (rx - w - .1, ry + d + .3, z)], "#04262d", ' opacity=".28"')
          + aerial + poly([(rx - w, ry + d, z), (rx + w, ry + d, z), (rx + w, ry + d, z + h), (rx - w, ry + d, z + h)], mix(shell, "#04262d", .12))
          + poly([(rx + w, ry - d, z), (rx + w, ry + d, z), (rx + w, ry + d, z + h), (rx + w, ry - d, z + h)], mix(shell, "#04262d", .26))
          + poly([(rx - w, ry - d, z + h), (rx + w, ry - d, z + h), (rx + w, ry + d, z + h), (rx - w, ry + d, z + h)], shell)
          + f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{s * .07:.1f}" fill="{c["accent_ink"] if p.theme == "light" else c["accent"]}"/>' + "</g>"
          + f'<g class="l" style="animation-delay:{done(4)}">{waves}</g>')
    if social:
        return
    p.css = css
    if ph:
        p.text(22, p.h - 44, "Bedroom A took three tests: 65 by the", 14, "muted")
        p.text(22, p.h - 24, "outlet, then 74 and 85 by the window.", 14, "muted")
        return
    ex = at(12, 0)[0]
    top = at(12 - g, g, a_best / 100 * full)[1]
    for k, (v, what, i) in enumerate(((a_best, "by the window, again", 4), (a_win, "by the window", 2), (a_out, "by the outlet", 1))):
        y0, y = at(12 - g, g, v / 100 * full)[1], top - 26 + k * 40
        p.add(f'<g class="l" style="animation-delay:{done(i)}">')
        p.path(f"M{ex - 2:.1f} {y0:.1f}L{ex + 20:.1f} {y - 7:.1f}h8", "muted", 1.5)
        p.text(ex + 36, y, f"{v:.0f}", 22, weight=700)
        p.text(ex + 72, y, what if k else "again", 20, "muted")
        p.add("</g>")
    p.text(wx - 40, wy + 7, "score of 100", 20, "muted", anchor="end")
    p.path(f"M{wx - 32:.1f} {wy:.1f}H{wx - 14:.1f}", "muted", 1.5)


# ------------------------------------------------------------------ every ping of every spot
def traces(p, ph):
    cap, s = 300, 13 if ph else 20
    m, pad = (14, 16) if ph else (36, 34)
    p.rect(m, m, p.w - 2 * m, p.h - 2 * m, "panel", 14 if ph else 20, shadow=True)
    p.text(m + pad, 46 if ph else 90, "Every ping, spot by spot", 19 if ph else 28, weight=700, on="panel")
    p.text(m + pad, 66 if ph else 122, "about 900 a spot, best score first", s, "muted", on="panel")
    x0, x1, h = (m + pad, p.w - m - pad - 44, 40) if ph else (346, 1050, 66)
    top, step = (100, 78) if ph else (160, 92)
    p.text(p.w - m - pad, 66 if ph else 122, "score", s, "muted", anchor="end", on="panel")
    for i, (loc, name) in enumerate(BEST_FIRST):
        v, y = pings(loc), top + i * step
        base = y + h + (6 if ph else 0)
        over = sum(q > cap for q in v)
        note = f"{over} over {cap} ms" if over else f"worst {max(v):.0f} ms"
        if ph:
            p.text(x0, y - 2, name, s, weight=600, on="panel")
            p.text(x1, y - 2, note, s, "warn" if over else "muted", 600 if over else 400, "end", on="panel")
        else:
            p.text(m + pad, y + 32, name, 21, weight=600, on="panel")
            p.text(m + pad, y + 58, note + (f", worst {max(v) / 1000:.1f} s" if over else ""), s, "warn" if over else "muted", on="panel")
        p.path(f"M{x0} {base}H{x1}", "line", 1)
        pts = " ".join(f"{x0 + k * (x1 - x0) / (len(v) - 1):.1f},{base - min(q, cap) / cap * h:.1f}" for k, q in enumerate(v))
        col = p.c["accent"] if i == 0 else mix(p.c["muted"], p.c["panel"], .15)
        p.add(f'<polyline fill="none" stroke="{col}" stroke-width="{1.1 if ph else 1.8}" stroke-linejoin="round" points="{pts}"/>')
        p.text(p.w - m - pad, base - (6 if ph else 14), f"{SCORE[loc]:.0f}", 22 if ph else 38, weight=700, anchor="end", on="panel")
    p.text(x0, top + 5 * step + (2 if ph else 22), f"line height: latency, 0 to {cap} ms" + ("" if ph else "; taller spikes are cut off at the top"), s, "muted", on="panel")


# ------------------------------------------------------------------ where the points come from
def points(p, ph):
    s = 13 if ph else 20
    m, pad = (14, 16) if ph else (36, 34)
    p.rect(m, m, p.w - 2 * m, p.h - 2 * m, "panel", 14 if ph else 20, shadow=True)
    p.text(m + pad, 46 if ph else 90, "Where the points come from", 19 if ph else 28, weight=700, on="panel")
    p.text(m + pad, 66 if ph else 122, "each part of the score, and its maximum", s, "muted", on="panel")
    names = {"latency": "Latency", "loss": "Loss" if ph else "Packet loss", "speed": "Speed", "jitter": "Jitter", "dns": "DNS"}
    x0, x1, gap = (m + pad, p.w - m - pad - 40, 6) if ph else (346, 1050, 16)
    top, step, h = (146, 58, 9) if ph else (212, 66, 14)
    per = (x1 - x0 - 4 * gap) / 100             # one point is as wide in every column
    x = x0
    for key, w in WEIGHTS.items():
        p.text(x, top - (32 if ph else 42), names[key], s, weight=600, on="panel")
        p.text(x, top - (16 if ph else 18), f"of {w}", s, "muted", on="panel")
        x += w * per + gap
    for i, (loc, name) in enumerate(BEST_FIRST):
        y, x = top + i * step + (18 if ph else 12), x0
        if ph:
            p.text(x0, y + 3, name, s, "muted", on="panel")
        else:
            p.text(m + pad, y + 25, name, 21, weight=600, on="panel")
        for key, w in WEIGHTS.items():
            v = POINTS[loc][key]
            if not ph:
                p.text(x, y + 14, f"{v:.0f}", s, weight=600, on="panel")
            by = y + (12 if ph else 22)
            p.rect(x, by, w * per, h, "sunk", h / 2)
            if v * per > h:
                p.rect(x, by, v * per, h, "accent" if i == 0 else mix(p.c["accent"], p.c["panel"], .42), h / 2)
            x += w * per + gap
        p.text(p.w - m - pad, y + (22 if ph else 34), f"{SCORE[loc]:.0f}", 20 if ph else 34, weight=700, anchor="end", on="panel")


# ------------------------------------------------------------------ terminal windows
def window(p, ph, title, lines, fs=None):
    """lines: (text, style). The text is what the script printed; '⋯' marks lines left out."""
    lh, m = (18.5, 14) if ph else (29, 20)
    if fs and not ph:
        fs, lh = fs, fs * 1.5
    else:
        fs = 12.4 if ph else 19.5
    bar = 32 if ph else 46
    p.rect(m, m, p.w - 2 * m, p.h - 2 * m - 8, "panel", 12 if ph else 16, "line", shadow=True)
    p.path(f"M{m} {m + bar}h{p.w - 2 * m}", "line", 1.5)
    for i in range(3):
        p.add(f'<circle cx="{m + (18 if ph else 28) + i * (15 if ph else 24)}" cy="{m + bar / 2}" r="{4.5 if ph else 7}" fill="{p.c["line"]}"/>')
    p.text(p.w / 2 + (22 if ph else 0), m + bar / 2 + (4 if ph else 7), title, 12.4 if ph else 19.5, "muted", 600, "middle", on="panel")
    y, cols = m + bar + lh * 1.3, 43 if ph else 92
    for line, style in lines:
        fill, weight = {"cmd": ("ink", 700), "head": ("accent_ink", 700), "dim": ("muted", 400), "bad": ("warn", 600)}.get(style, ("ink", 400))
        for k in range(0, max(len(line), 1), cols):
            if line[k:k + cols].strip():
                p.text(m + (14 if ph else 28), y, line[k:k + cols], fs, fill, weight, on="panel", mono=True)
            y += lh
    assert y - lh * .6 <= p.h - m - 8, ("terminal too short", y, p.h)


def between(lines, first, last):
    a = next(i for i, l in enumerate(lines) if first in l)
    b = next(i for i, l in enumerate(lines) if last in l and i >= a)
    return lines[a:b + 1]


def term_test(p, ph):
    L = TERMINAL["wifi_cell_stability_test.sh"]
    part = between(L, "Ping Test 1/6", "Jitter") + ["", "⋯", ""]
    if not ph:
        part += between(L, "Speed Test: Cloudflare_25MB", "Result") + [""]
    part += between(L, "Speed Test: Hetzner", "Result") + [""] + between(L, "DNS Resolution Tests", "122ms")[:None if not ph else 3]
    style = lambda l: "head" if "%] [" in l else "bad" if "failed" in l else "" if "Result" in l else "dim"
    window(p, ph, "replay of a recorded test", [("$ ./wifi_cell_stability_test.sh", "cmd")] + [(l, style(l)) for l in part])


def term_rank(p, ph):
    L = TERMINAL["plot_results.py"]
    if ph:
        part = between(L, "Network Quality Scores:", "Bedroom B:") + [""]
    else:
        part = between(L, "Rank ", "#5") + [""]
    part += between(L, "RECOMMENDED", "Packet Loss")
    style = lambda l: "head" if "RECOMMENDED" in l or "#1 " in l else "dim" if l.startswith(("Rank", "--", "Network")) else ""
    window(p, ph, "plot_results.py", [("$ python3 plot_results.py", "cmd"), ("⋯", "dim")] + [(l, style(l)) for l in part], fs=24)


# ------------------------------------------------------------------ diagrams
def node(p, x, y, w, h, head, *sub, s=20, hot=False, mono=False, hexa=False):
    on = "accent" if hot else "panel"
    ink, soft = ("on_accent", "on_accent") if hot else ("ink", "muted")
    if hexa:
        k = h * .28
        p.add(f'<path d="M{x + k:g} {y}H{x + w - k:g}L{x + w:g} {y + h / 2:g}L{x + w - k:g} {y + h}H{x + k:g}L{x:g} {y + h / 2:g}Z" fill="{p.c[on]}" '
              f'stroke="{p.c["accent_ink"]}" stroke-width="2" stroke-linejoin="round"/>')
    else:
        p.rect(x, y, w, h, on, 12 if s < 16 else 16, None if hot else "line", shadow=True)
    lh = s * 1.4
    ty = y + h / 2 - len(sub) * lh / 2 + s * .38
    p.text(x + w / 2, ty, head, s * 1.1, ink, 700, "middle", on=on, mono=mono)
    for i, t in enumerate(sub, 1):
        p.text(x + w / 2, ty + i * lh, t, s, soft, 400, "middle", on=on)


def architecture(p, ph):
    probes = [("ping", "900 echoes, six runs", "ICMP echo", ("1.1.1.1", "8.8.8.8")),
              ("curl", "three timed downloads", "HTTPS, TCP 443", ("speed.cloudflare.com", "speed.hetzner.de")),
              ("nslookup", "three lookups", "DNS, UDP 53", ("1.1.1.1  8.8.8.8", "9.9.9.9"))]
    if ph:
        s = 13
        p.rect(16, 16, 358, 254, "sunk", 16, "line")
        p.text(32, 42, "wifi_cell_stability_test.sh", 14, weight=700, on="sunk", mono=True)
        for i, (a, b, proto, _) in enumerate(probes):
            y = 58 + i * 68
            p.rect(30, y, 330, 58, "panel", 12, "line", shadow=True)
            p.text(46, y + 25, a, 14.3, weight=700, on="panel", mono=True)
            p.text(46, y + 45, b, s, "muted", on="panel")
            p.text(344, y + 35, proto, s, "accent_ink", 600, "end", on="panel")
        p.arrow([(101, 272), (101, 304)], "accent_ink", 3, head=6)
        p.text(110, 292, "probes go out", s, "muted")
        p.arrow([(289, 272), (289, 398)], head=6)
        node(p, 16, 306, 170, 58, "4G router", "the part you move", s=s, hot=True)
        p.text(281, 334, "one CSV row", s, "muted", anchor="end")
        p.text(281, 351, "per test", s, "muted", anchor="end")
        p.arrow([(101, 366), (101, 398)], "accent_ink", 3, head=6)
        p.rect(16, 400, 170, 138, "panel", 12, "line", shadow=True)
        p.text(30, 424, "Public servers", 14.3, weight=700, on="panel")
        for i, t in enumerate(("Cloudflare 1.1.1.1", "Google 8.8.8.8", "Quad9 9.9.9.9", "Cloudflare speed", "Hetzner speed")):
            p.text(30, 446 + i * 19, t, s, "muted", on="panel")
        p.rect(204, 400, 170, 138, "panel", 12, "line", shadow=True)
        p.text(218, 424, "net_tests/", 14.3, weight=700, on="panel", mono=True)
        for i, t in enumerate(("ping_results.csv", "speed_results.csv", "dns_results.csv", "one raw log a run")):
            p.text(218, 448 + i * 22, t, s, "muted", on="panel", mono=i < 3)
        p.arrow([(289, 540), (289, 572)], head=6)
        p.text(281, 560, "pandas", s, "muted", anchor="end")
        p.rect(16, 574, 358, 106, "panel", 12, "accent_ink", shadow=True)
        p.text(32, 599, "plot_results.py", 14.3, weight=700, on="panel", mono=True)
        for i, t in enumerate(("load_data()", "calculate_location_scores()", "create_ranking_chart()")):
            p.text(32, 623 + i * 21, t, s, "muted", on="panel", mono=True)
        p.arrow([(195, 682), (195, 714)], head=6)
        p.text(204, 702, "matplotlib", s, "muted")
        node(p, 16, 716, 358, 60, "net_tests/graphs/", "a chart per spot, a comparison, a ranking", s=s, mono=True)
        return
    s = 20
    p.rect(36, 36, 480, 382, "sunk", 24, "line")
    p.text(62, 78, "wifi_cell_stability_test.sh", 23, weight=700, on="sunk", mono=True)
    p.text(62, 106, "once per spot, about nine minutes", s, "muted", on="sunk")
    p.rect(724, 36, 116, 382, "accent", 24, shadow=True)
    p.text(782, 196, "4G", 34, "on_accent", 700, "middle", on="accent")
    p.text(782, 226, "router", 24, "on_accent", 700, "middle", on="accent")
    p.text(782, 262, "the part", s, "on_accent", anchor="middle", on="accent")
    p.text(782, 286, "you move", s, "on_accent", anchor="middle", on="accent")
    for i, (a, b, proto, hosts) in enumerate(probes):
        y = 124 + i * 94
        p.rect(62, y, 428, 78, "panel", 16, "line", shadow=True)
        p.text(84, y + 47, a, 22, weight=700, on="panel", mono=True)
        p.text(468, y + 47, b, s, "muted", anchor="end", on="panel")
        p.arrow([(492, y + 39), (722, y + 39)], "accent_ink", 3)
        p.text(619, y + 27, proto, s, weight=600, anchor="middle")
        p.arrow([(842, y + 39), (898, y + 39)], "accent_ink", 3)
        p.rect(900, y, 264, 78, "panel", 16, "line", shadow=True)
        for k, t in enumerate(hosts):
            p.text(1032, y + 33 + k * 27, t, 19, "ink", anchor="middle", on="panel", mono=True)
    p.text(1032, 78, "Public servers", 23, weight=700, anchor="middle")
    p.text(1032, 106, "on the internet", s, "muted", anchor="middle")
    p.arrow([(276, 420), (276, 498)])
    p.text(292, 466, "one CSV row per test", s, "muted")
    p.rect(36, 500, 480, 164, "panel", 16, "line", shadow=True)
    p.text(62, 540, "net_tests/", 22, weight=700, on="panel", mono=True)
    for i, t in enumerate(("ping_results.csv", "speed_results.csv", "dns_results.csv")):
        p.text(62, 576 + i * 30, t, s, "muted", on="panel", mono=True)
    p.text(490, 576, "one raw log", s, "muted", anchor="end", on="panel")
    p.text(490, 606, "for each run", s, "muted", anchor="end", on="panel")
    p.arrow([(518, 582), (612, 582)])
    p.text(565, 568, "pandas", s, "muted", anchor="middle")
    p.rect(614, 500, 352, 164, "panel", 16, "accent_ink", shadow=True, sw=2)
    p.text(636, 540, "plot_results.py", 22, weight=700, on="panel", mono=True)
    for i, t in enumerate(("load_data()", "calculate_location_scores()", "create_ranking_chart()")):
        p.text(636, 576 + i * 30, t, 19, "muted", on="panel", mono=True)
    p.arrow([(968, 582), (1004, 582)])
    node(p, 1006, 500, 158, 164, "graphs/", "PNG charts", "drawn with", "matplotlib", s=s, mono=True)


def flow(p, ph):
    if ph:
        s, x, w, h, step, top = 13, 56, 270, 56, 78, 20
        y = lambda i: top + i * step
        cx, L, R, mid = x + w / 2, x, x + w, h / 2
        steps = [("Name the spot", "the script asks for it", 0, 0), ("Name empty?", "yes: stop", 1, 0), ("1.1.1.1 answers?", "no: explain, then stop", 1, 0),
                 ("Run the next probe", "6 pings, 3 downloads, 3 lookups", 0, 1), ("Got an answer?", "no: save NA and go on", 1, 0),
                 ("Save the value", "one row in a CSV file", 0, 0), ("All 12 done?", "no: next probe", 1, 0), ("Print the summary", "for this spot", 0, 0),
                 ("Another spot?", "yes: move the router", 1, 0), ("plot_results.py", "scores and charts", 0, 0)]
        for i in range(len(steps) - 1):
            p.arrow([(cx, y(i) + h + 1), (cx, y(i + 1) - 1)], head=6)
        p.arrow([(L, y(6) + mid), (22, y(6) + mid), (22, y(3) + mid), (L - 1, y(3) + mid)], head=6)
        p.arrow([(R, y(4) + mid), (346, y(4) + mid), (346, y(6) + mid), (R + 1, y(6) + mid)], "warn", head=6)
        p.arrow([(R, y(8) + mid), (370, y(8) + mid), (370, y(0) + mid), (R + 1, y(0) + mid)], "accent_ink", 3, head=6)
        for i, (a, b, hx, hot) in enumerate(steps):
            node(p, x, y(i), w, h, a, b, s=s, hexa=bool(hx), hot=bool(hot))
        return
    s, h = 20, 80
    y = lambda i: 82 + i * 124
    A, B, C, w, mid = 56, 534, 872, 274, h / 2
    p.arrow([(C + w, y(4) + mid), (1172, y(4) + mid), (1172, 36), (A + w / 2, 36), (A + w / 2, y(0) - 1)], "accent_ink", 4)
    p.text(690, 64, "yes: move the router and start again", s, weight=600, anchor="middle")
    node(p, A, y(0), w, h, "Name the spot", "the script asks for it", s=s)
    p.arrow([(A + w / 2, y(0) + h + 1), (A + w / 2, y(1) - 1)])
    node(p, A, y(1), w, h, "Name empty?", s=s, hexa=True)
    node(p, A, y(2), w, h, "1.1.1.1 answers?", "one ping", s=s, hexa=True)
    for i, word, other in ((1, "yes", "no"), (2, "no", "yes")):
        p.arrow([(A + w, y(i) + mid), (386, y(i) + mid)])
        p.text(358, y(i) + mid - 12, word, s, "muted", anchor="middle")
        p.rect(388, y(i) + mid - 23, 70, 46, "ink", 23)
        p.text(423, y(i) + mid + 7, "Stop", s, "card", 700, "middle", on="ink")
        p.arrow([(A + w / 2, y(i) + h + 1), (A + w / 2, y(i + 1) - 1)])
        p.text(A + w / 2 + 14, y(i) + h + 28, other, s, "muted")
    node(p, A, y(3), w, h, "Create the CSV files", "if they are missing", s=s)
    p.path(f"M{B} {y(3) + mid}H508Q494 {y(3) + mid} 494 {y(3) + mid - 14}", "muted", 2.5)
    p.arrow([(A + w, y(3) + mid), (494, y(3) + mid), (494, y(0) + mid), (B - 1, y(0) + mid)])
    p.text(514, y(3) + mid - 12, "no", s, "muted", anchor="middle")
    node(p, B, y(0), w, h, "Run the next probe", "ping, curl or nslookup", s=s, hot=True)
    p.arrow([(B + w / 2, y(0) + h + 1), (B + w / 2, y(1) - 1)])
    node(p, B, y(1), w, h, "Got an answer?", s=s, hexa=True)
    p.arrow([(B + w / 2, y(1) + h + 1), (B + w / 2, y(2) - 1)])
    p.text(B + w / 2 + 14, y(1) + h + 28, "yes", s, "muted")
    p.arrow([(B + w, y(1) + mid), (C - 1, y(1) + mid)], "warn")
    p.text((B + w + C) / 2, y(1) + mid - 12, "no", s, "muted", anchor="middle")
    node(p, C, y(1), w, h, "Save NA", "the test goes on", s=s)
    node(p, B, y(2), w, h, "Save the value", "one row in a CSV file", s=s)
    p.arrow([(B + w / 2, y(2) + h + 1), (B + w / 2, y(3) - 1)])
    p.arrow([(C + w / 2, y(1) + h + 1), (C + w / 2, y(3) + mid), (B + w + 1, y(3) + mid)], "warn")
    node(p, B, y(3), w, h, "All 12 done?", s=s, hexa=True)
    p.arrow([(B + w / 2, y(3) + h + 1), (B + w / 2, y(4) - 1)])
    p.text(B + w / 2 + 14, y(3) + h + 28, "yes", s, "muted")
    node(p, B, y(4), w, h, "Print the summary", "for this spot", s=s)
    p.arrow([(B + w, y(4) + mid), (C - 1, y(4) + mid)])
    node(p, C, y(4), w, h, "Another spot?", s=s, hexa=True)
    p.arrow([(C + w / 2, y(4) + h + 1), (C + w / 2, y(5) - 1)])
    p.text(C + w / 2 + 14, y(4) + h + 28, "no", s, "muted")
    node(p, C, y(5), w, h, "plot_results.py", "scores and charts", s=s, mono=True)
    p.text(A, y(4) + 44, "12 probes", 24, weight=700)
    p.text(A, y(4) + 78, "6 ping runs, 3 downloads,", s, "muted")
    p.text(A, y(4) + 105, "3 DNS lookups. One that fails", s, "muted")
    p.text(A, y(4) + 132, "never stops the test.", s, "muted")


if __name__ == "__main__":
    n = {loc: f"{v:.0f}" for loc, v in SCORE.items()}
    lr, ao, aw, br, ab = (n[r[0]] for r in RUNS)
    save("hero", "Test each room. Keep the best one.",
         f"A cutaway house with three rooms. Each fills up to its score out of 100: living room {lr}, Bedroom B {br}, Bedroom A {ab}. "
         f"Bedroom A was tested three times: {ao} by the outlet, then {aw} and {ab} by the window, where the router stays.", hero, (1200, 880), (390, 560), COLOURS)
    save("traces", "Every ping, spot by spot", "Latency of about 900 pings at each tested spot, best score first. " + " ".join(
        f"{name}: score {n[loc]}, {sum(q > 300 for q in pings(loc))} pings over 300 ms, worst {max(pings(loc)):.0f} ms." for loc, name in BEST_FIRST), traces, (1200, 706), (390, 520), COLOURS)
    save("points", "Where the points come from", " ".join(
        f"{name}: " + ", ".join(f"{k} {v:.1f}" for k, v in POINTS[loc].items()) + f", total {SCORE[loc]:.1f}." for loc, name in BEST_FIRST), points, (1200, 586), (390, 446), COLOURS)
    save("terminal-test", "One room's test in the terminal", "Output of wifi_cell_stability_test.sh, replayed from a recorded test.", term_test, (1200, 780), (390, 440), COLOURS)
    save("terminal-ranking", "The ranking in the terminal", "Output of plot_results.py on the included measurements.", term_rank, (1200, 700), (390, 390), COLOURS)
    save("architecture", "Architecture", "wifi_cell_stability_test.sh sends pings, downloads and DNS lookups through the 4G router to public servers, and adds a row per test "
         "to CSV files in net_tests. plot_results.py reads them, scores each spot and writes charts.", architecture, (1200, 700), (390, 792), COLOURS)
    save("flow", "One room's test", "The script asks for a name and checks the connection, then runs 12 probes. A failed probe is saved as NA and the test goes on. "
         "Then move the router and start again, or run plot_results.py.", flow, (1200, 820), (390, 810), COLOURS)
    pic = Pic("light", COLOURS, 1200, 600)      # social-preview.png is a 1280 x 640 capture of this one
    hero(pic, False, social=True)
    (HERE / "social-preview.svg").write_text(pic.svg("Test each room. Keep the best one.", "A house whose rooms fill to their score.", 0))

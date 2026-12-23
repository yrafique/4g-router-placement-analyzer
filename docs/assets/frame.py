"""Frame the charts the scripts made: rounded corners, a hairline and a soft shadow on a clear margin.

Run from the repo root: python3 docs/assets/frame.py   (needs Pillow, which matplotlib installs)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
CHARTS = {HERE.parents[1] / "net_tests/graphs/comparison.png": "comparison-framed.png",
          HERE / "variability.png": "variability-framed.png"}
WIDTH, PAD, MARGIN, RADIUS = 1660, 40, 48, 28      # twice the size GitHub shows

for source, name in CHARTS.items():
    chart = Image.open(source).convert("RGB")
    inner = WIDTH - 2 * (MARGIN + PAD)
    chart = chart.resize((inner, round(chart.height * inner / chart.width)), Image.LANCZOS)
    box = (MARGIN, MARGIN, WIDTH - MARGIN, MARGIN + chart.height + 2 * PAD)
    out = Image.new("RGBA", (WIDTH, box[3] + MARGIN + 12))
    shadow = Image.new("L", out.size)
    ImageDraw.Draw(shadow).rounded_rectangle((box[0], box[1] + 14, box[2], box[3] + 14), RADIUS, fill=62)
    out.putalpha(shadow.filter(ImageFilter.GaussianBlur(20)))
    ImageDraw.Draw(out).rounded_rectangle(box, RADIUS, fill="white", outline="#d0d7de", width=2)
    out.paste(chart, (MARGIN + PAD, MARGIN + PAD))
    out.quantize(200, method=Image.Quantize.FASTOCTREE).save(HERE / name, optimize=True)
    print(name, out.size, (HERE / name).stat().st_size)

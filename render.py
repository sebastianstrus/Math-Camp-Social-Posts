#!/usr/bin/env python3
"""Fill template/template.html and render it to PNG with headless Chrome.

Formats:
  post45  – feed post, 1080×1350 (4:5)
  reel    – reel / story frame, 1080×1920 (9:16)
"""
import pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
TEMPLATE = ROOT / "template" / "template.html"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIZES = {"post45": (1080, 1350), "reel": (1080, 1920)}


def fill(title="", subtitle="", level="Can you solve it?", badge="Daily Puzzle", puzzle_html="", note="", fmt="reel"):
    html = TEMPLATE.read_text(encoding="utf-8")
    for key, val in {"TITLE": title, "SUBTITLE": subtitle, "LEVEL": level, "BADGE": badge,
                     "PUZZLE": puzzle_html, "NOTE": note, "FORMAT": fmt}.items():
        html = html.replace("{{" + key + "}}", val)
    return html


def render(html, out_png, fmt="reel"):
    w, h = SIZES[fmt]
    out_png = pathlib.Path(out_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    # the page must sit next to icon.png and the font, so it goes into template/
    with tempfile.NamedTemporaryFile("w", suffix=".html", dir=TEMPLATE.parent, delete=False, encoding="utf-8") as f:
        f.write(html)
        page = pathlib.Path(f.name)
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
            f"--window-size={w},{h}", "--virtual-time-budget=3000", f"--screenshot={out_png}"]
    try:
        for attempt in range(4):  # parallel headless Chromes occasionally crash; give each its own profile and retry
            with tempfile.TemporaryDirectory() as profile:
                try:  # a hung Chrome must not block the whole batch
                    r = subprocess.run(args + [f"--user-data-dir={profile}", page.as_uri()], capture_output=True, timeout=60)
                except subprocess.TimeoutExpired as e:
                    r = subprocess.CompletedProcess(e.cmd, 1, b"", b"timeout")
            if r.returncode == 0 and out_png.exists() and out_png.stat().st_size > 0:
                break
        else:
            raise RuntimeError(f"Chrome failed to render {out_png}: {r.stderr.decode()[-500:]}")
    finally:
        page.unlink(missing_ok=True)
    return out_png

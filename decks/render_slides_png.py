"""Render every slide of every deck as its own tightly-cropped 1280x720 PNG
(not a PDF-page screenshot, which leaves empty page-padding below the slide)."""
import importlib, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from deck_template import build_deck

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "png")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DECKS = ["apple", "jpmorgan", "meta", "softbank"]

for name in DECKS:
    mod = importlib.import_module(f"build_{name}_deck")
    total = len(mod.SLIDES)
    for i, slide_html in enumerate(mod.SLIDES, start=1):
        html = build_deck(name, [slide_html]).replace(">1/1<", f">{i}/{total}<")
        tmp = os.path.join(HERE, f"_tmp_{name}_{i}.html")
        open(tmp, "w").write(html)
        out_png = os.path.join(OUT, f"{name}_slide-{i}.png")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox",
                        "--window-size=1280,720", f"--screenshot={out_png}",
                        f"file://{tmp}"], capture_output=True)
        os.remove(tmp)
        print(f"{name} slide {i} -> {out_png}")

"""
Shared 7-slide HTML deck renderer. Dark theme matching the SVG charts (#0d1117 bg,
#e6edf3 text, #3e9e5c/#e0a83e/#d64545 accent), 16:9, self-contained (no external
assets/fonts/CDNs — renders correctly headless with no network access).

Every deck follows the same 7-slide shape:
  1. Title / hook
  2. Pain point — the sourced, dated fact
  3. Why it matters / systemic framing
  4. What we built (the tool/scenario)
  5. Real verified results
  6. Positive-sum fit (why this helps them, doesn't compete with them)
  7. Close — artifact + how to verify it yourself

Usage: import build_deck, pass a dict of slide content, get back one HTML string.
"""

CSS = """
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background:#05070a; font-family: -apple-system, Helvetica, Arial, sans-serif; }
  .slide {
    width: 1280px; height: 720px; background: #0d1117; color: #e6edf3;
    padding: 64px 72px; position: relative; page-break-after: always;
    display: flex; flex-direction: column; justify-content: flex-start;
  }
  .slide:last-child { page-break-after: avoid; }
  .kicker { color: #8b949e; font-size: 18px; letter-spacing: 2px; text-transform: uppercase;
            font-weight: 600; margin-bottom: 18px; }
  h1 { font-size: 46px; font-weight: 800; line-height: 1.15; margin-bottom: 22px; }
  h2 { font-size: 32px; font-weight: 700; margin-bottom: 20px; color: #e6edf3; }
  .lead { font-size: 24px; color: #c9d1d9; line-height: 1.5; max-width: 980px; }
  .source { color: #8b949e; font-size: 15px; margin-top: 10px; font-style: italic; }
  .factbox { background:#161b22; border-left: 5px solid #d64545; border-radius: 8px;
             padding: 24px 28px; margin: 18px 0; font-size: 21px; line-height: 1.5; }
  .factbox.good { border-left-color: #3e9e5c; }
  .factbox.warn { border-left-color: #e0a83e; }
  .grid { display: flex; gap: 24px; margin-top: 20px; }
  .card { background:#161b22; border-radius: 10px; padding: 22px 24px; flex: 1; }
  .card h3 { font-size: 18px; color: #8b949e; text-transform: uppercase; letter-spacing: 1px;
             margin-bottom: 10px; }
  .card .big { font-size: 40px; font-weight: 800; }
  .red { color: #d64545; } .amber { color: #e0a83e; } .green { color: #3e9e5c; }
  .footer { position:absolute; bottom: 36px; left: 72px; right: 72px; display:flex;
            justify-content: space-between; color:#484f58; font-size: 14px; }
  ul.plain { list-style: none; }
  ul.plain li { font-size: 21px; line-height: 1.7; padding-left: 30px; position: relative; }
  ul.plain li:before { content: "→"; position: absolute; left: 0; color: #3e9e5c; }
  .chart-wrap { margin-top: 18px; background:#0d1117; border-radius: 10px; }
  .mono { font-family: "SF Mono", Menlo, monospace; font-size: 16px; background:#161b22;
          border-radius: 8px; padding: 18px 20px; white-space: pre-wrap; line-height:1.5; }
  .num { font-size: 64px; font-weight: 900; }
  .row { display:flex; gap: 40px; align-items:baseline; }
</style>
"""


def slide(inner, n, total, target):
    return f'<div class="slide">{inner}<div class="footer"><span>{target}</span>' \
           f'<span>{n}/{total}</span></div></div>'


def build_deck(target, slides_html):
    body = "".join(slide(html, i + 1, len(slides_html), target)
                   for i, html in enumerate(slides_html))
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{target}</title>{CSS}" \
           f"</head><body>{body}</body></html>"

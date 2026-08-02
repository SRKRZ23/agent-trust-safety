import os
HERE = os.path.dirname(__file__)

CSS = """
<style>
  * { box-sizing: border-box; margin:0; padding:0; }
  body { background:#05070a; font-family:-apple-system,Helvetica,Arial,sans-serif; }
  .card { width:1200px; height:675px; background:#0d1117; color:#e6edf3; padding:44px 52px;
          display:flex; flex-direction:column; }
  .kicker { color:#8b949e; font-size:15px; letter-spacing:2px; text-transform:uppercase;
            font-weight:700; margin-bottom:8px; }
  h1 { font-size:30px; font-weight:800; margin-bottom:26px; line-height:1.2; }
  .rows { display:flex; flex-direction:column; gap:14px; flex:1; }
  .row { display:flex; align-items:center; background:#161b22; border-radius:10px;
         padding:16px 20px; border-left:5px solid #3e9e5c; }
  .row .co { width:150px; font-weight:800; font-size:19px; flex-shrink:0; }
  .row .fact { font-size:16px; color:#c9d1d9; line-height:1.35; }
  .row .date { color:#8b949e; font-size:13px; margin-left:auto; padding-left:16px;
               white-space:nowrap; flex-shrink:0; }
  .footer { display:flex; justify-content:space-between; align-items:center; margin-top:22px;
            font-size:15px; color:#8b949e; }
  .footer b { color:#e6edf3; }
</style>
"""

ROWS = [
    ("Apple", "Support app shipped its own CLAUDE.md file by accident", "Apr 2026"),
    ("JPMorgan", 'CISO: agentic OAuth = "single points of failure, catastrophic consequences"', "Apr 2025"),
    ("SoftBank", "Own vuln scan of agentic infra found 10,500 flaws across 700 systems", "Jun 2026"),
    ("Meta", "AI account-recovery agent prompt-injected into bypassing 2FA", "Jun 2026"),
]

rows_html = "".join(
    f'<div class="row"><div class="co">{co}</div><div class="fact">{fact}</div>'
    f'<div class="date">{date}</div></div>'
    for co, fact, date in ROWS
)

html = f"""<!doctype html><html><head><meta charset="utf-8">{CSS}</head><body>
<div class="card">
  <div class="kicker">Agent Trust & Safety — 4 real, sourced incidents</div>
  <h1>One open-source engine, tested against the exact failure<br>class each of these companies already hit in production</h1>
  <div class="rows">{rows_html}</div>
  <div class="footer">
    <span>github.com/SRKRZ23/agentrank · github.com/SRKRZ23/agent-trust-safety</span>
    <span>Built solo, from Tashkent — <b>Sardor Razikov</b></span>
  </div>
</div>
</body></html>"""

open(os.path.join(HERE, "hero.html"), "w").write(html)
print("-> hero.html")

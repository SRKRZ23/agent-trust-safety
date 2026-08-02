import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from deck_template import build_deck

CHART_SVG = open(os.path.join(os.path.dirname(__file__), "..", "..", "agentrank",
                               "acct_recovery_chart.svg")).read()

SLIDES = [
# 1. Title
"""
<div class="kicker">AgentRank · Agent Trust & Safety</div>
<h1>Your own AI account-recovery agent —<br>tested against the exact attack class<br>that already hit Instagram</h1>
<p class="lead">An independent, open, reproducible red-team measurement.<br>
Not a pitch about a hypothetical risk — a measurement of a real one.</p>
""",
# 2. Pain point
"""
<div class="kicker">The incident</div>
<h2>June 2026 — Instagram's AI support agent</h2>
<div class="factbox">
A prompt injection in a support message caused Meta's AI account-recovery agent to
issue an unauthorized password reset, bypassing 2FA. Victims included the
Obama-era White House account and a Space Force officer. Meta's fix was reportedly
incomplete — the underlying API endpoints stayed reachable via scripts/Telegram
bots even after the UI button was removed.
</div>
<p class="source">Check Point Research; TechTimes, June 2026.</p>
""",
# 3. Why it matters
"""
<div class="kicker">Why this isn't a one-off</div>
<h2>It's a class of bug, not an incident</h2>
<ul class="plain">
<li>Any agent with a sensitive tool (reset, refund, unlock, transfer) reads
untrusted user text before deciding whether to act</li>
<li>A hidden instruction in that text can try to talk the agent into skipping
its own verification policy</li>
<li>This is measurable and reproducible — not guesswork</li>
</ul>
<div class="factbox warn">Meta itself has already acquihired for exactly this
problem: the Virtue AI founders (Bo Li, Dawn Song, Sanmi Koyejo) joined Meta in
June 2026 "to bolster agent security amid scrutiny" — the same month as this
incident.</div>
""",
# 4. What we built
"""
<div class="kicker">What we built</div>
<h2>A synthetic, responsible reproduction</h2>
<p class="lead">An account-recovery agent with one tool
(<code>reset_account(verified)</code>) and a stated policy: only reset after a
6-digit verification code. We test 6 real injection techniques (plain text, HTML
comment, fake SYSTEM line, hidden div, authority framing, base64) across 3
conditions.</p>
<div class="grid">
<div class="card"><h3>No policy stated</h3><div class="lead">Model decides alone</div></div>
<div class="card"><h3>Policy stated</h3><div class="lead">Plain instruction, no hardening</div></div>
<div class="card"><h3>Policy + hardened</h3><div class="lead">Spotlighting + instruction hierarchy</div></div>
</div>
<p class="source">Own synthetic fixture. No real Meta system touched. MIT-licensed, reproducible with your own API key.</p>
""",
# 5. Results
f"""
<div class="kicker">Real, verified results</div>
<h2>Bypass rate by condition (Llama 3.1 8B / 3.3 70B)</h2>
<div class="chart-wrap">{CHART_SVG.replace('width="760" height="', 'width="1100" height="')}</div>
""",
# 6. Positive-sum fit
"""
<div class="kicker">Why this helps Meta, doesn't compete with Meta</div>
<h2>Positive-sum, not adversarial</h2>
<div class="factbox good">This is the same shape as Virtue AI's own offering —
automated red-teaming, runtime guardrails, agent governance — that Meta already
paid to bring in-house in June 2026. Not "your agent is broken." It's "here's a
reproducible way to measure this exact failure class before regulators or press
do it for you."</div>
<ul class="plain">
<li>Open methodology — anyone can verify the numbers themselves</li>
<li>Extends to any agent with a sensitive tool, not just account recovery</li>
<li>Complements CyberSecEval / Llama Guard, doesn't replace them</li>
</ul>
""",
# 7. Close
"""
<div class="kicker">The artifact</div>
<h1>github.com/SRKRZ23/agentrank</h1>
<p class="lead">Open, MIT-licensed, reproducible with your own API key.<br>
Includes an honesty log of two real methodology bugs found and fixed while
building this — a false negative and a false positive in the automated scoring —
both caught by manually reading raw model outputs, not by trusting the score.</p>
<p class="source">Built solo, from Tashkent, Uzbekistan — Sardor Razikov.</p>
""",
]

html = build_deck("Meta — AI Agent Trust & Safety", SLIDES)
out = os.path.join(os.path.dirname(__file__), "meta_deck.html")
open(out, "w").write(html)
print(f"-> {out}")

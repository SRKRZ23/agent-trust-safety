import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from deck_template import build_deck

SLIDES = [
"""
<div class="kicker">Agent-to-Agent OAuth Delegation Audit</div>
<h1>Making "a single compromised agent can<br>propagate risk across environments"<br>a number, not a warning</h1>
<p class="lead">A direct, technical response to your own CISO's public letter.</p>
""",
"""
<div class="kicker">The statement</div>
<h2>Patrick Opet's open letter, April 2025</h2>
<div class="factbox">
"The explosive growth of new value-bearing services in data management,
automation, artificial intelligence, and <b>AI agents</b> amplifies and rapidly
distributes these risks." Cited example: an AI calendar tool with broad
read/write roles and an auth token integrated into corporate email — if
compromised, grants attackers "unprecedented access to confidential data."
</div>
<p class="source">jpmorganchase.com/about/technology/blog/open-letter-to-our-suppliers, April 26 2025.</p>
""",
"""
<div class="kicker">You're already building this in-house</div>
<h2>March 2026 — "Securing the next generation of AI agents"</h2>
<p class="lead">Your own follow-up post lays out the exact right framing:
software/orchestration attack surface, identity/delegated-authority risk, and
data/instruction blurring requiring "policy-aware at runtime" labeling.</p>
<div class="factbox warn">The gap isn't awareness — it's tooling. OCC/Fed/FDIC's
April 2026 revised Model Risk Management guidance explicitly <b>excludes</b>
agentic AI from formal model-risk scope, punting to a future RFI. Banks need
something to show examiners before the formal rules land.</div>
""",
"""
<div class="kicker">What we built</div>
<h2>agent_oauth_blast_radius.py</h2>
<p class="lead">Given a fleet of agents (granted OAuth scopes + a call graph of
which agent invokes which other agent, and whether it forwards its own token or
an attenuated one), it computes:</p>
<div class="grid">
<div class="card"><h3>Over-permission</h3><div class="lead">Scopes broader than the task needs</div></div>
<div class="card"><h3>Token propagation</h3><div class="lead">Calls forwarding an unattenuated token</div></div>
<div class="card"><h3>Blast radius</h3><div class="lead">Full exposure if one agent alone is compromised</div></div>
</div>
<p class="source">Zero dependencies. Complements what you're already building — doesn't replace it.</p>
""",
"""
<div class="kicker">Real, verified output</div>
<h2>A synthetic 5-agent bank fleet</h2>
<div class="mono">== Over-permission findings: 1 ==
  [HIGH] calendar_sync_agent: granted [calendar.read, files.readwrite, mail.readwrite],
         needs only [calendar.read]  <span class="red">← mirrors Opet's own cited example</span>

== Token-propagation findings: 1 ==
  [HIGH] fraud_review_agent -> payments_agent: forwards its OWN token instead of
         an attenuated one

== Blast radius ranking ==
  fraud_review_agent      own=2 scopes -> blast radius=4 scopes, severity=14  <span class="red">← highest in the fleet</span>
      RISK: reaches [accounts.read, payments.initiate] via an unattenuated call
  customer_support_agent  own=3 scopes -> blast radius=4 scopes, severity=8
      (properly-attenuated delegation — correctly NOT flagged as risk)</div>
""",
"""
<div class="kicker">Why this is complementary, not competitive</div>
<h2>Positive-sum</h2>
<ul class="plain">
<li>Runs alongside your own in-house agentic-security framework, not instead of it</li>
<li>Turns a qualitative warning into a rankable, auditable number — exactly what
you'd show an examiner ahead of formal OCC/Fed rules</li>
<li>Same underlying engine also governs consumer-facing agent tools (account
recovery, support) — one methodology, many surfaces</li>
</ul>
<div class="factbox good">Built by someone who read your CISO's letter closely
enough to reproduce his own example almost verbatim as the first test case.</div>
""",
"""
<div class="kicker">The artifact</div>
<h1>Open, reproducible,<br>MIT-licensed</h1>
<p class="lead">Includes an honesty log: an earlier version conflated risky
propagation with intended, properly-scoped delegation under one alarming
message — found during testing, fixed before anyone saw the wrong version.</p>
<p class="source">Built solo, from Tashkent, Uzbekistan — Sardor Razikov.</p>
""",
]

html = build_deck("JPMorgan Chase — Agent OAuth Delegation Audit", SLIDES)
out = os.path.join(os.path.dirname(__file__), "jpmorgan_deck.html")
open(out, "w").write(html)
print(f"-> {out}")

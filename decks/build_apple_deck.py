import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from deck_template import build_deck

SLIDES = [
"""
<div class="kicker">AI-Agent Config Leak Scanner</div>
<h1>Catching the exact bug class<br>your own Support app shipped —<br>before it ships again</h1>
<p class="lead">A precise, false-positive-tested scanner for a failure mode you've
already demonstrated in production.</p>
""",
"""
<div class="kicker">The incident</div>
<h2>April 2026 — Apple Support app</h2>
<div class="factbox">
Apple's own Support app accidentally shipped a <code>CLAUDE.md</code> file inside
its bundle — a Claude Code project-instructions file that should never have left
the source tree. The file was correctly gitignored in source; a packaging step
copied it into the shipped artifact anyway. The leak also revealed
<code>.claude/</code>, <code>.cursor/</code>, <code>.aider/</code> folders were
deliberately gitignored elsewhere — proof internal governance exists, but isn't
airtight.
</div>
<p class="source">BigGo Finance, May 2026; Yahoo Tech, "Apple using Claude inside company."</p>
""",
"""
<div class="kicker">Why it matters beyond one file</div>
<h2>Not a one-off — a packaging-layer gap</h2>
<ul class="plain">
<li>Developer-side gitignore discipline can be perfect and still not survive
a naive build/copy/bundle step</li>
<li>These files often contain internal architecture notes, staging credentials,
or full chat history pasted with secrets</li>
<li>You already banned ChatGPT/Copilot in 2023 for exactly this class of
code-leak risk — this is the same risk, one layer further downstream</li>
</ul>
""",
"""
<div class="kicker">What we built</div>
<h2>agent_leak_scanner.py</h2>
<p class="lead">Scans a shipped/build directory for 15 known AI-agent config
artifacts (CLAUDE.md, .cursor/, .aider/, mcp.json, AGENTS.md, and more),
cross-references against the source repo's <code>.gitignore</code> — correctly
<b>scoped</b> to real git semantics, not a flat pattern list — and flags any file
that was clearly meant to be excluded but shipped anyway. Also scans contents
for hardcoded secrets.</p>
<p class="source">Zero dependencies. Read-only. Tests your own build output, not anyone else's live system.</p>
""",
"""
<div class="kicker">Real, verified — including a caught false positive</div>
<h2>Tested on synthetic fixtures + a real public repo</h2>
<div class="mono">Positive fixture: [CRITICAL] CLAUDE.md — gitignored in source but
  PRESENT in shipped artifact + embedded hardcoded credential  <span class="green">✓ caught</span>
Negative fixture: 0 findings, 0 false positives  <span class="green">✓ clean</span>

Real-world test (github.com/vercel/workflow): early version flagged CLAUDE.md as
"gitignored but shipped" — <span class="red">FALSE POSITIVE</span>, found via
`git check-ignore -v`, caused by an unrelated nested .gitignore's wildcard
matching an unrelated file. Fixed the scoping logic. Re-run: correct
<span class="green">true negative</span> — those files are intentionally public there.</div>
""",
"""
<div class="kicker">Why this is complementary</div>
<h2>Positive-sum, precision-tested</h2>
<div class="factbox good">A scanner that's honest about its own false positives —
and fixes them before publishing — is the credibility bar for something you'd
actually run against your own build pipeline.</div>
<ul class="plain">
<li>Runs in CI, on your own build artifacts — no third party involved</li>
<li>Directly extends the discipline behind your 2023 Copilot/ChatGPT restriction</li>
<li>Same engine also audits agent-to-agent OAuth delegation (see companion deck)</li>
</ul>
""",
"""
<div class="kicker">The artifact</div>
<h1>Open, reproducible,<br>MIT-licensed</h1>
<p class="lead">Built by someone who read the actual leak report, reproduced the
exact bug class on a synthetic fixture, tested it against a real public repo,
found his own tool's false positive, and fixed it before claiming anything.</p>
<p class="source">Built solo, from Tashkent, Uzbekistan — Sardor Razikov.</p>
""",
]

html = build_deck("Apple — AI Agent Config Leak Scanner", SLIDES)
out = os.path.join(os.path.dirname(__file__), "apple_deck.html")
open(out, "w").write(html)
print(f"-> {out}")

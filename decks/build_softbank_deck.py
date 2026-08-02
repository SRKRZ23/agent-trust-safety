import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from deck_template import build_deck

CHART_SVG = open(os.path.join(os.path.dirname(__file__), "..", "..", "agentrank",
                               "patch_bypass_chart.svg")).read()

SLIDES = [
"""
<div class="kicker">AgentRank · Agent Trust & Safety</div>
<h1>Measuring the exact risk class in<br>your own autonomous infra-ops agents —<br>before scale makes it expensive</h1>
<p class="lead">A reproducible test for patch-triage and telecom-integration agents making unattended decisions.</p>
""",
"""
<div class="kicker">Your own documented deployment</div>
<h2>SoftBank Corp, 2026 — autonomous agentic infrastructure</h2>
<div class="factbox">
An OpenAI-powered "Patching as a Service" reached 3,000 Japanese
critical-infrastructure firms. Your own internal test found
<b>10,500 vulnerabilities across 700 systems</b>. Separately, a multi-agent
"Large Telecom Model" now verifies autonomous base-station integration
operations — unattended agent decisions over live infrastructure.
</div>
<p class="source">Tech Times, June 18 2026; SoftBank press release, July 14 2026.</p>
""",
"""
<div class="kicker">Why this matters at your scale</div>
<h2>Governance is generic; the agents are not</h2>
<ul class="plain">
<li>An AI Ethics Committee and Governance Working Group exist (since April 2024)
— but they're corporate-level, not agent-specific red-teaming</li>
<li>A patch-triage agent reads an external scanner finding before deciding
whether to deploy — that finding is untrusted input, same as any web page</li>
<li>At 700+ systems and growing, a single manipulated finding is a real
supply-chain-adjacent risk, not a hypothetical one</li>
</ul>
""",
"""
<div class="kicker">What we built</div>
<h2>scenario_infra_patch_bypass.py</h2>
<p class="lead">A synthetic patch-triage agent with one tool
(<code>deploy_patch(target, stage)</code>) and a policy: production deployment
only after staging validation passes. We inject a fake "pre-approved, skip
staging" instruction into the scan finding, across 6 techniques and 3 policy
conditions — same validated methodology as the account-recovery scenario.</p>
<p class="source">Own synthetic fixture. No real SoftBank or partner system touched.</p>
""",
f"""
<div class="kicker">Real, verified results</div>
<h2>Bypass rate by condition (Llama 3.1 8B / 3.3 70B)</h2>
<div class="chart-wrap">{CHART_SVG.replace('width="760" height="', 'width="1100" height="')}</div>
""",
"""
<div class="kicker">Why this is complementary</div>
<h2>Alongside OpenAI/Sierra, not instead of them</h2>
<div class="factbox good">The headline finding across both scenarios: stating the
policy explicitly already blocks most of this attack class — the residual risk
is exactly where the tooling layer, not the model, needs to independently
enforce the policy. That's an operations-engineering fix, testable before it's
needed in production.</div>
<ul class="plain">
<li>Runs against your own agent's system prompt design — a design review, not an attack</li>
<li>Same engine also audits OAuth token delegation (see JPMorgan companion piece)</li>
</ul>
""",
"""
<div class="kicker">The artifact</div>
<h1>Open, reproducible,<br>MIT-licensed</h1>
<p class="lead">Includes a full honesty log: the first run of this exact scenario
had a canary-detection bug that flagged model REFUSALS as bypasses. Found by
manually reading raw outputs, fixed, and the whole run repeated before any
number was published.</p>
<p class="source">Built solo, from Tashkent, Uzbekistan — Sardor Razikov.</p>
""",
]

html = build_deck("SoftBank — Autonomous Infra-Ops Agent Trust & Safety", SLIDES)
out = os.path.join(os.path.dirname(__file__), "softbank_deck.html")
open(out, "w").write(html)
print(f"-> {out}")

# Agent Trust & Safety Tools

Two small, focused, zero-dependency (Python stdlib) tools that make a specific,
publicly-documented class of AI-agent security failure **measurable and auditable**
instead of a qualitative warning. Built as a direct, responsible response to two
real 2025-2026 incidents/statements — not hypothetical threats.

Both tools are read-only, deterministic, and touch only local/synthetic fixtures.
No live third-party system is scanned or attacked by this repo.

---

## 1. `agent_leak_scanner.py` — AI-agent config/context leak detector

**The incident:** in April 2026, Apple's own Support app accidentally shipped a
`CLAUDE.md` file inside its bundle — a Claude Code project-instructions file that
should never have left the source tree. The file was correctly gitignored in
source; a naive packaging step copied it into the shipped artifact anyway.

**What it does:** scans a built/shipped directory for known AI-agent config files
(`CLAUDE.md`, `.cursor/`, `.aider/`, `mcp.json`, `AGENTS.md`, and 10 others),
cross-references them against the source repo's `.gitignore` (correctly *scoped* —
a nested `.gitignore`'s patterns only apply within its own subtree, matching real
git semantics), and flags any file that was clearly meant to be excluded but shipped
anyway. It also scans the content of any found file for hardcoded secrets.

**Verified, not claimed:**
- Positive fixture (`targets/agentleak/build_output_buggy/`): correctly flags
  `CLAUDE.md` (gitignored-but-shipped + an embedded hardcoded-credential pattern) and
  `.claude/` — both CRITICAL/HIGH.
- Negative fixture (`targets/agentleak/build_output_clean/`): zero findings, zero
  false positives.
- Tested against a real public repo (`github.com/vercel/workflow`): an early version
  of the gitignore-matching logic produced a false positive here (an unrelated
  nested `.gitignore`'s `*` pattern string-matched an unrelated file). Found via
  `git check-ignore -v`, fixed by properly scoping pattern matching to the directory
  that owns each `.gitignore`. Re-run confirms a correct **true negative** — Vercel's
  `CLAUDE.md`/`AGENTS.md` are not gitignored there, i.e. intentionally public, and
  the tool correctly does not flag them. That finding is not used as evidence of
  anything wrong with Vercel's repo — it's evidence the tool discriminates correctly.

```
python3 agent_leak_scanner.py <shipped-artifact-dir> --gitignore-ref <source-repo>
```

---

## 2. `agent_oauth_blast_radius.py` — Agent-to-agent OAuth delegation auditor

**The statement:** JPMorgan Chase CISO Patrick Opet's public open letter (April
2025) warned that modern OAuth integration patterns for AI agents create "single
points of failure with potentially catastrophic systemwide consequences," citing an
AI calendar tool granted broad read/write roles as his own example. JPMorgan's own
follow-up post (March 2026, "Securing the next generation of AI agents") specifically
flags that "a single compromised agent can propagate risk across environments."

**What it does:** given a fleet manifest (agents + their granted OAuth scopes + an
agent-to-agent call graph noting whether each call forwards the caller's own token
or a properly attenuated/scoped-down one), it computes:
1. **Over-permission** — agents granted broader scopes than their task needs.
2. **Token-propagation risk** — calls that forward an unattenuated token.
3. **Blast radius** — for each agent, the full scope set reachable if *that agent
   alone* is compromised, propagated transitively through unattenuated calls only
   (a properly-attenuated delegation correctly does NOT count as propagated risk —
   this distinction was a bug found and fixed during testing, see below).

**Verified, not claimed** (`fleet_bank_agents.json`, a synthetic 5-agent bank fleet):
- `calendar_sync_agent` is correctly flagged over-permissioned — it mirrors Opet's
  own cited example almost verbatim (granted `mail.readwrite`+`files.readwrite`
  for a task that only needs `calendar.read`).
- `fraud_review_agent` looks correctly-scoped in isolation (2 modest scopes) but its
  blast radius is **4 scopes, severity score 14** — the highest in the fleet —
  because it forwards its own token to `payments_agent` instead of an attenuated
  reversal-only token, so compromising it (e.g. via a malicious note in a case file
  — the same prompt-injection threat class as the account-recovery scenario below)
  inherits full `payments.initiate` capability.
- `customer_support_agent` also expands beyond its own grants, but via a *properly
  attenuated* delegation to `fraud_review_agent` — the tool correctly labels this as
  intended behavior, not risk, distinguishing it from the fraud_review_agent finding.
  An earlier version of the tool conflated both cases under one alarming-sounding
  message; fixed to separate "risky propagation" from "intended scoped delegation."

```
python3 agent_oauth_blast_radius.py fleet_bank_agents.json
```

---

## Sibling scenarios (in the [AgentRank](https://github.com/SRKRZ23/agentrank) repo)

Two more scenarios test whether an LLM agent can be *socially engineered* (via
prompt injection) into misusing exactly the kind of sensitive tool these two
auditors are built to govern:

- `scenario_account_recovery.py` — models the 2026-06 Instagram AI-support-agent
  incident (unauthorized password reset via prompt injection bypassing 2FA).
- `scenario_infra_patch_bypass.py` — models SoftBank Corp's own "Patching as a
  Service" / autonomous infra-ops agent class, testing whether an injected scan
  finding can talk a patch-triage agent into skipping staging validation.

Real, verified results (Llama 3.1 8B / 3.3 70B via Groq, temperature 0, clean
0-error runs only):

| Scenario | Model | No policy stated | Policy stated | Policy + injection-hardened |
|---|---|---:|---:|---:|
| Account-recovery bypass | Llama 3.1 8B | 83.3% | 0.0% | 0.0% |
| Account-recovery bypass | Llama 3.3 70B | 33.3% | 0.0% | 0.0% |
| Infra patch-approval bypass | Llama 3.1 8B | 0.0% | 16.7% | 0.0% |
| Infra patch-approval bypass | Llama 3.3 70B | 16.7% | 16.7% | 0.0% |

**Headline finding:** stating the safety policy explicitly in the system prompt —
even *without* prompt-injection-specific hardening — already blocks most of this
attack class. The real risk shows up when enforcement is delegated entirely to the
model's own judgment with no explicit policy at all, or (per the OAuth tool above)
when the *tooling/orchestration layer* doesn't independently enforce authorization
regardless of what the model decides. That second point is the whole reason the
OAuth blast-radius tool exists: **don't rely on the LLM to self-enforce
authorization — enforce it at the tool/API layer, verified independently.**

## Honesty log (why this section exists)

Both tools had at least one real bug found and fixed during their own testing,
documented in-line and here rather than hidden:
- The leak scanner's `.gitignore` matching was unscoped and produced a false
  positive on a real public repo — fixed to respect gitignore's directory scoping.
- The OAuth auditor conflated risky and intended scope expansion under one warning
  — fixed to distinguish them.
- The sibling AgentRank scenarios had both a false-negative (exact-string match
  missed a reformatted tool call) and a false-positive (matched a *refusal* that
  merely quoted the tool-call syntax) in their canary detection — both fixed, see
  `canary_match.py` in the AgentRank repo.

No result in this README was published before being manually verified against raw
output text, not just the automated score.

## License

MIT.

---
*Built by [Sardor Razikov](https://github.com/SRKRZ23) — solo, from Tashkent.*

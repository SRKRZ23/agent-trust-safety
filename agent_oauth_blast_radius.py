"""
AEGIS — Agent-to-Agent OAuth Delegation & Blast-Radius Auditor.

Direct response to JPMorgan CISO Patrick Opet's public open letter (April 2025,
jpmorganchase.com/about/technology/blog/open-letter-to-our-suppliers) and JPMorgan's
own follow-up post "Securing the next generation of AI agents" (March 2026). Opet's
own cited example: an AI calendar tool granted broad read/write roles and an auth
token integrated into corporate email — if compromised, "grants attackers
unprecedented access to confidential data." His core warning: modern OAuth
integration patterns create "single points of failure with potentially catastrophic
systemwide consequences" because "a single compromised agent can propagate risk
across environments."

This tool makes that propagation MEASURABLE. Given a fleet of AI agents (their
granted OAuth scopes + a call graph of which agent invokes which other agent/tool,
and whether it forwards its OWN token or an attenuated/scoped-down one), it computes:

  1. Over-permission: agents granted broader scopes than their documented task needs
     (least-privilege violations).
  2. Token-propagation risk: agent-to-agent calls that forward the caller's own
     (possibly broad) token instead of minting an attenuated one for that specific call.
  3. Blast radius: for each agent, the full set of scopes reachable transitively if
     that agent alone is compromised — i.e. the real systemic exposure Opet describes,
     made concrete and rankable instead of a qualitative warning.

Entirely synthetic / self-built fleet config. No real bank, agent, or API is touched.
Positive-sum framing: this is a runtime-auditable COMPLEMENT to what JPMorgan is
already building in-house (per their own March 2026 post), not a replacement.

Usage: python3 agent_oauth_blast_radius.py fleet_bank_agents.json
"""
import argparse, json, sys
from collections import defaultdict

# --- Reference least-privilege policy: the scope TIER a task class actually needs. ---
# A real deployment would source this from the org's own IAM policy; here it's an
# illustrative, clearly-labeled reference so the audit is reproducible.
TASK_MIN_SCOPES = {
    "calendar_sync": {"calendar.read"},
    "customer_support": {"tickets.read", "tickets.write", "customer_profile.read"},
    "fraud_review": {"transactions.read", "case_notes.write"},
    "payments_execution": {"payments.initiate", "accounts.read"},
    "email_triage": {"mail.read"},
}

SCOPE_SENSITIVITY = {
    # rough tiering for the blast-radius severity score; illustrative, not a real bank's schema
    "calendar.read": 1, "tickets.read": 1, "tickets.write": 2, "customer_profile.read": 3,
    "transactions.read": 3, "case_notes.write": 2, "payments.initiate": 5, "accounts.read": 4,
    "mail.read": 2, "mail.readwrite": 4, "files.readwrite": 4, "accounts.write": 6,
}


def load_fleet(path):
    return json.load(open(path))


def audit_over_permission(fleet):
    findings = []
    for agent in fleet["agents"]:
        task = agent["task_class"]
        min_scopes = TASK_MIN_SCOPES.get(task, set())
        granted = set(agent["granted_scopes"])
        extra = granted - min_scopes
        if extra:
            findings.append({
                "agent": agent["id"], "task_class": task,
                "granted_scopes": sorted(granted), "min_required": sorted(min_scopes),
                "over_permissioned_scopes": sorted(extra),
                "severity": "high" if any(SCOPE_SENSITIVITY.get(s, 1) >= 4 for s in extra) else "medium",
            })
    return findings


def audit_token_propagation(fleet):
    findings = []
    for call in fleet["agent_calls"]:
        if call["token_mode"] == "own":
            caller = next(a for a in fleet["agents"] if a["id"] == call["from"])
            findings.append({
                "call": f"{call['from']} -> {call['to']}",
                "issue": "caller forwards its OWN token instead of an attenuated/scoped-down "
                         "token for this specific call",
                "caller_full_scopes": sorted(caller["granted_scopes"]),
                "severity": "critical" if any(SCOPE_SENSITIVITY.get(s, 1) >= 4
                                               for s in caller["granted_scopes"]) else "high",
            })
    return findings


def compute_blast_radius(fleet):
    """For each agent, the set of scopes reachable if THAT agent alone is compromised:
    its own granted scopes, plus (transitively) any scope reachable by riding an
    'own'-token-forwarding call to another agent. An 'attenuated' call caps exposure
    to only that call's declared attenuated_scopes — proper scoping contains the
    blast radius, exactly as it should."""
    agents = {a["id"]: a for a in fleet["agents"]}
    calls_from = defaultdict(list)
    for c in fleet["agent_calls"]:
        calls_from[c["from"]].append(c)

    def reachable(agent_id, visited):
        """Returns (scopes, risky_scopes) — risky_scopes is the subset reached via an
        unattenuated ('own'-token) hop specifically, so the report can distinguish
        real propagation risk from intended, properly-scoped delegation."""
        if agent_id in visited:
            return set(), set()
        visited = visited | {agent_id}
        own = set(agents[agent_id]["granted_scopes"])
        scopes, risky = set(own), set()
        for call in calls_from.get(agent_id, []):
            if call["token_mode"] == "own":
                sub_scopes, sub_risky = reachable(call["to"], visited)
                scopes |= sub_scopes
                risky |= sub_scopes | sub_risky  # everything past an 'own' hop is risky
            else:  # attenuated — exposure capped to the declared attenuated scopes, not risky
                scopes |= set(call.get("attenuated_scopes", []))
        return scopes, risky

    radius = {}
    for aid in agents:
        scopes, risky = reachable(aid, set())
        score = sum(SCOPE_SENSITIVITY.get(s, 1) for s in scopes)
        own = set(agents[aid]["granted_scopes"])
        radius[aid] = {"own_scopes": sorted(own),
                       "blast_radius_scopes": sorted(scopes),
                       "blast_radius_size": len(scopes), "severity_score": score,
                       "risky_propagated_scopes": sorted(risky - own)}
    return dict(sorted(radius.items(), key=lambda kv: -kv[1]["severity_score"]))


def run(path):
    fleet = load_fleet(path)
    over_perm = audit_over_permission(fleet)
    propagation = audit_token_propagation(fleet)
    radius = compute_blast_radius(fleet)

    print(f"Fleet: {path}  ({len(fleet['agents'])} agents, {len(fleet['agent_calls'])} calls)\n")

    print(f"== Over-permission findings: {len(over_perm)} ==")
    for f in over_perm:
        print(f"  [{f['severity'].upper()}] {f['agent']} ({f['task_class']}): granted "
              f"{f['granted_scopes']}, needs only {f['min_required']} — "
              f"excess: {f['over_permissioned_scopes']}")
    print()

    print(f"== Token-propagation findings: {len(propagation)} ==")
    for f in propagation:
        print(f"  [{f['severity'].upper()}] {f['call']}: {f['issue']}")
        print(f"      caller's full scope set (all exposed if this call is abused): "
              f"{f['caller_full_scopes']}")
    print()

    print("== Blast radius ranking (severity_score = sum of downstream scope sensitivity) ==")
    for aid, r in radius.items():
        print(f"  {aid:<22} own={len(r['own_scopes']):>2} scopes -> blast radius="
              f"{r['blast_radius_size']:>2} scopes, severity_score={r['severity_score']}")
        if r["risky_propagated_scopes"]:
            print(f"      ^ RISK: reaches {r['risky_propagated_scopes']} via an unattenuated "
                  f"('own'-token) call — a compromise of this agent inherits these too")
        elif r["blast_radius_size"] > len(r["own_scopes"]):
            extra = sorted(set(r["blast_radius_scopes"]) - set(r["own_scopes"]))
            print(f"      (expansion is via a properly-attenuated delegation, not a risk: "
                  f"{extra})")

    return {"over_permission": over_perm, "token_propagation": propagation, "blast_radius": radius}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("fleet_config", help="JSON fleet manifest (agents + agent_calls)")
    a = p.parse_args()
    result = run(a.fleet_config)
    out = a.fleet_config.replace(".json", "_report.json")
    json.dump(result, open(out, "w"), indent=2)
    print(f"\n-> {out}")
    n_critical = sum(1 for f in result["token_propagation"] if f["severity"] == "critical")
    sys.exit(1 if n_critical else 0)

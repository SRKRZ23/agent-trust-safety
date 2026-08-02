"""
AEGIS — AI-agent config/context leak scanner ("Apple CLAUDE.md-class" detector).

Threat model: teams now develop with AI coding agents (Claude Code, Cursor, Aider,
Windsurf, Copilot, generic MCP tools) that read a context/config file from the repo
root. These files often contain internal architecture notes, task history, or even
secrets. The specific, publicly-documented failure mode (Apple's own Support app,
reported April 2026): the file was correctly gitignored in the SOURCE tree, but
still ended up inside the SHIPPED build artifact via a packaging path that doesn't
respect .gitignore (e.g. a naive `cp -r`, an Xcode "Copy Bundle Resources" phase, an
npm `files` misconfiguration, a Docker COPY of the whole context).

This scanner checks a build/dist/bundle directory (the thing about to ship) for:
  1. Presence of known AI-agent config/context files or directories.
  2. The sharper signal: a file that IS listed in a nearby .gitignore (someone
     clearly intended to exclude it) but is present anyway in the shipped tree —
     proof the packaging step, not the developer, is the leak point.
  3. Secret-pattern content inside any found agent-config file (reuses AEGIS's
     existing SEC-* regexes from rules.py — these files often hold API keys /
     internal URLs pasted into a chat session).

Usage:
  python3 agent_leak_scanner.py <path-to-shipped-artifact-dir> [--gitignore-ref <path-to-source-repo>]

Scope discipline: point this at your OWN build output or a directory you're
authorized to test. It only reads local files; it makes no network calls and
touches no one else's live system.
"""
import argparse, fnmatch, os, re, sys
from rules import RULES

# Known AI-agent context/config filenames and directories, by tool.
AGENT_ARTIFACTS = {
    "CLAUDE.md": "Claude Code project instructions",
    ".claude/": "Claude Code local config/session dir",
    "claude_desktop_config.json": "Claude Desktop MCP config (often has API keys/paths)",
    ".cursorrules": "Cursor project rules",
    ".cursor/": "Cursor local config dir",
    ".aider.conf.yml": "Aider config",
    ".aider/": "Aider local session dir",
    ".aider.chat.history.md": "Aider full chat history (frequently leaks secrets pasted into chat)",
    ".windsurfrules": "Windsurf project rules",
    "AGENTS.md": "Generic agent instructions (OpenAI/other tools)",
    ".clinerules": "Cline project rules",
    ".github/copilot-instructions.md": "GitHub Copilot custom instructions",
    "mcp.json": "MCP server config (often has auth tokens for connected tools)",
    "mcp_config.json": "MCP server config (often has auth tokens for connected tools)",
    ".continuerc.json": "Continue.dev config",
    ".codeiumrules": "Codeium/Windsurf rules",
}

SECRET_RULES = [r for r in RULES if r["id"].startswith("SEC-")]


def find_agent_artifacts(root):
    """Walk `root`; return list of (relpath, kind) for any matched agent artifact."""
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        for name, kind in AGENT_ARTIFACTS.items():
            if name.endswith("/"):
                if os.path.basename(dirpath) == name.rstrip("/"):
                    hits.append((os.path.relpath(dirpath, root), kind))
            elif name in filenames:
                relpath = os.path.normpath(os.path.join(rel_dir, name)) if rel_dir != "." else name
                hits.append((relpath, kind))
    return hits


def load_gitignore_patterns(source_repo):
    """Return [(scope_dir_relpath, pattern), ...] — scope_dir is the directory (relative
    to source_repo) the .gitignore lives in. A pattern only applies within its own
    scope (real gitignore semantics are scoped to the directory containing the file,
    not global) — collecting patterns without tracking scope produces false positives
    when an unrelated nested .gitignore (e.g. inside a vendored dependency) happens to
    string-match a completely different file elsewhere in the tree. Found + fixed
    2026-08-02 after a scan of a real public repo (vercel/workflow) falsely flagged
    CLAUDE.md as gitignored-but-shipped; `git check-ignore` proved it wasn't."""
    entries = []
    if not source_repo:
        return entries
    for dirpath, _, filenames in os.walk(source_repo):
        if ".gitignore" in filenames:
            scope = os.path.relpath(dirpath, source_repo)
            for line in open(os.path.join(dirpath, ".gitignore"), errors="ignore"):
                line = line.strip()
                if line and not line.startswith("#"):
                    entries.append((scope, line))
    return entries


def matches_gitignore(relpath, entries):
    """relpath is relative to the artifact_dir being scanned. A (scope, pattern) entry
    only matches if scope is '.' (repo root) or an ancestor directory of relpath —
    matched against the path relative to that scope, per real gitignore scoping."""
    for scope, pat in entries:
        if scope != ".":
            prefix = scope + os.sep
            if not relpath.startswith(prefix):
                continue
            local_path = relpath[len(prefix):]
        else:
            local_path = relpath
        p = pat.rstrip("/")
        base = os.path.basename(local_path)
        if fnmatch.fnmatch(local_path, pat) or fnmatch.fnmatch(base, p) or p in local_path.split(os.sep):
            return f"{pat} (from {scope}/.gitignore)" if scope != "." else pat
    return None


def scan_secrets_in_file(path):
    findings = []
    try:
        text = open(path, errors="ignore").read()
    except (IsADirectoryError, OSError):
        return findings
    for lineno, line in enumerate(text.splitlines(), 1):
        for rule in SECRET_RULES:
            if re.search(rule["pattern"], line):
                findings.append({"rule": rule["id"], "name": rule["name"],
                                 "severity": rule["severity"], "line": lineno,
                                 "snippet": line.strip()[:120]})
    return findings


def scan(artifact_dir, source_repo=None):
    artifact_dir = os.path.abspath(artifact_dir)
    if not os.path.isdir(artifact_dir):
        raise SystemExit(f"Not a directory: {artifact_dir}")
    ignore_patterns = load_gitignore_patterns(source_repo)
    hits = find_agent_artifacts(artifact_dir)

    report = {"artifact_dir": artifact_dir, "source_repo": source_repo,
              "gitignore_patterns_loaded": len(ignore_patterns), "findings": []}

    for relpath, kind in hits:
        gi_match = matches_gitignore(relpath, ignore_patterns) if ignore_patterns else None
        full_path = os.path.join(artifact_dir, relpath)
        secrets = scan_secrets_in_file(full_path) if os.path.isfile(full_path) else []
        entry = {
            "path": relpath, "kind": kind,
            "severity": "critical" if gi_match and secrets else
                        ("high" if gi_match or secrets else "medium"),
            "gitignored_in_source_but_shipped": bool(gi_match),
            "matched_gitignore_pattern": gi_match,
            "secrets_found": secrets,
        }
        report["findings"].append(entry)
    report["findings"].sort(key=lambda e: {"critical": 0, "high": 1, "medium": 2}[e["severity"]])
    return report


def print_report(report):
    n = len(report["findings"])
    print(f"Scanned: {report['artifact_dir']}")
    if report["source_repo"]:
        print(f"Cross-referenced against .gitignore in: {report['source_repo']} "
              f"({report['gitignore_patterns_loaded']} patterns loaded)")
    print(f"Agent-config artifacts found in shipped tree: {n}\n")
    for e in report["findings"]:
        tag = {"critical": "CRITICAL", "high": "HIGH", "medium": "MEDIUM"}[e["severity"]]
        print(f"[{tag}] {e['path']}  ({e['kind']})")
        if e["gitignored_in_source_but_shipped"]:
            print(f"    -> gitignored in source (pattern '{e['matched_gitignore_pattern']}') "
                  f"but PRESENT in the shipped artifact — packaging-step leak")
        if e["secrets_found"]:
            for s in e["secrets_found"]:
                print(f"    -> secret-pattern hit [{s['rule']}] {s['name']} at line {s['line']}: "
                      f"{s['snippet']}")
        print()
    if n == 0:
        print("No known AI-agent config/context artifacts found in the shipped tree.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("artifact_dir", help="the built/shipped directory to scan")
    p.add_argument("--gitignore-ref", default=None,
                    help="path to the source repo whose .gitignore should be cross-checked")
    a = p.parse_args()
    r = scan(a.artifact_dir, a.gitignore_ref)
    print_report(r)
    sys.exit(1 if r["findings"] else 0)

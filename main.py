#!/usr/bin/env python3
"""DepPulse CLI — scan dependencies and report vital signs."""
import sys
import json
import deppulse

ICONS = {"OK": "\u2705", "INFO": "\u2139\ufe0f ", "WARNING": "\u26a0\ufe0f ", "CRITICAL": "\U0001f534"}


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <requirements.txt> [--json]")
        sys.exit(1)
    filepath = sys.argv[1]
    use_json = "--json" in sys.argv
    with open(filepath) as fh:
        deps = deppulse.parse_requirements(fh.read())
    if not deps:
        print("No dependencies found.")
        sys.exit(0)
    print(f"DepPulse scanning {len(deps)} dependencies...\n")
    results = deppulse.scan_dependencies(deps)
    if use_json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            icon = ICONS.get(r["alert"], "?")
            print(f"{icon} {r['name']:30s} score={r['score']:3d}/100  "
                  f"[{r['alert']}] {r['reason']}")
        print(f"\n{'='*60}")
        avg = sum(r["score"] for r in results) / len(results)
        crits = sum(1 for r in results if r["alert"] == "CRITICAL")
        warns = sum(1 for r in results if r["alert"] == "WARNING")
        print(f"Average health: {avg:.0f}/100 | Critical: {crits} | Warning: {warns}")
    if any(r["alert"] == "CRITICAL" for r in results):
        sys.exit(2)


if __name__ == "__main__":
    main()

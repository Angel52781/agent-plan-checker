# Agent Plan Checker

A free, dependency-free Python CLI from [Orbital Frameworks](https://orbitalframeworks.dev) that catches structural errors in AI coding-agent work plans **before execution**.

## Quick start

Requires Python 3.9+.

```sh
git clone https://github.com/Angel52781/agent-plan-checker.git
cd agent-plan-checker
python3 scripts/check.py examples/plan.json
python3 scripts/check.py examples/broken-plan.json
python3 -m unittest discover -s tests -v
```

The first example returns `STRUCTURE_OK` (exit 0); the second returns `REVIEW` (exit 1). Invalid input exits 2. You can also pipe JSON through stdin.

## Plan format

```json
{"schema":"agent-plan-check.v1","workPackages":[{"id":"build","objective":"Implement the feature","dependsOn":[]},{"id":"review","objective":"Review the change","dependsOn":["build"]}]}
```

Checks unique IDs, nonempty objectives, dependency validity, duplicates, unknown references and cycles (including tasks blocked by a cycle). Input is limited to 1 MiB and 500 packages. No network calls, dependencies or task execution.

**Limitations:** structural checks only. It does not validate file permissions, write conflicts, QA gates, security or delivery. A passing plan does not prove the work is correct.

## More tools

- [Free marketplace download](https://angelreana.gumroad.com/l/qrhclw) or [Agensi skill](https://agensi.io/skills/agent-plan-checker).
- After execution, [AI Delivery Verifier](https://angelreana.gumroad.com/l/drhjvk) checks listed artifacts against independently trusted hashes and expected scalar JSON values (separate paid product; not proof that tests ran).

Version 1.0.0 checker source, with additional public examples and regression tests. See SKILL.md for agent usage. Copyright Orbital Frameworks. The source is published for free use and review; no separate redistribution license is asserted here.

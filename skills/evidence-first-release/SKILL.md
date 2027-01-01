---
name: evidence-first-release
description: Prepare an evidence-backed release or pull request readiness report with regression tests, CI results, licensing and scoped changes.
license: MIT
compatibility: Local repository and authorized read access to relevant CI results. No remote writes required.
---

# Evidence-first release

1. Confirm the exact base and head revisions, clean scope, ownership, and contribution policy.
2. Reproduce the original problem when practical. Run targeted regression tests and the relevant existing suite; exercise the actual user entry point.
3. Check accessibility, dependency and data handling where applicable. Compare environmental failures against pristine base instead of declaring them fixed.
4. Record exact commands, versions, pass/fail/skip counts and checks not run. Treat pending approvals or unavailable CI as pending, not passing.
5. Review diff, provenance and licenses, and disclose AI assistance if the project requests it.
6. Summarize compatibility, risks, rollback path, and what a human reviewer should inspect.
7. Only propose publication or release. No merge, package publish, remote push, force-push, or external status comment without explicit approval for the action.

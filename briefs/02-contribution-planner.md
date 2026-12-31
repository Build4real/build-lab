# GitHub contribution planner

**Difficulty:** Intermediate · **Timebox:** Weekend · **Audience:** Students and working engineers

**Problem:** Builders need a short list of genuinely available issues that match their skills, not a pile of duplicate or closed tasks.

**Deliver:** Python CLI with local JSON issue fixtures, deterministic ranking, and a markdown task plan. Include repository contribution-policy checks and a timestamped last-verified field. Optional manual refresh via public API within rate limits; no auto assignment, PR posting, or scraping signed-in pages.

**Acceptance tests:**
- Exclude closed, assigned and duplicate issues; label unknown availability clearly rather than assuming.
- Exclude repositories whose contribution policy prohibits the proposed workflow.
- Rank skill match, impact and testability using transparent rules; identical inputs yield identical results.
- Maintain a fixture-only offline mode with 12 synthetic issues and expected top three.
- Generated plans include issue URL, next action, policy notes and uncertainty without claiming maintainer approval.

**Demo:** Compare a Python and a TypeScript preference against the same fixture. Explain why the results differ.

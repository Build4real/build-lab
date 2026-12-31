# Public-problem tracker

**Difficulty:** Intermediate · **Timebox:** 3–5 evenings · **Audience:** Civic-tech learners, teams, startup engineers

**Problem:** A fictional civic innovation team needs transparent status tracking across proposed software challenges without collecting sensitive citizen data.

**Deliver:** Local FastAPI + SQLite API and accessible HTML or React board. Store invented challenges with scope, acceptance criteria, public source, license, state and optional anonymized assignee alias. Use synthetic road-maintenance backlog entries (no incident details, real locations, contacts or identity records).

**Acceptance tests:**
- Create/list/filter/update fictional challenges and search by skill.
- Enforce state transitions, reject invalid state/length/duplicate identifiers.
- Show issue links and timestamps; avoid tracking personal data, tokens or user identities.
- Two independent writes cannot silently overwrite a newer version.
- Seed/test commands run locally without credentials; invalid input and empty board behave correctly.
- Keyboard navigation, clear accessible field labels and usable mobile widths.

**Demo:** Show a new challenge moving from Proposed to Review with a linked mock PR. No actual government affiliation or operational deployment.

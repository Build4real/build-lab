---
name: issue-fit-review
description: Screen a public open-source issue for a sensible contributor fit before proposing or implementing a patch.
license: MIT
compatibility: Repository checkout or authorized public repository read access. No external writes required.
---

# Issue fit review

1. Read the issue, latest comments, linked or competing pull requests, contribution rules, license, repository-specific agent guidance, and exact upstream revision.
2. Distinguish an unassigned issue from one that someone has already claimed. Respect assignment gates, AI-use restrictions, human-review requirements, and maintainers' availability preferences.
3. Explain a reproducible defect or useful improvement, expected result, affected components, smallest viable patch, and one regression test.
4. Check whether the needed test environment is available. If not, mark the work as blocked, rather than promising a verified contribution.
5. Return a recommendation: proceed locally, ask the maintainer for coordination, or hold. Do not post, assign yourself, open a pull request or contact anyone without authorization.
6. Do not include secrets, personal information, confidential datasets, or protected issue content in an output.

## Output

- Repository, issue URL and checked revision/date
- Reproduction or evidence
- Existing work and policy constraints
- Proposed test and acceptance criteria
- Recommendation and remaining uncertainty

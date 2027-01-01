---
name: privacy-safe-build-review
description: Review a proposed open-source build for data minimization, safe fixtures, visible consent controls, security boundaries, and Indian privacy readiness.
license: MIT
compatibility: Source review and synthetic fixtures. Not legal advice or a compliance certification.
---

# Privacy-safe build review

1. Identify what data enters the application, where it is stored, who receives it, retention, and deletion.
2. Prefer synthetic datasets and no collection. Do not reproduce real personal, government, employer, customer, or applicant records.
3. For optional browser storage, verify the default-off state, informed choices, explicit clearing, and no hidden network transfer.
4. Check least privilege, safe logging, bounded tools, explicit authorization and human review before irreversible side effects.
5. Use malformed and synthetic sensitive-looking inputs to verify errors do not disclose raw values.
6. Identify unresolved legal applicability, age requirements, grievance channels or policy obligations. Refer to current official sources and qualified review before expanding real-data intake.
7. Return evidence, identified risks and a tested mitigation plan; never claim comprehensive security or statutory compliance based on this review alone. Do not publish findings or contact maintainers without authorization.

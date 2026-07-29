---
name: sky-audit-tech-debt
description: 'Audit one declared Sky codebase scope for evidence-backed technical debt and prioritization. Use when checking hardcoded infrastructure, config drift, weak typing, missing tests, stale dependencies, or documentation gaps. Do not use to modify code, install packages, lower thresholds, open tickets, or query GitLab vulnerability state.'
---

# Audit Technical Debt

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own the local technical-debt inventory and prioritization. Findings are not
authorization to fix them.

## Procedure

1. Resolve explicit repository/category scope; do not scan the entire workspace
   unless requested.
2. Inspect repository rules, runtime, source, tests, configuration, dependency
   manifests, and architecture documentation.
3. Classify evidence:
   - hardcoded infrastructure or credentials risk;
   - mixed config/env patterns;
   - missing or weak tests relative to changed/business-critical paths;
   - `any`, ignored type errors, unsafe assertions;
   - dependency staleness;
   - missing architecture/ownership evidence.
4. Use repository/CI thresholds when present. Report missing thresholds rather
   than inventing a universal percentage.
5. Score with explicit `impact`, `risk`, and `ease`; use
   `(impact + risk) * ease` so higher ease increases priority.
6. Return ranked findings with file:line evidence, estimated effort,
   cross-repo dependency, and confidence.

Remote package queries may be read-only; never run audit fixes, change lockfiles,
or treat speculative matches as confirmed debt.

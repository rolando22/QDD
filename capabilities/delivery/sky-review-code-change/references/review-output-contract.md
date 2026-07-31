# Code Review Output Contract

Use this exact structure for local changes and merge requests:

```markdown
## Code Review — [Change name / VC-XXX]

### ✅ What's good
- [Positive observations]

### 🧭 Evidence map
[Include only when the conditional evidence-map gate applies]

### 🔴 Critical (blocks the merge)
- **[File:line]**: [problem] — [concrete suggestion]

### 🟡 Important (should be fixed before prod)
- **[File:line]**: [problem] — [concrete suggestion]

### 🟢 Suggestions (nice-to-have)
- **[File:line]**: [optional improvement]

### Summary
[1-3 lines summarizing the overall state and whether it's ready to merge or what's missing]

### Next recommended skill
[Choose one:]
- `/sky-run-local-validation` if compilation/type validation is still needed.
- `/sky-write-code-tests` if unit tests are missing.
- `/sky-commit-changes` if the review passed and there are local changes ready.
- `/sky-create-mr` if the review passed and the branch is already pushed.
```

Always include positive observations. Preserve every severity heading; write
`- No findings.` when a bucket is empty. Critical issues block the merge, and
every finding includes an exact file/line and concrete fix. State `Ready to
merge ✅` only when the reviewed diff and required validation support it.

Omit the entire `### 🧭 Evidence map` section for a simple one-file or two-hop
review. Include it only for at least three material hops or when a finding
depends on an unverified, inferred, or contradicted contract boundary.

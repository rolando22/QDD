# Independent review, correction and revalidation

Apply this loop to implementation tickets and corrections on existing ticket
branches. A direct review-only request stays read-only. Publishing an MR is not
permission to merge, deploy or write Jira.

## Required sequence

1. Identify all candidate repositories and current target bases. Implement the
   authorized scope, then run the smallest useful existing checks.
2. Give the complete effective diff and acceptance criteria to a reviewer that
   did not author the change. Explicitly delegate one bounded read-only review
   to a separate agent when the runtime allows it; do not create another chat.
   The implementer cannot satisfy this gate by invoking the review skill on
   itself. No particular model, packaged specialist or fixed agent count is
   required. If a higher-priority instruction forbids delegation, or no
   independent reviewer is available, keep this gate BLOCKED and continue
   independent authorized work. Never substitute self-approval.
3. The reviewer establishes candidate identity from current source and, for an
   MR, its remote diff. It checks correctness before style and independently
   traces real producers, transformations, persistence and immediate consumers.
   For each changed shared value, establish its meaning, units, currency,
   passenger/route aggregation and all in-scope origins. The same field name or
   a fixture prepared by the implementer does not establish the same semantics.
4. Preserve every finding ID and disposition. Reproduce a supported blocking
   defect before correction. Correct it within the existing authorized scope
   without asking the user to request the fix again; preserve separate authority
   gates. Reuse tests first and add only missing regression/contract protection.
5. Execute the failed case against the correction and the focused regression.
   Return the corrected complete candidate to the independent reviewer, who
   verifies each blocking finding's resolution. Repeat only for an actual new
   change, finding or failed check. A bot's style recommendation alone does not
   require code changes or another validation cycle.
6. After the last correction, run consolidated local validation with the
   repository runtime and required checks. A reproduction that bypasses the
   real mapper, normalizer or reconciliation step must disclose that limit.
   Report local checks, behavior evidence, CI and environment QA separately.
7. Check the evidence record below before publication and again before claiming
   MR_READY or RETEST_READY. Source, tests, dependencies, base changes and rebase
   invalidate evidence for affected content: inspect the new diff, repeat the
   affected checks and obtain a current independent disposition. Do not rerun
   unaffected repositories merely to manufacture new test counts.

## Local evidence record

Keep the JSON record and evidence outside the reviewed repository (or in an
already ignored local artifact directory); never commit it with application code.
Resolve all paths from the invocation, not a personal machine path.

Capture all repositories together:

```sh
python3 <review-skill-dir>/scripts/check_review_loop.py snapshot \
  --repo api=<api-path> --repo web=<web-path> > <evidence-dir>/candidate.json
```

`--base-ref` defaults to `origin/main` for every repository. When targets differ,
add an override such as `--repo-base web=origin/master` to both commands.

Use that generated array for both candidate fields below only after the
corresponding review/validation actually occurred. Each artifact is a nonempty
file, addressed relative to the record, with its actual SHA-256. Record real
agent/reviewer identities; never invent an independent reviewer or its verdict.

```json
{
  "schema_version": 1,
  "implementer_id": "actual-implementer-id",
  "reviewer_id": "actual-independent-reviewer-id",
  "reviewed_candidate": [],
  "review_verdict": "APPROVED",
  "review_report": {"path": "review.md", "sha256": "actual-sha256"},
  "contract_changed": false,
  "contract_origins": [],
  "findings": [],
  "reviewed_finding_ids": [],
  "validation": {
    "candidate": [],
    "status": "PASSED",
    "report": {"path": "validation.json", "sha256": "actual-sha256"}
  }
}
```

For a changed shared contract, set `contract_changed` to true and enumerate
`contract_origins`: each entry identifies `value`, `producer` and `meaning`
(units/currency/aggregation included), with `source` and `consumer` artifacts
using the same path/hash structure. Cite actual source transformations or
raw producer evidence; an implementer-normalized fixture alone is insufficient.
The reviewer checks coverage of all in-scope origins; the guard cannot infer
that an omitted producer exists.

For each earlier blocking finding retain `{id, blocking: true, status}`. FIXED
requires `before` with status FAIL, `after` with status PASS and `regression`
with status PASS, each containing artifact `path` and `sha256`. A justified
DISMISSED finding requires a `rationale` artifact. The final reviewer must
address every such ID in `reviewed_finding_ids`; never erase a finding to close
it. With no findings, retain the explicit empty lists.

```sh
python3 <review-skill-dir>/scripts/check_review_loop.py check \
  --repo api=<api-path> --repo web=<web-path> --record <evidence-dir>/review-loop.json
```

Require REVIEW_LOOP_ACCOUNTED and a passing current validation receipt before
publication or the terminal readiness claim. Keep their paths in the local
handoff, outside the MR body. The guard fingerprints tracked and non-ignored
untracked content plus target-base SHA in each repository. An ordinary commit
or staging operation with identical reviewed content, including renames and
deletions, does not require repeating the review; remote
publication must still read back the committed HEAD separately. Fetch target
refs before capture; the guard does not fetch or verify deployments. Recheck
ignored dependency/environment changes explicitly because they are outside the
fingerprint.

This mechanical check detects missing/stale evidence, self-review identities,
open findings and missing re-tests. It does not authenticate a reviewer, prove
that a cited artifact is true or guarantee that review discovers every bug.
Do not report structural success as semantic correctness or QA PASS.

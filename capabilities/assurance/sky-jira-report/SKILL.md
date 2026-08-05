---
name: sky-jira-report
description: 'Generate a current read-only Jira report for a sprint, workload, blockers, epic, or executive scope. Use when the user asks for Jira status reporting. Never edit issues, assign owners, transition status, add comments, create releases, publish externally, or infer unavailable dates or metrics.'
---

# Jira Report — Sky Project

## Available report types

- `sprint` *(default)*: status and story-point progress.
- `carga` / `workload`: active work grouped by assignee.
- `bloqueados` / `blockers`: explicit blockers, linked blockers, and stale movement.
- `epica VC-XXX` / `epic`: progress of one epic and its children.
- `ejecutivo` / `executive`: compact shareable sprint summary.

## Phase 1: Auto-detect context

1. Resolve Jira site/project, requested mode, sprint/epic, fields, and report timestamp through the
   Atlassian integration.
2. Default to the current open sprint and `sprint` mode only when the request does not name another
   scope.
3. For "my tickets" or personal workload, resolve the current Atlassian identity first. If the
   integration cannot provide it, ask the user once; never substitute a stored personal name.
4. Query all relevant issues with pagination. Preserve actual status labels and use Jira
   `statusCategory` only for done/open aggregation.

## Mode: `sprint` (default)

### Step 1 — Load all sprint tickets

Read every issue in the selected sprint with key, summary, type, status, assignee, story points,
priority, update time, resolution state, and blockers when available.

### Step 2 — Group by status

Keep Jira's returned status names. For each category with more than 20 issues, show the first 10
and append `[+N más]`; do not silently truncate.

### Step 3 — Calculate metrics

Calculate ticket and story-point totals/completed/pending only from returned fields. Report missing
story points separately; never coerce them to zero for progress claims.

### Output

Use the exact `sprint` mode in `references/jira-report-output-contract.md`.

## Mode: `carga`

### Step 1 — Load open sprint with assignees

Use unresolved/open issues in the selected sprint and retain unassigned work as its own group.

### Step 2 — Group by person

Calculate ticket count and available story points per assignee without comparing productivity.

### Output

Use the exact `workload` mode in the output contract.

## Mode: `bloqueados`

### Step 1 — Detect problematic tickets

Include three independently labeled sets:

- explicitly blocked tickets/status/flag;
- issues with an inbound/outbound Jira blocker link;
- in-progress issues with no update for more than three days, labeled as heuristic stale-work
  alerts rather than confirmed blockers.

### Output

Use the exact `blockers` mode in the output contract.

## Mode: `epica VC-XXX`

### Step 1 — Read the epic and its children

Resolve all child issue types and calculate progress from actual status category and available
story points. Do not substitute linked-but-unrelated work for epic children.

### Step 2 — Calculate progress

Show completed/total tickets and points, active work, blockers, and missing estimates.

### Output

Use the exact `epic` mode in the output contract.

## Mode: `ejecutivo`

### Step 1 — Load sprint

Require the real sprint end date for closing-risk calculation. If absent, report risk as
`UNAVAILABLE`; do not guess.

When the end date is available and closure is within three calendar days, calculate pending
percentage from supported sprint metrics:

- `Alto`: more than 40% pending;
- `Medio`: 20% through 40% pending;
- `Bajo`: less than 20% pending.

Outside the three-day closing window, state the remaining days and do not manufacture a closing
risk label from those thresholds.

### Output

Use the exact `executive` mode in the output contract.

## Rules

- Read `references/jira-report-output-contract.md` completely before rendering; select exactly one
  mode and preserve its labels, order, limits, and empty-state wording.
- Separate confirmed blockers from heuristic alerts and confirmed metrics from unavailable fields.
- Return the report in chat unless the user explicitly requests a local artifact.
- Never write, transition, assign, comment, create releases, or publish the report.

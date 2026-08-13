---
name: sky-mutation-test
description: "Use when measuring the real quality of a Sky microservice tests by applying mutation testing with StrykerJS. Supports three modes: --ticket (analyzes only the files changed on the current branch, default when invoked by an external QA agent that already knows the ticket — e.g. sky-qa, a workspace-specific agent outside QDD-Sky's own package library), --spec <path> (analyzes one specific spec named by the dev), and --full (full MS analysis with incremental baseline). Installs and uninstalls Stryker ephemerally without leaving a git trace, showing the install commands so the dev can run them manually. Supports --prune to clean the Stryker packages from node_modules after restoration. Also use it when the dev says 'mutation testing', 'mutantes sobrevividos', 'mutation score', 'stryker', or 'calidad de tests'."
allowed-tools: Read, Write, Bash
---

# sky-mutation-test

Measures a Sky microservice's test quality by running StrykerJS mutation
testing ephemerally: installs, runs, reports, and restores the repo to
exactly its previous state.

## Invocation

- Argument hint: `--ticket <TICKET> | --spec <path> | --full [--prune]`

```
sky-mutation-test --ticket <TICKET> [--prune]        # agent mode: current branch's specs
sky-mutation-test --spec <path-to-spec> [--prune]    # dev mode: one specific spec
sky-mutation-test --full [--prune]                   # full mode with incremental baseline
```

```bash
sky-mutation-test --ticket VC-1234
sky-mutation-test --spec src/microservice/application-core/booking/interactors/create-booking.interactor.spec.ts
sky-mutation-test --full --prune
```

> **`--prune`:** adds `npm prune` after restoration to remove the Stryker
> packages from `node_modules`. Does not require registry access. Use it if
> the dev wants a clean disk.

## Reference Loading

Read `templates/mutation-report.md` completely before generating the final
report. Its heading order, stats table, and conditional sections are an
exact output contract — do not maintain a second inline template.

Use the bundled scripts under `scripts/` for every deterministic operation
(context validation, suite gate, SUT resolution, config generation, the
install/run/restore cycle, and report stats). Do not reimplement their logic
inline — read a script before running it if its behavior is unclear.

---

## Ephemeral mode — temporary state and future approval

**⚠️ This behavior is temporary.** Sky has not yet approved Stryker as a
project dependency; the install is ephemeral and leaves no git trace.

**The day Sky approves Stryker**, migrate to a persistent install: add
`@stryker-mutator/core`, `@stryker-mutator/jest-runner`, and
`@stryker-mutator/typescript-checker` to devDependencies; commit
`stryker.config.json`; add to `package.json`:

```json
{
  "scripts": {
    "test:mutation": "stryker run --incremental",
    "test:mutation:scoped": "stryker run --mutate"
  }
}
```

And remove this skill's backup/restore/cleanup logic. Until then, **follow
the ephemeral flow**.

---

## Step 1 — Detect repo and validate context

```bash
scripts/detect-context.sh
```

Run from the MS root. It exits non-zero and prints the exact reason on
stderr if: the repo is a microfrontend (`"vue"`/`"single-spa"` in
`package.json`), there are no specs under `src/`, `package.json` is missing,
or `node_modules` is not gitignored. On `CONTEXT_OK`, continue.

**Ticket for output paths:** always ask the dev:
> "¿Dónde querés guardar los reportes? Ingresá el ticket (ej: VC-1234) o escribí `none` para usar la fecha de hoy."
- With a ticket → `.sky-qa/<TICKET>/`
- With `none` → `.sky-qa/mutation-testing-{YYYY-MM-DD}/`

If the dev already passed `--ticket <TICKET>` as an argument, use it
directly without asking. The same applies when this skill is invoked by
an agent outside QDD-Sky's own package library that already resolved the
ticket (e.g. `sky-qa`, a workspace-specific agent — not a QDD-Sky
package, referenced here only because it's the typical caller in
`--ticket` mode).

---

## Step 2 — Verify a green suite (gate before installing)

Stryker runs a full test pass before mutating; failing tests → it aborts
with a cryptic error.

```bash
scripts/verify-suite.sh [--jest-config <path>] [--spec <path-to-spec>]
```

When `--jest-config` is omitted, it auto-detects a config by checking, in
order, `jest.config.ts`, `jest.config.js`, `jest.config.cjs`,
`jest.config.mjs`, `jest.config.json`, and `src/test/jest.config.ts`. If
none exist and `package.json` declares a `test` script, the full-suite run
uses `npm test` instead of a bare `npx jest` — the project's own script
already encodes whatever config/flags it needs, instead of this script
guessing. A bare `npx jest` (no `--config`, no `npm test`) is only the
last resort. It runs the scoped `--spec` or the full suite, and falls back
to a full-suite run if the scoped run fails on `globalSetup` rather than
on the spec itself.

| Signal | Action |
|---|---|
| `SUITE_GREEN` (exit 0) | Continue to Step 3 |
| Non-zero exit | Abort: "Suite roja — corregir antes de correr mutation testing." |

---

## Step 3 — Resolve specs and SUTs

*Applies only to `--ticket` and `--spec` modes. In `--full`, skip to Step 4.*

**`--ticket` mode — get the list of changed specs:**

```bash
BASE=$(git merge-base HEAD $(git remote show origin 2>/dev/null | grep "HEAD branch" | awk '{print $NF}') 2>/dev/null || echo "HEAD~1")
git diff --name-only "$BASE"...HEAD -- "*.spec.ts"
```

If it returns nothing: `git diff --name-only HEAD~1 -- "*.spec.ts"`. If
still nothing, report it and offer to switch to `--full`.

**`--spec` mode:** the list is the path passed as the argument.

```bash
scripts/resolve-specs.sh <spec-path> [<spec-path> ...]
```

Prints one tab-separated line per spec — `RESOLVED|UNRESOLVED`, spec path,
SUT path (or `-`), fallback used — walking sibling → `__tests__/` → import
parsing → unresolved. `UNRESOLVED` does not abort the run; record it in the
report's `UNRESOLVED` section and continue with the remaining specs.

> **Key resolver property:** Stryker mutates at source-file (SUT) granularity.
> Mutating a changed spec's SUT makes Stryker run ALL of that spec's tests
> automatically, including pre-existing and new ones. This audits the whole
> suite's quality against that SUT with no extra step.

**Final list:** deduplicate if multiple specs resolve to the same SUT.

---

## Step 4 — Generate `stryker.config.json`

```bash
node scripts/generate-stryker-config.js --ticket <TICKET> \
  --mutate <SUT_1> --mutate <SUT_2> \
  [--jest-config src/test/jest.config.ts]
# --full mode:
node scripts/generate-stryker-config.js --ticket <TICKET> --full [--incremental [--force]]
```

Writes `stryker.config.json` at the **MS root** (not `/tmp/`) — Stryker
resolves `mutate`, `jest.config`, and `reporters` paths relative to the
config's directory, so an external config with repo-relative paths would
fail resolution. The file lives in the repo only during execution; Step 5
always removes it.

It reads `rootDir`/`testRegex`/`testEnvironment`/`moduleNameMapper` from
`package.json`'s `jest` block, then merges in the given `--jest-config` file's
exported config on top (falling back to the `package.json` subset alone if
that file can't be `require`d) — the merged object is the **only** thing
written to `jest.config`; `configFile` is never also set, because Stryker's
jest-runner replaces file-based config entirely once `config` is present,
which would silently drop the merge. It always sets
`checkers: ["typescript"]` (filters mutants that don't compile, avoiding
false "survived" results from type errors), and never sets
`thresholds.break` — we always want to see the full results, never cut the
run short for a low score. `--full` omits `mutate` (Stryker mutates
everything with coverage); `moduleNameMapper`/`rootDir` are omitted when
`package.json` doesn't declare them (PayPlus/Layout B repos).

---

## Step 5 — Install, run, and restore

**Verify Jest compatibility** against the version the script prints before
confirming:

| Jest version | Compatibility |
|---|---|
| `^29.x` | ✅ Compatible |
| `^28.x` | ✅ Compatible |
| `^27.x` | ⚠️ Verify `@stryker-mutator/jest-runner` ≥ 7.x |
| `^26.x` or lower | ⚠️ May require an older runner version. Proceed with caution. |

This is a **Jest**-vs-**Stryker-runner** check; the script separately
validates **Node**-vs-**Stryker-core**, since Stryker's Node requirement
moves with its major version (Stryker 9.x needs Node ≥22, and several Sky
MSs still run Node 18) — installing `latest` blind would pull an
incompatible version. It compares `.nvmrc` (declared) against `node -v`
(effective, the one that actually runs `npm install`) and picks a pinned
version range for the effective major; an unmapped Node major aborts
instead of guessing.

Present the command, wait for confirmation ("listo", "sí", "ejecutar"), then
run it:

```bash
scripts/run-mutation-test.sh --ticket <TICKET> [--incremental] [--prune]
```

This single script owns the whole risky window as one atomic operation —
`node_modules/` is gitignored, so the agent runs it directly:

0. **Checks availability first.** If `@stryker-mutator/core` already
   resolves (Sky approved it as a persistent devDependency — see the
   "Ephemeral mode" section above), it skips everything below: no version
   validation, no backup, no install, no restore. It just runs `npx
   stryker run` and prints `STRYKER_PERSISTENT`. Otherwise it prints that
   Stryker isn't installed and continues with the ephemeral flow — this is
   the "propose to install" signal; the confirmation gate above is what
   actually authorizes it.
1. Resolves a Stryker version range for the effective Node major (aborts on
   an unmapped major) and backs up `package.json`/`package-lock.json`
   **textually** (never `git checkout`, which would destroy dependencies the
   dev added as uncommitted ticket work) — tracking whether a lockfile
   existed originally, so restore can delete one npm creates rather than
   leave it behind. Snapshots `git status --porcelain`.
2. Registers an exit trap that restores the backup on Ctrl-C or a crash —
   registered **before** `npm install`, so a failed or interrupted install
   (401/403, network) is rolled back too, not just a failed Stryker run.
3. Installs the three `@stryker-mutator/*` packages pinned to the resolved
   range.
4. Runs `npx stryker run` (`--incremental` for `--full` mode), streaming to
   `.sky-qa/<TICKET>/stryker-stdout.log`. Do not interrupt it — on large
   repos it can take >10 minutes. `set -euo pipefail` ensures a failing
   `stryker run` still fails the script even though its output is piped
   through `tee`.
5. Restores the backup, removes `stryker.config.json` and `.stryker-tmp/`,
   then disarms the trap.
6. Diffs `git status --porcelain` before/after, **excluding
   `.sky-qa/<TICKET>/`** (this run's own report artifacts — expected new
   files that Step 6 needs, not pollution), and prints `RESTORE_CLEAN` or
   the exact diff of anything else that changed.

If `npm install` fails with 401/403: invoke `sky-check-npm-registry-auth` to
renew the registry token and rerun this script.

| `run-mutation-test.sh` output | Action |
|---|---|
| `STRYKER_PERSISTENT` | ✅ Stryker was already installed persistently — nothing to restore. Continue to Step 6. |
| `RESTORE_CLEAN` | ✅ Perfect restoration. Continue to Step 6. |
| `RESTORE_DIFF:` + extra files (outside `.sky-qa/<TICKET>/`) | ❌ List them for the dev and ask them to remove them manually before committing. |
| `RESTORE_DIFF:` + missing files | ⚠️ Incomplete backup. Verify with the dev. |

If `--prune` was passed, the script prints `PRUNE_PENDING` — show `npm
prune` to the dev for manual execution (removes devDependencies not
declared in the now-restored `package.json`; no network access needed).

---

## Step 6 — Generate `mutation-report.md` (at `.sky-qa/<TICKET>/mutation-report.md`)

```bash
node scripts/compute-report-stats.js .sky-qa/<TICKET>/mutation-report.json
```

Prints `score`, `killed`, `survived`, `noCoverage`, `timeout`, `total`, and
the full `survivedList`/`noCoverageList` mutant objects (file, line,
mutator, replacement). Fill in `templates/mutation-report.md` with these
stats and write it to `.sky-qa/<TICKET>/mutation-report.md`. Do not maintain
a second inline copy of the report structure.

---

## Notes

**Target architecture:** `src/microservice/application-core/{domain}/interactors/`.
Do not include in `mutate` the paths excluded from `collectCoverageFrom`
(`.dto.ts`, `.module.ts`, `.configuration.ts`, `index.ts`, `main.ts`).

**Two spec layouts:**
- **Layout A** (NestJS): sibling spec —
  `interactors/create-booking.interactor.spec.ts` next to the `.ts`.
- **Layout B** (PayPlus, Express): spec under `__tests__/` one level up. The
  resolver covers both with Fallbacks 1 and 2. For Layout B, omit
  `moduleNameMapper` and `rootDir` if they are not present in
  `package.json`.

**Why a textual backup instead of `git checkout`:** if the dev added a
dependency as part of their ticket, that dependency lives in `package.json`
as an uncommitted change. `git checkout -- package.json` would restore to
the last commit, destroying that dependency. The backup copies the current
content, installs Stryker on top, and restores the copy — preserving the
dev's changes.

**Stryker packages in `node_modules`:** `node_modules/` is gitignored
(verified in Step 1); git never sees them. They stay on disk until
`npm prune` (`--prune`) or `rm -rf node_modules/`. They do not appear in the
diff.

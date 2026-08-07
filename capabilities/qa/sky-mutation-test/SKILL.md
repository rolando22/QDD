---
name: sky-mutation-test
description: "Use when measuring the real quality of a Sky microservice tests by applying mutation testing with StrykerJS. Supports three modes: --ticket (analyzes only the files changed on the current branch, default when invoked by the sky-qa agent), --spec <path> (analyzes one specific spec named by the dev), and --full (full MS analysis with incremental baseline). Installs and uninstalls Stryker ephemerally without leaving a git trace, showing the install commands so the dev can run them manually. Supports --prune to clean the Stryker packages from node_modules after restoration. Also use it when the dev says 'mutation testing', 'mutantes sobrevividos', 'mutation score', 'stryker', or 'calidad de tests'."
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

Run from the MS root: `ls package.json src/ 2>/dev/null`

**Abort signals:**

| Signal | Action |
|---|---|
| `package.json` contains `"vue"` or `"single-spa"` | Abort: "Este es un microfrontend. sky-mutation-test aplica solo a microservicios backend con specs Jest." |
| No specs under `src/` | Abort: "No se encontraron specs en src/." |
| No `package.json` in cwd | Abort: "Ejecutar desde la raíz del microservicio." |

**Ticket for output paths:** always ask the dev:
> "¿Dónde querés guardar los reportes? Ingresá el ticket (ej: VC-1234) o escribí `none` para usar la fecha de hoy."
- With a ticket → `.sky-qa/<TICKET>/`
- With `none` → `.sky-qa/mutation-testing-{YYYY-MM-DD}/`

If the dev already passed `--ticket <TICKET>` as an argument, use it
directly without asking.

**Verify `node_modules` is gitignored** (if not, warn and stop):
`git check-ignore -q node_modules && echo "OK" || echo "ADVERTENCIA: node_modules NO está en .gitignore"`

---

## Step 2 — Verify a green suite (gate before installing)

Stryker runs a full test pass before mutating; failing tests → it aborts
with a cryptic error. Detect the config: `ls src/test/jest.config.ts 2>/dev/null && echo "CONFIG_FILE" || echo "INLINE"`

```bash
# Separate config:
npx jest --config=./src/test/jest.config.ts --runInBand --silent --passWithNoTests 2>&1 | tail -5
# Inline config:
npx jest --runInBand --silent --passWithNoTests 2>&1 | tail -5
# --spec mode (scoped to the spec):
npx jest <path-to-spec> --runInBand --silent 2>&1 | tail -5
```

If the scoped run fails on `globalSetup` (not the spec itself), warn and run
the full suite as a fallback.

| Signal | Action |
|---|---|
| Tests pass (exit 0) | Continue to Step 3 |
| Tests fail | Abort: "Suite roja — N tests fallando. Corregir antes de correr mutation testing." |
| No tests found | Abort: "No se encontraron specs." |

---

## Step 3 — Back up `package.json` and `package-lock.json`

**The repo is dirty when this runs** — the dev has uncommitted work. This is
the reason for the textual backup strategy: `git checkout` on `package.json`
or `package-lock.json` would destroy dependencies the dev may have added as
part of their ticket.

**Never use `git checkout -- package.json` or `git checkout -- package-lock.json` to restore. Always restore from the textual backup.**

```bash
STRYKER_BACKUP_DIR="/tmp/sky-stryker-backup-$$"
mkdir -p "$STRYKER_BACKUP_DIR"
cp package.json "$STRYKER_BACKUP_DIR/package.json.bak"
cp package-lock.json "$STRYKER_BACKUP_DIR/package-lock.json.bak" 2>/dev/null || true
git status --porcelain > "$STRYKER_BACKUP_DIR/git-status-before.txt"
echo "Backup guardado en: $STRYKER_BACKUP_DIR"
cat "$STRYKER_BACKUP_DIR/git-status-before.txt"
```

Note `$STRYKER_BACKUP_DIR` — it is reused in Steps 8 and 9.

---

## Step 4 — Install Stryker

**Verify Jest compatibility before installing:**

```bash
node -e "const p = require('./package.json'); const v = p.devDependencies?.jest || p.dependencies?.jest; console.log('jest:', v)"
```

| Jest version | Compatibility |
|---|---|
| `^29.x` | ✅ Compatible |
| `^28.x` | ✅ Compatible |
| `^27.x` | ⚠️ Verify `@stryker-mutator/jest-runner` ≥ 7.x |
| `^26.x` or lower | ⚠️ May require an older runner version. Proceed with caution. |

**Install Stryker** (the agent runs this directly — `node_modules/` is
gitignored and the install is reverted in Step 8):

```bash
npm install --save-dev \
  @stryker-mutator/core \
  @stryker-mutator/jest-runner \
  @stryker-mutator/typescript-checker
```

If the install fails with 401/403: invoke `sky-check-npm-registry-auth` to
renew the registry token and retry.

**Register an exit trap** to guarantee restoration on Ctrl-C or crash:

```bash
trap 'echo "Restaurando backup..."; \
  cp "$STRYKER_BACKUP_DIR/package.json.bak" package.json; \
  cp "$STRYKER_BACKUP_DIR/package-lock.json.bak" package-lock.json 2>/dev/null || true; \
  rm -f stryker.config.json; \
  echo "Restauración completada."' EXIT
```

---

## Step 5 — Resolve specs and SUTs

*Applies only to `--ticket` and `--spec` modes. In `--full`, skip to Step 6.*

**`--ticket` mode — get the list of changed specs:**

```bash
BASE=$(git merge-base HEAD $(git remote show origin 2>/dev/null | grep "HEAD branch" | awk '{print $NF}') 2>/dev/null || echo "HEAD~1")
git diff --name-only "$BASE"...HEAD -- "*.spec.ts"
```

If it returns nothing: `git diff --name-only HEAD~1 -- "*.spec.ts"`. If
still nothing, report it and offer to switch to `--full`.

**`--spec` mode:** the list is the path passed as the argument.

### SUT resolution fallback chain for each spec

**Fallback 1 — Sibling:** `SUT=$(echo "$spec_path" | sed 's/\.spec\.ts$/.ts/') && [ -f "$SUT" ] && echo "RESOLVED: $SUT" || echo "FALLBACK_1_MISS"`

**Fallback 2 — Spec under `__tests__/`:**

```bash
SUT="$(dirname "$spec_path")/../$(basename "$spec_path" .spec.ts).ts"
[ -f "$SUT" ] && echo "RESOLVED: $SUT" || echo "FALLBACK_2_MISS"
```

**Fallback 3 — Parse the spec's imports** (resolve the relative path; if it
points to `index.ts`, find the real symbol):

```bash
grep -E "^import .+ from ['\"](\./|\.\./)(?!.*mock|.*helper|.*fixture)" "$spec_path" | head -3
grep -r "export" "$(dirname "$spec_path")/../index.ts" 2>/dev/null | head -5
```

**Fallback 4 — UNRESOLVED:** record it in the report's `UNRESOLVED` section.
Do not abort — continue with the remaining specs.

> **Key resolver property:** Stryker mutates at source-file (SUT) granularity.
> Mutating a changed spec's SUT makes Stryker run ALL of that spec's tests
> automatically, including pre-existing and new ones. This audits the whole
> suite's quality against that SUT with no extra step.

**Final list:** deduplicate if multiple specs resolve to the same SUT.

---

## Step 6 — Generate `stryker.config.json`

Read the jest config (if the repo uses `src/test/jest.config.ts`, use that
file; otherwise read the `jest` block from `package.json`):

```bash
node -e "
const p = require('./package.json');
const j = p.jest || {};
console.log(JSON.stringify({
  rootDir: j.rootDir, testRegex: j.testRegex, transform: j.transform,
  moduleNameMapper: j.moduleNameMapper, testEnvironment: j.testEnvironment
}, null, 2));
"
# If it uses jest.config.ts:
node -e "
try {
  const config = require('./src/test/jest.config.ts');
  console.log(JSON.stringify(config.default || config, null, 2));
} catch(e) { console.error('Fallback a package.json:', e.message); }
"
```

`stryker.config.json` is written at the **MS root** (not `/tmp/`): Stryker
resolves the `mutate`, `jest.config`, and `reporters` paths relative to the
config's directory — an external config with paths relative to the repo
produces resolution errors. **The file lives temporarily in the repo during
execution and is always removed in Step 8.**

**Template — fill in with the values read from `package.json`:**

```json
{
  "testRunner": "jest",
  "checkers": ["typescript"],
  "cleanTempDir": "always",
  "reporters": ["html", "json", "clear-text", "progress"],
  "jest": {
    "configFile": "<JEST_CONFIG_PATH_IF_EXISTS_OR_OMIT>",
    "projectType": "custom",
    "config": {
      "rootDir": "<rootDir_from_package_json>",
      "testRegex": "<testRegex_from_package_json>",
      "testEnvironment": "<testEnvironment_from_package_json>",
      "transform": { "^.+\\.(t|j)s$": "ts-jest" },
      "moduleNameMapper": { "<key>": "<value>", "...": "..." }
    }
  },
  "tsconfigFile": "tsconfig.json",
  "mutate": ["<SUT_1>", "<SUT_2>"],
  "htmlReporter": { "fileName": ".sky-qa/<TICKET>/mutation-report.html" },
  "jsonReporter": { "fileName": ".sky-qa/<TICKET>/mutation-report.json" },
  "incrementalFile": ".sky-qa/<TICKET>/stryker-incremental.json"
}
```

**Construction rules:**
- `mutate`: `--ticket`/`--spec` → SUTs from Step 5. `--full` → omit (Stryker
  mutates everything with coverage).
- `moduleNameMapper`: copy from `package.json`; if absent (PayPlus/Layout B
  repos), omit.
- `rootDir`: from `package.json`; if not present, omit.
- `configFile` under `jest`: include if the repo uses
  `src/test/jest.config.ts`; omit for inline config.
- `checkers: ["typescript"]`: always include — filters mutants that don't
  compile, avoiding false "survived" results from type errors.
- **Do not include `thresholds.break`**: we always want to see the results,
  never cut the run short for a low score.
- `--full` with `--incremental`: add `"incremental": true`. To rebuild the
  baseline from scratch, tell the dev to delete the `incrementalFile` or add
  `"force": true`.

---

## Step 7 — Run Stryker

Present the command, wait for confirmation ("listo", "sí", "ejecutar"), then
run it:

```bash
mkdir -p ".sky-qa/${TICKET}"
# --ticket / --spec mode:
npx stryker run 2>&1 | tee ".sky-qa/${TICKET}/stryker-stdout.log"
# --full mode:
npx stryker run --incremental 2>&1 | tee ".sky-qa/${TICKET}/stryker-stdout.log"
```

Stryker shows a progress bar. Do not interrupt it. On large repos it can
take >10 minutes.

---

## Step 8 — Restore the repo's state

**Always run this, regardless of whether Stryker succeeded or errored.**

```bash
# NEVER git checkout — it would destroy the dev's ticket dependencies
cp "$STRYKER_BACKUP_DIR/package.json.bak" package.json
cp "$STRYKER_BACKUP_DIR/package-lock.json.bak" package-lock.json 2>/dev/null || true
rm -f stryker.config.json   # config generated by this skill
rm -rf .stryker-tmp/        # cleanTempDir:"always" removes it; clean up in case of interruption
echo "node_modules/ conserva @stryker-mutator/* (gitignoreado — git no lo ve)."
```

If `--prune` was passed, show `npm prune` to the dev for manual execution
(removes devDependencies not declared in the now-restored `package.json`; no
network access needed).

---

## Step 9 — Verify the repo ended up clean

```bash
git status --porcelain > "$STRYKER_BACKUP_DIR/git-status-after.txt"
diff "$STRYKER_BACKUP_DIR/git-status-before.txt" "$STRYKER_BACKUP_DIR/git-status-after.txt"
```

| Result | Action |
|---|---|
| No differences | ✅ Perfect restoration. Continue to Step 10. |
| Extra files in "after" | ❌ List them for the dev and ask them to remove them manually before committing. |
| Missing files in "after" | ⚠️ Incomplete backup. Verify with the dev. |

> The check compares against the initial git snapshot, not against a
> "clean repo". The dev's uncommitted changes must still be present — it
> only fails if files that were NOT there before appear.

---

## Step 10 — Generate `mutation-report.md` (at `.sky-qa/<TICKET>/mutation-report.md`)

```bash
node -e "
const r = require('./.sky-qa/${TICKET}/mutation-report.json');
const files = r.files || {};
const mutants = Object.entries(files).flatMap(([file, data]) =>
  (data.mutants || []).map(m => ({ ...m, file }))
);
const killed     = mutants.filter(m => m.status === 'Killed').length;
const survived   = mutants.filter(m => m.status === 'Survived').length;
const noCoverage = mutants.filter(m => m.status === 'NoCoverage').length;
const timeout    = mutants.filter(m => m.status === 'Timeout').length;
const total2     = mutants.length;
const score      = total2 > 0 ? ((killed + timeout) / total2 * 100).toFixed(1) : 'N/A';
console.log(JSON.stringify({ score, killed, survived, noCoverage, timeout, total: total2, survivedList: mutants.filter(m => m.status === 'Survived') }, null, 2));
"
```

Fill in `templates/mutation-report.md` with the collected stats and write it
to `.sky-qa/<TICKET>/mutation-report.md`. Do not maintain a second inline
copy of the report structure.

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

# Ticket Diff Extraction Contract

## Required inputs

Resolve and report before editing:

- repository and current worktree state;
- ticket and intended behavior;
- explicit clean base ref and its SHA;
- destination branch;
- candidate commits in chronological order, including author and subject;
- declared paths or behavior to include and exclude.

The base is a material decision. If several base tags/refs are plausible and
produce different ticket deltas, stop and ask before branch creation.

## Candidate inspection

Inspect all candidates before applying any diff:

```bash
git log --format='%h %an %s' --no-merges <base>..<source-tip>
git show --stat --oneline <candidate>
git show <candidate>
git diff --name-status <base>..<source-tip>
```

Classify every changed path:

| Class | Include |
| --- | --- |
| Application source owned by the ticket | Yes |
| Focused tests and ticket fixtures | Yes |
| Feature-specific schema/config required by the behavior | Yes, after consumer/config proof |
| `CHANGELOG.md`, `changelog.md`, version fields, release notes | No; release metadata owner |
| Lockfile | No, unless the declared functional change itself changes a dependency and the parent workflow assigns it here |
| `.env*`, credentials, tokens, dumps, logs, generated noise | No by default; include only an exact item explicitly requested by the user after one warning |
| `README.md`, `AGENTS.md`, general docs | Only when explicitly part of the ticket |
| Unrelated author/ticket paths | Never |

Commit subject, Jira key, and author are discovery evidence, not ownership
proof. When a commit contains both ticket and unrelated paths, extract only the
ticket paths.

An explicit sensitive-item inclusion remains local reconstruction authority; it
does not authorize push or publication.

## Net-effect rule

Do not replay mixed history with `git cherry-pick`. For overlapping commits,
calculate the accumulated final effect from the clean base to the selected
source tip and apply it once. Intermediate duplicate or reverted states must
not survive in the reconstructed branch.

For a small or ambiguous diff, read the base file and each chronological diff,
then edit the final intended state with `apply_patch`. For a large mechanical
diff, use a package-owned extraction helper only when it previews exact paths,
supports explicit exclusions, and applies from the confirmed base. No helper is
currently implied by this contract.

## Ambiguity gate

When candidates include other tickets, authors, or unexplained paths, present:

```markdown
Commits candidatos desde `<base>`:

✅ INCLUIR
- `<sha>` — <subject> — <author> — <ticket evidence>

⚠️ REVISAR / EXCLUIR
- `<sha>` — <subject> — <author> — <why ownership is unproven>

¿Confirmás que sólo se reconstruye el alcance marcado como ✅ INCLUIR?
```

Do not pause when path ownership and the net effect are already proven by the
ticket, current source, and consumer evidence.

## Verification

After applying the diff, prove both positive inclusion and negative exclusion:

```bash
git status --short
git diff --stat <base>...HEAD
git diff --name-status <base>...HEAD
git diff <base>...HEAD -- <included-paths>
git diff <base>...HEAD -- <excluded-paths>
```

The result remains local and uncommitted. Report:

```markdown
Reconstrucción:
- repositorio: <repo>
- base: <ref> (<sha>)
- rama: <branch>
- source tip: <ref/sha>

Incluido:
- `<path>` — <evidence>

Excluido:
- `<path>` — <reason>

Verificación:
- inclusión positiva: OK | BLOCKED
- exclusión negativa: OK | BLOCKED
- contrato inmediato: COMPATIBLE | INCOMPATIBLE | UNVERIFIED

Pendiente:
- <runtime check or `Ninguno dentro de esta capacidad`>
```

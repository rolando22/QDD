# Rebase ritual

Rebase one implemented ticket branch onto the freshly updated default branch,
per repository. Resolve every value from current repository evidence; never
substitute a memorized branch name, base, or remote.

## Required values

| Placeholder | Resolve from |
| --- | --- |
| `<DEFAULT_BRANCH>` | `git symbolic-ref refs/remotes/origin/HEAD` or repository configuration |
| `<TICKET_BRANCH>` | explicit argument or current checkout |
| `<SIGNATURE>` | a string or hunk unique to the ticket's change, taken from the branch diff |

## Procedure (repeat per repository sharing the branch)

1. Fetch the remote base — never rebase onto a stale base, and never move the
   local base branch to do it:

   ```bash
   git fetch origin <DEFAULT_BRANCH>
   ```

   Rebase onto `origin/<DEFAULT_BRANCH>` directly. Do not run
   `git branch -f <DEFAULT_BRANCH> ...`, `git reset` on the base, or any other
   command that forces the local `<DEFAULT_BRANCH>` pointer: the local base may
   hold the developer's unpublished commits, and this flow must preserve them.
   Check `git rev-list --left-right --count origin/<DEFAULT_BRANCH>...<DEFAULT_BRANCH>`
   and, when the local base is ahead, report it — do not "fix" it.
2. Predict conflicts before rebasing by comparing changed-file sets against
   the fetched remote base:

   ```bash
   git log --oneline <TICKET_BRANCH>..origin/<DEFAULT_BRANCH>
   git diff --name-only $(git merge-base <TICKET_BRANCH> origin/<DEFAULT_BRANCH>)..<TICKET_BRANCH>
   git diff --name-only $(git merge-base <TICKET_BRANCH> origin/<DEFAULT_BRANCH>)..origin/<DEFAULT_BRANCH>
   ```

   Files in both lists are the expected conflict set. Announce it before
   rebasing.
3. Rebase `<TICKET_BRANCH>` onto `origin/<DEFAULT_BRANCH>`.
4. Resolve changelog conflicts as the normal case, not an anomaly:
   - keep the incoming released entries from `origin/<DEFAULT_BRANCH>` AND the
     ticket's own entry, placed under the correct section of the unreleased
     block;
   - preserve the file's exact existing syntax (unreleased heading, release
     headings, type markers);
   - never resurrect an entry that `origin/<DEFAULT_BRANCH>` already moved into a
     released section;
   - never drop another ticket's line.
5. Verify the change survived the rebase by its signature:

   ```bash
   git grep -n "<SIGNATURE>" -- <changed-paths>
   git status --porcelain   # must be empty
   ```

6. Report, without pushing:

   ```bash
   git rev-list --left-right --count origin/<TICKET_BRANCH>...<TICKET_BRANCH>
   ```

   State ahead/behind versus the remote branch and whether a
   `git push --force-with-lease` would be needed (diverged SHAs after a
   rebase). Do not perform the push; the developer owns it.
7. A repository whose branch is already based on the fetched
   `origin/<DEFAULT_BRANCH>` is a valid no-op — say so explicitly instead of
   rebasing anyway.

## Stop conditions

- A conflict outside the predicted set or outside the changelog pattern that
  cannot be resolved from branch evidence: stop, show both sides, and ask.
- The signature is absent after the rebase: abort the claim of success and
  investigate before reporting.

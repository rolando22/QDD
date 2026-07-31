---
name: sky-find-gitlab-repo
description: 'Find Sky GitLab repositories and local checkouts by name, topic, URL, or code identifier. Use for repository discovery and, only when explicitly requested, open one confirmed repository in the browser. Do not clone, modify remotes, or treat a fuzzy match as confirmed ownership.'
disable-model-invocation: false
allowed-tools: Bash(glab *), Bash(jq *), Bash(xdg-open *), Bash(open *)
---

# Find GitLab Repo

## Operating Contract

Search for Sky repositories by name, namespace, URL, topic, or code identifier.
Return exact project identities and requested URL forms without cloning or
mutating local/remote state. Opening a confirmed GitLab web URL is allowed only
when the user explicitly requests browser opening.

## Invocation Metadata

- Argument hint: `<search-term> [list|table|web|clone] [limit]`
- Search term: required.
- Human modes: `list`, `table`, `web`, `clone`, or `open`.
- Explicit browser mode: `<search-term> open [limit]`.
- Deterministic helper formats: `path`, `name`, `ssh`, `web`, or `json`.

## Workflow Summary

1. Search local workspace names and remotes first.
2. Discover and use a GitLab MCP for remote search. When it lacks group-wide
   project search, record `MCP status: INSUFFICIENT` and use the configured
   `glab`/API route.
3. Rank exact project path, exact remote, name, description, and code evidence.
4. Return confirmed matches separately from candidates.

Load `SKY_GITLAB_BASE_URL`, `SKY_GITLAB_HOST`, and
`SKY_GITLAB_GROUP_PATH` from runtime configuration or
`<workspace>/.sky-ai/qdd.env`. The fallback uses
`scripts/find-repos.sh <term> <path|name|ssh|web|json|open> [limit]` for
deterministic group-wide search and requires `glab` plus `jq`. The limit must
be a positive integer and defaults to 50.

Stop after repository paths, URLs, local checkout state, and missing access. In
`open` mode, open only the exact confirmed web URL. If several matches remain,
require an explicit selection instead of opening a fuzzy candidate. Do not
clone or mutate repository state.

## Reference Loading

Read
[references/repository-search-output-contract.md](references/repository-search-output-contract.md)
before returning results. Preserve the requested human mode (`list`, `table`,
`web`, `clone`, or `open`) and always separate confirmed matches from candidates.
Never substitute a local path, numeric project id, or inferred owner for a
requested web or clone URL.

## Requirements and Search Rules

- Remote group search includes subgroups and paginates results.
- Use a configured GitLab MCP first; deterministic fallback requires `glab`
  and `jq` authenticated for the configured group.
- Search exact namespace/path and configured remotes before fuzzy name or
  description matches.
- If several candidates remain, return all relevant candidates with the missing
  discriminator. Do not select one silently or pass a fuzzy URL to the clone
  capability.

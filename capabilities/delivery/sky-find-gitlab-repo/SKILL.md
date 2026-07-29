---
name: sky-find-gitlab-repo
description: 'Find Sky GitLab repositories and local checkouts by name, topic, URL, or code identifier. Use for repository discovery; do not clone, open a browser, modify remotes, or treat a fuzzy match as confirmed ownership.'
---

# Find GitLab Repo

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Search local workspace names and remotes first.
2. Discover and use a GitLab MCP for remote search. When it lacks group-wide
   project search, record `MCP status: INSUFFICIENT` and use the configured
   `glab`/API route.
3. Rank exact project path, exact remote, name, description, and code evidence.
4. Return confirmed matches separately from candidates.

Load `SKY_GITLAB_BASE_URL`, `SKY_GITLAB_HOST`, and
`SKY_GITLAB_GROUP_PATH` from runtime configuration or
`<workspace>/.sky-ai/qdd.env`. The fallback uses
`scripts/find-repos.sh <term> <path|name|ssh|web|json>` for deterministic
group-wide search and requires `glab` plus `jq`.

Stop after repository paths, URLs, local checkout state, and missing access. Do not
clone or mutate anything.

# Confluence publication contract

## Exact preview

Before a write that was not already authorized with exact content and
destination, return:

```text
Confluence publication preview:
- Source: <local relative path>
- Title: <page title>
- Site: <site>
- Space: <space name> (<space key>, <space id>)
- Parent: <page title> (<page id>)
- Intent: create | update
- Current page: <url | not found>
- Content: <short material summary>

Proceed with this exact Confluence mutation?
```

Do not include raw credentials, private memory, local absolute user paths, or
the full document when the user already reviewed it. The source path may be
workspace-relative.

## Exact result

After mutation and read-back, return:

```text
Confluence publication:
- Title: <page title>
- URL: <page url | unavailable>
- Space: <space name> (<space key>, <space id>)
- Parent: <page title> (<page id>)
- Intent: create | update
- Version: <read-back version | unavailable>
- Content read-back: OK | unavailable
- State: DONE | PENDING_APPROVAL | BLOCKED_CONFIG | BLOCKED_STANDARD_DRIFT | FAILED
```

`DONE` requires title, destination, version, URL, and body availability from a
fresh Confluence read. A successful create/update response without read-back is
`FAILED` or a precisely reported tool/read blocker, never confirmed
publication.

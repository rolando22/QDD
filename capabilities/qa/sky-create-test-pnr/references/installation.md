# PNR capability installation

For `sky-create-test-pnr`, report this package-specific preflight during installation:

| Requirement | Classification | Ready when |
| --- | --- | --- |
| Python 3 | required | `python3` is available |
| PNR configuration | required | a populated `<workspace>/.sky-ai/qdd.env` exists, or authenticated `glab` can read the declared GitLab projects |
| Direct registry v2 | required baseline | the packaged non-Prod direct URL and exact host allowlist are present; this enables automatic passenger update without user input |
| GitLab MCP/connector | optional | available for the AI to inspect current source/configuration contracts |
| `glab` | conditional | required only for automatic in-process subscription resolution when the transferable file is incomplete |
| Browser/Agent Browser/Playwright | optional fallback | suggested for automatic acquisition only if the direct v2 route is proven unavailable and v1 Turnstile fallback is selected |

If QDD's host exposes a GitLab plugin or connector, suggest connecting it for source-contract
discovery. Do not install it automatically. If no plugin is available, offer authenticated `glab`.
If the user supplies a complete `qdd.env`, GitLab tooling is optional at execution time. These are
known working options, not an allowlist: report any other available authorized secret/configuration
provider and let the AI select it after validating the current contract.

Do not block installation or the first PNR attempt on browser tooling. During installation, detect
and suggest an available controllable browser capability such as
Agent Browser, Playwright, or the host's native browser tool. Do not install it automatically. If
none is available and direct v2 is unavailable, explain the manual fallback: the user obtains a fresh token through the real
non-Prod passenger flow, writes it to a local owner-only file, and supplies that file path to
`--turnstile-token-file`. Runtime/temporary use remains the default, but an explicit request may
persist the exact QA/Stage token in `qdd.env` or another exact local target after one warning.

Do not request or copy a plaintext secret unnecessarily during installation. When the user
explicitly chooses an exact local value and target, honor that scoped persistence without inferring
permission to copy it into other QDD source, generated plugin contents, commits, or output.

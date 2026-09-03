# PNR capability installation

For `sky-create-test-pnr`, report this package-specific preflight during installation:

| Requirement | Classification | Ready when |
| --- | --- | --- |
| Python 3 | required | `python3` is available |
| PNR configuration | required | a populated `<workspace>/.sky-ai/qdd.env` exists, or authenticated `glab` can read the declared GitLab projects |
| GitLab MCP/connector | optional | available for the AI to inspect current source/configuration contracts |
| `glab` | conditional | required only for automatic in-process subscription resolution when the transferable file is incomplete |
| Browser/Agent Browser | not required | the v2 passenger endpoint removes the Turnstile dependency |

If QDD's host exposes a GitLab plugin or connector, suggest connecting it for source-contract
discovery. Do not install it automatically. If no plugin is available, offer authenticated `glab`.
If the user supplies a complete `qdd.env`, GitLab tooling is optional at execution time. These are
known working options, not an allowlist: report any other available authorized secret/configuration
provider and let the AI select it after validating the current contract.

Never request a plaintext secret in the installer. Never copy a credential into QDD source,
generated plugin contents, a tracked file, or installation output.

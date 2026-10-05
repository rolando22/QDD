---
name: sky-run-local-microfrontend
description: 'Run a Sky root-config and one or more single-spa microfrontends locally, prove the served SystemJS bundle, and hand off the exact current import-map override. Use for local MFE setup, browser loading failures, or a developer-ready local test loop; do not implement product changes, rebase, commit, or publish.'
---

# Sky Run Local Microfrontend

## Owner

Own the local runtime handoff for a Sky root-config plus route MFE, parcel, or
shared-library bridge. Resolve and start the repository-native processes,
prove that the browser can load the intended local artifact, and keep the
developer supplied with the exact override that is current after every rebuild.

`sky-microfrontends` owns the architecture/contract diagnosis;
`sky-iterate-local-findings` owns rebase and interactive fixes;
`sky-run-local-validation` owns final code validation. This capability neither
edits product code nor commits, pushes, deploys, publishes, or modifies a
remote import map.

## Invocation

- Argument hint: `<root-config> <mfe-or-import-map-key> [--shell-url <url>]`

Use it when the developer needs a root-config and MFE running locally, a
verified import-map override, or diagnosis of a local SystemJS loading failure.
It is not the right entrypoint for a request that is only to inspect MFE
architecture or to fix product code.

## Required reading

Read [references/local-runtime-handoff.md](references/local-runtime-handoff.md)
before starting a server or handing off an override. It contains the required
runtime proof and the exact end-of-message override contract.

Also use `sky-microfrontends` and read its
`references/local-override-recipes.md` and
`references/microfrontend-knowledge.md` before resolving the runtime chain.
Those references remain the source of truth for root-config, single-spa,
SystemJS, CORS, and import-map behavior.

## Procedure

1. Inspect the root-config and target repository configuration to resolve the
   application identity, start commands, local origins, public path, override
   mechanism/key, and actual emitted bundle. Do not infer any of them from a
   familiar project or an older terminal session.
2. Start only the required local processes using repository-native commands.
   Keep their logs and process identity available for the current session.
3. Directly request the candidate bundle URL. Require success, a JavaScript
   response, and module content compatible with the repository's SystemJS
   contract; an HTML dev-server fallback is a failure, not a valid bundle.
4. Apply only the exact application override through the root-config's proven
   mechanism. Verify browser network evidence that the requested bundle is the
   local URL and that the selected route reaches `MOUNTED`/renders.
5. After any rebuild, resolve the emitted URL again. If a content-hashed name
   changed, update the override command before the next handoff; never give a
   stale URL merely because its process still answers.
6. End every response while a local MFE is active with the contract in the
   required reference. If a valid current override cannot be proven, say so
   instead of emitting a guessed command.

## Boundaries

- Preserve unrelated overrides and browser storage. Change or remove only the
  resolved key in scope.
- Do not treat a successful compiler message, a dev-server home page, or an
  HTTP 200 HTML fallback as proof that the MFE can load.
- Do not recommend backend CORS changes until browser evidence distinguishes
  the shell document origin, local bundle origin, and API request origin.
- A local bundle is `RUNTIME_EVIDENCE`; it does not prove QA, deployment, or
  production behavior.

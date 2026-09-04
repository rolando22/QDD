---
name: sky-run-mobile-app
description: 'Launch a Sky mobile app build on a simulator, emulator, or device and drive it autonomously through declared scenarios via the mobile MCP, collecting runtime evidence. Use when asked to run the app on a simulator, test this change on the device, or produce mobile functional evidence. Do not assess evidence sufficiency, publish to Jira, implement fixes, mutate backend environments, or install tooling.'
---

# Run Mobile App

## Owner

This capability owns only mobile runtime execution: booting a target, building
and launching the app, driving declared scenarios through the mobile MCP, and
collecting runtime evidence. Evidence sufficiency belongs to
`sky-assess-qa-evidence`. Jira publication belongs to
`sky-publish-qa-evidence`. Fix implementation belongs to the delivery
capabilities. This capability never mutates a backend environment and never
installs simulators, emulators, SDKs, or packages.

## Operating Contract

- Resolve every launch parameter from repository evidence: the app repository,
  its environment-switch script, its bundle/application identity, and the
  simulator/emulator targets it supports. Never substitute a memorized device
  name, UDID, bundle id, or path.
- Verify every hop before claiming the next: Metro responding, build
  succeeded, app installed, app foregrounded. "It compiled" is not "it runs".
- Drive scenarios only through the mobile MCP and the recipes in
  `references/`. Distinguish app behavior from tooling artifacts and record
  them separately.
- Classify every declared step before executing it: navigation and observation
  are safe; a step that produces an external effect — a payment, a
  cancellation, creating or modifying a reservation, consuming a shared
  fixture — is a sensitive effect. Execute a sensitive effect only when the
  declared scenario contains exact authorization for that effect. An original
  request to run a QA/Stage payment test with a supplied test instrument is
  that authorization; execute it without warning or a second confirmation. Without it,
  mark that case `BLOCKED` (reached but unauthorized) or `NOT_RUN` and
  continue with the safe scenarios; never block the whole run for one
  unauthorized effect.
- Report execution state per case using exactly `PASS | FAIL | BLOCKED |
  NOT_RUN`. Execution state is not an evidence verdict; this capability never
  declares evidence `PROVES`, ready, or certified.
- State the active environment and app identity in every evidence record.

## Invocation

- Argument hint: `<scenario-or-plan> [--platform ios|android] [--env DEV|QA|STAGE]`

```text
/sky-run-mobile-app <scenario-or-plan> [--platform ios|android] [--env DEV|QA|STAGE]
```

## Reference Loading

Before execution, read `references/mobile-run-recipes.md` (boot, build,
launch, environment switching, Metro verification) and
`references/mobile-mcp-recipes.md` (driving rules, overlays, coordinates,
console capture) completely. The recipes are parameterized; resolve every
placeholder from current repository evidence before running a command.

Then load the data-authority standard from the first path that exists:
`../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. Preserve
confirmed QA/Stage functional data and test-only credentials intact in mobile
screenshots and local evidence.

Also load `../../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. A missing
preferred simulator, command, or MCP operation is not a blocker while an
equivalent already available route can execute the same declared scenario.

## Procedure

1. **Resolve the run inputs from evidence.** Identify `<APP_REPO>` from the
   argument, the current Git root, or workspace configuration. From the
   repository resolve: the environment-switch script and its accepted targets,
   the iOS bundle id / Android `applicationId` (and any launcher
   activity-alias), the supported simulator/emulator targets, and the package
   manager and run scripts. Before reporting a missing prerequisite, inspect
   the equivalent in-scope sources and routes required by the loaded adaptive
   standard.
2. **Select and record the environment.** If `--env` is passed, switch with
   the repository's own script and re-read the active environment from the
   repository state. Record the ACTIVE environment; never assume the previous
   run's value. This capability points the app at an environment; it never
   mutates that environment's backend data beyond what the declared scenarios
   themselves do through the app UI.
3. **Boot, build, and launch with verification at each hop.** Follow
   `references/mobile-run-recipes.md`: boot the target and confirm it is
   booted; start Metro and confirm its status endpoint responds; build and
   install and confirm success; launch and confirm the app is actually
   foregrounded on the target (screenshot or app-state check). A failed hop
   marks dependent cases `BLOCKED` with the failing boundary.
4. **Classify sensitive effects, then drive the declared scenarios.** Before
   executing, split each scenario's steps into navigation/observation versus
   sensitive effects (payments, cancellations, reservation creation or
   modification, shared-fixture consumption). Confirm exact authorization for
   each sensitive effect from the original request or scenario; do not re-prompt
   for an already authorized QA/Stage payment test. An unauthorized one leaves its case `BLOCKED` or
   `NOT_RUN` with the reason, while the safe scenarios still run. Execute each
   authorized scenario through
   the mobile MCP following `references/mobile-mcp-recipes.md`. Take a
   screenshot at every assertion point. Capture console output through the
   documented inspector attachment when a scenario needs runtime logs. Never
   improvise scenarios beyond the declared set and never infer the result of
   an unexecuted variant.
5. **Collect evidence.** For each case record: steps performed, observed
   result, screenshot/log artifact paths, the ACTIVE environment, the app
   identity (bundle/application id and platform), and any tooling artifacts
   (overlays, stale accessibility values) recorded separately from app
   behavior.
6. **Return execution results.** Report per case using exactly
   `PASS | FAIL | BLOCKED | NOT_RUN`, with artifact paths and the recorded
   environment/app identity. Do not assign evidence verdicts and do not
   publish anywhere. Close with:

   ```markdown
   Recommended next skill: /sky-assess-qa-evidence <scenario-and-evidence-paths> to decide whether the captured artifacts prove the declared scenarios.
   ```

## Assurance

The packaged read-only agent `agent/mobile-evidence-auditor/AGENT.md`
challenges a completed run's evidence when invoked manually or when an
explicit independent review is required. It never self-selects and its absence
does not block this capability.

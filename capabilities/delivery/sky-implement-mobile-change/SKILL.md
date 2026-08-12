---
name: sky-implement-mobile-change
description: 'Implement a defined change in a Sky React Native mobile repository following its Clean Architecture and repository conventions. Use when the mobile scope is already defined by a ticket, plan, or confirmed bug fix. Do not create branches, commit, run device or simulator QA, write standalone test suites, or decide product scope.'
---

# Implement Mobile Change

## Owner

This capability owns only the local production edit of a confirmed change scope
inside a Sky React Native mobile repository (the passenger app and its mobile
design system). Branch creation, commit, publication, test-suite authoring
(`sky-write-code-tests`), the consolidated validation gate
(`sky-run-local-validation`), and on-device functional execution
(`sky-run-mobile-app`) are separate capabilities.

## Operating Contract

- Require a defined scope. If the requested change lacks a concrete expected
  behavior, affected flow, or acceptance intent, return `BLOCKED` with the
  missing decision instead of inventing product behavior.
- Resolve the target repository and its current conventions from repository
  evidence and the knowledge source (`sky-consult-knowledge-source`) — never
  from memorized structure, memorized package versions, or memorized flags.
- Preserve unrelated user work and every immediate consumer contract. Do not
  use stash, reset, or destructive checkout.
- Do not add hosts, API URLs, keys, or environment values in code when the
  repository's environment configuration owns them.
- Never use formatter/linter auto-fix, `--no-verify`, or a weakened type
  configuration as an implementation shortcut.
- A change that compiles is not a change that works on a device. State the
  on-device gap explicitly; never claim runtime behavior this capability did
  not observe.

## Reference Loading

Before editing, read `references/mobile-implementation-conventions.md`
completely. Every project-specific fact in it is a knowledge-snapshot claim
that must be re-verified against the current repository before it is relied on.

## Procedure

1. **Resolve the repository and conventions from evidence.** Identify the
   target mobile repository from the argument, the current Git root, or
   workspace configuration. Consult `sky-consult-knowledge-source` for its
   architecture document and read the repository's own instructions,
   `package.json` scripts, and the directories the change touches. Confirm the
   layer layout, state-management shape, navigation mechanism, and styling
   system as they exist now; treat the reference file only as a map of what to
   verify.
2. **Confirm the defined scope.** Restate the expected behavior, the affected
   screens/slices/services, and any feature-flag gating. If a material product
   decision is missing, stop with `BLOCKED`.
3. **Inspect the affected flow before editing.** Read the current screen,
   hook, slice, service, and navigation entries involved, plus their immediate
   consumers, so the diff is the smallest coherent change.
4. **Implement respecting layer boundaries and patterns.** Keep domain,
   infrastructure, and presentation responsibilities where the repository
   places them. Follow the conventions in the reference file after verifying
   them: environment values from the constants layer, feature flags through the
   repository's flag mechanism, state through its typed store patterns
   (including persistence migrations when a persisted shape changes), styling
   through the design-system primitives and theme tokens.
5. **Run only the repository's own fast gates while developing.** Use the
   typecheck, lint, and unit-test commands declared by the repository's
   `package.json` for the touched area. Do not install tooling. Leave the
   consolidated final gate to `sky-run-local-validation`.
6. **Report.** Return the exact production diff, the decisions taken, the
   validation already executed, and — explicitly — what remains unverified
   on-device. Route runtime verification to `sky-run-mobile-app`; this
   capability never runs the app on a simulator, emulator, or device.

If a downstream consumer (another screen, slice consumer, persisted state
reader, or native layer) rejects the new contract, return `BLOCKED` with the
exact boundary instead of forcing the change through.

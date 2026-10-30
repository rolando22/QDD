# Contributing

QDD Sky contains runtime packages that are ready to share.

## Promotion criteria

- The intent has one clear owner.
- The change improves an existing workflow or capability before adding a new layer.
- `SKILL.md` states the final behavior directly.
- Required references and tools are packaged with their owner.
- Paths, hosts, and shared configuration resolve through `.env.defaults` or the runtime.
- Capabilities never expand into workflows.
- Advanced operations and non-core artifacts stay under `optional/` and require explicit selection.
- Agents provide an independent second review. Executable operations remain capabilities, and each `AGENT.md` stays inside its owner package.
- Runtime instructions remain in English. User-facing output contracts and generated artifact templates remain in neutral Spanish.

## Reviewing QDD pull requests

Review PRs to this repository as changes to an agent harness: skills, workflows,
agents, tools, packaging, and their runtime contracts.

- Trace findings through the composed workflow and its existing owner checks before declaring a blocker.
- Prefer deterministic scripts for mechanical checks that prevent retries or repeated model work;
  account for their setup and runtime cost.
- Require additional model review passes, evidence requests, or blocking gates only when justified by
  a concrete failure path in a supported workflow. A script-level counterexample that skips an existing
  owner check does not by itself establish a missing workflow control.
- Prioritize frequent runtime context and token use over occasional maintenance convenience while
  preserving required correctness, authority, and evidence gates.
- Preserve strict rules and all remotely visible output contracts verbatim, including
  required reminders in their owning skills. Do not remove them as duplicated prose
  or infer permission to relax them from a successful simulation. Simplify only
  internal development instructions whose omission has supporting behavioral evidence.

## Validation

Run only the tests or dry runs for the affected package. Also review its parent
workflow when authority, handoffs, cross-repository contracts, or terminal
states change.

Test executable behavior, package resources/dependencies, and public output
contracts. Keep exact golden assertions for contracted templates and states;
avoid freezing incidental instruction wording or repeating the same prose
assertion in every caller. Evaluate instruction-only behavioral changes with
focused positive/negative scenarios rather than treating string presence as
proof of model behavior.

For runtime evaluations, use isolated snapshots of real representative code.
Prefer the complete tracked Git snapshot over hand-picked file extensions so
tool configuration travels with its source. Run a baseline before injecting
faults, record declared runtimes and expected-value derivations, and classify
fixture/setup errors separately from harness defects. Inspect actual outputs
and retain failed attempts; evaluator self-grades alone are insufficient.

Before completing a repository-wide format-contract change, run:

```bash
python3 scripts/run_tests.py
```

Memory adapter validation procedures, captured evidence, and comparison drafts
are [maintainer documentation](docs/maintenance/memory/README.md). They are not
part of the plugin or installation payload. Keep `docs/memory/` limited to the
active seed pair; the build copies those two files explicitly.

## Release increments

Every pull request receives `release:minor` by default. Select one of these
labels before merging to control the next version published to `release-beta`:

- `release:major`
- `release:minor`
- `release:patch`

The workflow calculates the next version from the highest version already
published to `release-beta` or as a `vX.Y.Z` tag. Existing prerelease tags are
also considered, so no version file needs to be maintained by contributors.

Update `README.md` and `docs/CATALOG.md` for every public name, trigger,
responsibility, or package change. Update requirements, architecture, use cases,
and handoffs when installation, authority, or composition changes.

An explicitly declared output format is public behavior. Update its owning
reference/template, `contracts/format-contracts.json`, consumers, golden
assertions, and documentation in the same change. Do not replace a template
with a prose field list.

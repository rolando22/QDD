# Local microfrontend override recipes

These recipes are concrete but parameterized. Resolve every value from current
repository evidence; never substitute a memorized port, hostname, storage key,
bundle name, or application identity.

## Required values

| Placeholder | Resolve from |
| --- | --- |
| `<APP_NAME>` | single-spa registration and import-map key |
| `<DEV_COMMAND>` | target MFE `package.json` scripts |
| `<DEV_ORIGIN>` | dev-server configuration or command output |
| `<BUNDLE_PATH>` | bundler output/public path and network evidence |
| `<OVERRIDE_MECHANISM>` | root-config source or documented UI/plugin |
| `<OVERRIDE_KEY>` | exact root-config override contract |
| `<SHELL_ORIGIN>` | browser address-bar/document origin after loading the root-config |
| `<API_ORIGIN>` | backend URL used by the mounted MFE |

Stop when any value required for the requested operation remains unresolved.

## Recipe A — start and prove the local bundle

1. Run `<DEV_COMMAND>` from the target MFE repository.
2. Request `<DEV_ORIGIN><BUNDLE_PATH>` directly.
3. Require an HTTP success, JavaScript content type when configured, and the
   expected emitted filename. A dev-server landing page is not bundle proof.
4. Inspect the browser response headers. The root-config origin must be allowed
   by `Access-Control-Allow-Origin`, or the repository must intentionally allow
   the exact development origins it documents.

For a repository-owned dev-server change, configure CORS in that dev server,
not in application runtime code. Prefer its existing configuration shape. Do
not use wildcard origins when credentials are involved. Verify with an OPTIONS
or bundle request from the actual root-config origin.

### QA shell with a localhost bundle

Loading an MFE bundle from `http://localhost:<port>` through an override in a
remote QA root-config does not make the browser page origin `localhost`. The
document remains on `<SHELL_ORIGIN>` (the QA shell), so API requests normally
send that QA shell value in the HTTP `Origin` header. The bundle URL and the
request origin are separate facts.

Before changing backend CORS:

1. record the address-bar/document origin and the local bundle URL separately;
2. inspect the failing browser request's actual `Origin` header;
3. compare it with the backend's current allowlist and credential policy;
4. change only the owner that is actually rejecting the request.

Do not add `localhost` to backend CORS merely because JavaScript was downloaded
from localhost. Add a local origin only when the application itself is opened
as a local document/root-config and network evidence shows that exact origin.

## Recipe B — choose HMR or deterministic watch/reload

1. Inspect whether the bundler and single-spa adapter support HMR for the
   lifecycle entrypoint.
2. If the repository already wires HMR, keep that path and prove that one
   source edit updates the mounted application without duplicate lifecycle or
   shared-runtime errors.
3. Otherwise use the repository's watch/build command, wait for the emitted
   bundle to change, then reload the browser. State this as watch + reload, not
   HMR.
4. When the bundle changes but the browser remains stale, inspect cache headers,
   service workers, and the exact override before changing application code.

## Recipe C — apply and remove the import-map override

1. Record the current resolved URL for `<APP_NAME>`.
2. Through `<OVERRIDE_MECHANISM>`, set only `<OVERRIDE_KEY>` to
   `<DEV_ORIGIN><BUNDLE_PATH>`.
3. Reload using the mechanism required by that root-config.
4. Prove in browser network evidence that `<APP_NAME>` resolves to the local
   URL and reaches `MOUNTED`; also verify the intended route renders.
   Confirm separately that the package name, layout `<application name>`,
   single-spa registration, and import-map key remain identical.
5. At the end, remove only `<OVERRIDE_KEY>`, reload, and prove resolution has
   returned to the recorded environment URL.

Do not edit a deployed import map to create a local override. Do not clear all
browser storage or all overrides when one exact entry can be removed.

## Recipe D — test a shared-library change end to end (design system)

A shared library resolved through the import map (for example the design
system) is not a registered application: it has no lifecycle, and a component
workshop such as Storybook validates props in isolation but cannot exercise
instance detection, import-map resolution, or integration with the consuming
microfrontends. End-to-end validation therefore goes through the same override
mechanism, usually via a bridge package that bundles the library for the
module loader.

Additional required values, resolved from current repository evidence:

| Placeholder | Resolve from |
| --- | --- |
| `<LIBRARY_PACKAGE>` | the library's `package.json` name and the import-map key |
| `<LIBRARY_REGISTRY>` | the library repository's `.npmrc` scope/registry mapping |
| `<BRIDGE_REPO>` | the repository that bundles the library for the module loader; confirm its exact name from the import map — historical names may contain typos that must be preserved |
| `<BRIDGE_BUNDLE_URL>` | the bridge dev-server origin plus its emitted bundle path |
| `<TESTING_VERSION>` | the library's current version plus a throwaway pre-release suffix |

### Publication rule for this recipe (explicit exception)

The general rule of this capability — never publish without explicit scope and
authority — has one declared exception here: when the user requests end-to-end
validation of a shared-library change, that request authorizes publishing the
throwaway `<TESTING_VERSION>` pre-release, because the bridge consumes the
library from `<LIBRARY_REGISTRY>` and a purely local substitution would not
prove registry consumption. Do not remove or "optimize away" this publication:
it is a necessary part of the validation, not an accident of the flow.

The exception is bounded:

- **What it authorizes**: exactly one pre-release publication of
  `<LIBRARY_PACKAGE>` at `<TESTING_VERSION>`, using the library repository's
  own publish script against `<LIBRARY_REGISTRY>` — script, registry, version,
  and dist-tag all resolved from the current repository, never memorized.
- **Read-back confirmation**: after publishing, list the package's versions on
  `<LIBRARY_REGISTRY>` and confirm `<TESTING_VERSION>` is present before
  claiming the publish succeeded.
- **Restoration**: at the end, revert the library's testing version bump and
  the bridge's dependency/lockfile changes that pointed at
  `<TESTING_VERSION>`, unless the real release version is being prepared.
- **Still out of scope**: a stable/clean-semver release, moving the `latest`
  dist-tag, publishing any other package, or any publication beyond the one
  pre-release this validation requires.

1. In the library repository, set `<TESTING_VERSION>` as a pre-release tag
   (for example `X.Y.Z-<context>-v1`). Never publish a clean semver for a
   test: it occupies the real version on the registry.
2. Publish with the repository's own publish script against
   `<LIBRARY_REGISTRY>`. A registry that does not implement `npm whoami`
   (for example a GitLab package registry) still accepts the publish when the
   `.npmrc` token mapping is valid — verify auth readiness with
   `sky-check-npm-registry-auth`, not with `whoami`. Confirm the tag landed by
   listing the package's versions.
3. In `<BRIDGE_REPO>`, point the dependency at `<TESTING_VERSION>`, remove the
   library's stale entry from the lockfile so the install cannot keep the
   previous version, install, and start the bridge dev server with the Node
   version that actually compiles it cleanly — prove it with a direct request
   to `<BRIDGE_BUNDLE_URL>` returning HTTP success and a permissive
   `Access-Control-Allow-Origin`. A dev server can serve a stale bundle while
   reporting a compile error only as a page overlay; the direct request plus
   the compile output are the evidence, not the landing page.
4. Apply Recipe C with `<OVERRIDE_KEY>` = the library's import-map key and the
   local URL = `<BRIDGE_BUNDLE_URL>`. Prove in network evidence that the
   library resolves locally, then exercise the consuming flows the change
   affects — including every runtime identity the library detects (for
   example Retail, corporate, and public-market shells) when instance
   detection is part of the change.
5. For further edits, rebuild the library and let the bridge's watch pick it
   up; re-publish only when another repository must consume the version from
   the registry.
6. At the end, remove the override (Recipe C step 5) and revert the library's
   testing version bump unless the real release version is being prepared.

## Failure interpretation

| Observation | Next boundary to verify |
| --- | --- |
| Direct bundle request fails | dev command, origin, output filename |
| Browser blocks bundle | CORS and protocol/mixed-content policy |
| Local URL is not requested | override key/mechanism and cache |
| Bundle loads, status not mounted | lifecycle exports and runtime error |
| Changes require reload | verify whether watch + reload is the actual contract |
| Duplicate framework/runtime | externals and shared dependency source |

# Sky microfrontend knowledge reference

Use this reference to inspect the actual implementation rather than memorizing
an environment-specific inventory.

## Runtime chain

```text
browser route
→ root-config layout or registration
→ single-spa application name
→ SystemJS/import-map key
→ environment or local-override bundle URL
→ exported bootstrap/mount/unmount lifecycles
→ shared runtime dependencies and observable UI
```

Every hop must use the same application identity. A mismatch in route,
registration name, import-map key, bundle name, or public path is a load blocker.

For Sky route MFEs, enforce this identity chain from current source:

```text
package.json name
= <application name="..."> in web-apps-layout.html
= single-spa registration name
= SystemJS import-map key
```

Do not normalize or silently translate `@skyairline/<name>` into
`@sky/<name>`; both forms exist and the exact current value is contractual.

## Project types

- **Root config**: owns layout/routing, application registration, import-map
  composition, global error handling, and shared runtime bootstrap.
- **Route MFE**: owns one bounded UI surface and exports the single-spa
  lifecycle contract.
- **Parcel**: mounted by another application and does not own a top-level route.
- **Shared library**: exposes versioned code; it is not a single-spa application.

## Inspection checklist

1. `package.json`: Vue/single-spa/bundler versions and repository-native scripts.
2. Root-config entrypoint: registered applications and custom props.
3. Layout/routes: path, nesting, default/error routes, and exact application name.
4. Import maps: key, bundle URL source, environment overlays, and override support.
5. MFE entrypoint: `bootstrap`, `mount`, `unmount`, router base, and public path.
6. Bundler: library target, output filename, externals, CORS headers, source maps.
7. Shared dependencies: source, compatible range, singleton behavior, and failure mode.
8. Browser evidence: bundle request, console error, lifecycle state, rendered route.

## SystemJS build and externals contract

- A Sky Vue MFE loaded through SystemJS must emit SystemJS-compatible output.
  In Vue CLI/Webpack repositories this is normally
  `configureWebpack.output.libraryTarget: "system"`; treat a different or
  missing target as a load blocker unless the repository proves an equivalent
  bundler contract.
- Everything listed in `externals` is omitted from the MFE bundle and must be
  resolved at runtime by the effective import map. For every external, prove
  the exact import-map key and provider URL/source used by the target shell.
- A module-resolution failure can mean either a missing import-map provider or
  a dependency that should have been bundled. Do not add/remove an external
  until that ownership decision is evidenced.
- `vue` and `single-spa` are shared runtime dependencies in the established Sky
  layout. Verify their configured external/import-map relationship and
  compatible versions from the active root-config and MFE; do not copy a
  memorized version.

## Environment and import-map contract

The established Sky environment identifiers and conventional build entrypoints
are:

| Environment | `SKY_APP_ENVIRONMENT` | Conventional build script |
| --- | --- | --- |
| Local | `LOCAL` | `npm run start` |
| QA | `QA` | `npm run build-qa` |
| TSTS | `TSTS` | `npm run build-tsts` |
| Stage | `STAGE` | `npm run build-stage` |
| Production | `PROD` | `npm run build-production` |

Verify the actual `.env*` and `package.json` before execution; a repository may
expose only a subset or use a repository-declared wrapper. Do not silently map
one environment to another.

In remote root-configs, `APP_IMPORT_BUCKET` identifies the environment import
map source, commonly through:

```html
<script type="systemjs-importmap" src="<%= process.env.APP_IMPORT_BUCKET %>"></script>
```

Trace `APP_IMPORT_BUCKET` from the selected environment file/build input to the
effective network response. Never replace the remote map or infer its value
from an older environment. `SKY_APP_ENVIRONMENT` is the runtime environment
identity, not the import-map URL; validate both independently.

Use the repository `.nvmrc` through `nvm use` when present. Discover Node and
shared-library versions from current source rather than carrying a global
version inventory.

## Local development

- Prefer the project's documented start/build/watch command.
- Read the root-config's actual local override mechanism; do not invent a port
  or storage key.
- Local development may use an inline SystemJS import map or
  `import-map-overrides`; use the mechanism already supported by the active
  root-config and change only the selected application key.
- Verify the emitted filename before setting an override.
- If hot reload is unavailable, describe the repository's real rebuild/reload
  loop.
- Clear or update only the exact override/cache entry in scope.

## Common failure classes

| Symptom | Evidence to inspect | Typical boundary |
| --- | --- | --- |
| Module cannot be resolved | import-map key and network request | registration → import map |
| Bundle loads but app does not mount | lifecycle exports and single-spa status | bundle → lifecycle |
| Route never activates | layout path and activeWhen/router base | route → registration |
| Duplicate Vue/runtime errors | externals and shared version source | MFE → shared dependency |
| Local bundle blocked | CORS/public path/output filename | browser → local dev server |
| Stale behavior after deploy | import-map revision and cache headers | environment map → bundle |

Return confirmed evidence, inference, and missing verification separately.

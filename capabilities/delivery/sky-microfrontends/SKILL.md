---
name: sky-microfrontends
description: 'Explain, design, configure, or troubleshoot Sky microfrontends built with single-spa, Vue, SystemJS, root-config layouts, and import maps. Use for MFE registration, local loading, routing, shared dependencies, or root-config integration. Do not assume ports, CDN URLs, package versions, or environment mappings without current repository evidence.'
---

# Sky Microfrontends

## Operating Contract

Explain, design, configure, or troubleshoot the current Sky microfrontend
runtime from repository evidence. Trace route, registration, import map, bundle,
lifecycle, and shared dependency identity before proposing a fix.

## Reference Loading

Read `references/microfrontend-knowledge.md` and
`references/local-override-recipes.md` before answering or changing an
MFE/root-config integration. Use them as discovery and execution checklists;
current repository code and configuration remain authoritative.

## Workflow Summary

1. Resolve the target repository and consult `sky-consult-knowledge-source`
   before broad navigation. Reuse only covered, sufficiently current context;
   verify the runtime chain and changed contracts in current code.
2. Classify the target as root-config, route MFE, parcel, or shared library.
3. Inspect current `package.json`, single-spa registration, layout definition,
   import maps, `SKY_APP_ENVIRONMENT`/`APP_IMPORT_BUCKET`, bundler
   configuration, public path, and repository scripts.
4. Trace route → application name → import-map key → bundle URL → lifecycle
   export before proposing a fix.
5. For shared dependencies, prove compatible versions and the runtime source;
   do not infer singleton safety from package names alone. Preserve SystemJS
   output and prove every external has an import-map provider. To validate a
   shared-library change end to end (for example the design system), apply the
   shared-library recipe: an isolated component workshop does not prove
   instance detection or import-map resolution, and registry auth readiness is
   verified with `sky-check-npm-registry-auth`. That recipe carries an explicit
   publication exception: an end-to-end validation request authorizes
   publishing the library's throwaway pre-release version, because the bridge
   consumes the library from the registry and a local-only substitution would
   not prove registry consumption. Its script, registry, version, and tag are
   resolved from the current repository, the publish is confirmed by read-back,
   and the testing changes are reverted afterward.
6. For local development, use repository-native commands and its actual import-
   map override mechanism. Apply the parameterized CORS, HMR/watch, and import-
   map recipe only after resolving every placeholder from repository evidence.
   Report missing CORS, bundle naming, public-path, or cache evidence separately.
   When a local MFE is overridden inside a remote QA shell, distinguish the
   local bundle origin from the browser document/API request origin before
   proposing backend CORS changes.
7. For a code change, stop at the bounded requested operation. Use the normal
   delivery workflow only when the user explicitly asks for implementation.

## Boundaries

- Do not hardcode a personal workspace layout, port, tenant, CDN, environment,
  Node version, or MFE inventory.
- Do not treat a successful bundle build as proof that root-config routing and
  runtime loading work.
- Do not modify remote import maps, deploy, or publish without explicit scope
  and authority. The single declared exception is the shared-library recipe's
  throwaway pre-release publication, which an end-to-end validation request
  itself authorizes; anything beyond that one pre-release (a stable release,
  another package, a `latest` tag move) remains out of scope.

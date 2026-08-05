# QDD Sky knowledge source

`SkyDocs/` is the versioned, portable architecture knowledge source used by QDD
Sky. It contains one `ARCHITECTURE.md` per documented repository while
preserving the GitLab hierarchy that identifies that repository.

## Relative paths

- From a capability in this source distribution:
  `../../../docs/knowledge-source/SkyDocs`.
- From a capability installed in a flat runtime:
  `../_qdd-docs/knowledge-source/SkyDocs`.

`INSTALL.md` copies this directory without changing its internal hierarchy.
Skills must not replace it with an environment variable, absolute path,
personal checkout convention, workspace search, or repository-local document.

## Current baseline

- Architecture documents: 647.
- Canonical filename: `ARCHITECTURE.md`.
- Identity: full relative repository hierarchy first; document traceability is
  required before accepting a basename-only match.
- Duplicate logical paths are resolved to one document using the most recent
  available source version; repeated container segments are not part of the
  repository identity.

The documents are reusable context, not current release, deployment, or runtime
truth. Contract-critical and freshness-sensitive claims still require direct
verification.

# Local microfrontend runtime handoff

Resolve all values from the current root-config and MFE repositories. A local
URL, port, storage key, output name, and asset path are evidence, not defaults.

## Required runtime proof

Before saying that a local MFE is ready, record:

| Fact | Required evidence |
| --- | --- |
| Application identity | package name, layout/registration name, and exact import-map key agree. |
| Root shell | its local or selected shell URL responds and the intended route is available. |
| MFE artifact | direct request to the exact URL returns success and JavaScript, with the expected SystemJS/module content. |
| Override | the root-config's actual mechanism maps only the resolved key to that exact URL. |
| Browser runtime | Network shows the local artifact and the application renders or reaches the expected single-spa lifecycle state. |

Inspect the active emitted filename after every rebuild. When it is content
hashed, a previously valid URL can become stale even if the dev server remains
up. Do not substitute an endpoint that merely returns HTML: loading that as a
JavaScript module produces `Unexpected token '<'`.

If the direct request returns a dev-server fallback, 404, redirect to HTML, or
a non-JavaScript content type, stop before writing an override. Re-resolve the
bundler public path/output name and repeat the proof.

## End-of-message override contract

While one or more local MFEs are active, the final lines of **every response**
must contain the exact, current browser action needed to load each relevant
local MFE. This applies to the initial local handoff and to every later update
after HMR/watch recompiles.

For a root-config using `localStorage` import-map overrides, append a fenced
`js` block in this form, with values observed in the current session:

```js
localStorage.setItem(
  "<EXACT_OVERRIDE_KEY>",
  "<VERIFIED_LOCAL_BUNDLE_URL>"
);
location.reload();
```

If more than one application is overridden, include one `setItem` for each
verified key followed by one reload. Name a hard reload shortcut only as an
additional cache remedy; the code block must already contain the normal reload.

For a different proven override mechanism, append its exact current command or
click path plus a reload. Never present a placeholder, guessed port, obsolete
hash, root shell URL in place of a bundle, or a URL that was not directly
verified. When proof is incomplete, end with a concise statement that the
override is intentionally withheld and name the exact missing fact.

The only valid exception is after all local MFE processes and overrides in
scope have been removed; state that no local override remains active.

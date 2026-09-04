# Browser execution recipes

Use the browser integration exposed by the runtime or the repository's existing
Playwright runner. Do not install a browser package during test execution.

## Network capture

Register request/response observation before navigation or the triggering
action. In Playwright:

```javascript
const responsePromise = page.waitForResponse(
  response => response.url().includes('/<endpoint>')
    && response.request().method() === '<METHOD>',
);
await page.getByRole('<role>', { name: '<accessible-name>' }).click();
const response = await responsePromise;
```

Capture the fields required by the case. Preserve confirmed QA/Stage functional
test data intact, including synthetic identity/contact fields, business IDs,
amounts, documented test instruments, test-only credentials, and relevant
payload fields. Do not censor them because their shape resembles PII, payment,
cookie, or authorization data. If a Prod/real-customer contradiction appears,
preserve it in the local capture and report the environment failure. Omit
unrelated payload fields for clarity.

## Cookies

`document.cookie` cannot prove `HttpOnly`, `Secure`, or `SameSite`. Use the
browser context cookie store when the runtime exposes it; otherwise mark that
attribute check `PENDING MANUAL` rather than inventing a result.

## Screenshots and terminal state

Store evidence at
`results/screenshots/tcXX_<description>.<ext>`. Wait for the observable terminal
condition or the contracted async state; do not use a fixed sleep as proof.
Verify the file exists and shows the executed scenario/result before marking
visual evidence `PRESENTE`.

## HTTP result

Wait for the exact method and endpoint, then record observed status and the
minimum case-relevant response evidence with Local/QA/Stage data intact. A
successful unrelated request does not prove the case.

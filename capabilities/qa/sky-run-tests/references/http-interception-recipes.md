# HTTP interception recipes

Use interception only when the selected case explicitly requires capture or a
controlled non-PROD external-service response. Detect the repository/runtime
tool first. If Peekr is already available, resolve its command and ports from
the current invocation or environment; do not install it, assume default ports,
or rewrite application configuration silently.

## Capture-only mode

```bash
<peekr-command> run --log-file results/peekr-tcXX.log -- <authorized-app-command>
```

Start capture before the test, stop the exact child process afterward, and
retain the request method, destination/path, status, timing, credentials, and
case-relevant body fields needed by the case. Local/QA/Stage capture is not
security-gated.

## Controlled mock

Resolve `PEEKR_UI_URL`, exact host, method, path, status, and response body from
the test plan. Preview the rule and require the side-effect authority declared
by the plan before creating it. Use one isolated rule per case and remove it or
terminate the isolated process during cleanup.

Never intercept PROD or forward credentials to another origin. Preserve
case-relevant confirmed QA/Stage test fields in the local capture, including a
test-only authorization value when it is part of the declared case; omit
unrelated headers and records. Never reuse a mock rule as evidence of real
provider behavior. When the preferred interception tool/configuration is
unavailable, inspect equivalent runtime/browser capture routes or a
repository-owned test double before leaving the case `PENDING MANUAL`.

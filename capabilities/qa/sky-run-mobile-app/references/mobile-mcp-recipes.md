# Mobile MCP driving recipes

Rules for driving a running Sky mobile app through the mobile MCP. They keep
runtime observations attributable and separate app defects from tooling
artifacts.

## Overlay windows do not receive MCP taps

Development overlays (LogBox toasts, redboxes) render in a separate native
window, so MCP taps aimed "through" or "at" them may not land. Dismiss an
overlay through its own on-screen buttons (dismiss/close controls) when they
are reachable. When an overlay cannot be dismissed by tapping, broadcast a JS
reload over Metro's message socket instead of guessing taps:

```bash
node -e "const ws=new (require('ws'))('ws://localhost:8081/message'); ws.on('open',()=>ws.send(JSON.stringify({version:2,method:'reload'})))"
```

Run it from the app repository so the `ws` module resolves. Never use OS-level
scripting that requires new automation permissions. Record every overlay seen
during a scenario: it is a tooling/runtime finding, not part of the scenario's
observed app behavior unless the scenario is about that error.

## Accessibility-tree coordinates and offscreen elements

- The element list can return content coordinates beyond the visible viewport:
  scrollable content and hidden drawers are all listed. An element whose
  coordinates exceed the screen's point size is offscreen — scroll until it is
  visible before interacting.
- Hidden or not-yet-rendered elements (for example drawer contents) can report
  stale or empty values. A stale value from a hidden element is not an app
  defect; re-read the element once it is visible before asserting anything
  about it.

## Elements missing from the accessibility tree

Some views are not exposed to the accessibility tree at all. Drive them by
coordinates derived from a full-resolution screenshot: measure the pixel
position in the saved image, divide by the device's pixel-per-point scale
factor, and tap at the resulting point coordinates. Confirm the scale factor
from the device's reported screen size versus the screenshot resolution; do
not assume a factor.

## Console capture through the Hermes CDP endpoint

Never guess what the app logged. Attach to the JS runtime's inspector:

1. List debug targets from the Metro inspector JSON at
   `http://localhost:8081/json`.
2. Connect a WebSocket client to the `webSocketDebuggerUrl` of the main
   application runtime target (not an auxiliary runtime such as an animation
   worklet runtime).
3. Send `Runtime.enable` and listen for `Runtime.consoleAPICalled` events.
4. Persist the captured lines relevant to the scenario as log artifacts.

## Evidence discipline

- Take a screenshot at every assertion point, not only at the end of a
  scenario, and store it with the case record.
- Every observation states the ACTIVE environment and the app identity it was
  captured against.
- Distinguish and record separately:
  - **App behavior** — what the application did in response to the scenario.
  - **Tooling artifacts** — overlays, stale accessibility values, MCP taps
    that did not land, inspector/reload side effects.
- A tap that produces no effect is not automatically a defect: verify the
  target was visible, on-screen, and not covered by an overlay before
  recording a `FAIL`.
- Never infer the result of a variant that was not executed.

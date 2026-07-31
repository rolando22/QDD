# Illustrated explainer delivery contract

Return exactly:

```text
Illustrated HTML: <absolute local path or NOT_CREATED>
Assets: <absolute local asset paths or none>
Scenes: <count>
Certainty coverage: COMPLETE | PARTIAL | NOT_APPLICABLE
Image review: PASS | FAIL | NOT_RUN
Desktop layout: PASS | FAIL | NOT_RUN
Tablet layout: PASS | FAIL | NOT_RUN
Mobile layout: PASS | FAIL | NOT_RUN
Accessibility review: PASS | PENDING_MANUAL | FAIL | NOT_RUN
Publication: NOT_REQUESTED
Result: CREATED | REVIEWED | BLOCKED | FAILED
Pending/risk: <none or exact gap>
```

The handoff contains only verified local artifact locations.

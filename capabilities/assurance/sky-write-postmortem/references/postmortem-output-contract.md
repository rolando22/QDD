# Postmortem output contract

Use this exact section order:

```markdown
# Postmortem - [Incident Name] - [Date]

## Executive Summary
[2-3 sentences: what happened, duration, mitigation]

## Impact
- Duration: [XX min / XX hours]
- Affected services: [repos/services]
- Affected users/operations: [estimate]
- Severity: SEV[1/2/3]

## Timeline
| Time | Event |
| --- | --- |
| HH:MM | [event] |

## Root Cause
[2-4 paragraphs with the 5 Whys result]

## Contributing Factors
- [factor]
- [factor]

## What Worked Well
- [example]

## What Did Not Work Well
- [example]

## Action Items
| Action | Owner | Due date |
| --- | --- | --- |
| [add contract test] | [owner] | [date] |
| [add Dynatrace alert] | [owner] | [date] |
| [document runbook] | [owner] | [date] |

## Lessons Learned
[1-3 concrete, actionable lessons]
```

Keep the document blameless. Separate symptom, immediate cause, and systemic
root cause. Every action item needs an owner and due date; ask for missing
values instead of inserting a personal default.

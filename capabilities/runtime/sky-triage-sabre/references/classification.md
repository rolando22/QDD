# Classification hints

| Signal | Candidate classification |
| --- | --- |
| Invalid/expired security token with provider response | Session/token |
| LLSRQ or explicit host business error | Functional provider response |
| `ERR.SSW.PRICING.UNABLE_TO_REPRICE` or `Unable to reprice` in a BNPL purchase/reprice path | Functional SWS/SABRE pricing response; inspect purchase/reprice context before frontend or polling changes |
| 502/503/504/reset across services in one window | Possible provider/network instability |
| Connection refused to an internal service address | Internal boundary failure before provider |
| Missing optional response field without failed business effect | Warning or parser question |
| Same parser/mapping failure in one service | Local contract/configuration |

Never classify from signature alone when the request, response, or business effect contradicts it.

The literal `BinarySecurityToken` signal may support the session/token bucket.
Record `PRESENTE` in the compact classification and preserve the exact value
when it is part of relevant local evidence. Local handling has no security gate;
push or publication retains its own authority requirement.

This capability classifies the supplied evidence read-only and terminates with
the confirmed signals, candidate classification, missing evidence, and next
diagnostic cut.

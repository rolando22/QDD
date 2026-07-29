# Classification hints

| Signal | Candidate classification |
| --- | --- |
| Invalid/expired security token with provider response | Session/token |
| LLSRQ or explicit host business error | Functional provider response |
| 502/503/504/reset across services in one window | Possible provider/network instability |
| Connection refused to an internal service address | Internal boundary failure before provider |
| Missing optional response field without failed business effect | Warning or parser question |
| Same parser/mapping failure in one service | Local contract/configuration |

Never classify from signature alone when the request, response, or business effect contradicts it.

This capability classifies the supplied evidence read-only and terminates with
the confirmed signals, candidate classification, missing evidence, and next
diagnostic cut.

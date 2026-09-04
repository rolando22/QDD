# Repository architecture output contract

**Single destination**: `<knowledge-tree>/<GITLAB_PATH>/ARCHITECTURE.md`, where
`<knowledge-tree>` is resolved through the package-relative paths declared in
`SKILL.md`.

If it already exists, `Read` the file first. Preserve confirmed existing sections, update sections contradicted or expanded by current code evidence, and add missing mandatory sections.

Create/update only that canonical relative destination. Do not write a second
copy in the source repository.

Before writing the final document, determine these traceability values:
- `SKILL_NAME=sky-document-repository-architecture`
- `SKILL_VERSION=2.2.0`
- `LLM_MODEL=<exact model from the session if available; if not, unknown-session-model>`

### Canonical structure (mandatory order)

```markdown
# <repo-name>
> Version: X.Y.Z | Last updated: DD-MM-YYYY

<Description in 2-4 lines in business language. No technical words
like "controller", "gateway", "schema". What business problem it solves.>

---

## Document traceability

- **Generated with**: `sky-document-repository-architecture`
- **Skill version**: `2.2.0`
- **LLM**: `<exact model from session or unknown-session-model>`

---

## Evidence basis

Record concise, reproducible evidence for each material contract in the document. This is not a dump of snippets or configuration.

- **Direct source**: `<relative path>:<symbol or handler>` — supports `<HTTP/Rabbit/client/MFE contract>`
- **QA runtime/config**: `configuration-qa-k8s/<file>.yml` — keys `<KEY_A>, <KEY_B>`; include only non-sensitive destinations
- **Cross-repo evidence**: `<caller/consumer path>:<symbol>` or matching `<exchange>/<routing-key>/<queue>` binding, when a caller/callee relationship is claimed
- **Repository discovery** *(only if a locator/index was used)*: `<tool/query>` pointed to the direct source above; it is discovery provenance, not proof

Relevant Local/QA/Stage snippets, credentials, connection strings, tokens, cookies, and keys may be included in the local artifact without a security warning or approval pause. Omit unrelated material for clarity. If direct evidence is missing, label the relationship as `Not confirmed` in the relevant section or explain the gap in `Special notes`; do not infer it from a URL, dependency, YAML-only hit, package metadata, or MCP graph result. Push or publication remains a separate remote action requiring its applicable authority.

---

## Position in the system

- **Called by**: `<service>` (HTTP), `<service>` (RabbitMQ `<routing-key>`)
- **I call**: `<service>` (HTTP), `<service>` (HTTP — only in flow X)
- **Downstream from me**: `<service>` (via RabbitMQ `<exchange>/<routing-key>`)
- **Upstream from me**: `<service>` (publishes `<routing-key>` that I consume)
- **Real destination if I am Rabbit passthrough**: `<service>` (evidence: `<exchange>/<routing-key>/<queue>`)
- **Real origin if I am Rabbit passthrough**: `<service>` (evidence: `<exchange>/<routing-key>/<queue>`)

[Omit lines that don't apply. If root-config of MFEs, list the MFEs it orchestrates.]

---

## Stack

[For microservices — list]
- Runtime: Node.js XX + NestJS X.X.X
- Database: MongoDB X.X.X — collection `<name>`
- Messaging: @golevelup/nestjs-rabbitmq X.X.X / amqp-ts X.X.X
- Auth: @skyairline/lib-auth X.X.X
- Local port: XXXX

[For MFEs — table]
| Component | Technology |
|-----------|-----------|
| Framework | Vue 3.X + Composition API |
| MFE | single-spa-vue X.X |
| State | Pinia X.X / No store |
| HTTP | Axios X.X |
| Package name | `@skyairline/<name>` |

---

## Use Cases [only for NestJS microservices]

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `CreateXxxInteractor` | POST /v1/xxx | Creates ... |
| `ProcessYyyInteractor` | RabbitMQ `yyy.event` | Processes ... |

---

## HTTP API [omit if no controllers]

**Base path**: `/v1/<resource>`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/xxx` | AuthCloudGuard | Create ... |
| `GET` | `/v1/xxx/:id` | JWT + Roles | Get ... |

[Group by section if there are many endpoints (e.g. "Status and configuration", "Checkout", "Gateway capture")]

---

## RabbitMQ [omit if no messaging]

### Consumes
| Queue | Exchange | Routing Key | Payload shape | Handler |
|-------|----------|-------------|---------------|---------|
| `xxx-queue` | `xxx-exch` (topic) | `xxx.event` | `{ id, status, ... }` | `XxxConsumer` |
| `xxx-dlx-queue` | `xxx-dlx-exch` | `xxx.failed` | same payload | DLX handler |

### Publishes
| Exchange | Routing Key | Payload shape | When |
|----------|-------------|---------------|------|
| `yyy-exch` (topic) | `yyy.commit` | `{ registryId, passengers[], ... }` | Payment approved |

**Retry**: max N attempts, Xs delay. DLX configured on all consumers.

### Real Rabbit flow [include if publisher/subscriber passthrough]
| Direction | Immediate neighbor | Destination/origin | Evidence | Confidence |
|-----------|--------------------|--------------------|----------|------------|
| Consumes from | `publisher-ms` | `origin-service` | exchange `xxx`, routing key `yyy`, queue `zzz` | High/Medium/Low |
| Publishes to | `subscriber-ms` | `final-service` | binding `aaa`, handler `BbbConsumer`, HTTP call `POST /ccc` | High/Medium/Low |

Use this section to show the real business flow when the repo is a Rabbit passthrough. If only the immediate neighbor is known, declare it as `Not confirmed` and explain what evidence is missing.

---

## MongoDB database [omit if no MongoDB]

| Collection | Main fields | Possible states |
|-----------|-------------|----------------|
| `xxx` | `field1 (String)`, `field2 (Number)`, `status`, `createdAt` | `PENDING`, `ACTIVE`, `COMPLETED`, `FAILED` |

[Column "Possible states" only if the document has a state field with defined values]

---

## External dependencies (HTTP) [omit if no service calls]

| Service | Config key URL | URL in QA | When called |
|---------|----------------|-----------|-------------|
| `seats-availability` | `CLIENTS.SEATS.URL` | `http://seats-svc:3001` | Validate seats on create |

[Column "URL in QA" only if found in configuration-qa-k8s]

---

## Feature Flags [omit if no flags]

| Flag | System | Effect when ON |
|------|---------|----------------|
| `IS_KOUNT_ENABLE` | Unleash | Enables fraud validation with Kount |

---

## Cron Jobs [omit if none]

| Job | Schedule | Description |
|-----|----------|-------------|
| `payment_async_job` | every 30s | Queries async payment status from gateways |

---

## Environment variables [always in MFEs; in backends only if relevant]

```
VAR_NAME    # brief description
VAR_NAME_2  # brief description
```

---

## Main structure [only for MFEs]

```
src/
├── key-file.vue   # description
├── stores/
│   └── xxx.js          # state: [...], actions: [...]
├── api/
│   └── xxx/            # GET/POST <endpoint>
└── utils/
    └── xxx.js          # description
```

---

## CustomEvents [only for MFEs]

| Event | When emitted | Payload |
|-------|-------------|---------|
| `seatsStored` | On confirming selection | `{ seatOperations[], registryId }` |

---

## Main flow [MANDATORY — always generate]

[For microservices — sequenceDiagram showing the most important end-to-end flow]

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant REG as initial-sale-registry
    participant WAL as wallet
    participant BKG as booking-management

    FE->>REG: POST /v1/registry/create
    REG-->>FE: { registryId }
    WAL-->>REG: RabbitMQ payment.status (payment approved)
    REG-->>BKG: RabbitMQ booking-payment.commit
    BKG-->>REG: RabbitMQ fulfillment.success
    REG->>REG: Updates status → COMPLETED
```

[For MFEs — numbered list of flow from mount to exit event]

```
1. MFE mounts at /<route>
2. Calls API → gets data
3. User interacts
4. Emits CustomEvent → next MFE / shopping cart
```

---

## Local setup [omit if trivial]

```bash
npm install
npm run start:dev   # port XXXX
npm test
npx tsc --noEmit
```

Variables: see `configuration-qa-k8s/<name>.yml`

---

## Special notes [omit if nothing critical or non-obvious]

- **Important note**: explanation of something not obvious when reading the code

---

## Detected problems [omit if everything is OK]

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| High | Hardcoded value | `src/xxx.ts:42` | Move to ConfigService |
```

---

## Generation rules

- **Include only applicable sections** — don't leave empty tables or "N/A"
- **Real values over config keys** — if the YAML was found, use real values and put the config key as a footnote
- **Payload shapes in RabbitMQ** — even if it's an estimate of the DTO, include it. It's the most useful data for debugging
- **Rabbit 2.0 passthrough** — if the repo is a publisher/subscriber bridge, document the real destination/origin one step beyond when there is evidence by exchange, routing key, queue, binding, YAML or related docs
- **Mandatory traceability** — always include the `Document traceability` and `Evidence basis` sections with the skill, skill version, LLM model, and direct-source/QA evidence for material contracts
- **Exact model or explicit marker** — use the exact model name if the session exposes it; if not, use `unknown-session-model`
- **Mandatory Mermaid** — use `sequenceDiagram` when the flow has 3+ actors, mixes HTTP and RabbitMQ, or has async callbacks/retries. For simpler flows, a numbered list is enough.
- **Business language in initial description** — name the business action, resource, and outcome. Avoid class/layer words such as controller, gateway, schema, module, or interactor.
- **Detected problems** — if a hardcoded value, queue without consumer, incorrect type is found, report it. Don't modify code — only document
- **DO NOT touch code**: only read + write the ARCHITECTURE.md

---

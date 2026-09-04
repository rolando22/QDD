# Jira QA Evidence — DONE Contract

Use this contract whenever QA evidence is published, corrected, or validated in Jira. The eligible
target is the implementation ticket associated with the executed case: a User Story or a
Bug/Error. Do not redirect the evidence to an epic, deploy Step, generic task, Confluence page, or
another ticket merely because it is easier to update.

## Exact published format

Publish one block per executed case, with these four labels in this exact order:

```markdown
**Escenario:**
[caso ejecutado]

**Pasos:**
1. [paso]
2. [paso]
3. [paso]

**Resultado:**
[PASS / FAIL] — [resultado funcional observado]

**Evidencia:**
[imagen o video insertado visualmente dentro del comentario]
```

The media marker above illustrates position only. Never publish it as placeholder text.

If one Jira comment contains multiple cases, repeat the complete four-field block for each case
without adding a title, introduction, separator, certification, technical appendix, or closing
paragraph.

## Public evidence rules

- Under `Evidencia`, insert only real images or video as inline Jira media. Do not write filenames,
  attachment IDs, local paths, URLs, `Adjuntos`, descriptions, captions, or any other text.
- Uploading a file to the Jira Attachments section is not enough. Insert the media inside the
  comment immediately after `Evidencia`.
- If the available Jira connector can publish only text or serialize media as filenames/links, use
  an authenticated Jira UI to insert the approved local media and save the comment. Do not treat the
  connector-only result as DONE.
- Keep runtime correlation, workload/log details, database identifiers, timestamps, implementation
  notes, security/redaction disclaimers, and automated-test summaries in the local execution record.
  Do not add them to the published Jira comment.
- For a backend-only case, a real QA/STAGE runtime-log or database screenshot/video may be the
  inline media when it directly shows the executed entity, result, environment, and correlation
  time. Even then, do not accompany it with technical prose under `Evidencia`.
- Preserve confirmed QA/Stage functional test data intact, including synthetic identity/contact
  fields, business identifiers, amounts, documented test instruments, test-only credentials, and
  case-relevant payload fields. Do not blur, crop, replace, or reject otherwise qualifying media
  solely because those test values resemble personal, payment, or secret data.
- Do not publish data proven to belong to Prod or a real person/customer without separate exact
  authority. Exclude unrelated browser content. Publication still requires approval of the exact
  media and destination, but that approval does not require a second redacted copy.

## DONE validation

Mark `Evidencia Jira: DONE` only when all checks pass:

1. The user explicitly approved the exact Jira write and destination.
2. The comment is on the exact associated User Story or Bug/Error.
3. The four labels exist once per case, in the required order.
4. `Escenario`, `Pasos`, and `Resultado` describe only the executed functional case and observed
   outcome.
5. `Evidencia` contains inline image/video media and no evidence text.
6. Jira visibly finished rendering every image/video inside the saved comment.
7. A live Jira UI read-back confirms the saved comment, not merely the Attachments section or a
   connector's textual serialization.
8. There is no extra text after the final evidence media of the comment. When several case blocks
   are intentionally combined, the only content allowed after an intermediate block is the next
   exact `Escenario` block.
9. No Jira workflow status was changed as part of evidence publication.

If any check fails, record `Evidencia Jira: PENDIENTE`, correct the comment only when authorized,
and do not call the evidence ready, certified, complete, or done.

## Boundary examples

- Valid: `Evidencia` followed immediately by two rendered screenshots.
- Invalid: `Evidencia: Adjuntos screenshot-01.png y screenshot-02.png`.
- Invalid: screenshots exist only in Jira's Attachments section.
- Invalid: rendered screenshots followed by runtime correlation, log details, or a closing note.

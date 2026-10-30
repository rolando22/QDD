# Glosario operativo de QDD Sky

Este documento explica qué responsabilidad tiene cada pieza pública de QDD
Sky, dónde termina su trabajo y quién continúa. Los nombres entre comillas de
código son los nombres planos que se instalan en cada runtime; las carpetas del
repositorio solo los agrupan por dominio.

## Cómo leer las piezas

| Pieza | Qué es | Qué responsabilidad tiene | Cuándo se usa |
|---|---|---|---|
| Workflow (flujo) | Un flujo completo de trabajo. | Garantiza que el pedido llegue hasta su resultado final aunque delegue cada operación en una capability distinta. | Cuando el usuario pide un resultado de punta a punta. |
| Capability (capacidad) | Una función acotada. | Ejecuta una sola operación, entrega un resultado verificable y devuelve el control. | Directamente para una tarea puntual o desde un workflow. |
| Agent (agente) | Un revisor especializado de solo lectura. | Cuestiona el resultado ya producido por su capability dueña en un control independiente. | Manualmente o cuando el riesgo declarado exige una revisión independiente. |
| Reference (referencia) | Conocimiento o reglas versionadas. | Conserva procedimientos, contratos y criterios que la pieza dueña debe aplicar. | Cuando el `SKILL.md` la declara como referencia obligatoria. |
| Format contract (contrato de formato) | Un formato de salida reconocido externamente. | Fija títulos, orden, campos, tablas, estados, enlaces y secciones condicionales. | Para artefactos como MR, evidencia QA, Step de Jira, `ARCHITECTURE.md` o documentos de release. |
| Script | Mecánica determinística empaquetada. | Automatiza validaciones o transformaciones repetibles; no reemplaza el juicio ni la autoridad de la capability. | Solo desde la pieza que lo posee o cuando sus instrucciones lo permiten. |
| Optional package (paquete opcional) | Una operación especializada de selección explícita. | Resuelve un pedido concreto sin incorporarse automáticamente a los workflows principales. | Cuando el usuario pide expresamente ese entregable u operación. |

La regla central es simple: el workflow es dueño de que el flujo se complete;
la capability es dueña de una operación; el agent audita, pero no ejecuta ni
publica. Dividir un workflow en capabilities no permite perder pasos ni cambiar
su estado final.

`budget_mode: low` es una preferencia independiente de la complejidad y del
modo automático/manual. Se puede pedir para una corrida ("modo low-budget") o
guardar en `.sky-ai/preferences.md`. Reduce exploración y revisiones opcionales;
mantiene el resultado pedido, las pruebas enfocadas, la revisión del diff, la
validación final, los contratos y las autorizaciones. Ver
`docs/standards/budget-mode.md`.

Dos reglas compartidas completan ese modelo:

- las recetas y herramientas nombradas son rutas probadas, no listas cerradas;
  antes de `BLOCKED`, QDD intenta o descarta con evidencia las alternativas
  equivalentes disponibles dentro del alcance autorizado;
- los datos funcionales y credenciales de Local/QA/Stage son datos no
  productivos y se conservan intactos. Su lectura, uso, visualización y
  persistencia local, incluidos commits locales, no lleva warning ni gate; la
  autoridad se exige recién para push, upload u otra escritura remota;
- si una alternativa o corrección aportada por el usuario demuestra una mejora
  reutilizable, QDD completa el pedido y recomienda de forma no bloqueante el
  workflow, capability, contrato de agente o regla compartida que conviene
  actualizar, junto con una validación enfocada.
- para cambios en main/QA, planificación, implementación y review parten del
  diff y revisan sólo las rutas de código y contratos que podrían afectar TSTS; un
  inventario histórico se hace por repositorio en una corrida puntual. TSTS es
  un seguimiento adicional: no bloquea QA/Stage salvo que el pedido incluya
  aceptación TSTS o el mismo contrato también rompa el alcance solicitado.

## Qué entrada elegir

- Use un workflow si el pedido nombra un resultado completo: tomar un ticket,
  investigar un incidente, verificar un cambio, corregir hallazgos QA o
  preparar un release.
- Use una capability si el pedido nombra una sola operación: crear una rama,
  revisar código, ejecutar pruebas, consultar Dynatrace o redactar un Step de
  Jira.
- Use un agent solo para revisar un resultado existente de su capability
  dueña. El agent no reemplaza la operación principal.

## Workflows: resultados completos

### `sky-take-ticket`

**Responsabilidad:** llevar un ticket o bug autorizado desde la lectura de Jira
hasta todos los MR reales requeridos.

**Recorrido que debe conservar:** leer el ticket, su padre y enlaces relevantes
→ resolver repositorios y contratos → crear o reconstruir las ramas del ticket
→ implementar → escribir pruebas enfocadas → revisar y corregir → ejecutar la
validación local realizable → crear commits → publicar y verificar las ramas
fuente como parte de la creación del MR → crear y releer cada MR.

**Termina en:** `MR_READY` o un bloqueo explícito. No termina al dejar cambios
locales, una rama o un commit sin el MR prometido. Al cerrar, recomienda
actualizar `ARCHITECTURE.md` sólo ante cambios materiales y avisa al final si
algún repositorio modificado pertenece a PCI.

### `sky-investigate-issue`

**Responsabilidad:** investigar un síntoma sin mutar código ni ambientes y
llevar la evidencia hasta el último salto confirmado.

**Recorrido que debe conservar:** fijar ambiente, síntoma, ventana y
correladores → seleccionar solo los cortes de código, runtime o contrato
necesarios → separar hechos de inferencias → identificar el último salto
confirmado, el primer salto fallido cuando esté probado y el primer salto no
verificado.

**Termina en:** `INVESTIGATED` o `BLOCKED`. Puede recomendar una corrección,
pero esa recomendación no autoriza implementarla.

### `sky-verify-change`

**Responsabilidad:** demostrar si un candidato identificado cumple los
criterios seleccionados en local, QA o Stage.

**Recorrido que debe conservar:** verificar la identidad desplegada cuando
aplica → planificar el conjunto mínimo suficiente → crear un fixture solo con
autoridad separada → ejecutar los casos → recopilar evidencia runtime acotada
→ evaluar la evidencia → publicar en Jira solo con aprobación exacta → agregar
los resultados sin mezclar sus dimensiones.

**Termina en:** `PASS`, `FAIL` o `BLOCKED`. Mantiene separados el resultado de
ejecución, la suficiencia de la evidencia y el estado de publicación en Jira.

### `sky-fix-qa-findings`

**Responsabilidad:** corregir una iteración QA demostrada y devolver un set de
retest enfocado.

**Recorrido que debe conservar:** leer la iteración QA → clasificar cada
hallazgo → corregir código de producción o pruebas con su dueño correspondiente
→ revisar y corregir → validar localmente → crear commit y actualizar las ramas
existentes → definir casos fallidos más regresión dirigida.

**Termina en:** `RETEST_READY`, `PARTIAL`, `BLOCKED` o `FAILED`. No declara el
`PASS` QA final: `sky-verify-change` retoma la verificación del candidato.

### `sky-prepare-release`

**Responsabilidad:** preparar artefactos de release para un cambio que ya fue
verificado.

**Recorrido que debe conservar:** consumir evidencia de verificación → resolver
Jira Release y manifiesto de tickets → preparar notas y rama cuando corresponda
→ actualizar metadata → validar → crear commits → crear el MR o tag solicitado
→ verificar el release → redactar o publicar artefactos de promoción solo con
la autoridad específica requerida.

**Termina en:** `RELEASE_READY`, `TAG_PUBLISHED` o `BLOCKED`. Preparar el
release no equivale a ejecutar QA, desplegar, hacer merge ni escribir en Jira o
Confluence sin aprobación.

## Capabilities de delivery y código

| Capability | Responsabilidad única | Límite y continuidad |
|---|---|---|
| `sky-refine-ticket` | Leer un ticket y evaluar alcance, criterios, ambigüedad, complejidad y riesgo contractual. | Es de solo lectura; devuelve el alcance confirmado o los puntos que impiden comenzar. |
| `sky-plan-change` | Convertir alcance confirmado en un plan implementable con repositorios, contratos, orden y validación. | Entrega el plan; no crea ramas ni implementa. |
| `sky-perfect-ui` | Implementar o revisar una superficie UI contra un nodo Figma o referencia aprobada, con medición estricta de tokens, estilos, estados y responsive. | No modifica el diseño fuente, no publica ni declara pixel-perfect sin baseline equivalente y evidencia visual medida. |
| `sky-generate-technical-spec` | Producir la especificación técnica estándar desde requisitos confirmados y evidencia del repositorio. | Es dueña del formato de la especificación; no ejecuta el cambio. |
| `sky-microfrontends` | Mapear root config, import maps, lifecycle, rutas, eventos, estado compartido y consumidores inmediatos de un MFE. | Es de solo lectura; entrega el mapa técnico al flujo que lo solicitó. |
| `sky-create-ticket-branch` | Crear una rama local limpia desde una base confirmada. | Solo crea Git local; no reconstruye historia mezclada ni publica la rama. |
| `sky-reconstruct-ticket-branch` | Reconstruir el delta neto de un ticket sobre una base limpia cuando su historia está mezclada. | Es alternativa a la creación normal de rama; no pertenece a la preparación de release. |
| `sky-implement-change` | Modificar código de producción dentro de un alcance ya definido. | Entrega el diff de producción; las pruebas, revisión y validación conservan dueños separados. |
| `sky-write-code-tests` | Cubrir comportamiento requerido faltante, regresiones concretas y contratos modificados, reutilizando pruebas existentes. | Respeta los umbrales del repositorio/CI; entrega el diff de pruebas sin corregir código productivo ni imponer un porcentaje global. |
| `sky-review-code-change` | Revisar el diff por correctitud, arquitectura, contratos, tipos, seguridad y regresiones. | En entregas y correcciones exige un revisor independiente; incluye el comprobante del ciclo de hallazgos y revalidación. Sigue siendo de solo lectura. |
| `sky-run-local-validation` | Ejecutar una pasada consolidada realizable de build o typecheck, checks enfocados, tests y smoke aplicable. | Reporta qué pasó, falló o no pudo ejecutarse; no crea commits ni prueba un ambiente remoto. |
| `sky-run-local-microfrontend` | Levantar root-config y MFEs locales, comprobar el bundle SystemJS servido y entregar el override vigente. | No implementa producto, no hace rebase/commit ni cambia import maps remotos; el override se actualiza tras cada rebuild. |
| `sky-explore-code` | Localizar y explicar código o un flujo acotado. | Es de solo lectura; no convierte la exploración en implementación. |
| `sky-trace-contract` | Seguir productor, payload, transporte, consumidor, persistencia y efecto observable entre límites. | Entrega la traza primaria; para alto riesgo puede pasar por `contract_trace_auditor`. |
| `sky-find-gitlab-repo` | Resolver un proyecto GitLab y su checkout local por nombre, URL o identificador. | Solo resuelve identidad y ubicación; no clona. |
| `sky-clone-gitlab-repo` | Clonar un proyecto GitLab ya resuelto en un destino explícito. | Entrega el checkout local; no decide qué repositorio corresponde. |
| `sky-check-npm-registry-auth` | Verificar scope y registry npm de un repositorio y aplicar una reparación local con placeholder o token disponible. | La reparación local no lleva warning ni aprobación de seguridad; push o publicación conservan su gate remoto. |
| `sky-implement-mobile-change` | Implementar un cambio definido en un repositorio móvil Sky (React Native) respetando sus capas y convenciones verificadas en el código actual. | Entrega el diff de producción; la verificación en dispositivo pertenece a `sky-run-mobile-app` y la validación final a `sky-run-local-validation`. |
| `sky-iterate-local-findings` | Iterar interactivamente una rama ya implementada con el desarrollador: rebase sobre la base actualizada, ejecución local verificada y corrección de hallazgos reportados. | Todo queda sin commit: el desarrollador es dueño de la historia. Las iteraciones QA formales pertenecen a `sky-fix-qa-findings`; la mecánica de release a sus capabilities. |
| `sky-commit-changes` | Crear un commit local desde un alcance staged intencional. | No decide el contenido ni publica la rama. |
| `sky-push-branch` | Publicar una rama fuente exacta y verificar su SHA remoto. | No crea MR, no hace merge y nunca publica a una rama protegida. |
| `sky-create-mr` | Crear o reutilizar un MR real con formato exacto, push explícito cuando corresponde y read-back determinístico. | Hereda evidencia de workflows; en invocación directa exige un checkout seguro. No hace merge. |
| `sky-publish-mr-review` | Publicar una revisión ya renderizada en un MR y releer el comentario. | Requiere aprobación del cuerpo y destino exactos; no produce la revisión primaria. |

## Capabilities de QA

| Capability | Responsabilidad única | Límite y continuidad |
|---|---|---|
| `sky-plan-tests` | Seleccionar estrategias y casos según superficie, riesgo, ambiente y efecto observable. | Es dueña del `test_plan.md` cuando se necesita artefacto; no ejecuta pruebas. |
| `sky-run-tests` | Ejecutar los casos o suites seleccionados y conservar los estados normalizados y detallados. | Produce registros de ejecución y conserva datos de prueba QA/Stage intactos; no evalúa suficiencia de evidencia ni publica en Jira. |
| `sky-verify-deployment` | Comparar la identidad esperada con los artefactos desplegados. | Es de solo lectura; una identidad no verificada bloquea la aceptación del candidato esperado. |
| `sky-assess-qa-evidence` | Determinar si capturas, video, logs u otros artefactos prueban el escenario declarado. | Produce el veredicto primario sin censurar datos de prueba QA/Stage; no ejecuta el caso ni publica la evidencia. |
| `sky-publish-qa-evidence` | Publicar en el issue Jira exacto una evidencia con veredicto vigente `PROVES` y cuerpo aprobado. | Publica el medio QA/Stage aprobado intacto y verifica su read-back; no cambia el veredicto. |
| `sky-create-test-pnr` | Crear una reserva sintética controlada en QA, TSTS o Stage; completar DeUna cuando se pide un PNR pago. | Requiere petición explícita, hosts verificados y salida de pago confirmada; el CLI solo crea la reserva y la ejecución de pago pertenece a `sky-run-tests`. |
| `sky-run-mobile-app` | Lanzar la app móvil Sky en simulador/emulador y recorrer escenarios declarados de forma autónoma vía el MCP móvil, recolectando evidencia runtime. | Produce resultados de ejecución por caso; no evalúa suficiencia de evidencia (eso es de `sky-assess-qa-evidence`) ni publica en Jira. |

Unit, component, HTTP/contract, browser, async, persistence y runtime son
estrategias que `sky-plan-tests` selecciona y `sky-run-tests` ejecuta; no son
capabilities públicas separadas.

## Capabilities de runtime e investigación

| Capability | Responsabilidad única | Límite y continuidad |
|---|---|---|
| `sky-inspect-k8s-workload` | Leer estado, eventos, imágenes y logs de workloads no-PROD con correladores acotados. | Es dueña de la evidencia Kubernetes; no diagnostica por sí sola todo el incidente ni muta el cluster. |
| `sky-query-grafana` | Consultar logs de aplicación de QA, TSTS o Stage en Grafana con ambiente, servicio, ventana UTC y correlador acotados. | Devuelve evidencia de logs; no atribuye estado de pods, imagen desplegada ni éxito del pago sin otro dato. |
| `sky-query-dynatrace` | Generar o ejecutar DQL enfocada con servicio, ventana y correladores explícitos. | Es dueña de la consulta Dynatrace; devuelve evidencia de solo lectura al workflow. |
| `sky-trace-rabbitmq` | Seguir publisher, exchange, binding, queue, consumer, ACK/NACK, DLQ y efecto inmediato. | Es dueña de la traza RabbitMQ; no corrige configuración ni código. |
| `sky-triage-sabre` | Clasificar evidencia SABRE, SWS, host, sesión, token, timeout o respuesta funcional. | Clasifica; las lecturas de Dynatrace o Kubernetes corresponden a sus capabilities especializadas. |

## Capabilities de release y promoción

| Capability | Responsabilidad única | Límite y continuidad |
|---|---|---|
| `sky-write-release-notes` | Producir release notes locales respaldadas por evidencia actual de Jira y GitLab. | Es dueña del formato de notas; no crea rama, tag ni release en Jira. |
| `sky-implementation-doc` | Redactar o refrescar el documento vivo de implementación por épica o ticket suelto: tickets, repositorios, MRs y el porqué de cada cambio. | Es dueña del historial técnico local; no publica en Confluence ni escribe release notes ni deploy doc. |
| `sky-create-release-branch` | Construir una rama local de release desde base, manifiesto, orden y exclusiones explícitas. | No publica la rama ni mezcla reconstrucción de ramas de ticket. |
| `sky-update-release-metadata` | Actualizar changelog, versión y lockfile sin reserializar contenido no relacionado. | Entrega el diff de metadata; commit y tag tienen dueños separados. |
| `sky-manage-release-tag` | Verificar, crear o publicar un tag exacto; una reescritura exige refs object/peeled previos y nuevos, más aprobación. | No verifica todo el release ni autoriza despliegues. |
| `sky-verify-release` | Verificar manifiesto, contenido, metadata, topología, peeled refs, MR y pipelines actuales. | Produce el bundle primario de verificación; para alto riesgo puede pasar por `release_evidence_auditor`. |
| `sky-manage-jira-release` | Resolver y auditar Jira Releases, `fixVersion` y manifiestos de release parcial. | Crear o asociar valores en Jira requiere aprobación exacta; no redacta el Step de deploy. |
| `sky-create-jira-deploy-step` | Redactar o crear el `Paso regular`, `Paso Urgente` o `Paso Hotfix` estándar con tabla repo/tag, destino organizacional y owner portable; luego enlazar tickets explícitos o confirmados por el release mediante Jira `Relates`. | La descripción conserva sólo la tabla. En la primera ejecución resuelve el owner desde Atlassian o lo pide al usuario; crear o actualizar el issue y sus enlaces requiere aprobación exacta y read-back. |
| `sky-write-deploy-doc` | Escribir un documento local de deploy cuando el handoff es complejo o fue pedido explícitamente. | Es dueña del formato del documento; no lo publica. |
| `sky-publish-confluence-document` | Publicar un documento final en la página y destino Confluence aprobados y releerlo. | Solo posee la publicación aprobada; no redacta ni reestructura el documento. |
| `sky-link-release-doc-in-jira` | Asociar una URL de documentación ya publicada a una Jira Release o issue exacto. | Solo posee el enlace aprobado; no publica en Confluence ni crea la documentación. |

## Capabilities de control independiente, conocimiento y reportes

Estas capabilities son operaciones públicas independientes. Pueden usarse sin
pertenecer a un workflow cuando el pedido coincide exactamente con su
responsabilidad.

| Capability | Responsabilidad única | Límite y continuidad |
|---|---|---|
| `sky-seed-native-memory` | Sembrar o actualizar los aprendizajes curados de QDD una vez en una memoria persistente compatible. | La instalación permite elegir Codex, Claude, Engram o ninguna memoria. Codex queda pendiente de consolidación; no participa de workflows ni crea un store paralelo. Solo se distribuyen la semilla activa y su manifiesto; pruebas y evidencia quedan en mantenimiento. |
| `sky-audit-tech-debt` | Auditar deuda técnica local con evidencia y prioridad explícita. | Es de solo lectura; no implementa las mejoras. |
| `sky-audit-gitlab-vulnerabilities` | Consultar el ledger paginado de vulnerabilidades GitLab y su cobertura. | Es de solo lectura; no corrige ni descarta hallazgos. |
| `sky-consult-knowledge-source` | Resolver y evaluar primero el árbol de `ARCHITECTURE.md` incluido en `docs/knowledge-source/SkyDocs`. | Consulta por ruta relativa y reporta vigencia; no sustituye la verificación del código actual. |
| `sky-document-repository-architecture` | Crear o actualizar el `ARCHITECTURE.md` estándar de un repositorio usando evidencia directa. | Entrega el documento local; con pedido explícito `--github-pr`, publica sólo ese documento mediante un PR verificado de QDD. |
| `sky-document-cross-repository-flow` | Crear o actualizar un flujo funcional end-to-end entre repositorios, organizado bajo un dominio propietario. | Es dueña del formato en `docs/knowledge-source/flows/<dominio>/`; requiere pedido explícito, verifica cada salto y no automatiza actualizaciones. |
| `sky-jira-report` | Generar un reporte actual de sprint, carga, bloqueos, epic o estado ejecutivo. | Es de solo lectura; no actualiza tickets ni requiere pertenecer a otro workflow. |
| `sky-write-postmortem` | Escribir un postmortem local y sin culpa para un incidente resuelto. | Es dueña del formato del postmortem; no investiga el incidente ni publica el documento. |

## Agentes empaquetados

| Agent | Capability dueña | Qué revisa | Qué devuelve |
|---|---|---|---|
| `contract_trace_auditor` | `sky-trace-contract` | Desafía una traza contractual ya completada, especialmente en cambios multi-repo o de alto riesgo. | Hallazgos de cobertura y contradicción; no repite la investigación ni modifica código. |
| `qa_evidence_auditor` | `sky-assess-qa-evidence` | Audita si la evaluación propuesta realmente está respaldada por la evidencia QA o Stage. | `CLEAR`, `GAPS_FOUND` o `NOT_EVALUABLE`; no emite una segunda evaluación primaria ni publica en Jira. |
| `release_evidence_auditor` | `sky-verify-release` | Desafía un bundle fresco de verificación antes de una publicación o reescritura de tags de alto riesgo o un release multi-repo. | Hallazgos sobre suficiencia y contradicciones; no recolecta evidencia primaria ni publica tags. |
| `mobile_evidence_auditor` | `sky-run-mobile-app` | Audita la evidencia de una ejecución móvil completada: continuidad de capturas, identidad de app y ambiente, y que artefactos del tooling no se cuenten como comportamiento de la app. | `CLEAR`, `GAPS_FOUND` o `NOT_EVALUABLE`; no ejecuta escenarios ni publica evidencia. |

Los agents también pueden invocarse manualmente. No se eligen a sí mismos, no
mutan estado, no publican contenido y no agregan autoridad a la capability que
revisan.

## Paquetes opcionales

| Paquete | Responsabilidad única | Resultado |
|---|---|---|
| `sky-audit-day` | Ejecutar una doble pasada ciega (dos jueces independientes) sobre el diff de una feature, fix o hotfix con criterios del stack real de Sky. | Reemplaza a `judgment-day` para trabajo Sky; la corrección queda acotada a hallazgos confirmados por ambos jueces. |
| `sky-mutation-test` | Medir la calidad real de los tests de un microservicio Sky con mutation testing (StrykerJS) instalado y restaurado de forma efímera. | Es de solo lectura sobre el resultado final; nunca deja rastro de Stryker en git ni en el árbol commiteado. |
| `sky-rebuild-tag-chain` | Reconstruir explícitamente una cadena histórica de tags con manifiestos semánticos y fuentes SHA object/peeled registradas. | Cadena reconstruida o bloqueo verificable; nunca es la continuación automática de un release normal. |
| `sky-create-html-explainer` | Crear o revisar un HTML local con plantilla reutilizable y comprobador de layout. | Se activa por pedir HTML o una explicación interactiva; conserva validación responsive y composición según el contenido. |
| `sky-package-spike-deliverable` | Empaquetar una investigación terminada en el formato pedido; usa Markdown si no se indicó uno. | HTML y presentaciones son soporte opcional a demanda; un documento o JSON no requiere sus generadores. |
| `sky-create-presentation` | Crear o revisar una presentación Sky local desde evidencia suministrada. | Presentación local renderizada y revisada. |
| `sky-create-illustrated-explainer` | Crear un explicador ilustrado con escenas raster generadas y HTML responsive. | Entregable visual local validado. |
| `sky-process-ticket-backlog` | Iterar un backlog de varios tickets suministrado por el usuario a través de `sky-take-ticket`, con verificación de aislamiento entre ramas y un reporte consolidado. | `BATCH_COMPLETE`, `BATCH_PARTIAL` o `BLOCKED`; no agrega autoridad sobre la que `sky-take-ticket` ya declara. |

## Autoridad y continuidad

- Un handoff recomienda la siguiente capability, pero no le concede autoridad.
- Leer no autoriza escribir. Jira, Confluence, tags, fixtures compartidos y
  otros efectos gobernados conservan sus aprobaciones específicas.
- El workflow continúa automáticamente entre operaciones rutinarias ya
  incluidas en el pedido. Se detiene solo ante una decisión material, falta de
  acceso o una acción no autorizada.
- Un formato exacto pertenece a una sola capability. El workflow lo transporta
  sin renombrar campos, cambiar el orden ni resumirlo en otro formato.
- Una etapa obligatoria que no puede ejecutarse se informa como bloqueo; no se
  elimina del flujo porque su capability no esté disponible.

## Resolución de herramientas

1. Usar el MCP o connector nativo disponible para la integración.
2. Usar CLI o API para una operación determinística que la integración no
   expone.
3. Usar browser solo cuando la integración principal no puede producir la
   evidencia visual requerida.
4. Devolver `BLOCKED`, `UNVERIFIED` o `NOT_EXECUTED` si falta acceso o evidencia;
   nunca inventarlos.

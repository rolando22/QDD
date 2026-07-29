# Handoff de verificación

Pass this compact envelope to `sky-verify-change`:

```text
Ticket/cambio:
Alcance y exclusiones:
Ambiente:
Comportamiento esperado:
Comportamiento observado antes del cambio:
Repositorios, ramas y SHA/tag/imagen candidatos:
Fronteras modificadas:
Criterios de aceptación:
Etapa completada:
Último salto confirmado:
Primer salto fallido: ninguno confirmado | [salto y evidencia]
Primer salto no verificado: ninguno | [salto y prueba faltante]
Marcas temporales y correladores:
Evidencia y resultados de validación final:
Confirmado:
Inferencia:
Faltante:
Riesgos conocidos:
Verificación pendiente del entorno de ejecución:
Autoridad disponible:
Siguiente paso:
Estado terminal:
Clase de resultado: DONE | PARTIAL | BLOCKED | FAILED
Artefactos:
Mutaciones realizadas:
```

Use current repository evidence. Do not present local refs or remembered deployment state as current
runtime truth.

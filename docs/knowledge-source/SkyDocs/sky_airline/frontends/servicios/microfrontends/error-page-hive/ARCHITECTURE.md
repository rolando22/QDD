# error-page-hive
> Versión: 1.0.x (`@skyairline/app-page-error`) | Última actualización: 14-07-2026

Microfrontend de **página de error transversal** de Sky. Se muestra cuando falla la carga de un MFE o hay un error de aplicación/estado en el shell "Hive". Presenta el mensaje de error y ofrece salidas de recuperación (volver al home / deeplink / sitio corporativo), leyendo el contexto de la búsqueda previa para orientar al usuario. Es un MFE `single-spa` de fallback.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: los shells (Hive) cuando ocurre un error / no carga un MFE.
- **Redirige a** (config): home (`VUE_APP_DEEPLINK_HOME`), sitio corporativo (`VUE_APP_CORPO_URL`).
- **Contexto**: `utils/getHistorySearchData.js` recupera datos de la búsqueda para el CTA de recuperación.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-page-error`, puerto dev 8090, modo standalone) |
| Config | `.env.{qa,tsts,stage,production}` (URLs de redirección) |

---

## Estructura principal

```
src/
├── main.js               # single-spa lifecycles
├── ChangeStatus.vue      # pantalla de error + acciones de recuperación
└── utils/getHistorySearchData.js
```

---

## Notas especiales

- **Fallback transversal**: no es de un dominio; lo usan los shells ante errores/estados. `ChangeStatus.vue` maneja las salidas (home/corpo/deeplink).
- Contenido de error + redirección; sin backend de negocio.

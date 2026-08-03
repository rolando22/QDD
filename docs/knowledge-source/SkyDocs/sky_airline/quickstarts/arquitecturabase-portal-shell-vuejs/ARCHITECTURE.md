# arquitecturabase-portal-shell-vuejs
> Versión: 0.0.1 (plantilla "arquitecturabase-portales-shell") | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para el **shell (host) de portales backoffice** en Vue de Sky. No es una app productiva: es el scaffold del que parten los portales backoffice que montan microfrontends. Trae de fábrica el arranque del portal con **configuración de ACL/permisos**, **i18n** y layout base, listo para orquestar MFEs.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos portales backoffice (shells).
- **No tiene** lógica de negocio propia; provee el esqueleto de arranque (`startup`) con ACL e idioma.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue (vue-cli-service) |
| Rol | **Shell / host de portal backoffice** |
| Arranque | `src/startup` (acl-config, lang-config) |
| Build | vue-cli-service (`local`/`qa`/`stage`/`production`) |

---

## Estructura de referencia

```
src/
├── startup/
│   ├── acl-config/     # configuración de permisos/roles (ACL)
│   └── lang-config/    # i18n
├── views/              # vistas base del portal
├── utils/ (+ types)
└── assets/             # estilos/fuentes/imágenes del layout base
```

Convención que replican los portales backoffice: arranque centralizado en `startup` (ACL + idioma), layout base y punto de montaje para los MFEs.

---

## Cómo usar

```bash
npm install
npm run serve            # vue-cli-service serve
npm run build-qa|stage|production
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: base de los shells de backoffice (donde se montan los `app-*`/`skyops-*` MFEs).
- Foco en **ACL + i18n** de arranque: lo que todo portal backoffice necesita antes de cargar módulos.
- Convive con `arquitecturabase-vue3` (SPA Vue 3), `arquitectura-base-nodejs` (Express), `arquitecturabase-nestjs-job`.

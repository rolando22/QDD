# skyin-auth-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **autenticación del portal SKYIN** (backoffice). Librería Vue embebible
que resuelve el login/autorización de los usuarios internos del portal de
backoffice, contra el servicio de auth cloud. Es la puerta de entrada de la suite
SKYIN.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el shell/portal SKYIN (monta este módulo para autenticar)
- **Llamo a** (vía `api/`): `sky-auth` / `sky-auth-requests` (servicio de autorización cloud de Sky)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-auth` |

---

## Estructura principal

```
src/
├── auth-module.vue           # login del portal SKYIN
├── api/
│   ├── sky-auth.ts · sky-auth-requests.ts
```

---

## Flujo principal

```
1. El portal SKYIN monta @skyairline/skyin-auth
2. auth-module → login del usuario interno
3. api/sky-auth → valida contra el auth cloud de Sky
4. Habilita el acceso a los demás módulos SKYIN
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Es el **gate de auth** de la suite SKYIN; el resto de módulos asumen sesión autenticada.
- Equivalente interno de `util-login-api` (auth del frontend cliente), pero para backoffice.

# sky-login-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **login embebible** (`@skyairline/sky-login`). Librería Vue que expone el
componente de inicio de sesión —formulario + login social (redes)— para que los
portales lo integren. Es una pieza reutilizable de autenticación de cara al cliente.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: portales que embeben el login (retail/corporativo)
- **Backend**: `sky-login-bff` / `accounts-ms` (ver [flujo-autenticacion.md](../../../flujos/flujo-autenticacion.md))

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| Empaquetado | Librería (module) |
| Package name | `@skyairline/sky-login` |

---

## Estructura principal

```
src/
├── sky-login-module.vue          # componente de login
├── components/
│   ├── social-network-buttons.vue  # login social (redes)
│   ├── input.vue
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Login | Formulario email/contraseña (`sky-login-module`) |
| Social | Botones de redes (`social-network-buttons`) |

---

## Flujo principal

```
1. Un portal embebe @skyairline/sky-login
2. sky-login-module → formulario de login (+ social)
3. Autentica contra sky-login-bff / accounts-ms
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Login **embebible** (module), distinto de `app-sky-login` (MFE single-spa) — misma función, distinto empaquetado. Ver [flujo-autenticacion.md](../../../flujos/flujo-autenticacion.md).

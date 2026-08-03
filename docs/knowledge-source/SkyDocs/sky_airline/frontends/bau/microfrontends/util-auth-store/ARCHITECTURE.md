# util-auth-store
> Versión: 1.24.0 | Última actualización: 07-07-2026

**Store compartido de autenticación** (BAU). Módulo utility single-spa que expone
un store Pinia (`baseStore`) con el token de sesión y servicios de infraestructura
para verificar el JWT, consultar reservas/órdenes y secciones. Centraliza el
estado de auth y las llamadas de sesión para que los MFEs del canal lo compartan
en runtime.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: MFEs del canal BAU vía import-map (`@sky/util-auth-store`)
- **Llamo a**: Auth API (`AUTH_API_URL`, `/auth/verify-jwt`), Order/Reservation API (`ORDER_COMMON_API_URL`), Section service
- **Persistencia**: `pinia-plugin-persist` (token sobrevive recargas)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Estado | Pinia (+ `pinia-plugin-persist`) |
| HTTP | Axios (instancias por API) |
| Package name | `@sky/util-auth-store` |

---

## Estructura principal

```
src/
├── sky-util-auth-store.ts / main.ts     # entrypoint del módulo
├── store/index.ts                        # UseBaseStore('baseStore') → { token }
├── infraestructure/
│   ├── index.ts
│   └── service/
│       ├── authService.ts        # axios (AUTH_API_URL) → POST /auth/verify-jwt
│       ├── orderService.ts       # axios (ORDER_COMMON_API_URL) → reservas/órdenes
│       └── sectionService.ts     # secciones
├── utils/storage.ts                      # persistencia del token
└── types/store.ts
```

---

## Store: `UseBaseStore('baseStore')`

| Aspecto | Detalle |
|---------|---------|
| Estado | `token: string` (`IBaseStore`) |
| Actions | set/clear token (reset a `token: ""`) |
| Persistencia | `pinia-plugin-persist` + `utils/storage.ts` |

## Servicios de infraestructura

| Servicio | API (env) | Uso |
|----------|-----------|-----|
| `authService` | `AUTH_API_URL` → `POST /auth/verify-jwt` | Verifica el JWT de sesión |
| `orderService` | `ORDER_COMMON_API_URL` | Consulta reservas/órdenes |
| `sectionService` | (config) | Secciones del portal |

---

## Flujo principal

```
1. Un MFE hace System.import("@sky/util-auth-store")
2. UseBaseStore('baseStore') → lee el token (persistido)
3. authService.verifyJwt(token) valida la sesión contra AUTH_API_URL
4. orderService / sectionService resuelven datos de sesión (reservas, secciones)
5. El token compartido queda disponible para todos los MFEs del canal
```

---

## Variables de entorno

```
AUTH_API_URL           # verificación de JWT (/auth/verify-jwt)
ORDER_COMMON_API_URL   # reservas / órdenes
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Store single-spa compartido: a diferencia de `lib-auth` (backend), este es el estado de auth del **frontend** (token + verificación de sesión).
- El store se llama `baseStore` internamente.

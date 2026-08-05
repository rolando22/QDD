# lib-sky-client
> Versión: (`@skyairline/lib-sky-client`) | Última actualización: 14-07-2026

Librería **cliente HTTP compartida** de Sky. Envuelve **Axios** para estandarizar las llamadas entre microservicios: inyecta un **tracking-id** (interceptor de trazabilidad distribuida) y resuelve la **autenticación** obteniendo/renovando el token contra el servicio de auth (`/v1/auth`). Es la base de los `http_client` del ecosistema, para no reimplementar auth + tracing en cada MS.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Consumida por (npm)**: microservicios que llaman a otros servicios Sky por HTTP.
- **Depende de**: servicio de auth (`/v1/auth`) para obtener el token.
- **No tiene runtime propio**: es una librería (sin servidor, sin DB).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Lenguaje | **TypeScript** (compila a `dist/`) |
| HTTP | **Axios** 1.7 |
| Distribución | paquete npm `@skyairline/lib-sky-client` (`main: dist/index.js`) |

---

## Contrato exportado (`src/main`)

| Export | Función |
|--------|---------|
| `interceptor/tracking-id` | Interceptor que agrega un tracking-id a cada request (tracing distribuido) |
| `service/get-token` | Obtención/renovación del token de auth (`/v1/auth`) |
| cliente Axios preconfigurado | Instancia con interceptores + auth listos |

---

## Cómo usar

```ts
import { /* cliente */ } from '@skyairline/lib-sky-client';
// crea requests con tracking-id + token inyectados automáticamente
```

---

## Notas especiales

- **Estandariza tracing + auth**: un cambio aquí afecta a todos los MS que la usan → versionar con cuidado.
- **Tracking-id**: clave para la observabilidad (correlación de logs/trazas entre servicios).
- Sin runtime: se propaga por dependencia npm, no por red.

# sabre-session-manager-client
> Versión: 1.1.8 | Última actualización: 07-07-2026

**Librería cliente para el manejo de sesiones de Sabre** (`@skyairline/sabre-session-manager-client`).
Encapsula la comunicación con Sabre DC (Digital Connect) gestionando el ciclo de
sesión/contexto de forma transparente: provee clientes HTTP con interceptores que
inyectan y mantienen el "session object context", de modo que los microservicios
que consumen Sabre no tengan que administrar tokens/sesiones a mano.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: microservicios que integran con Sabre DC (búsqueda, reservas, pasajero) — evitan gestionar la sesión Sabre por su cuenta
- **Envuelve**: Sabre DC (Digital Connect) + un servicio de "session object context"
- **No tiene estado propio**: es una librería (clientes HTTP + interceptores)

---

## Stack

- Runtime: librería TypeScript (axios como base HTTP)
- Testing: `axios-mock-adapter`, `jest-mock-axios`
- Package name: `@skyairline/sabre-session-manager-client`

---

## Estructura / API pública

```
src/main/
├── index.ts
└── clients/
    ├── sabre-dc-client.ts                 # cliente Sabre DC (sin contexto)
    ├── sabre-dc-client-with-context.ts    # cliente Sabre DC con manejo de sesión/contexto
    ├── session-object-context/
    │   └── session-object-context.client.ts  # gestiona el session object context
    └── interceptors/
        ├── request-interceptor.ts / request-with-context-interceptor.ts
        ├── response-interceptor.ts / response-with-context-interceptor.ts
        └── interceptor.helper.ts
```

| Export | Qué provee |
|--------|-----------|
| `SabreDcClient` | Cliente HTTP a Sabre DC (uso directo) |
| `SabreDcClientWithContext` | Igual pero mantiene sesión/contexto automáticamente |
| `SessionObjectContextClient` | Gestiona el session object context (obtener/renovar) |
| Interceptores | Inyectan credenciales/contexto en request y propagan el contexto en response |

---

## Cómo funciona

1. El MS instancia `SabreDcClientWithContext`.
2. El **request interceptor** inyecta el session object context (token/sesión) en cada llamada.
3. El **response interceptor** captura y actualiza el contexto devuelto por Sabre.
4. Si la sesión expira, `SessionObjectContextClient` la renueva de forma transparente.
5. El MS solo hace la llamada de negocio; la sesión Sabre se maneja sola.

---

## Setup local

```bash
npm install
npm run build
npm test
```

---

## Notas especiales

- Existe también `sabre-session-manager-cron-job` (job que administra/limpia sesiones): esta librería es el **cliente** que las consume.
- Centraliza el manejo de sesión Sabre → evita que cada MS reimplemente la lógica de tokens/contexto DC.

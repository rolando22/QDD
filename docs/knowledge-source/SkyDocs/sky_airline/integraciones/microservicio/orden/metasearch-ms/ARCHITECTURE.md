# metasearch-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **metasearch**. Responde a las búsquedas de metabuscadores (Google
Flights, Kayak, Skyscanner, etc.) consultando disponibilidad/tarifas en Sabre, para que
esos agregadores muestren los vuelos de Sky. Es la puerta de Sky hacia los metabuscadores.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: metabuscadores externos (a través del gateway)
- **Llamo a**: Sabre (`sabre.client`)

---

## Stack
- Node.js + NestJS · Integración Sabre · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `meta-search` | Búsqueda de disponibilidad/tarifas para metabuscadores |

---

## Flujo principal
```
1. Metabuscador → consulta de vuelos
2. meta-search → Sabre → disponibilidad/tarifas
3. devuelve los vuelos de Sky al agregador
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Canal hacia **metabuscadores** (Google Flights, etc.); distinto del shopping del sitio propio.

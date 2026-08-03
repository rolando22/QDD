# sws-passenger-il
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Capa de integración (IL) con Sabre Web Services** para datos de pasajero.
Su función actual es actualizar el **FFN (Frequent Flyer Number)** de un pasajero
en una reserva contra Sabre vía SOAP. Aísla al ecosistema de los detalles del API
SOAP de Sabre para operaciones de pasajero post-compra.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-ffn` (MFE) y flujos MMB que agregan FFN post-compra (HTTP `POST /update-ffn`)
- **Llamo a**: Sabre Web Services (SOAP)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado (uso marginal)
- Mensajería: `@golevelup/nestjs-rabbitmq` (declarado)
- Cache: `@nestjs/cache-manager`
- Integración: Sabre Web Services (SOAP — `xml`)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `UpdateFfnInteractor` | `POST /update-ffn` | Actualiza el FFN del pasajero en la reserva contra Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/update-ffn` | Actualizar Frequent Flyer Number de un pasajero |

---

## Dependencias externas (SOAP)

| Servicio | Config key | Valor QA | Uso |
|----------|-----------|----------|-----|
| Sabre Web Services | (`uri`) | `https://webservices.cert.platform.sabre.com/H2` | Actualización de FFN (SOAP, vía `sabre.client` + `soapRequest`) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FFN as mmb-ffn (MFE)
    participant IL as sws-passenger-il
    participant SAB as Sabre Web Services (SOAP)

    FFN->>IL: POST /update-ffn (reserva + pasajero + FFN)
    IL->>SAB: sesión + update passenger FFN (SOAP)
    SAB-->>IL: confirmación
    IL-->>FFN: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-passenger-il.yml`

---

## Notas especiales

- **IL = Integration Layer**: solo aísla el SOAP de Sabre; sin lógica de negocio propia.
- Superficie mínima (un endpoint); pensado para crecer con más operaciones de pasajero.

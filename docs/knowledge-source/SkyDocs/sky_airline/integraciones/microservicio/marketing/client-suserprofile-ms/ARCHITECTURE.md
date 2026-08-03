# client-suserprofile-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **super perfil de cliente (loyalty)**. Provee el perfil consolidado del socio para backoffice/loyalty: valida existencia de identificación, decodifica tokens (Firebase/Sky), obfusca datos sensibles y expone el pasajero. Es el 'super profile' referenciado por varios servicios de wallet/loyalty.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: wallet, loyalty, backoffice (HTTP `v1/loyalty/profile`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `passenger` | Perfil del pasajero |
| `identificationExists` | ¿Existe la identificación? |
| `skyTokenDecoded` / `firebaseTokenDecoded` | Decodifica tokens |
| `obfuscate` | Obfusca datos sensibles |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- 'Super profile' del cliente (loyalty); referenciado como `super-user-profile`/`super-user-profile-ms` por wallet/compensación.

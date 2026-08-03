# app-business-management
> Versión: 1.6.0 | Última actualización: 14-07-2026

Microfrontend de **administración de la cuenta empresa** en el portal Business/Corporativo de Sky. Permite al administrador de la empresa gestionar sus **centros de costo**, **sucursales (branch offices)**, **documentos** y el **registro/alta de usuarios** delegados. Es uno de los MFEs `app-business-*` que el shell del portal empresas monta tras el login.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal empresas (single-spa), tras `app-business-login`.
- **Yo llamo (HTTP)** — vía APIM (`VUE_APP_API_BASEURL`, subscription key):
  - `business-management` (`VUE_APP_BUSINESS_MANAGEMENT_BASEURL`) — gestión general
  - `business-client` (`VUE_APP_...`) — datos de la empresa
  - `branchoffice-client` (`VUE_APP_BUSINESS_BRANCHOFFICE_BASEURL`) — sucursales
  - `business-documents-client` (`VUE_APP_BUSINESS_DOICUMENTS_BASEURL`) — documentos
  - `business-users-client` (`VUE_APP_BUSINESS_USERS_BASEURL`) — usuarios
  - `business-login-client` (`VUE_APP_BUSINESS_LOGIN_BASEURL`) — sesión

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-business-management`, import-map) |
| HTTP | Axios (un cliente por servicio en `src/api/*-client/`) vía APIM |
| Build | vue-cli-service |

---

## Estructura principal

```
src/
├── api/
│   ├── business-client/          # empresa
│   ├── branchoffice-client/      # sucursales
│   ├── business-documents-client/# documentos
│   ├── business-users-client/    # usuarios
│   └── business-login-client/    # sesión
├── components/
│   ├── CostCentersDrawer/        # centros de costo
│   ├── DocumentComponent/ · DocumentModal/  # documentos
│   └── UsersRegisterDrawer/      # alta de usuarios
└── views/
```

---

## Flujo principal

```
1. Shell monta el MFE tras login (app-business-login)
2. Admin gestiona centros de costo (CostCentersDrawer) → business-management
3. Administra sucursales → branchoffice-client
4. Sube/consulta documentos → business-documents-client
5. Registra usuarios delegados (UsersRegisterDrawer) → business-users-client
```

---

## Notas especiales

- **Foco real**: centros de costo, sucursales, documentos y registro de usuarios (más específico que "empresa/usuarios/convenios" del doc previo).
- **Multi-cliente APIM**: un axios-client por servicio con subscription key.
- Parte de la familia `app-business-*` (login, navbar, header, management, passengers).

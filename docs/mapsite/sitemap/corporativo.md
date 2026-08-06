# Corporativo / B2B — portal de empresas

- **Root-config**: `root-business`
- **Layout**: `root-business/src/microfrontend-layout.html`
- **Prefijo**: `/es/<país>` — **rutas duplicadas literalmente para `chile` y `peru`**
- **Sin `:language`/`:homeMarket` dinámicos**: acá los segmentos están hardcodeados

Portal donde las empresas cliente compran y administran sus viajes corporativos.
Es el único portal cuyo layout declara el árbol dos veces, una por país.

---

## Redirecciones

```
/           → /es/chile/login
/es         → /es/chile/login
/chile      → /es/chile/login
/es/chile   → /es/chile/login
/en         → /es/chile/login
/peru       → /es/peru/login
/es/peru    → /es/peru/login
```

Entrar al portal sin ruta siempre termina en el login de Chile.

---

## Árbol (idéntico bajo `/es/chile` y `/es/peru`)

```
[siempre activo, fuera de toda ruta]
├── @skyairline/app-business-header ...................... app-business-header
└── @sky/app-retail-footer .............................. —

/es/{chile|peru}
│
├── AUTENTICACIÓN
│   ├── /login (exact) .......... @skyairline/app-business-login .. app-business-login
│   ├── /login/holding (exact) .. @skyairline/app-business-login .. app-business-login
│   └── /login/update-profile (exact)  @skyairline/app-business-login  app-business-login
│
├── /home (exact) ── Home autenticada
│   ├── @skyairline/app-business-navbar ................. app-business-navbar
│   └── @skyairline/app-business-home ................... app-business-home
│
├── /management ─── Gestión de la empresa (usuarios, sucursales, config)
│   ├── @skyairline/app-business-navbar ................. app-business-navbar
│   └── @skyairline/app-business-management ............. app-business-management
│
├── /my-travels ─── Viajes de la empresa
│   ├── @skyairline/app-business-navbar ................. app-business-navbar
│   └── @skyairline/app-business-travels ................ app-business-travels
│
├── /frequent-passengers ── Libreta de pasajeros frecuentes
│   ├── @skyairline/app-business-navbar ................. app-business-navbar
│   └── @skyairline/app-business-passengers ............. app-business-passengers
│
├── /checkout (exact) ── Pago corporativo
│   └── @skyairline/app-retail-payment-process ......... app-retail-payment-process
│       (+ hueco reservado para el carrito, aún sin MFE montado)
│
├── /booking ────── Confirmación de compra
│   └── @skyairline/purchase-confirmation-mfe ........... app-reservation-order
│
└── (default) ..... @skyairline/app-page-error .......... error-page-hive
```

Además hay dos `<route default>` de nivel superior (uno dentro de `/es`, otro en la raíz) que
también montan `app-page-error`: cualquier país o prefijo no contemplado cae en la página de error.

---

## Notas

- **El carrito no está montado**: en `/checkout` el layout tiene un `div.shopping-cart` con el
  comentario `... aqui irá el carrito de compras ...`. Es un hueco pendiente, no un MFE.
- **La búsqueda y selección de vuelo no viven acá**: el flujo de compra corporativo reutiliza el
  root de venta (`initial-sale`), que monta `app-business-header` de forma permanente justamente
  para soportar el contexto corporativo. Este root cubre login, gestión y el cierre de la compra.
- `app-business-navbar` se monta en cada ruta interna, no globalmente: el login y el checkout
  quedan sin navbar a propósito.
- Agregar un país nuevo obliga a **duplicar el bloque completo** en el layout.

## MFEs y librerías del canal sin ruta propia

| Repo | Rol |
|------|-----|
| `util-business-store` | Estado compartido del canal corporativo |
| `util-business-common` | Utilidades comunes B2B |
| `util-business-events` | Bus de eventos entre MFEs corporativos |
| `root-business-feature-flags` | Feature flags del canal |
| `app-landing-charter` | Landing de vuelos charter |
| `app-skyin-business-management` | Gestión de empresas desde el backoffice SKYIN |
| `app-skyin-refunds` | Devoluciones corporativas desde SKYIN |
| `sky-corporate` | Sitio corporativo (fuera de este root) |
| `portal-backoffice-perucompras` | Backoffice de PerúCompras (Mercado Público PE) |

## Relación con Mercado Público

`root-public-market` reutiliza `app-business-navbar`, `app-business-management` y
`app-business-travels` — las mismas pantallas de gestión, con otro header y otra home.
Ver [mercado-publico.md](mercado-publico.md).

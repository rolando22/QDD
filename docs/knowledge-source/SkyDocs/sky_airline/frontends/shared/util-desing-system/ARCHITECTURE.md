# util-desing-system
> Versión: 1.30.0 | Última actualización: 07-07-2026

**Wrapper single-spa del Design System.** Es un módulo utility que re-exporta la
librería `@skyairline/designsystem` e inyecta su CSS, para exponerla como un
módulo cargable vía import-map/SystemJS en el ecosistema single-spa. Permite que
los MFEs consuman los componentes del design system como una dependencia
compartida en runtime (en vez de bundlearla en cada MFE).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Envuelve a**: `@skyairline/designsystem` (ver su `ARCHITECTURE.md`)
- **Me consumen**: los MFEs vía import-map (`@skyairline/util-desing-system`), evitando duplicar el design system en cada bundle
- **No tiene lógica propia**: solo re-export + CSS

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Sirve | nginx (`nginx.conf`) — se despliega como asset estático |
| Package name | `@skyairline/util-desing-system` |

---

## Contenido

```
src/skyairline-util-desing-system.ts   # todo el módulo:
    export * from "skyairline/designsystem";
    import  "skyairline/designsystem/dist/@skyairline/designsystem.css";
dist/    # bundle compilado servido por nginx
```

Es, literalmente, un **barrel + import de CSS**: reexporta todos los componentes del design system y carga sus estilos.

---

## Flujo principal

```
1. El import-map del shell apunta @skyairline/util-desing-system a este bundle (nginx)
2. Un MFE hace System.import("@skyairline/util-desing-system")
3. Obtiene todos los componentes de @skyairline/designsystem + su CSS ya inyectado
4. Design system compartido en runtime entre todos los MFEs
```

---

## Setup local

```bash
npm install
npm run build     # genera dist/ servido por nginx
```

Variables: `.env.qa` / `.env.stage` / `.env.production`

---

## Notas especiales

- **No confundir** con `designsystem`: aquel es la librería de componentes real; este es solo su envoltorio single-spa para carga compartida en runtime.
- El typo "desing" (por "design") es parte del nombre real del repo/paquete.
- Acoplado 1:1 a la versión de `designsystem` que reexporta.

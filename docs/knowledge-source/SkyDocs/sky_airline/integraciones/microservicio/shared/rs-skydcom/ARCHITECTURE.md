# rs-skydcom
> Versión: (Flask/Python 3.7) | Última actualización: 14-07-2026

Microservicio **RS-SKYDCOM** (Python/Flask) que integra con el sistema de reservas **Radixx** (`sky.res.radixxhost.com`) para alimentar procesos de **preflight** y **tarifa cero**, diferenciados por país (**CL** y **PE**). Hace login y scraping/consultas contra Radixx (p. ej. `GetFlightStatus`) para obtener datos de vuelos y armar la información que consume la reportería/notificaciones (preflight, zero-fare) del ecosistema.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Fuente externa**: **Radixx** (`https://sky.res.radixxhost.com`) — login (`/Login`, `/Login/Do`) y flight status (`/FlightStatus/GetFlightStatus`), vía `requests` con HTTPBasicAuth.
- **Alimenta**: procesos de **preflight** y **tarifa cero** por país (relacionado con `ancillaries-notifications-job`).
- **Localización**: `.locales` (contenido por país).

---

---

## Stack

- Runtime: **Python 3.7 + Flask** (`main.py`)
- Integración: **Radixx** (HTTP scraping/API, `requests` + HTTPBasicAuth, sesión)
- Localización: `.locales` (CL/PE)

---

## Scripts / módulos principales

| Script | Función |
|--------|---------|
| `preflight_cl.py` · `preflight_pe.py` | Datos de preflight por país |
| `tarifa_zero_cl.py` · `tarifa_zero_pe.py` | Cálculo/armado de tarifa cero por país |
| `main.py` | Bootstrap Flask |

---

## Flujo principal

```
1. Login a Radixx (sesión con HTTPBasicAuth)
2. Consulta flight status / datos del vuelo
3. Arma la info de preflight / tarifa cero según país (CL/PE)
4. La expone/entrega para notificaciones/reportería
```

---

## Notas especiales

- **Corrige el doc previo**: no genera boarding passes; **integra con Radixx** para preflight + tarifa cero por país. (El boarding pass/Apple Wallet lo hace `app-external-wallets-ms`.)
- **Scraping de Radixx**: frágil ante cambios del portal; credenciales en config (secreto).
- **Python 3.7** (EOL): candidato a actualización. Relacionado con `ancillaries-notifications-job` (preflight/zero-fare).

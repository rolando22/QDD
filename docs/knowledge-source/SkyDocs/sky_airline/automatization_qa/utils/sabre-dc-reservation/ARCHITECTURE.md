# sabre-dc-reservation
> Versión: scripts Python (QA util) | Última actualización: 14-07-2026

Herramienta de **QA** para **generar reservas de Sabre (Digital Connect) rápidamente**. Es un conjunto de scripts Python que crean PNRs de prueba en Sabre — nacionales, internacionales, Miami, offload, casos especiales y full-flight — e incluso ejecutan check-in, para armar data de prueba del canal Sabre sin hacerlo a mano. No es un servicio productivo: acelera el testing/QA.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Genera reservas en**: **Sabre (Digital Connect)** vía HTTP (`requests`), usando `config.yaml`.
- **Uso**: crear PNRs de prueba (1 ADT) para QA / automatización, y hacer check-in / supervisar.
- No expone API ni consume microservicios internos: llama directo a Sabre.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Lenguaje | **Python 3** (`requests`) |
| Config | `config.yaml` |
| Utilidades | `utils.py` (`book_flight`), `service_utils.py` (`do_check_in`, `supervise`), `utils_miami.py` |

---

## Scripts principales

| Script | Genera |
|--------|--------|
| `create-reservation.py` | Reserva base (1 ADT) |
| `create-dom-cases.py` | Casos domésticos |
| `create-inter-cases.py` | Casos internacionales |
| `create-miami-cases.py` | Casos Miami |
| `create-offload-cases.py` | Casos de offload |
| `create-special-cases-reservation.py` | Casos especiales |
| `full-flight.py` | Llenar un vuelo completo |

---

## Uso

```bash
pip3 install requests
python3 create-inter-cases.py   # (o agregar el repo al PATH y correr el script directo)
```

---

## Notas especiales

- **Utilidad de QA, no runtime**: su valor es generar data de prueba en Sabre rápido. Limitación conocida (README): sólo genera reservas de **1 ADT**.
- Depende de credenciales/entorno Sabre en `config.yaml` — tratar como secreto.

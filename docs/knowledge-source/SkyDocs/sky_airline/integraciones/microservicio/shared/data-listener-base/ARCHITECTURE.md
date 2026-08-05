# data-listener-base
> Versión: plantilla Python | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para **listeners/consumers de RabbitMQ en Python** ("Proyecto base para listeners de rabbit"). No es un servicio productivo: es el scaffold del que parten los jobs listeners/extractores Python de Sky (familia `*-extractor-job`: `ink-extractor-job`, `pdc-extractor-job`, `ink-sr-extractor-job`). Provee el esqueleto de un consumer de RabbitMQ con almacenamiento y configuración.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos listeners/consumers Python de RabbitMQ.
- **No tiene** lógica de negocio propia; trae el consumer y el storage genéricos.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Lenguaje | **Python 3** (`requirements.txt`) |
| Mensajería | **RabbitMQ** (consumer) |
| Estructura | `core/consumer.py`, `core/storage`, `core/config.py`, `main.py` |

---

## Estructura de referencia

```
main.py              # bootstrap del listener
core/
├── consumer.py      # consumer de RabbitMQ (suscripción + handler)
├── storage/         # persistencia (Mongo/Redis según se implemente)
├── config.py        # configuración por entorno (.env)
└── utils.py
```

Convención que replican los extractores Python: `core/consumer.py` se suscribe a una cola/exchange y procesa mensajes; `core/storage` persiste; `main.py` arranca.

---

## Cómo usar

```bash
pip3 install -r requirements.txt
python3 main.py
# Implementar el handler del consumer en core/consumer.py
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: base común de los listeners/extractores Python (`ink-*`, `pdc-*`).
- Contraparte Node de esta idea: los `*-subscriber`/`Events Bus` de `arquitectura-base-nodejs`.

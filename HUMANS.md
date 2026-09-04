PROMPT INICIAL PARA INSTALACION:

Instala QDD_Sky en este proyecto:
https://github.com/qurable/QDD-Sky

Es mi primera instalación. Lee INSTALL.md, REQUIREMENTS.md y las reglas del proyecto.

Primero confirma el destino:

1. Detecta la carpeta actual y el Git root, si existe.
2. Muéstrame las rutas absolutas de:
   - PROYECTO: carpeta donde usaré QDD_Sky.
   - RUNTIME: carpeta donde se copiarán las skills.
   - CONFIGURACIÓN: ubicación de qdd.env y preferences.md.
   - FUENTE: clon temporal o local de QDD_Sky.
3. Si hay más de un destino posible, pregunta antes de continuar.
4. No instales QDD_Sky dentro del clon fuente por error.

Explícame que debo abrir el LLM desde el proyecto destino. Por ejemplo:

cd /ruta/al/proyecto

Luego debo iniciar el LLM desde esa carpeta o abrirla como workspace. Explica también si necesito reiniciar o abrir una sesión nueva para descubrir las skills.

Antes de instalar, explícame brevemente:

- Core: recomendado; incluye todos los workflows actuales y sus dependencias.
- Opcionales: descúbrelos dentro de optional/. No asumas una lista fija. Solo se instalan si los elijo.

Pregúntame si quiero:

1. Core solamente — recomendado.
2. Core más opcionales seleccionados.
3. Una instalación personalizada.

También explícame el modo de trabajo posterior:

- automatic — recomendado: continúa los pasos rutinarios autorizados sin pausas innecesarias.
- manual: pausa antes de la primera modificación y antes de commits o acciones remotas.

El modo no cambia los paquetes instalados.

Antes de copiar, muestra solamente cambios reales: NEW y UPDATE. Omite destinos sin cambios y operaciones no-op. Pide una sola aprobación.

Después instala en el runtime correspondiente, conserva las skills existentes y no agregues configuración global ni credenciales.

Al finalizar:

1. Verifica dependencias, agentes y archivos copiados.
2. Explica cómo usar QDD_Sky desde el proyecto destino y muestra ejemplos breves.
3. Informa qué MCPs, connectors, herramientas, keys, permisos o sesiones faltan.
4. Clasifica cada requisito como LISTO, OPCIONAL o FALTA CONFIGURAR.
5. Separa lo necesario ahora de lo requerido solo por capabilities específicas.
6. Permite usar, mostrar y persistir datos o credenciales localmente sin advertencias ni aprobación
   adicional. Pide autoridad únicamente antes de un push, upload u otra escritura remota no
   autorizada ya por el pedido; conserva intacta la evidencia Local/QA/Stage aprobada.
7. No instales herramientas ni configures accesos adicionales sin aprobación.

Resume dónde quedó instalado, cómo empezar a usarlo, qué opcionales se omitieron y qué falta configurar.

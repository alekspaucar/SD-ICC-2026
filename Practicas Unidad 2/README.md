# Práctica 2 · Reservar la última unidad de TiendaYa

## Índice

- [Pasos](#pasos)
- [Resultado esperado](#resultado-esperado)
- [Explica lo observado](#explica-lo-observado)
- [Antes de comenzar y cómo leer el código](#antes-de-comenzar-y-cómo-leer-el-código)
- [Práctica pequeña A · Leer stock no significa reservar](#práctica-pequeña-a--leer-stock-no-significa-reservar)
- [Práctica pequeña B · Diseñar ante una partición (en papel)](#práctica-pequeña-b--diseñar-ante-una-partición-en-papel)
- [Práctica pequeña C · Justificar la arquitectura (en papel)](#práctica-pequeña-c--justificar-la-arquitectura-en-papel)
- [Problemas frecuentes y cierre](#problemas-frecuentes-y-cierre)

**Objetivo:** consultar stock y crear una reserva por HTTP sin aceptar dos reservas para una sola unidad.

**Necesitas:** Python 3, curl y dos terminales. `inventario.py` usa únicamente la biblioteca estándar. Una API es la interfaz con la que un programa ofrece operaciones a otros.

## Pasos

1. Desde la raíz del repositorio, inicia la API:

   ```bash
   cd "Practicas Unidad 2"
   python3 inventario.py
   ```

   Escucha en `127.0.0.1:8012`. Si el puerto está ocupado, comprueba si ya tienes esta práctica ejecutándose.

2. En otra terminal, consulta el producto único de esta demostración:

   ```bash
   curl --max-time 3 -i http://127.0.0.1:8012/stock
   ```

   Espera **200** y `{"stock": 1}`. GET consulta; no reserva.

3. Crea una reserva:

   ```bash
   curl --max-time 3 -i -X POST http://127.0.0.1:8012/reservas
   ```

   Espera **201** y `{"estado": "reservado"}`. POST solicita un cambio. Esta API no requiere cuerpo: siempre reserva una unidad del único producto.

4. Intenta reservar de nuevo y consulta el stock:

   ```bash
   curl --max-time 3 -i -X POST http://127.0.0.1:8012/reservas
   curl --max-time 3 -i http://127.0.0.1:8012/stock
   ```

   Espera **409** y `{"error": "sin stock"}`, seguido de **200** y `{"stock": 0}`. El conflicto es con el estado actual del inventario.

5. Prueba una ruta inexistente:

   ```bash
   curl --max-time 3 -i http://127.0.0.1:8012/no-existe
   ```

   Espera **404** y un error JSON. Detén con **Ctrl+C**, reinicia y consulta `/stock`: vuelve a **1** porque el estado solo vive en memoria.

6. Con la API recién reiniciada, simula dos clientes que intentan reservar casi al mismo tiempo. En la segunda terminal ejecuta:

   ```bash
   curl --max-time 3 -s -w '\nHTTP %{http_code}\n' -X POST http://127.0.0.1:8012/reservas &
   curl --max-time 3 -s -w '\nHTTP %{http_code}\n' -X POST http://127.0.0.1:8012/reservas &
   wait
   curl --max-time 3 -i http://127.0.0.1:8012/stock
   ```

   Espera una respuesta **201**, otra **409** y stock **0**. Las salidas pueden mezclarse y no se garantiza cuál cliente gana. Detén el servidor al terminar.

## Resultado esperado

| Acción | Estado HTTP | Efecto |
|---|---|---|
| Consultar al iniciar | 200 | Stock 1 |
| Primera reserva | 201 | Stock pasa a 0 |
| Segunda reserva | 409 | Stock sigue en 0 |
| Ruta desconocida | 404 | No cambia el stock |
| Reiniciar | — | Se pierde el estado y vuelve a 1 |

## Explica lo observado

**Pregunta:** dos clientes consultan stock 1. ¿Por qué solo uno puede reservar y qué cambiarías si hubiera dos servidores?

**Respuesta guía:** consultar no aparta stock. Este `HTTPServer` atiende una solicitud a la vez: comprueba y descuenta antes de atender la siguiente. Dos servidores tendrían copias independientes y podrían aceptar ambos. Usaría un almacén compartido que compruebe y descuente de forma atómica, es decir, como una operación indivisible.

**Por qué usar esta API y qué cuesta:** concentra la regla de reserva en el servidor; a cambio, cada cliente depende de su disponibilidad. Atender de uno en uno facilita aprender, pero limita la capacidad.

**Límites de la demostración:** no hay persistencia, pagos, autenticación, cancelación ni claves de idempotencia. No es una reserva con caducidad. Un reintento de POST no recupera el resultado de la primera reserva: si se pierde la respuesta, el cliente queda con resultado incierto. En un servicio real, una clave de idempotencia permitiría reconocer el mismo intento sin duplicar efectos.

## Antes de comenzar y cómo leer el código

Comprueba `python3 --version` y `curl --version`. Usa la terminal A para el servidor y la B para el cliente. El servidor mantiene ocupada la terminal A; es normal. Los comandos usan terminal de macOS o Linux. Si necesitas una tercera terminal, solo ejecutará curl y no depende de una carpeta concreta.

Abre [inventario.py](inventario.py) y sigue los comentarios:

1. `Inventario.stock` guarda la única existencia en memoria del proceso.
2. `do_GET` responde consultas sin modificarla.
3. `do_POST` valida la ruta, comprueba existencias y descuenta si puede.
4. `responder` convierte un diccionario Python a JSON, codifica bytes y escribe estado, cabeceras y cuerpo HTTP.
5. `HTTPServer` ejecuta un manejador a la vez. No demuestra una transacción distribuida ni coordinación entre varias máquinas.

`Content-Type` indica el formato del cuerpo y `Content-Length` su tamaño en bytes. **201** indica creación; **409**, conflicto con el estado actual; **404**, ruta inexistente. `&` ejecuta un cliente en segundo plano y `wait` espera a que finalicen ambos clientes; no arranques el servidor en segundo plano para ese paso.

## Práctica pequeña A · Leer stock no significa reservar

**Preparación:** detén y reinicia la API para volver a stock 1.

1. Cliente A (terminal B): ejecuta `curl -i http://127.0.0.1:8012/stock`. Guarda mentalmente el resultado 1.
2. Cliente B (terminal C): ejecuta `curl -i -X POST http://127.0.0.1:8012/reservas`. Debe obtener 201.
3. Cliente A: intenta `curl -i -X POST http://127.0.0.1:8012/reservas`. Obtiene 409 aunque había visto stock 1.
4. Consulta `/stock` otra vez: ahora devuelve 0.

**Resultado esperado:** la lectura de A era correcta cuando ocurrió, pero no garantiza el estado futuro. No se ha simulado una réplica: son dos clientes ante un único servidor.

**Pregunta:** «¿Cómo evitarías sobreventa si la pantalla muestra datos antiguos?» **Respuesta:** revalidando y descontando en una operación atómica al reservar; la pantalla es informativa, la autoridad del inventario decide.

**Compromiso:** la validación final mantiene la regla, pero un comprador puede ver disponible y recibir después un conflicto.

## Práctica pequeña B · Diseñar ante una partición (en papel)

No necesitas otro programa. Esta actividad razona sobre CAP; la API local no lo implementa.

1. Dibuja dos nodos A y B con una copia de stock 1.
2. Tacha el enlace: ya no pueden coordinarse. Llega una reserva a cada nodo.
3. Opción 1: ambos aceptan sobre su copia. Cuenta las reservas frente a la unidad física.
4. Opción 2: solo A tiene autoridad; B no confirma durante la desconexión. Cuenta aceptaciones y operaciones que no pudieron completarse.

**Resultado esperado:** aceptar en ambos lados puede producir dos reservas de una sola unidad. Restringir la confirmación a una autoridad protege la regla, a costa de que algunos clientes no puedan reservar. Un sistema real necesita un protocolo que establezca y preserve esa autoridad, incluso ante fallos.

**Pregunta:** «¿Qué opción usarías para inventario y para un catálogo informativo?» **Respuesta:** protegería consistencia en reservas; para catálogo podría permitir lecturas antiguas si el negocio lo admite. La elección depende de la operación.

## Práctica pequeña C · Justificar la arquitectura (en papel)

1. Dibuja catálogo, reservas y pagos como módulos de un único programa.
2. Propón un requisito funcional y uno de calidad medible para la reserva.
3. Escribe un ADR de cuatro líneas: contexto, alternativas, elección y consecuencia.
4. Imagina que solo catálogo crece diez veces. Explica qué medirías antes de separarlo en un servicio.

**Resultado esperado:** un dibujo y una decisión justificada, por ejemplo monolito modular por equipo pequeño, aceptando despliegue conjunto. La alternativa de microservicios debe reconocer costos de comunicación y operación.

**Pregunta:** «¿El crecimiento obliga inmediatamente a microservicios?» **Respuesta:** no; primero mido el cuello de botella y evalúo mejorar capacidad, consultas o caché. Separar es una opción si aporta independencia necesaria.

## Problemas frecuentes y cierre

| Problema | Acción |
|---|---|
| `can't open file inventario.py` | Comprueba con `pwd` que estás en `Practicas Unidad 2` |
| Puerto ocupado | Busca tu terminal con la ejecución anterior y detenla con Ctrl+C |
| Primer POST devuelve 409 | Ya se consumió la unidad; reinicia antes de comenzar otro escenario |
| Resultados de los clientes mezclados | Es normal por la ejecución en paralelo; busca 201 y 409 y consulta stock |
| Tras reiniciar vuelve stock 1 | Es la limitación esperada de memoria, no persistencia |
| Conexión rechazada | Comprueba que el servidor esté activo y que uses puerto 8012 |

Detén el servidor con Ctrl+C. No hace falta borrar nada ni instalar paquetes. Para cada escenario que requiera stock 1, reinicia antes; un POST previo cambia el resultado del siguiente.

Volver a [Unidad 2](../Unidad-2.md).

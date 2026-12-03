# Unidad 2 · Arquitectura y comunicación

**Caso guía:** TiendaYa debe consultar productos, reservar la última unidad y gestionar un pago. La decisión se justifica así: necesidad → elección → costo → comprobación.

## Ruta de estudio y vocabulario inicial

1. Diseñar desde los requisitos y sus riesgos.
2. Entender estilos antes de compararlos.
3. Elegir mecanismos de comunicación según la operación.
4. Mantener datos correctos durante concurrencia y fallos.
5. Integrar decisiones en el caso TiendaYa y validarlas.

Una **arquitectura** organiza las partes del software y sus relaciones. Una **instancia** es una ejecución concreta de un programa. Una **caché** almacena resultados reutilizables durante un tiempo. **Concurrencia** significa que varias operaciones se solapan. Un **componente** es una parte del software con una responsabilidad; un **servicio** ofrece operaciones a otros programas. Un **contrato** define operaciones, datos y errores. **Desplegar** es poner una versión en ejecución. Una **dependencia** es otro componente necesario para una operación. Una **réplica** es una copia del servicio o sus datos. **Stock** significa existencias disponibles.

## Tema 1. Proceso de diseño arquitectónico

### 1.1. Requisitos, restricciones y riesgos

- **Qué es:** un requisito funcional expresa qué hace el sistema; un atributo de calidad expresa cómo debe comportarse. Una restricción limita las soluciones permitidas; un riesgo es algo incierto que puede perjudicar el resultado.
- **Cuándo usarlos:** antes de elegir estilos o tecnologías, para saber qué problema se necesita resolver.
- **Ejemplo:** TiendaYa debe reservar productos (función), sin sobreventa (regla de negocio), con respuesta rápida (calidad), usando el proveedor de pagos contratado (restricción). Una respuesta de pago perdida es un riesgo.
- **Ventajas:** hacen comprobables las decisiones y evitan añadir complejidad sin necesidad.
- **Compromisos:** obtener requisitos toma tiempo y pueden cambiar; priorizarlos implica posponer otros deseos.
- **Pregunta:** «¿Dividir la aplicación en procesos es un requisito funcional?» **Respuesta:** no; normalmente es una decisión de diseño que debe justificarse mediante necesidades. Puede ser una restricción si viene impuesta explícitamente.

### 1.2. Atributos de calidad medibles

Un **percentil 95 (p95)** de dos segundos significa que al menos el 95 % de observaciones no supera ese tiempo. Un escenario de calidad precisa contexto, estímulo, respuesta y medida. Los siguientes valores son metas didácticas propuestas, no mediciones del sistema.

| Atributo: qué significa | Escenario TiendaYa y cuándo importa | Ventaja y compromiso | Pregunta → respuesta justificada |
|---|---|---|---|
| Rendimiento: tiempo y cantidad de trabajo atendido | 100 clientes concurrentes consultan; p95 menor de 2 s | Mejora experiencia; cachés y capacidad cuestan | ¿Solo medir el promedio? → No, puede ocultar peticiones lentas. |
| Disponibilidad: poder prestar el servicio | Tras caer una instancia, recuperar consultas en 30 s | Reduce interrupciones; requiere redundancia y recuperación | ¿Una copia garantiza continuidad? → No, hay que detectar el fallo y desviar tráfico. |
| Seguridad: proteger acceso y datos | Una persona sin sesión intenta reservar; se rechaza | Evita accesos indebidos; añade controles y gestión de identidad | ¿Cifrar basta? → No, también necesito autorización, es decir, comprobar permisos. |
| Modificabilidad: facilidad de cambiar | Incorporar otro proveedor de pagos sin cambiar catálogo | Reduce impacto; exige límites claros e interfaces | ¿Separar en módulos ayuda? → Sí, si respetan sus responsabilidades y contratos. |
| Observabilidad: inferir qué ocurre desde señales | Un pedido falla; localizar el paso por su identificador | Facilita diagnóstico; almacenar señales cuesta y exige cuidar datos sensibles | ¿Solo un mensaje “falló”? → No permite distinguir inventario, red y pago. |
| Consistencia de datos: garantías sobre lecturas y cambios | Dos clientes reservan una unidad; se acepta solo uno | Protege inventario; coordinar operaciones limita concurrencia | ¿Más velocidad justifica dos reservas? → No si evitar sobreventa es una regla prioritaria. |

**Pregunta:** «¿Qué atributo priorizarías en una reserva?» **Respuesta:** evitar sobreventa es obligatorio; después fijo metas de tiempo y disponibilidad compatibles con esa regla. No optimizo velocidad a costa de confirmar existencias inexistentes.

**Señales:** un registro o log cuenta eventos; una métrica resume cantidades como errores por minuto; una traza conecta pasos de una petición entre servicios. En TiendaYa, un identificador de pedido permite relacionarlos. Usarlas facilita diagnosticar, a cambio de instrumentación y almacenamiento.

### 1.3. Las cinco fases del diseño

| Fase | Qué produces en TiendaYa | Por qué sirve y qué cuesta |
|---|---|---|
| 1. Comprender el problema | Actores: comprador, administrador, proveedor de pagos; flujo de compra y riesgos | Delimita el alcance; requiere hablar con interesados |
| 2. Priorizar calidad | Evitar sobreventa antes que aceptar siempre reservas | Resuelve conflictos; puede reducir disponibilidad |
| 3. Elegir estilo y justificar | Una aplicación inicial organizada por responsabilidades y un ADR | Conserva el motivo; debe revisarse al cambiar requisitos |
| 4. Definir componentes y contratos | Catálogo, reservas, adaptador de pagos y estados del pedido | Reduce ambigüedad; exige acordar errores y versiones |
| 5. Validar e iterar | Dos reservas concurrentes y simulaciones de fallos | Detecta riesgos; una prueba pequeña no demuestra capacidad de producción |

Un **estilo arquitectónico** es una forma habitual de organizar componentes y relaciones. Un **ADR** es un registro de decisión arquitectónica: contexto, alternativas, elección y consecuencias. Un **adaptador** traduce el contrato propio al de un proveedor.

**Ejemplo de ADR:** “Equipo pequeño y baja carga. Elegimos un programa organizado por responsabilidades frente a varios programas que se comunican por red, para reducir operación; aceptamos desplegar el conjunto. Revisaremos si catálogo necesita escalar independientemente”.

**Pregunta:** «¿Diseñar termina al dibujar componentes?» **Respuesta:** no; debo probar los riesgos y revisar la decisión con resultados. El diagrama comunica una propuesta, no demuestra que funciona.

## Tema 2. Estilos arquitectónicos

### 2.1. Monolito modular

- **Qué es:** una aplicación que se despliega como una unidad, organizada en módulos con responsabilidades y límites claros.
- **Ejemplo:** TiendaYa tiene módulos de catálogo, reservas y pagos dentro del mismo programa.
- **Por qué usarlo:** empezar con despliegue sencillo y llamadas internas fáciles de seguir.
- **Costo:** normalmente se despliega y escala el conjunto; sin disciplina, los módulos se vuelven dependientes entre sí.
- **Pregunta:** «¿Puede tener módulos si se despliega todo junto?» **Respuesta:** Sí; modularidad significa separar responsabilidades, no necesariamente procesos.

### 2.2. Arquitectura en capas

- **Qué es:** separar presentación, lógica de negocio y acceso a datos. Puede aplicarse dentro de un monolito o de un servicio.
- **Ejemplo:** el controlador recibe la reserva, la lógica comprueba stock y la capa de datos lo actualiza.
- **Por qué usarla:** evitar mezclar la interfaz con las reglas del negocio.
- **Costo:** más interfaces y pasos; capas mal definidas pueden convertirse en simples intermediarios.
- **Pregunta:** «¿La interfaz debería descontar stock directamente?» **Respuesta:** No; la regla pertenece a negocio para mantenerla común a todos los clientes.

### 2.3. Microservicios

- **Qué es:** servicios alrededor de capacidades del negocio, con despliegues independientes y comunicación por red.
- **Ejemplo:** catálogo y reservas de TiendaYa funcionan como servicios separados.
- **Por qué usarlos:** escalar o modificar una capacidad sin desplegar toda la aplicación, cuando el equipo puede operarlos.
- **Costo:** fallos remotos, observación de varios procesos y coordinación de datos. Separar servicios no asegura independencia si todos dependen de las mismas tablas.
- **Pregunta:** «¿Los elegirías para un equipo pequeño?» **Respuesta:** Solo si una necesidad concreta compensa el costo de operar y coordinar varios servicios.

### 2.4. SOA

- **Qué es:** arquitectura orientada a servicios: capacidades reutilizables expuestas mediante contratos, frecuente en integración empresarial.
- **Ejemplo:** TiendaYa integra facturación y logística de diferentes proveedores.
- **Por qué usarla:** compartir capacidades entre aplicaciones de una organización.
- **Costo:** acuerdos, versiones y gobierno de contratos. No exige un único protocolo ni un intermediario central.
- **Pregunta:** «¿Cuándo elegirías SOA?» **Respuesta:** Al compartir e integrar capacidades entre aplicaciones empresariales con contratos acordados.

### 2.5. Eventos y serverless

- **Qué es:** un evento comunica un hecho ocurrido; serverless ejecuta código sobre infraestructura administrada por un proveedor. Pueden combinarse, pero son ideas distintas.
- **Ejemplo:** `ReservaCreada` activa el envío de un correo; este podría ejecutarse como una función administrada.
- **Por qué usarlos:** desacoplar tareas posteriores y atender demanda variable.
- **Costo:** eventos duplicados o retrasados; en funciones, límites de ejecución, dependencia del proveedor y posibles arranques en frío, es decir, la espera para preparar una nueva ejecución que aún no estaba activa.
- **Pregunta:** «¿Todo evento necesita una función serverless?» **Respuesta:** No; cualquier consumidor puede procesarlo. Elijo ejecución administrada si demanda y límites encajan.

### 2.6. Elegir un estilo sin mezclar niveles

```text
Monolito modular: un despliegue
┌─────────────────────────────────────┐
│ Catálogo │ Reservas │ Pagos          │  llamadas internas
└─────────────────────────────────────┘

Microservicios: despliegues independientes
[Catálogo] ← red → [Reservas] ← red → [Pagos]
```

Una separación en servicios necesita contratos, manejo de fallos y coordinación de datos. La estructura del dibujo por sí sola no garantiza autonomía.


| Situación | Opción inicial y motivo | Compromiso |
|---|---|---|
| Equipo pequeño, cambios coordinados | Monolito modular: un despliegue y límites internos | Escalado del conjunto |
| Separar interfaz, reglas y datos | Capas: organiza responsabilidades dentro de la aplicación | Más pasos e interfaces |
| Dominios con equipos y ritmos diferentes | Microservicios: despliegue y escalado por capacidad | Operación distribuida y coordinación |
| Integrar aplicaciones empresariales existentes | SOA: capacidades compartidas mediante contratos | Gobierno de contratos |
| Reaccionar a hechos sin bloquear al comprador | Eventos: productores y consumidores independientes | Retrasos y duplicados |
| Tareas breves de demanda irregular | Serverless: ejecución administrada bajo demanda | Límites y dependencia del proveedor |

Las opciones pueden combinarse: un monolito puede usar capas y publicar eventos. **Pregunta:** «¿Capas o microservicios?» **Respuesta:** no son alternativas excluyentes; capas organiza el interior, microservicios divide unidades de despliegue.

## Tema 3. Mecanismos de comunicación

### 3.1. Síncrona y asíncrona

- **Qué es:** en comunicación síncrona el solicitante espera el resultado; en asíncrona continúa y el resultado se procesa después.
- **Ejemplo:** confirmar la reserva exige respuesta inmediata; el correo puede enviarse después.
- **Por qué usarlas:** síncrona para decisiones inmediatas; asíncrona para desacoplar tiempos de trabajo.
- **Costo:** la primera depende de la disponibilidad inmediata del receptor; la segunda exige manejar estados pendientes, errores y duplicados.
- **Pregunta:** «¿Enviarías el correo antes de responder al comprador?» **Respuesta:** No es necesario; lo procesaría después para que su latencia no retrase la confirmación.

### 3.2. API, HTTP y REST

- **Qué es:** una API es la interfaz que ofrece un programa. **JSON** es un formato de texto para intercambiar datos con objetos, listas y valores. HTTP define solicitudes y respuestas; REST organiza una interfaz alrededor de recursos y operaciones uniformes.
- **Ejemplo:** TiendaYa consulta `GET /stock` y crea una reserva con `POST /reservas`.
- **Por qué usarlos:** contratos comprensibles para web y aplicaciones móviles.
- **Costo:** diseñar estados, validaciones y errores. HTTP no impide por sí mismo vender dos veces la última unidad.
- **Pregunta:** «¿Usarías GET para reservar?» **Respuesta:** No; GET consulta sin solicitar cambios de estado. Uso POST y defino su resultado y errores.

### 3.3. GraphQL

- **Qué es:** interfaz donde el cliente solicita campos concretos de un esquema.
- **Ejemplo:** la app pide solo nombre y precio de productos de TiendaYa.
- **Por qué usarlo:** dar flexibilidad a pantallas con necesidades diferentes.
- **Costo:** controlar consultas costosas, permisos por campo y resolución eficiente de datos. Un esquema describe tipos y campos permitidos; una consulta pide datos y una mutación solicita cambios.
- **Pregunta:** «¿Lo usarías para esta API de dos rutas?» **Respuesta:** No hace falta; REST es suficiente y evita añadir control de consultas a un caso simple.

### 3.4. RPC, RMI y gRPC

- **Qué es:** RPC permite invocar operaciones remotas; RMI es un mecanismo de objetos remotos en Java; gRPC usa contratos tipados y suele serializar con Protobuf, un formato binario definido por esquemas.
- **Ejemplo:** reservas llama a `ConsultarPrecio(producto)` en otro servicio.
- **Por qué usarlos:** definir operaciones explícitas y, con gRPC, generar clientes a partir del contrato.
- **Costo:** compatibilidad de esquemas y herramientas; una llamada remota puede fallar o tardar aunque parezca una llamada local.
- **Pregunta:** «¿Una llamada remota equivale a una local?» **Respuesta:** No; puede ejecutarse y perder su respuesta, por eso necesito timeout y control de duplicados.

### 3.5. TCP, UDP y WebSocket

- **Qué es:** TCP ofrece un flujo de bytes fiable y ordenado mientras la conexión funciona; UDP envía datagramas sin garantizar entrega u orden; WebSocket mantiene comunicación bidireccional sobre una conexión.
- **Ejemplo:** TiendaYa usa WebSocket para avisar cambios del estado del pedido; UDP podría servir para telemetría tolerante a pérdidas, no para confirmar reservas sin mecanismos adicionales.
- **Por qué usarlos:** elegir según fiabilidad, interacción y tolerancia a pérdidas.
- **Costo:** TCP requiere delimitar mensajes si diseñas un protocolo propio; UDP obliga a implementar garantías necesarias; WebSocket exige reconexión y mantener conexiones abiertas.
- **Pregunta:** «¿Usarías UDP para confirmar una reserva sin más?» **Respuesta:** No; no garantiza entrega ni orden. Necesitaría garantías adicionales en la aplicación.

### 3.6. Colas y registro de eventos

- **Qué es:** una cola entrega trabajo a consumidores; un registro conserva eventos que pueden releerse. RabbitMQ suele usarse para colas y Kafka para registros particionados.
- **Ejemplo:** repartir correos entre trabajadores o permitir que facturación y analítica lean eventos de pedidos por separado.
- **Por qué usarlos:** absorber picos y desacoplar productores de consumidores.
- **Costo:** operar un intermediario, vigilar retrasos y gestionar duplicados. No hay un orden global automático entre todas las particiones.
- **Pregunta:** «¿Cola de correos o registro histórico?» **Respuesta:** Cola para repartir trabajo; registro para conservar y releer hechos con consumidores independientes.

### 3.7. Comparar mecanismos por necesidad

| Necesidad | Elección razonable | Por qué y cuándo cambiarla |
|---|---|---|
| Consultar recursos desde web y móvil | HTTP con REST | Contrato sencillo; GraphQL si muchas pantallas necesitan combinaciones variables de campos |
| Operaciones internas con esquema estricto | gRPC | Clientes generados; asumir herramientas y compatibilidad del contrato |
| Integrar objetos de aplicaciones Java compatibles | RMI | Encaja en ese entorno; limita interoperabilidad frente a contratos independientes del lenguaje |
| Repartir trabajos pendientes | Cola, por ejemplo RabbitMQ | Un consumidor procesa cada entrega; reconocerla no elimina la necesidad de controlar duplicados |
| Releer historia con consumidores independientes | Registro, por ejemplo Kafka | Conserva eventos; gestionar particiones y retención cuesta |
| Estado del pedido actualizado en ambos sentidos | WebSocket | Evita consultas periódicas; mantener y recuperar conexiones cuesta |
| Protocolo propio con orden y entrega fiable | TCP | Da un flujo de bytes; debes definir mensajes, tiempos de espera y errores |
| Lecturas frecuentes que admiten pérdidas | UDP | Menor mecanismo de transporte; la aplicación debe tolerar o resolver pérdidas |

**No están al mismo nivel:** TCP/UDP transportan datos; HTTP y WebSocket definen intercambios de aplicación; REST es un estilo para diseñar interfaces; un intermediario de mensajes gestiona entregas entre productores y consumidores.

## Tema 4. Datos, concurrencia y CAP

### 4.1. Concurrencia y atomicidad

- **Qué es:** concurrencia es tener operaciones que se solapan; atomicidad permite tratar un cambio como una unidad indivisible.
- **Ejemplo:** queda una unidad y hay dos clientes. Comprobar `stock > 0` y descontar deben formar una sola operación protegida.
- **Por qué usarlas:** aceptar una reserva y rechazar la otra sin stock negativo.
- **Costo:** serialización, bloqueos o conflictos. Un bloqueo dentro de un proceso no coordina varios servidores; para eso se necesita una autoridad compartida con operaciones atómicas.
- **Pregunta:** «¿Dos procesos comparten una variable Python?» **Respuesta:** No; cada proceso tiene su propia memoria. La protección local no coordina servidores separados.

### 4.2. Consistencia y CAP

- **Consistencia linealizable (C):** cada operación parece ocurrir en un único instante entre su inicio y su respuesta, respetando el orden real. Tras completarse una reserva, una consulta posterior no muestra la unidad como libre.
- **Disponibilidad en CAP (A):** toda petición recibida por un nodo que no falla termina con una respuesta válida para la operación; contestar “no puedo reservar” para proteger consistencia no conserva esta garantía. No es lo mismo que un porcentaje de tiempo activo.
- **Tolerancia a particiones (P):** considerar que los mensajes entre grupos de nodos pueden no llegar. La partición es una condición de fallo, no una función que convenga desactivar.
- **Consistencia eventual:** si dejan de llegar cambios y la comunicación se recupera, las copias convergen; no garantiza que una lectura inmediata esté actualizada.

```text
Grupo A: stock 1    X comunicación interrumpida X    Grupo B: stock 1
       ¿quién puede autorizar la única reserva sin duplicarla?
```

| Durante la partición | TiendaYa | Qué se sacrifica |
|---|---|---|
| Priorizar C (decisión CP) | Solo el lado autorizado confirma; el otro rechaza o espera | Disponibilidad de algunas operaciones |
| Priorizar A (decisión AP) | Cada lado responde con su información local | Lecturas pueden estar atrasadas; aceptar cambios exige resolver conflictos |

**Pregunta:** «¿Una copia de stock y un servidor local prueban CAP?» **Respuesta:** no; necesito nodos separados, comunicación que falle y un protocolo de coordinación. La práctica local solo ilustra algunos riesgos de datos desactualizados.
- **Qué es:** consistencia trata las garantías al observar y modificar datos. CAP establece que, durante una partición de red, no se puede garantizar simultáneamente consistencia linealizable y disponibilidad de todas las operaciones. Una partición impide que ciertos nodos se comuniquen.
- **Ejemplo:** TiendaYa rechaza o aplaza reservas si no puede confirmar el stock con la autoridad; el catálogo podría mostrar una copia atrasada si el negocio lo acepta.
- **Por qué usarlo:** decidir qué promesa conservar cuando la red divide el sistema.
- **Costo:** proteger la reserva puede reducir disponibilidad; aceptar información atrasada puede mostrar productos agotados. CAP no significa «elige dos» en cualquier situación.

## Tema 5. Resiliencia y coordinación

**Resiliencia** es la capacidad de limitar el impacto de fallos y recuperar el servicio. Un **timeout** limita cuánto se espera; un **reintento** vuelve a solicitar; la **idempotencia** evita efectos adicionales al repetir una misma operación lógica. Se explican desde cero en [Unidad 1](Unidad-1.md).

| Mecanismo | Ejemplo y cuándo usarlo | Ventaja y compromiso | Pregunta → respuesta |
|---|---|---|---|
| Timeout | Pagos no debe ocupar un trabajador indefinidamente | Libera recursos; deja posible resultado incierto | ¿Timeout equivale a rechazo? → No, debo comprobar el resultado. |
| Reintento con espera creciente y variación aleatoria | Una consulta falla transitoriamente; se reintenta con límite | Puede recuperar; aumenta latencia y carga. La variación evita que todos reintenten juntos | ¿Reintentar todo error? → No, un dato inválido no se arregla repitiéndolo. |
| Idempotencia | Repetir una reserva con la misma clave devuelve su resultado previo | Evita duplicados; exige conservar claves y resultados de forma coordinada | ¿Misma clave con otro producto? → Rechazar por conflicto de contenido. |
| Degradación controlada | Si recomendaciones falla, mostrar productos sin recomendaciones | Mantiene funciones básicas; reduce prestaciones | ¿Inventar éxito del pago? → No, degradar nunca debe violar la regla del negocio. |


### 5.1. Saga y compensación

- **Qué es:** una saga coordina pasos con transacciones locales; si un paso falla, ejecuta acciones de negocio que compensan pasos anteriores.
- **Ejemplo:** reservar stock → intentar pago → liberar la reserva si el pago falla de forma definitiva.
- **Por qué usarla:** coordinar servicios sin una única transacción que abarque todo.
- **Costo:** estados intermedios y compensaciones que también pueden fallar; requiere reintentos y seguimiento. Compensar no equivale a borrar lo ocurrido.
- **Pregunta:** «¿Libero stock inmediatamente tras timeout del pago?» **Respuesta:** No; el pago puede haberse realizado. Primero verifico su estado o mantengo la compra pendiente.

### 5.2. Circuit Breaker y Bulkhead

- **Qué es:** Circuit Breaker deja temporalmente de llamar a una dependencia que falla y luego prueba su recuperación; Bulkhead separa recursos para aislar fallos.
- **Ejemplo:** TiendaYa limita llamadas a Payphone durante una caída y reserva recursos separados para consultar el catálogo.
- **Por qué usarlos:** evitar que una dependencia caída agote todo el sistema.
- **Costo:** configurar umbrales, probar recuperación y mantener capacidad separada; algunas operaciones se rechazan antes de intentarlas.
- **Pregunta:** «¿Cuál elegirías si pagos consume todos los trabajadores?» **Respuesta:** Bulkhead para aislar recursos; Circuit Breaker lo complementa al frenar llamadas a pagos si falla.

**Estados de Circuit Breaker:** cerrado deja pasar y cuenta fallos; abierto rechaza llamadas temporalmente; semiabierto permite unas pocas pruebas. Si recupera, cierra; si falla, vuelve a abrir. Abrir no repara al proveedor. Los umbrales deben medirse para evitar bloquear fallos aislados.

## Tema 6. Integración del caso TiendaYa

### 6.1. Gateway y Service Discovery

- **Qué es:** un Gateway es una entrada que enruta peticiones; Service Discovery localiza las instancias disponibles de un servicio.
- **Ejemplo:** la app entra por el Gateway de TiendaYa, que localiza una instancia de reservas.
- **Por qué usarlos:** simplificar el acceso del cliente y adaptarse a cambios de ubicación.
- **Costo:** más infraestructura y posibles cuellos de botella; información de ubicación desactualizada.
- **Pregunta:** «¿Necesitan los clientes conocer cada servidor?» **Respuesta:** No si hay una entrada estable; descubrimiento ayuda a localizar instancias detrás de ella.

### 6.2. CQRS y datos por servicio

- **Qué es:** CQRS separa los modelos de lectura y escritura; datos por servicio significa que cada servicio controla sus propios datos y los demás acceden por contratos.
- **Ejemplo:** reservas mantiene el stock autorizado y una vista de catálogo se actualiza después para facilitar consultas.
- **Por qué usarlos:** optimizar lecturas y dar autonomía a servicios con necesidades distintas.
- **Costo:** sincronización, posible retraso de las vistas y consultas entre dominios más complejas. CQRS no exige bases diferentes ni almacenar todos los cambios como eventos.
- **Pregunta:** «¿Reservarías usando solo la vista de catálogo?» **Respuesta:** No; puede estar atrasada. La reserva debe comprobarse en la autoridad del stock.

### 6.3. Recorrido completo de una compra

```text
Comprador → entrada de la API → Catálogo: consultar producto
                            → Reservas: comprobar y descontar stock
                            → Pagos: solicitar cobro
                                ├─ aprobado → confirmar pedido → evento → correo
                                ├─ rechazado → liberar reserva
                                └─ resultado incierto → pendiente → consultar estado
```

En el monolito inicial estas responsabilidades son módulos; las flechas internas son llamadas del programa. Si se separan en servicios, las flechas cruzan la red y aparecen fallos parciales. Un Gateway separado solo se añade si aporta una necesidad concreta.

| Decisión | Motivo en TiendaYa | Costo y comprobación |
|---|---|---|
| Reserva sobre una autoridad de stock | Evitar vender dos veces | Limita disponibilidad; probar dos clientes simultáneos |
| Consulta de precio antes de confirmar | Mostrar el importe que se acepta | Depende de la respuesta; medir latencia y versionar el precio aceptado |
| Correo posterior mediante evento | El correo lento no detiene la compra | Puede duplicarse; usar identificador de pedido para deduplicar |
| Pago incierto como pendiente | Un timeout no demuestra rechazo | Requiere consultar al proveedor y conciliar resultados |
| Compensar cuando el pago se rechaza | Recuperar stock retenido | La liberación también puede fallar; reintentar de forma idempotente |
| Aislar recursos de pagos | Proteger consultas si el proveedor cae | Más capacidad reservada; probar catálogo durante el fallo |

**Pregunta:** «¿Usarías todos los patrones desde el comienzo?» **Respuesta:** no; aplico los que resuelven riesgos concretos. El monolito modular puede bastar inicialmente; cada separación necesita una razón y una prueba.

## Practicar

[API para reservar la última unidad](Practicas%20Unidad%202/README.md).

**Base disponible:** versión previa de esta unidad en el repositorio. Los PDF y el PPTX mencionados no estuvieron accesibles durante esta edición; falta contrastar la cobertura con ellos.

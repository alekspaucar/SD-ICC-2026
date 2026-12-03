# Unidad 1 · Fundamentos de Sistemas Distribuidos

**Caso guía:** TiendaYa vende por Internet. Un cliente consulta productos y reserva una unidad. Empezamos con dos procesos en tu computadora; después imaginamos que están en máquinas distintas.

## Ruta de estudio

1. Fundamentos: qué se distribuye y cómo se comunican los procesos.
2. Middleware, transparencia y apertura: cómo facilitar el uso y la integración.
3. Escalabilidad y tipos de sistemas: qué problema resuelve cada organización.
4. Ocho falacias: qué suposiciones evitar al diseñar.

Un **proceso** es un programa en ejecución; una **red** conecta equipos para intercambiar información. **CPU** es el procesador que ejecuta instrucciones. **Concurrencia** significa que varias operaciones se solapan en el tiempo. Una **API** es la interfaz de operaciones que ofrece un programa. **Autenticar** es comprobar la identidad del solicitante. **Stock** es la cantidad disponible de un producto. Una **instancia** es una ejecución concreta de un programa. Una **réplica** es una copia de un servicio o de sus datos.

```text
Comprador → Cliente web → red → Servidor TiendaYa → inventario
                          ← respuesta ←
```

## Tema 1. Fundamentos

### 1.1. Sistema distribuido y nodo

- **Qué es:** varios procesos autónomos, llamados nodos, se coordinan enviando mensajes por una red. No comparten automáticamente memoria ni un reloj perfecto.
- **Ejemplo:** la web de TiendaYa consulta a un servidor de inventario en otra máquina.
- **Por qué usarlo:** compartir recursos y repartir trabajo entre equipos.
- **Costo:** mensajes lentos o perdidos y fallos parciales: un nodo puede fallar mientras los demás siguen funcionando.
- **Pregunta:** «¿Dos programas en el mismo equipo bastan para practicar?» **Respuesta:** Sí, permiten observar mensajes entre procesos; no reproducen fallos independientes de máquinas reales.

### 1.2. Cliente-servidor

- **Qué es:** el cliente solicita un servicio y el servidor recibe la solicitud y responde. Son roles; un servidor también puede ser cliente de otro.
- **Ejemplo:** el navegador pide el catálogo de TiendaYa al servidor.
- **Por qué usarlo:** concentrar datos y reglas para que muchos clientes usen el mismo servicio.
- **Costo:** dependes de la conexión y de la capacidad del servidor; una caída puede impedir atender pedidos.
- **Pregunta:** «¿Quién es el cliente cuando inventario consulta precios?» **Respuesta:** Inventario: el rol depende de quién solicita la operación, no del nombre del proceso.

### 1.3. Mensaje, protocolo y contrato

- **Qué es:** un mensaje lleva información; el protocolo define cómo intercambiarla; el contrato precisa qué operaciones y datos acepta el servicio.
- **Ejemplo:** `GET /stock` por HTTP (protocolo de solicitudes y respuestas) responde un JSON (formato de texto con objetos, listas y valores) como `{"stock": 1}`.
- **Por qué usarlo:** permitir que cliente y servidor se entiendan aunque estén escritos en lenguajes distintos.
- **Costo:** ambos deben respetar formatos y versiones; cambiar el contrato puede romper clientes.
- **Pregunta:** «¿Basta con que ambos programas usen HTTP?» **Respuesta:** No; también deben acordar rutas, datos y errores. Por ejemplo, acordar JSON no define qué campos debe enviar cada cliente.

### 1.4. Latencia y ancho de banda

- **Qué es:** latencia es cuánto tarda una comunicación; ancho de banda es cuántos datos pueden transferirse por segundo.
- **Ejemplo:** pedir diez productos en una consulta evita diez viajes de red separados.
- **Por qué medirlos:** saber si conviene reducir viajes o enviar menos datos.
- **Costo:** agrupar puede aumentar el tamaño de la respuesta; comprimir consume CPU.
- **Pregunta:** «¿Más ancho de banda elimina la espera de cada viaje?» **Respuesta:** No; mejora la capacidad de transferencia, pero no elimina la latencia.

### 1.5. Fallo parcial y timeout

- **Qué es:** un fallo parcial afecta solo a una parte del sistema. Un timeout es el límite de espera del cliente.
- **Ejemplo:** TiendaYa muestra productos, pero el servicio de pagos no responde en dos segundos.
- **Por qué usarlos:** reconocer dependencias que fallan y evitar esperar indefinidamente.
- **Costo:** un timeout demasiado corto descarta respuestas útiles; uno largo mantiene recursos ocupados. No recibir respuesta no demuestra que la operación no ocurrió.
- **Pregunta:** «¿Un timeout demuestra que no hubo reserva?» **Respuesta:** No; la operación pudo ejecutarse y perderse su respuesta.

### 1.6. Reintento e idempotencia

- **Qué es:** reintentar es enviar de nuevo; una operación idempotente conserva el mismo efecto al repetirla. Una clave de idempotencia identifica una operación lógica para evitar duplicarla.
- **Ejemplo:** TiendaYa reenvía una reserva con la misma clave y recupera el resultado anterior sin descontar otra unidad.
- **Por qué usarlos:** recuperarse de fallos transitorios sin duplicar efectos.
- **Costo:** guardar claves y resultados; limitar reintentos y espaciar los intentos para no saturar el servicio. Un POST no es idempotente automáticamente.
- **Pregunta:** «¿Reintentarías automáticamente un cobro?» **Respuesta:** Solo con un mecanismo para reconocer el mismo cobro y evitar duplicarlo.

## Tema 2. Middleware, transparencia y apertura

### 2.1. Middleware

- **Qué es:** software intermedio que facilita la comunicación y oculta parte de sus detalles técnicos.
- **Ejemplo:** una biblioteca HTTP de TiendaYa arma mensajes y lee respuestas sin programar cada byte de la red.
- **Por qué usarlo:** reutilizar mecanismos de comunicación e integrar plataformas diferentes.
- **Costo:** dependencias, configuración y errores de la capa intermedia; no elimina los fallos de red.
- **Pregunta:** «¿El middleware vuelve fiable toda la red?» **Respuesta:** No; simplifica comunicación, pero debes manejar fallos y tiempos de espera.

### 2.2. Transparencia

- **Qué es:** ocultar ciertos detalles de distribución para simplificar el uso.
- **Ejemplo:** el comprador usa `tiendaya` sin saber qué máquina atiende la consulta.
- **Por qué usarla:** acceso uniforme aunque cambie la ubicación o haya réplicas, es decir, copias del servicio o sus datos.
- **Costo:** ocultar demasiado puede confundir: una reserva cuyo resultado se desconoce debe mostrarse como pendiente, no como confirmada.

| Tipo: qué oculta | Ejemplo y cuándo ayuda en TiendaYa | Ventaja y costo |
|---|---|---|
| Acceso: diferencias para operar sobre recursos | Consultar un producto con una interfaz común | Simplifica clientes; adaptar formatos cuesta |
| Ubicación: máquina que atiende | Mover catálogo sin cambiar la dirección pública | Facilita operación; requiere localizar el destino |
| Migración: cambio de ubicación | Mover datos a otro nodo fuera de una consulta | Flexibilidad; transferir datos tarda |
| Reubicación: traslado mientras se utiliza | Mantener la consulta durante el traslado | Continuidad; preservar sesiones y estado es complejo |
| Replicación: existencia de copias | Consultar cualquiera de varias copias del catálogo | Más capacidad; sincronización y posibles retrasos |
| Concurrencia: compradores simultáneos | Dos reservas sin interferencia incorrecta | Protege datos; coordinar puede hacer esperar |
| Fallos: recuperación interna | Repetir una lectura en otra copia sin intervención | Facilita uso; reintentar cambios exige idempotencia |
| Persistencia: memoria o almacenamiento duradero | Consultar un pedido sin saber dónde se guarda | Interfaz uniforme; almacenar y recuperar tiene costo |

- **Pregunta:** «¿Ocultarías un resultado de pago incierto?» **Respuesta:** No; mostraría pendiente hasta verificarlo para no prometer una compra inexistente.

### 2.3. Apertura y heterogeneidad

- **Qué es:** apertura significa usar interfaces documentadas y estándares; heterogeneidad significa convivir con tecnologías diferentes.
- **Ejemplo:** una app Android y una web consultan la misma API HTTP de TiendaYa.
- **Por qué usarlas:** integrar clientes y sustituir componentes con menos cambios.
- **Costo:** mantener compatibilidad y acordar formatos, errores y autenticación.
- **Pregunta:** «¿Abierto significa sin autenticación?» **Respuesta:** No; apertura trata de interfaces y compatibilidad, no de permitir acceso a cualquiera.

## Tema 3. Escalabilidad

### 3.1. Escalabilidad vertical y horizontal

- **Qué es:** vertical es dar más CPU o memoria a una máquina; horizontal es añadir máquinas o instancias.
- **Ejemplo:** TiendaYa mejora su servidor o reparte consultas entre tres servidores.
- **Por qué usarlas:** atender más demanda. Vertical suele ser más simple; horizontal permite repartir carga.
- **Costo:** vertical tiene un límite físico y económico; horizontal exige distribuir solicitudes y coordinar datos. Añadir servidores no garantiza más velocidad.
- **Pregunta:** «¿Qué elegirías para un crecimiento pequeño?» **Respuesta:** Vertical si cubre la demanda a costo razonable; horizontal cuando repartir carga justifica su coordinación.

### 3.2. Dimensiones y técnicas para crecer

- **Qué es:** crecer no solo es atender más usuarios (tamaño); también puede significar operar a mayor distancia (geografía) o entre más organizaciones (administración).
- **Cuándo usarlo:** antes de comprar servidores, identifica el límite real: CPU, red, datos o coordinación entre equipos.
- **Ejemplo:** TiendaYa abre en otra ciudad; un servidor más potente no elimina la distancia de red.
- **Ventajas y compromisos:** medir evita inversiones inútiles; repartir datos acerca el servicio, pero obliga a mantener copias y reglas coherentes.
- **Pregunta:** «¿Tres servidores resuelven cualquier lentitud?» **Respuesta:** no; si todos esperan la misma base saturada, ese recurso sigue limitando el sistema.

| Técnica definida | Cuándo elegirla en TiendaYa | Beneficio y costo |
|---|---|---|
| Balanceo: repartir solicitudes entre instancias | Muchas consultas independientes | Reparte carga; debe detectar instancias caídas |
| Caché: guardar temporalmente resultados reutilizables | Catálogo consultado con frecuencia | Reduce viajes; puede devolver precios antiguos |
| Replicación: mantener copias | Acercar lecturas o soportar fallos | Más capacidad o continuidad; sincronizar tiene costo |
| Particionado: repartir conjuntos de datos | Catálogo demasiado grande para una máquina | Divide trabajo; consultas entre partes son más complejas |

## Tema 4. Tipos de sistemas distribuidos

Son clasificaciones por finalidad; un mismo sistema puede combinar varias. No deben confundirse con estilos de software de la unidad 2.

### 4.1. Sistemas de cómputo distribuido

- **Qué es:** varios equipos colaboran para ejecutar cálculos. Un **clúster** agrupa equipos administrados como conjunto; un **grid** reúne recursos de dominios administrativos distintos; la **nube** ofrece recursos bajo demanda administrados por un proveedor.
- **Cuándo usarlo:** trabajos grandes que puedan dividirse, como procesar millones de imágenes.
- **Ejemplo:** TiendaYa reparte la generación de miniaturas de su catálogo entre trabajadores.
- **Ventajas:** más capacidad y posibilidad de ejecutar tareas en paralelo.
- **Desventajas:** dividir tareas y mover datos cuesta; un cálculo con pasos dependientes puede acelerar poco. Clúster exige administración propia; grid exige acuerdos; nube implica facturación y dependencia del proveedor.
- **Pregunta:** «¿Clúster o grid para equipos propios en el mismo centro?» **Respuesta:** clúster, por administración común; un grid tiene más sentido si se coordinan recursos de organizaciones diferentes.

### 4.2. Sistemas de información distribuidos

- **Qué es:** aplicaciones y datos repartidos que colaboran en operaciones del negocio. Una **transacción** agrupa cambios con garantías de ejecución; una integración permite que aplicaciones distintas intercambien datos.
- **Cuándo usarlo:** coordinar inventario, pagos, facturación y logística.
- **Ejemplo:** TiendaYa consulta inventario y envía el pedido a una empresa de entregas.
- **Ventajas:** reutiliza aplicaciones especializadas y comparte información.
- **Desventajas:** un fallo puede dejar pasos pendientes; coordinar cambios entre varias aplicaciones es más difícil que en una sola base.
- **Pregunta:** «¿Por qué no confirmar un pedido solo porque facturación respondió?» **Respuesta:** todavía podrían faltar stock o pago; hay que comprobar las condiciones del negocio y coordinar los pasos.

### 4.3. Sistemas ubicuos y redes de sensores

- **Qué es:** dispositivos integrados en el entorno que recogen datos o actúan, a menudo con batería, movilidad o conexión intermitente. IoT significa Internet de las cosas.
- **Cuándo usarlo:** observar el mundo físico y actuar cerca del lugar donde ocurre algo.
- **Ejemplo:** sensores de temperatura en la bodega de TiendaYa envían lecturas y alertan sobre productos refrigerados.
- **Ventajas:** medición continua y respuesta local.
- **Desventajas:** energía y capacidad limitadas, seguridad de dispositivos y desconexiones. Hay que identificar lecturas antiguas o perdidas.
- **Pregunta:** «¿Detendrías la alarma local si se cae Internet?» **Respuesta:** no; la detección crítica debe poder funcionar localmente y sincronizar datos al recuperar conexión.

### 4.4. Cliente-servidor y entre pares: clasificación por organización

- **Qué es:** en cliente-servidor se distinguen solicitantes y proveedores; en **P2P** (entre pares), los participantes pueden ofrecer y solicitar recursos entre sí.
- **Cuándo usarlo:** cliente-servidor para una autoridad de reservas; P2P para compartir archivos sin concentrar todas las transferencias en un servidor.
- **Ejemplo:** TiendaYa centraliza stock; una red de distribución de archivos entre participantes sería otro problema.
- **Ventajas y compromisos:** cliente-servidor simplifica control y permisos, pero concentra dependencias; P2P reparte recursos, pero dificulta localizar participantes, confiar en ellos y coordinar datos.
- **Pregunta:** «¿Usarías P2P para vender la última unidad?» **Respuesta:** no como solución inicial; necesito una autoridad clara sobre el stock, y P2P no proporciona esa garantía por sí mismo.

## Tema 5. Las ocho falacias de la computación distribuida

Una **falacia** es una suposición que parece cierta y puede conducir a una decisión equivocada. La **topología** describe cómo se conectan los nodos. **TLS** cifra la comunicación y permite verificar la identidad del servidor mediante certificados. **Autenticar** es comprobar quién solicita acceso. **Paginar** es dividir una lista en porciones.

Cada fila conecta la suposición con una decisión y su costo.

| No supongas que… | Ejemplo y decisión en TiendaYa | Costo de la decisión |
|---|---|---|
| Siempre funciona | Establecer timeout y gestionar reintentos | Esperas y control de duplicados |
| La latencia es cero | Reducir consultas consecutivas | Respuestas más grandes |
| El ancho de banda es infinito | Paginar el catálogo | Más solicitudes al recorrerlo |
| Es segura | Cifrar con TLS y autenticar | Certificados y gestión de credenciales |
| La topología no cambia | Localizar instancias disponibles | Mantener información de ubicación |
| Hay un solo administrador | Acordar contratos entre equipos | Coordinación humana |
| Transportar datos es gratis | Medir tráfico y transferencias | Instrumentación |
| Todas las máquinas son iguales | Usar formatos comunes | Conversión y validación |

### Preguntas sobre las ocho falacias

| Pregunta del ingeniero | Respuesta justificada |
|---|---|
| ¿La petición siempre llegará? | No; establezco espera limitada y recupero el resultado antes de duplicar una operación. |
| ¿Da igual hacer diez llamadas que una? | No; cada viaje agrega latencia. Agrupo cuando el tamaño de respuesta lo permite. |
| ¿Enviarías todo el catálogo en cada consulta? | No; pagino para limitar tráfico, aceptando más consultas al recorrerlo completo. |
| ¿Confiarías en una petición por venir de la red interna? | No; cifro y verifico identidad y permisos porque la ubicación no garantiza confianza. |
| ¿Guardarías para siempre la dirección de una instancia? | No; puede cambiar. Mantengo configuración actualizable o descubrimiento de servicios. |
| ¿Cambiarías el contrato del proveedor sin acordarlo? | No; hay administradores diferentes y necesito compatibilidad entre equipos. |
| ¿Copiar datos a otra región no cuesta? | Cuesta tráfico, tiempo y operación; mido antes de replicar todo. |
| ¿Ambos programas interpretarán igual cualquier dato? | No; defino formato, codificación y unidades; por ejemplo, precio y moneda explícitos. |

## Practicar

[Cliente-servidor y fallos de conexión](Practicas%20Unidad%201/README.md).

**Base disponible:** versión previa de esta unidad en el repositorio. Los PDF y el PPTX mencionados no estuvieron accesibles durante esta edición; falta contrastar la cobertura con ellos.

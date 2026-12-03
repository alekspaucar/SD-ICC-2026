# Práctica 1 · Cliente-servidor y fallos de conexión

## Índice

- [Pasos](#pasos)
- [Resultado esperado](#resultado-esperado)
- [Explica lo observado](#explica-lo-observado)
- [Antes de comenzar y problemas frecuentes](#antes-de-comenzar-y-problemas-frecuentes)
- [Práctica pequeña A · Medir latencia sin suponer que es cero](#práctica-pequeña-a--medir-latencia-sin-suponer-que-es-cero)
- [Práctica pequeña B · Reconocer un contrato](#práctica-pequeña-b--reconocer-un-contrato)
- [Cierre y repaso](#cierre-y-repaso)

**Objetivo:** distinguir una respuesta de error del servidor de un fallo de conexión en TiendaYa.

**Necesitas:** Python 3, curl y dos terminales. No hay dependencias adicionales. Usamos HTTP: un protocolo de solicitudes y respuestas. Ambos procesos estarán en tu computadora, pero se comunicarán por la interfaz de red local.

## Pasos

1. Desde la raíz del repositorio, entra en esta carpeta e inicia el servidor:

   ```bash
   cd "Practicas Unidad 1"
   python3 -m http.server 8011 --bind 127.0.0.1
   ```

   `127.0.0.1` es tu propia computadora; `8011` es el puerto donde escucha este servidor. Representa un servidor de TiendaYa. Si el puerto está ocupado, detén tu proceso anterior o usa otro puerto en todos los comandos.

2. En otra terminal, consulta un recurso existente:

   ```bash
   curl --max-time 3 -i http://127.0.0.1:8011/README.md
   ```

   `curl` es el cliente; `-i` muestra las cabeceras y el estado HTTP. Espera **200 OK** y el contenido de esta guía. Observa también el registro en la terminal del servidor.

3. Solicita un recurso inexistente:

   ```bash
   curl --max-time 3 -i http://127.0.0.1:8011/no-existe
   ```

   Espera **404**: el servidor está funcionando, pero no encuentra ese recurso.

4. Detén el servidor con **Ctrl+C** en su terminal y repite la consulta:

   ```bash
   curl --max-time 3 -i http://127.0.0.1:8011/README.md
   ```

   Espera un error de conexión, normalmente `curl: (7)`. No hay respuesta HTTP. El límite de tres segundos evita una espera indefinida; en esta prueba local la conexión suele rechazarse inmediatamente, sin agotar el límite.

5. Reinicia el servidor con el comando del paso 1 y repite la consulta: vuelve el **200**. Detén el servidor al terminar.

## Resultado esperado

| Situación | Qué observa el cliente | Qué significa |
|---|---|---|
| Servidor activo, recurso existente | 200 y contenido | Solicitud atendida |
| Servidor activo, recurso inexistente | 404 | Error del recurso, con comunicación exitosa |
| Servidor detenido | Error de conexión, sin estado HTTP | No logró conectarse al servicio |
| Servidor reiniciado | 200 y contenido | Servicio disponible otra vez |

## Explica lo observado

**Pregunta:** si TiendaYa devuelve 404 o no permite conectarse, ¿usarías la misma solución y por qué?

**Respuesta guía:** no. Para 404 reviso ruta y recurso; para conexión reviso proceso, dirección, puerto y red. Un timeout solo limita la espera, no repara la causa. Esta prueba muestra conexión rechazada; no simula una partición entre máquinas ni prueba que toda la red haya fallado.

**Por qué usar este modelo y qué cuesta:** centraliza recursos para varios clientes, pero cada consulta depende de que el servidor y la conexión estén disponibles.

## Antes de comenzar y problemas frecuentes

Ejecuta `python3 --version` y `curl --version`: ambos deben mostrar su versión. Los comandos están pensados para terminales de macOS o Linux. Cada terminal conserva su propia carpeta actual; `pwd` permite comprobarla. En la terminal del cliente no necesitas cambiar de carpeta para ejecutar curl.

| Si ocurre… | Comprueba… |
|---|---|
| `command not found` | Que Python 3 y curl estén instalados y disponibles en esa terminal |
| `Address already in use` | Si ya tienes una ejecución tuya usando el puerto; detén esa ejecución con Ctrl+C |
| 404 al pedir README | Que hayas iniciado el servidor desde `Practicas Unidad 1` |
| No vuelve el prompt del servidor | Es normal: está esperando clientes; usa la otra terminal |
| curl devuelve 404 sin error de ejecución | Un error HTTP no es necesariamente un error de conexión; mira el estado mostrado por `-i` |

## Práctica pequeña A · Medir latencia sin suponer que es cero

**Preparación:** mantén activo el servidor del paso 1. En la terminal del cliente ejecuta tres veces:

```bash
# Descarta el cuerpo y muestra tiempos medidos en segundos.
# El tiempo total incluye la conexión y la transferencia de esta consulta.
curl --max-time 3 -s -o /dev/null -w 'conexion=%{time_connect}s total=%{time_total}s\n' http://127.0.0.1:8011/README.md
```

**Resultado esperado:** tiempos pequeños, variables y normalmente mayores que cero. Si se redondean a cero, no demuestra latencia física cero: la medida tiene precisión limitada. Anota los tres resultados; no hay un valor fijo correcto.

**Pregunta:** «¿Usarías estos tiempos para prometer el rendimiento entre ciudades?» **Respuesta:** no; localhost evita la distancia real y la prueba usa poca carga. Debo medir con ubicaciones, tráfico y tamaño de datos representativos.

**Ventaja y costo de medir:** convierte una impresión en evidencia, pero una medida poco representativa puede llevar a conclusiones equivocadas.

## Práctica pequeña B · Reconocer un contrato

1. Con el servidor activo, compara `GET /README.md` con `GET /no-existe` usando los comandos anteriores.
2. Anota método, ruta, estado y tipo de contenido de cada respuesta. El tipo aparece en la cabecera `Content-Type`.
3. Imagina que TiendaYa cambia la ruta del catálogo sin avisar a sus clientes. ¿Qué verían?

**Resultado esperado:** una ruta existente devuelve 200; la inexistente, 404. Este servidor sirve archivos, no una API JSON de inventario. El cliente y el servidor deben coincidir en las rutas aunque compartan HTTP.

**Pregunta:** «¿La apertura evita que un cambio de ruta rompa clientes?» **Respuesta:** no por sí sola; documentar el contrato y mantener compatibilidad permite integrar, pero cambiarlo exige acordar la transición.

## Cierre y repaso

Detén únicamente el servidor que abriste con Ctrl+C. Debes poder explicar quién fue cliente, quién servidor, qué cruzó la conexión y por qué 404, conexión rechazada y timeout son situaciones distintas. Esta práctica observa las dos primeras; un servidor lento que supera el límite produciría timeout, normalmente `curl: (28)`, pero no lo hemos simulado aquí.

Volver a [Unidad 1](../Unidad-1.md).

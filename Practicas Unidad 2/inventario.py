"""API didáctica de TiendaYa: un producto y una unidad en memoria.

Ejecutar: python3 inventario.py. No requiere instalar paquetes.
Esta versión atiende una petición a la vez; no coordina varios procesos.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Inventario(BaseHTTPRequestHandler):
    # Atributo de clase: lo comparten los manejadores de ESTE proceso.
    # Reiniciar crea de nuevo el valor 1; no hay base de datos ni persistencia.
    stock = 1

    def responder(self, codigo, datos):
        """Construye una respuesta HTTP con un cuerpo en formato JSON."""
        # HTTP transmite bytes. Primero convertimos el diccionario a texto JSON
        # y luego codificamos ese texto como bytes UTF-8.
        cuerpo = json.dumps(datos).encode('utf-8')
        self.send_response(codigo)
        self.send_header('Content-Type', 'application/json')
        # Se mide la cantidad de bytes, no la cantidad de caracteres del texto.
        self.send_header('Content-Length', str(len(cuerpo)))
        self.end_headers()  # Separa las cabeceras del cuerpo de la respuesta.
        self.wfile.write(cuerpo)

    def do_GET(self):
        """GET consulta existencias: leer no aparta ninguna unidad."""
        if self.path == '/stock':
            self.responder(200, {'stock': Inventario.stock})
        else:
            self.responder(404, {'error': 'ruta desconocida'})

    def do_POST(self):
        """POST intenta reservar una unidad del único producto disponible."""
        if self.path != '/reservas':
            self.responder(404, {'error': 'ruta desconocida'})
        elif Inventario.stock == 0:
            # La ruta existe, pero la reserva entra en conflicto con el stock.
            self.responder(409, {'error': 'sin stock'})
        else:
            # Comprobación y descuento ocurren antes de atender otra solicitud.
            # Esto funciona porque HTTPServer atiende de uno en uno. Cambiar a
            # varios hilos requeriría sincronizar; varios procesos necesitarían
            # una autoridad compartida que actualice el stock de forma atómica.
            Inventario.stock -= 1
            self.responder(201, {'estado': 'reservado'})


if __name__ == '__main__':
    # Solo escucha en la propia computadora. "with" cierra el socket al salir.
    # serve_forever mantiene el servidor esperando solicitudes hasta Ctrl+C.
    with HTTPServer(('127.0.0.1', 8012), Inventario) as servidor:
        servidor.serve_forever()

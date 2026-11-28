# ──────────────────────────────────────────────────────────────
# ✈️ AeroLista · Servidor de reservas
# Este archivo conecta la página web con la lista de pasajeros.
# ──────────────────────────────────────────────────────────────

import traceback  # Muestra el detalle de los errores en la terminal.

# Flask recibe las solicitudes del navegador y devuelve HTML o JSON.
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException  # Errores HTTP como 404 y 405.

import verificador  # Ejecuta las pruebas del panel de progreso.
import revisar  # Comprueba el tipo de valor que retorna cada método.
import persistencia  # Lee y guarda las reservas en archivos JSON.
from lista_pasajeros import ListaPasajeros
from pasajero import Pasajero
from vuelo import VUELO, asiento_existe, total_asientos

# 📋 El servidor comparte esta lista entre todas las solicitudes.
lista = ListaPasajeros()
persistencia.cargar(lista)  # Recupera las reservas guardadas al iniciar.
print(f"  Reservas cargadas en la lista enlazada: {lista.cantidad}")

app = Flask(__name__)


@app.get("/")
def inicio():
    # La plantilla recibe los datos del vuelo para construir la página.
    return render_template("index.html", vuelo=VUELO)


# ──────────────────────────────────────────────────────────────
# 📦 Respuestas JSON de la API
# ──────────────────────────────────────────────────────────────
def respuesta_ok(datos=None, mensaje="", avisos=None, codigo=200):
    """Construye una respuesta exitosa con datos y avisos opcionales."""
    return jsonify({
        "ok": True,
        "datos": datos,
        "mensaje": mensaje,
        "avisos": avisos or [],  # La respuesta incluye una lista aunque esté vacía.
    }), codigo


def respuesta_error(mensaje, codigo=400):
    """Envía el mensaje de error con su código HTTP."""
    return jsonify({"ok": False, "mensaje": mensaje}), codigo


# ──────────────────────────────────────────────────────────────
# 🔎 Consultas del vuelo y las reservas
# ──────────────────────────────────────────────────────────────
@app.get("/api/vuelo")
def ver_vuelo():
    """Entrega al navegador los datos para dibujar el mapa de asientos."""
    return respuesta_ok(VUELO)


def a_diccionarios(pasajeros):
    """Convierte cada pasajero en un diccionario para enviarlo como JSON."""
    resultado = []
    for pasajero in pasajeros:
        resultado.append(pasajero.a_diccionario())
    return resultado


@app.get("/api/resumen")
def ver_resumen():
    """Devuelve la cantidad de reservas, el estado de la lista y la capacidad."""
    cantidad = revisar.entero(lista.longitud(), "longitud")
    vacia = revisar.booleano(lista.esta_vacia(), "esta_vacia")
    return respuesta_ok({"cantidad": cantidad, "vacia": vacia, "total_asientos": total_asientos()})


@app.get("/api/reservas")
def listar_reservas():
    """Devuelve todas las reservas o las de la clase indicada."""
    # El filtro se recibe como parámetro de la URL.
    clase = request.args.get("clase", "")
    if clase == "":
        pasajeros = revisar.lista_de_pasajeros(lista.listar(), "listar")
    else:
        pasajeros = revisar.lista_de_pasajeros(lista.filtrar_por_clase(clase), "filtrar_por_clase")
    return respuesta_ok(a_diccionarios(pasajeros))


@app.get("/api/reservas/<int:numero>")
def buscar_reserva(numero):
    """Busca una reserva por el número entero que llega en la URL."""
    pasajero = revisar.pasajero_o_none(lista.buscar(numero), "buscar")
    if pasajero is None:
        return respuesta_error(f"No existe la reserva #{numero}", 404)
    return respuesta_ok(pasajero.a_diccionario(), f"Reserva #{numero} encontrada")


@app.get("/api/asientos/<asiento>")
def buscar_asiento(asiento):
    """Indica quién ocupa un asiento o si está disponible."""
    asiento = asiento.upper()  # Unifica las consultas como 7d y 7D.
    pasajero = revisar.pasajero_o_none(lista.buscar_por_asiento(asiento), "buscar_por_asiento")
    if pasajero is None:
        return respuesta_ok(None, f"El asiento {asiento} está libre")
    return respuesta_ok(pasajero.a_diccionario(), f"En el {asiento} viaja {pasajero.nombre}")


@app.get("/api/cedulas/<cedula>")
def buscar_cedula(cedula):
    """Localiza al pasajero asociado con la cédula indicada."""
    pasajero = revisar.pasajero_o_none(lista.buscar_por_cedula(cedula), "buscar_por_cedula")
    if pasajero is None:
        return respuesta_error(f"Ningún pasajero tiene la cédula {cedula}", 404)
    return respuesta_ok(pasajero.a_diccionario(), "Pasajero encontrado")


# ──────────────────────────────────────────────────────────────
# 🛠️ Manejo de errores de Flask y de la lista de pasajeros
# ──────────────────────────────────────────────────────────────
@app.errorhandler(NotImplementedError)
def metodo_pendiente(error):
    """Informa qué método de la lista está pendiente de implementar."""
    metodo = str(error)
    return jsonify({"ok": False, "pendiente": True, "metodo": metodo,
                    "mensaje": f"Falta implementar {metodo}() en lista_pasajeros.py"}), 501


@app.errorhandler(revisar.ErrorEnTuMetodo)
def metodo_con_problema(error):
    """Devuelve el error detectado al revisar el resultado de un método."""
    return jsonify({"ok": False, "error_codigo": True, "mensaje": str(error)}), 500


@app.errorhandler(Exception)
def error_inesperado(error):
    """Conserva los códigos HTTP y registra las demás excepciones."""
    if isinstance(error, HTTPException):
        return jsonify({"ok": False, "mensaje": f"{error.code} {error.name}"}), error.code
    traceback.print_exc()  # El detalle de Python queda en la terminal.
    return jsonify({"ok": False, "error_codigo": True,
                    "mensaje": f"Error en el código Python → {type(error).__name__}: {error}"}), 500


def leer_formulario():
    """Lee y normaliza los campos enviados por el navegador."""
    datos = request.get_json(silent=True) or {}  # Usa un diccionario vacío si falta el JSON.
    nombre = str(datos.get("nombre", "")).strip()
    cedula = str(datos.get("cedula", "")).strip()
    edad = str(datos.get("edad", "")).strip()
    asiento = str(datos.get("asiento", "")).strip().upper()
    return nombre, cedula, edad, asiento


def validar_campos(nombre, cedula, edad, asiento):
    """Devuelve el primer error de validación o una cadena vacía."""
    if len(nombre) < 2:
        return "Escribe el nombre del pasajero"
    if not (cedula.isdigit() and len(cedula) == 10):
        return "La cédula debe tener 10 dígitos"
    if not str(edad).isdigit() or int(edad) > 120:
        return "La edad debe ser un número entre 0 y 120"
    if not asiento_existe(asiento):
        return f"El asiento '{asiento}' no existe en este avión"
    return ""


# ──────────────────────────────────────────────────────────────
# 🎫 Gestión de reservas
# ──────────────────────────────────────────────────────────────
@app.post("/api/reservas")
def reservar():
    """Valida el formulario, registra al pasajero y guarda la reserva."""
    nombre, cedula, edad, asiento = leer_formulario()
    problema = validar_campos(nombre, cedula, edad, asiento)
    if problema != "":
        return respuesta_error(problema)

    # Si una búsqueda está pendiente, se registra un aviso y se continúa.
    avisos = []
    try:
        if lista.buscar_por_asiento(asiento) is not None:
            return respuesta_error(f"El asiento {asiento} ya está reservado")
    except NotImplementedError:
        avisos.append("No se revisó si el asiento estaba libre: falta buscar_por_asiento()")
    try:
        if lista.buscar_por_cedula(cedula) is not None:
            return respuesta_error(f"La cédula {cedula} ya tiene una reserva en este vuelo")
    except NotImplementedError:
        avisos.append("No se revisó si la cédula se repetía: falta buscar_por_cedula()")

    pasajero = Pasajero(persistencia.nuevo_numero(), nombre, cedula, int(edad), asiento)
    lista.ingresar(pasajero)
    persistencia.guardar(lista)  # Guarda la lista actualizada en disco.
    mensaje = f"Reserva #{pasajero.numero} creada: {nombre} en el asiento {asiento}"
    return respuesta_ok(pasajero.a_diccionario(), mensaje, avisos, 201)


@app.put("/api/reservas/<int:numero>")
def modificar_reserva(numero):
    """Actualiza el nombre, la edad o el asiento de una reserva existente."""
    nombre, cedula, edad, asiento = leer_formulario()
    pasajero = revisar.pasajero_o_none(lista.buscar(numero), "buscar")
    if pasajero is None:
        return respuesta_error(f"No existe la reserva #{numero}", 404)
    problema = validar_campos(nombre, pasajero.cedula, edad, asiento)  # Valida con la cédula registrada.
    if problema != "":
        return respuesta_error(problema)

    avisos = []
    try:
        pasajero_del_asiento = lista.buscar_por_asiento(asiento)
        # El pasajero puede conservar su asiento o elegir uno libre.
        if pasajero_del_asiento is not None and pasajero_del_asiento.numero != numero:
            return respuesta_error(f"El asiento {asiento} ya es de {pasajero_del_asiento.nombre}")
    except NotImplementedError:
        avisos.append("No se revisó si el asiento nuevo estaba libre: falta buscar_por_asiento()")

    reserva_modificada = revisar.booleano(lista.modificar(numero, nombre, int(edad), asiento), "modificar")
    if not reserva_modificada:
        return respuesta_error(f"No se pudo modificar la reserva #{numero}", 404)
    persistencia.guardar(lista)
    pasajero_actualizado = lista.buscar(numero)
    return respuesta_ok(pasajero_actualizado.a_diccionario(), f"Reserva #{numero} actualizada", avisos)


@app.delete("/api/reservas/<int:numero>")
def eliminar_reserva(numero):
    """Cancela la reserva y deja disponible el asiento correspondiente."""
    eliminado = revisar.pasajero_o_none(lista.eliminar(numero), "eliminar")
    if eliminado is None:
        return respuesta_error(f"No existe la reserva #{numero}", 404)
    persistencia.guardar(lista)
    mensaje = f"Reserva #{numero} cancelada: el asiento {eliminado.asiento} quedó libre"
    return respuesta_ok(eliminado.a_diccionario(), mensaje)


@app.post("/api/restaurar")
def restaurar_datos():
    """Reemplaza las reservas actuales por los datos de ejemplo."""
    persistencia.restaurar(lista)
    return respuesta_ok(None, "Se restauraron las 12 reservas de ejemplo")


@app.get("/api/progreso")
def ver_progreso():
    """Entrega al panel los resultados de las pruebas de la lista."""
    return respuesta_ok(verificador.revisar_todo())


# 🚀 Inicio del servidor local
if __name__ == "__main__":
    app.run(debug=True, port=5050)
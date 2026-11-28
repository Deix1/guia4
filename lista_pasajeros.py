# ──────────────────────────────────────────────────────────────
# 🧳 AeroLista · Lista enlazada de pasajeros
#
# Las reservas se guardan en el orden en que se registran.
# head apunta a la primera reserva y next enlaza cada nodo
# con el siguiente. El último nodo tiene next en None.
#
#     head → [#1005] → [#1002] → [#1009] → None
#
# 🔗 Para recorrer la lista, empieza en self.head y avanza
# con nodo_actual.next hasta llegar a None.
# Las búsquedas, los cambios y las bajas operan sobre los nodos.
# listar() y filtrar_por_clase() devuelven listas de Python.
# Los métodos devuelven resultados sin usar print() ni input().
# ──────────────────────────────────────────────────────────────

from pasajero import Pasajero


class Nodo:
    """Guarda un pasajero y la referencia al siguiente nodo."""

    def __init__(self, data):
        self.data = data
        self.next = None  # El nodo empieza sin sucesor.


class ListaPasajeros:
    """Mantiene las reservas del vuelo en orden de registro."""

    def __init__(self):
        self.head = None  # Referencia al primer nodo cuando hay reservas.
        self.cantidad = 0  # Total de reservas registradas.

    # ➕ Registro de una reserva
    def ingresar(self, pasajero):
        nuevo = Nodo(pasajero)

        if self.head is None:
            self.head = nuevo  # La primera reserva pasa a ser la cabeza.
        else:
            nodo_actual = self.head
            while nodo_actual.next is not None:
                nodo_actual = nodo_actual.next
            nodo_actual.next = nuevo  # Enlaza la reserva al final.

        self.cantidad = self.cantidad + 1
        return True

    # 🔎 Consultas de la lista

    def esta_vacia(self):
        """Devuelve True cuando la lista no tiene un primer nodo."""
        return self.head is None

    def longitud(self):
        """Devuelve el total registrado en el contador."""
        return self.cantidad

    def listar(self):
        """Devuelve los pasajeros en orden de registro o [] si la lista está vacía."""
        pasajeros = []
        nodo_actual = self.head
        while nodo_actual is not None:
            pasajeros.append(nodo_actual.data)
            nodo_actual = nodo_actual.next
        return pasajeros

    def buscar(self, numero):
        """Devuelve el pasajero con ese número de reserva o None."""
        nodo_actual = self.head
        while nodo_actual is not None:
            if nodo_actual.data.numero == numero:
                return nodo_actual.data
            nodo_actual = nodo_actual.next
        return None

    def buscar_por_asiento(self, asiento):
        """Devuelve quién ocupa el asiento indicado o None si está libre."""
        nodo_actual = self.head
        while nodo_actual is not None:
            if nodo_actual.data.asiento == asiento:
                return nodo_actual.data
            nodo_actual = nodo_actual.next
        return None

    def buscar_por_cedula(self, cedula):
        """Devuelve el pasajero con esa cédula o None si no hay coincidencia."""
        nodo_actual = self.head
        while nodo_actual is not None:
            if nodo_actual.data.cedula == cedula:
                return nodo_actual.data
            nodo_actual = nodo_actual.next
        return None

    # 📝 Actualización y cancelación de reservas

    def modificar(self, numero, nuevo_nombre, nueva_edad, nuevo_asiento):
        """Actualiza los datos del pasajero en su posición actual.

        Devuelve True si encuentra la reserva y False si el número no existe.
        """
        pasajero = self.buscar(numero)
        if pasajero is None:
            return False
        pasajero.nombre = nuevo_nombre
        pasajero.edad = nueva_edad
        pasajero.asiento = nuevo_asiento
        return True

    def eliminar(self, numero):
        """Quita la reserva y devuelve el pasajero eliminado o None."""
        nodo_actual = self.head
        nodo_anterior = None
        while nodo_actual is not None:
            if nodo_actual.data.numero == numero:
                pasajero = nodo_actual.data
                if nodo_anterior is None:
                    self.head = nodo_actual.next
                else:
                    nodo_anterior.next = nodo_actual.next
                self.cantidad = self.cantidad - 1
                return pasajero
            nodo_anterior = nodo_actual
            nodo_actual = nodo_actual.next
        return None

    # 💺 Consulta por clase de asiento

    def filtrar_por_clase(self, clase):
        """Devuelve los pasajeros de la clase indicada en orden de registro."""
        pasajeros = []
        nodo_actual = self.head
        while nodo_actual is not None:
            if nodo_actual.data.clase() == clase:
                pasajeros.append(nodo_actual.data)
            nodo_actual = nodo_actual.next
        return pasajeros
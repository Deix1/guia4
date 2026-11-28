import re
from pathlib import Path

proyecto = Path(__file__).resolve().parent
cambios = {
    "lista_pasajeros.py": {
        "actual": "nodo_actual",
        "anterior": "nodo_anterior",
    },
    "persistencia.py": {
        "actual": "nodo_actual",
        "contenido": "datos_guardados",
    },
    "vuelo.py": {
        "ejecutiva": "asientos_ejecutiva",
        "economica": "asientos_economica",
        "fila_texto": "texto_fila",
    },
    "app.py": {
        "ocupante": "pasajero_del_asiento",
        "cambiado": "reserva_modificada",
        "actualizado": "pasajero_actualizado",
    },
}

for nombre_archivo, nombres in cambios.items():
    archivo = proyecto / nombre_archivo
    original = archivo.read_bytes().decode("utf-8")
    patron = r"\b(?:" + "|".join(nombres) + r")\b"
    actualizado = re.sub(patron, lambda coincidencia: nombres[coincidencia[0]], original)
    if actualizado != original:
        archivo.write_bytes(actualizado.encode("utf-8"))
        print(f"Actualizado: {nombre_archivo}")
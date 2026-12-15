"""
Lee nodos.csv y aristas.csv y valida los datos antes de construir el grafo.

Validaciones (guía QuitoExpress 2.0, p. 3):
- identificadores de nodo únicos y tipo válido
- cada arista apunta a nodos que existen
- distancias y capacidades numéricas y no negativas
- 'activa' es true o false
- no hay dos filas para la misma vía en el mismo sentido
"""
import csv

from modelos.entidades import Nodo, Arista, TIPOS_VALIDOS

COLUMNAS_NODOS = ["id_nodo", "nombre", "tipo", "x", "y"]
COLUMNAS_ARISTAS = ["origen", "destino", "costo_distancia", "capacidad_max", "activa"]


class ErrorDatos(Exception):
    """Error en los archivos de entrada. El mensaje indica archivo y línea."""


def _leer_filas(ruta, columnas_esperadas):
    try:
        with open(ruta, encoding="utf-8", newline="") as archivo:
            lector = csv.DictReader(archivo)
            faltantes = [c for c in columnas_esperadas if c not in (lector.fieldnames or [])]
            if faltantes:
                raise ErrorDatos(f"{ruta}: faltan las columnas {faltantes}")
            # La línea 1 es el encabezado, por eso los datos empiezan en la línea 2
            return [(numero, fila) for numero, fila in enumerate(lector, start=2)]
    except FileNotFoundError:
        raise ErrorDatos(f"No existe el archivo {ruta}")


def _numero(valor, campo, donde, entero=False):
    try:
        numero = int(valor) if entero else float(valor)
    except (TypeError, ValueError):
        raise ErrorDatos(f"{donde}: '{campo}' debe ser numérico, se encontró '{valor}'")
    if numero < 0:
        raise ErrorDatos(f"{donde}: '{campo}' no puede ser negativo ({numero})")
    return numero


def cargar_nodos(ruta):
    nodos = []
    vistos = set()
    for linea, fila in _leer_filas(ruta, COLUMNAS_NODOS):
        donde = f"{ruta}, línea {linea}"
        id_nodo = fila["id_nodo"].strip()
        tipo = fila["tipo"].strip()
        if not id_nodo:
            raise ErrorDatos(f"{donde}: id_nodo vacío")
        if id_nodo in vistos:
            raise ErrorDatos(f"{donde}: id_nodo repetido '{id_nodo}'")
        if tipo not in TIPOS_VALIDOS:
            raise ErrorDatos(f"{donde}: tipo '{tipo}' no válido, use {TIPOS_VALIDOS}")
        vistos.add(id_nodo)
        nodos.append(Nodo(
            id_nodo=id_nodo,
            nombre=fila["nombre"].strip(),
            tipo=tipo,
            x=_numero(fila["x"], "x", donde),
            y=_numero(fila["y"], "y", donde),
        ))
    return nodos


def cargar_aristas(ruta, ids_validos):
    aristas = []
    vistas = set()
    for linea, fila in _leer_filas(ruta, COLUMNAS_ARISTAS):
        donde = f"{ruta}, línea {linea}"
        origen = fila["origen"].strip()
        destino = fila["destino"].strip()
        for extremo in (origen, destino):
            if extremo not in ids_validos:
                raise ErrorDatos(f"{donde}: el nodo '{extremo}' no existe en nodos.csv")
        if origen == destino:
            raise ErrorDatos(f"{donde}: una vía no puede ir de '{origen}' a sí mismo")
        if (origen, destino) in vistas:
            raise ErrorDatos(f"{donde}: vía repetida {origen} -> {destino}")
        activa = fila["activa"].strip().lower()
        if activa not in ("true", "false"):
            raise ErrorDatos(f"{donde}: 'activa' debe ser true o false, se encontró '{activa}'")
        vistas.add((origen, destino))
        aristas.append(Arista(
            origen=origen,
            destino=destino,
            costo_distancia=_numero(fila["costo_distancia"], "costo_distancia", donde),
            capacidad_max=_numero(fila["capacidad_max"], "capacidad_max", donde, entero=True),
            activa=(activa == "true"),
        ))
    return aristas


def cargar_red(ruta_nodos, ruta_aristas):
    """Devuelve (nodos, aristas) ya validados. Lanza ErrorDatos si algo está mal."""
    nodos = cargar_nodos(ruta_nodos)
    ids = {n.id_nodo for n in nodos}
    aristas = cargar_aristas(ruta_aristas, ids)
    return nodos, aristas

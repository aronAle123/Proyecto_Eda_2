"""
Grafo dirigido propio con LISTA DE ADYACENCIA (estructura principal).

- Cada arista es un solo sentido: agregar A -> B NO crea B -> A.
- La lista guarda, por cada nodo, las vías que salen de él.
- Memoria: O(V + E). Recorrer los vecinos de un nodo: O(grado del nodo).
"""
from modelos.cargador_csv import cargar_red
from modelos.entidades import Arista


class Grafo:
    def __init__(self):
        self.nodos = {}        # id_nodo -> Nodo
        self.adyacencia = {}   # id_nodo -> [Arista, ...] (vías que SALEN del nodo)

    # ---------- construcción ----------
    @classmethod
    def desde_csv(cls, ruta_nodos, ruta_aristas):
        nodos, aristas = cargar_red(ruta_nodos, ruta_aristas)
        grafo = cls()
        for nodo in nodos:
            grafo.agregar_nodo(nodo)
        for arista in aristas:
            grafo.agregar_arista(arista)
        return grafo

    def agregar_nodo(self, nodo):
        if nodo.id_nodo in self.nodos:
            raise ValueError(f"El nodo {nodo.id_nodo} ya existe")
        self.nodos[nodo.id_nodo] = nodo
        self.adyacencia[nodo.id_nodo] = []

    def agregar_arista(self, arista: Arista):
        if arista.origen not in self.nodos or arista.destino not in self.nodos:
            raise ValueError(f"Vía {arista.origen} -> {arista.destino}: extremo inexistente")
        if self.obtener_arista(arista.origen, arista.destino) is not None:
            raise ValueError(f"La vía {arista.origen} -> {arista.destino} ya existe")
        self.adyacencia[arista.origen].append(arista)

    # ---------- consultas ----------
    def obtener_arista(self, origen, destino):
        """Devuelve la Arista origen -> destino, o None si no existe. O(grado de origen)."""
        for arista in self.adyacencia.get(origen, []):
            if arista.destino == destino:
                return arista
        return None

    def aristas_salientes(self, id_nodo, solo_activas=True):
        return [a for a in self.adyacencia[id_nodo] if a.activa or not solo_activas]

    def vecinos(self, id_nodo, solo_activas=True):
        """IDs de los nodos a los que se puede ir directamente desde id_nodo."""
        return [a.destino for a in self.aristas_salientes(id_nodo, solo_activas)]

    def todas_las_aristas(self, solo_activas=False):
        for id_nodo in self.adyacencia:
            yield from self.aristas_salientes(id_nodo, solo_activas)

    def num_nodos(self):
        return len(self.nodos)

    def num_aristas(self, solo_activas=False):
        return sum(1 for _ in self.todas_las_aristas(solo_activas))

    def es_aislado(self, id_nodo):
        """Sin vías que salgan ni que lleguen (sin importar si están activas)."""
        if self.adyacencia[id_nodo]:
            return False
        return all(a.destino != id_nodo for a in self.todas_las_aristas())

    # ---------- contingencias (cierres de vías) ----------
    def cerrar_via(self, origen, destino):
        self._cambiar_estado(origen, destino, False)

    def abrir_via(self, origen, destino):
        self._cambiar_estado(origen, destino, True)

    def _cambiar_estado(self, origen, destino, activa):
        arista = self.obtener_arista(origen, destino)
        if arista is None:
            raise ValueError(f"No existe la vía {origen} -> {destino}")
        arista.activa = activa

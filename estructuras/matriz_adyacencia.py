"""
MATRIZ DE ADYACENCIA (estructura secundaria, para contrastar con la lista).

- Matriz V x V: la celda [i][j] guarda la Arista i -> j, o None si NO existe.
  Usar None (y no 0) permite distinguir una vía de costo 0 de una vía inexistente.
- Guarda las MISMAS Arista que el grafo, así un cierre de vía se ve en las dos.
- Memoria: O(V²). Preguntar si existe i -> j: O(1). Recorrer vecinos: O(V).
"""


class MatrizAdyacencia:
    def __init__(self, grafo):
        self.ids = list(grafo.nodos)                              # posición -> id_nodo
        self.indice = {id_nodo: i for i, id_nodo in enumerate(self.ids)}  # id_nodo -> posición
        n = len(self.ids)
        self.celdas = [[None] * n for _ in range(n)]
        for arista in grafo.todas_las_aristas():
            i = self.indice[arista.origen]
            j = self.indice[arista.destino]
            self.celdas[i][j] = arista

    def obtener_arista(self, origen, destino):
        """O(1): va directo a la celda."""
        return self.celdas[self.indice[origen]][self.indice[destino]]

    def existe_arista(self, origen, destino, solo_activas=False):
        arista = self.obtener_arista(origen, destino)
        return arista is not None and (arista.activa or not solo_activas)

    def vecinos(self, id_nodo, solo_activas=True):
        """O(V): hay que revisar toda la fila, aunque el nodo tenga pocos vecinos."""
        fila = self.celdas[self.indice[id_nodo]]
        return [self.ids[j] for j, a in enumerate(fila)
                if a is not None and (a.activa or not solo_activas)]

    def num_celdas(self):
        return len(self.ids) ** 2

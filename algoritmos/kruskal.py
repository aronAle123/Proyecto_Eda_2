"""
Algoritmo de Kruskal (Árbol / Bosque de Expansión Mínima) solo entre bodegas y centros.
- Ordena las vías activas por costo ascendente y usa Union-Find para evitar ciclos.
- Se detiene al completar |V| - 1 aristas (o al revisar todas si la red está desconectada).
- Complejidad: O(E log E) por el ordenamiento de aristas.
"""

TIPOS_KRUSKAL = ("bodega", "centro")


class UnionFind:
    """Estructura de conjuntos disjuntos con compresión de caminos y unión por rango."""

    def __init__(self, elementos):
        self.padre = {x: x for x in elementos}
        self.rango = {x: 0 for x in elementos}

    def find(self, x):
        if self.padre[x] != x:
            self.padre[x] = self.find(self.padre[x])
        return self.padre[x]

    def union(self, a, b):
        raiz_a = self.find(a)
        raiz_b = self.find(b)
        if raiz_a == raiz_b:
            return False  # Ya están en la misma componente (formaría ciclo)

        if self.rango[raiz_a] < self.rango[raiz_b]:
            self.padre[raiz_a] = raiz_b
        elif self.rango[raiz_a] > self.rango[raiz_b]:
            self.padre[raiz_b] = raiz_a
        else:
            self.padre[raiz_b] = raiz_a
            self.rango[raiz_a] += 1
        return True


def kruskal(grafo, mostrar=False):
    """
    Ejecuta Kruskal sobre bodegas y centros. Si la red está desconectada,
    genera un bosque de expansión mínima.

    Devuelve el mismo formato que prim():
      - 'aristas': lista de tuplas (origen, destino, costo) seleccionadas
      - 'costo_total': suma de los costos de las aristas seleccionadas
      - 'componentes': lista de listas con los nodos de cada árbol del bosque
      - 'es_bosque': True si hay más de un árbol (red desconectada)
    """
    nodos_validos = sorted(
        id_nodo for id_nodo, nodo in grafo.nodos.items()
        if nodo.tipo in TIPOS_KRUSKAL
    )
    conjunto_validos = set(nodos_validos)

    aristas_candidatas = [
        (a.costo_distancia, a.origen, a.destino)
        for a in grafo.todas_las_aristas(solo_activas=True)
        if a.origen in conjunto_validos and a.destino in conjunto_validos
    ]
    aristas_candidatas.sort()

    uf = UnionFind(nodos_validos)
    aristas_mst = []
    costo_total = 0.0
    meta_aristas = max(0, len(nodos_validos) - 1)

    if mostrar:
        print("Arista | Costo | Decisión | Costo acumulado")

    for costo, u, v in aristas_candidatas:
        if len(aristas_mst) == meta_aristas:
            break

        if uf.union(u, v):
            aristas_mst.append((u, v, costo))
            costo_total += costo
            if mostrar:
                print(f"{u} -- {v} | {costo:.2f} km | ACEPTA | {costo_total:.2f} km")
        elif mostrar:
            print(f"{u} -- {v} | {costo:.2f} km | DESCARTA (ciclo) | {costo_total:.2f} km")

    grupos = {}
    for nodo in nodos_validos:
        raiz = uf.find(nodo)
        grupos.setdefault(raiz, []).append(nodo)
    componentes = list(grupos.values())

    return {
        "aristas": aristas_mst,
        "costo_total": round(costo_total, 2),
        "componentes": componentes,
        "es_bosque": len(componentes) > 1,
    }


import heapq

TIPOS_PRIM = ("bodega", "centro")


def _construir_adyacencia_troncal(grafo):
    """
    Filtra solo nodos de tipo bodega/centro y arma su adyacencia no dirigida
    usando únicamente las vías activas entre ellos.
    """
    nodos_validos = sorted(
        id_nodo for id_nodo, nodo in grafo.nodos.items()
        if nodo.tipo in TIPOS_PRIM
    )
    conjunto_validos = set(nodos_validos)
    ady = {u: [] for u in nodos_validos}

    for arista in grafo.todas_las_aristas(solo_activas=True):
        u, v = arista.origen, arista.destino
        if u in conjunto_validos and v in conjunto_validos:
            ady[u].append((arista.costo_distancia, v))
            ady[v].append((arista.costo_distancia, u))

    return nodos_validos, ady


def prim(grafo, mostrar=False):
    """
    Ejecuta Prim sobre bodegas y centros. Si hay componentes desconectadas,
    genera un bosque de expansión mínima.

    Devuelve un diccionario con:
      - 'aristas': lista de tuplas (origen, destino, costo) seleccionadas
      - 'costo_total': suma de los costos de las aristas seleccionadas
      - 'componentes': lista de listas con los nodos de cada árbol del bosque
      - 'es_bosque': True si hay más de un árbol (red desconectada)
    """
    nodos_validos, ady = _construir_adyacencia_troncal(grafo)
    visitados = set()
    aristas_mst = []
    componentes = []
    costo_total = 0.0

    if mostrar:
        print("Árbol | Acción | Costo acumulado")

    for inicio in nodos_validos:
        if inicio in visitados:
            continue

        # Inicia un nuevo árbol (si hay más de uno, se forma un bosque)
        visitados.add(inicio)
        componente_actual = [inicio]
        num_arbol = len(componentes) + 1
        heap = []

        if mostrar:
            print(f"#{num_arbol}    | inicia en {inicio} | {costo_total:.2f} km")

        for costo, vecino in ady[inicio]:
            heapq.heappush(heap, (costo, inicio, vecino))

        while heap:
            costo, u, v = heapq.heappop(heap)
            if v in visitados:
                continue

            visitados.add(v)
            componente_actual.append(v)
            aristas_mst.append((u, v, costo))
            costo_total += costo

            if mostrar:
                print(f"#{num_arbol}    | agrega {u} -- {v} ({costo:.2f} km) | {costo_total:.2f} km")

            for sig_costo, vecino in ady[v]:
                if vecino not in visitados:
                    heapq.heappush(heap, (sig_costo, v, vecino))

        componentes.append(componente_actual)

    return {
        "aristas": aristas_mst,
        "costo_total": round(costo_total, 2),
        "componentes": componentes,
        "es_bosque": len(componentes) > 1,
    }
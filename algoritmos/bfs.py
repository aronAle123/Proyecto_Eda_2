"""
BFS (búsqueda en anchura) con cola FIFO: sale el PRIMERO, los nuevos entran al FINAL.
Los vecinos se visitan en orden alfabético y cada nodo se descubre una sola vez.
Revisa cada nodo y cada vía una vez: O(V + E) con lista de adyacencia.
"""


def bfs(grafo, s, mostrar=False):
    """
    Recorre desde s por las vías activas. Devuelve (d, padre):
      d[v]     = número de paradas desde s hasta v
      padre[v] = nodo que salía de la cola cuando se descubrió v
    Con mostrar=True imprime la tabla: Paso | Fo | Acción | Fi
    """
    if s not in grafo.nodos:
        raise ValueError(f"El nodo '{s}' no existe en la red")
    d = {s: 0}
    padre = {s: None}
    cola = [s]
    paso = 1
    if mostrar:
        print("Paso | Fo | Acción | Fi (cola)")
        print(f"{paso} | – | descubre {s} (d=0) | [{s}]")

    while cola:
        u = cola.pop(0)                         # sale el PRIMERO
        paso += 1
        nuevos = []
        for v in sorted(grafo.vecinos(u)):      # orden alfabético
            if v not in d:                      # solo no descubiertos
                d[v] = d[u] + 1
                padre[v] = u
                cola.append(v)                  # entra al FINAL
                nuevos.append(v)
        if mostrar:
            if nuevos:
                distancias = ", ".join(f"d={d[v]}" for v in nuevos)
                accion = f"descubre {', '.join(nuevos)} ({distancias})"
            else:
                accion = "descubre null"
            print(f"{paso} | {u} | {accion} | [{', '.join(cola)}]")
    return d, padre


def ruta_menos_paradas(grafo, s, destino):
    """Lista de nodos de s a destino con menos paradas, o None si no hay ruta."""
    if destino not in grafo.nodos:
        raise ValueError(f"El nodo '{destino}' no existe en la red")
    d, padre = bfs(grafo, s)
    if destino not in d:
        return None
    ruta = []
    actual = destino
    while actual is not None:                   # subir por los padres
        ruta.append(actual)
        actual = padre[actual]
    ruta.reverse()                              # darle la vuelta
    return ruta

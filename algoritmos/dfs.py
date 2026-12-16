"""
DFS (búsqueda en profundidad) iterativo con tiempos d/f.
Usa una pila LIFO y mira el de ARRIBA: si tiene un vecino libre lo descubre, si no, finaliza.
Los vecinos se visitan en orden alfabético.
Revisa cada nodo y cada vía una vez: O(V + E) con lista de adyacencia.
"""


def _recorrer(ady, raices, mostrar=False):
    """DFS desde cada raíz que siga sin descubrir. Devuelve (d, f, padre)."""
    d, f, padre = {}, {}, {}
    t = 0
    # iter() recuerda por qué vecino iba cada nodo, para no empezar de nuevo
    pendientes = {u: iter(ady[u]) for u in ady}
    if mostrar:
        print("t | descubr. | finali. | Padres | Pila | Vecinos")

    for s in raices:
        if s in d:
            continue
        t += 1
        d[s] = t
        padre[s] = None
        pila = [s]
        if mostrar:
            print(f"{t} | d[{s}]={t} | — | P[{s}]=∅ | [{s}] | {','.join(ady[s])}")

        while pila:
            u = pila[-1]                        # mirar el de ARRIBA sin sacarlo
            sig = None
            for v in pendientes[u]:
                if v not in d:
                    sig = v                     # primer vecino libre
                    break
            t += 1
            if sig is not None:                 # DESCUBRIR
                d[sig] = t
                padre[sig] = u
                pila.append(sig)
                if mostrar:
                    print(f"{t} | d[{sig}]={t} | — | P[{sig}]={u} | "
                          f"[{', '.join(pila)}] | {','.join(ady[sig])}")
            else:                               # FINALIZAR
                f[u] = t
                pila.pop()
                if mostrar:
                    print(f"{t} | | f[{u}]={t} | | [{', '.join(pila)}] |")

    if mostrar:
        print("\nV | P | d | f | d/f")
        for v in sorted(d):
            print(f"{v} | {padre[v] or '–'} | {d[v]} | {f[v]} | {d[v]}/{f[v]}")
    return d, f, padre


def _lista_ordenada(grafo):
    """Vecinos activos de cada nodo, en orden alfabético."""
    return {u: sorted(grafo.vecinos(u)) for u in sorted(grafo.nodos)}


def dfs(grafo, s=None, mostrar=False):
    """
    Devuelve (d, f, padre): tiempo de descubrimiento, de finalización y padre.
    Con s: solo lo alcanzable desde s.
    Sin s: DFS completo; reinicia en el siguiente nodo no descubierto.
    """
    if s is not None and s not in grafo.nodos:
        raise ValueError(f"El nodo '{s}' no existe en la red")
    ady = _lista_ordenada(grafo)
    raices = ady if s is None else [s]
    return _recorrer(ady, raices, mostrar)


def alcanzables(grafo, s):
    """Nodos a los que se puede llegar desde s, en el orden en que DFS los descubre."""
    d, _, _ = dfs(grafo, s)
    return list(d)


def componentes(grafo):
    """Grupos de nodos conectados entre sí, sin importar el sentido de las vías."""
    ambos = {u: set() for u in sorted(grafo.nodos)}
    for u in grafo.nodos:
        for v in grafo.vecinos(u):              # cada vía se anota en ambos lados
            ambos[u].add(v)
            ambos[v].add(u)
    ady = {u: sorted(ambos[u]) for u in ambos}

    d, _, padre = _recorrer(ady, ady)
    grupos = []
    for v in d:                                 # en orden de descubrimiento
        if padre[v] is None:                    # cada reinicio es un grupo nuevo
            grupos.append([v])
        else:
            grupos[-1].append(v)
    return grupos


def nodos_aislados(grafo):
    """Nodos sin ninguna vía activa, ni de entrada ni de salida."""
    return [grupo[0] for grupo in componentes(grafo) if len(grupo) == 1]


def encontrar_ciclo(grafo):
    """Un ciclo, por ejemplo ['A', 'B', 'A'], o None si no hay ninguno."""
    d, f, padre = dfs(grafo)
    for u in d:
        for v in sorted(grafo.vecinos(u)):
            # v se descubrió antes que u y terminó después: v seguía en la pila
            if d[v] < d[u] and f[u] < f[v]:
                ciclo = [v]
                actual = u
                while actual != v:              # subir por los padres hasta v
                    ciclo.append(actual)
                    actual = padre[actual]
                ciclo.append(v)
                ciclo.reverse()
                return ciclo
    return None
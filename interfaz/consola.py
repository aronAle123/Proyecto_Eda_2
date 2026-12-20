"""Script de consola de respaldo para la demo: ejecuta BFS, DFS y Prim."""
import os

from algoritmos.bfs import bfs, ruta_menos_paradas
from algoritmos.dfs import dfs, componentes, encontrar_ciclo
from algoritmos.prim import prim
from estructuras.grafo import Grafo
from algoritmos.kruskal import kruskal

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(BASE, "datos")

REDES = {
    "1": ("Red Quito (principal)", "nodos.csv", "aristas.csv"),
    "2": ("Red Guía", "red_guia/nodos.csv", "red_guia/aristas.csv"),
    "3": ("Caso borde: Desconectado", "casos_borde/desconectado_nodos.csv", "casos_borde/desconectado_aristas.csv"),
}


def cargar_red_menu():
    print("\n--- Seleccionar red ---")
    for clave, (nombre, _, _) in REDES.items():
        print(f"  {clave}. {nombre}")
    opcion = input("Opción [1]: ").strip() or "1"
    if opcion not in REDES:
        print("Opción inválida, usando Red Quito.")
        opcion = "1"
    nombre, f_nodos, f_aristas = REDES[opcion]
    grafo = Grafo.desde_csv(os.path.join(DATOS, f_nodos), os.path.join(DATOS, f_aristas))
    print(f"Cargada: {nombre} ({grafo.num_nodos()} nodos, {grafo.num_aristas()} vías)")
    return grafo


def ejecutar_bfs(grafo):
    origen = input("Nodo origen (ej. B01): ").strip().upper()
    destino = input("Nodo destino opcional para ruta (Enter para omitir): ").strip().upper()
    try:
        bfs(grafo, origen, mostrar=True)
        if destino:
            ruta = ruta_menos_paradas(grafo, origen, destino)
            if ruta:
                print(f"\nRuta con menos paradas: {' -> '.join(ruta)} ({len(ruta) - 1} paradas)")
            else:
                print(f"\nNo existe ruta activa de {origen} a {destino}.")
    except ValueError as e:
        print(f"Error: {e}")


def ejecutar_dfs(grafo):
    origen = input("Nodo origen (Enter para DFS completo): ").strip().upper() or None
    try:
        dfs(grafo, s=origen, mostrar=True)
        print(f"\nComponentes conexas: {componentes(grafo)}")
        ciclo = encontrar_ciclo(grafo)
        print(f"Ciclo detectado: {' -> '.join(ciclo) if ciclo else 'Ninguno'}")
    except ValueError as e:
        print(f"Error: {e}")


def ejecutar_prim(grafo):
    print("\n--- Prim (solo bodegas y centros) ---")
    res = prim(grafo, mostrar=True)
    tipo = "Bosque (red desconectada)" if res["es_bosque"] else "Árbol de expansión mínima"
    print(f"\nResultado: {tipo}")
    print(f"Componentes ({len(res['componentes'])}): {res['componentes']}")
    print(f"Aristas seleccionadas ({len(res['aristas'])}): {res['aristas']}")
    print(f"Costo total: {res['costo_total']:.2f} km")

def ejecutar_kruskal(grafo):
    print("\n--- Kruskal (solo bodegas y centros) ---")
    res = kruskal(grafo, mostrar=True)
    tipo = "Bosque (red desconectada)" if res["es_bosque"] else "Árbol de expansión mínima"
    print(f"\nResultado: {tipo}")
    print(f"Componentes ({len(res['componentes'])}): {res['componentes']}")
    print(f"Aristas seleccionadas ({len(res['aristas'])}): {res['aristas']}")
    print(f"Costo total: {res['costo_total']:.2f} km")


def main():
    grafo = cargar_red_menu()
    while True:
        print("\n=== MENÚ DE CONSOLA (RESPALDO DEMO) ===")
        print("1. Ejecutar BFS")
        print("2. Ejecutar DFS")
        print("3. Ejecutar Prim (bodegas y centros)")
        print("4. Ejecutar Kruskal (bodegas y centros)")
        print("5. Cambiar de red")
        print("6. Salir")
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            ejecutar_bfs(grafo)
        elif opcion == "2":
            ejecutar_dfs(grafo)
        elif opcion == "3":
            ejecutar_prim(grafo)
        elif opcion == "4":
            ejecutar_kruskal(grafo)
        elif opcion == "5":
            grafo = cargar_red_menu()
        elif opcion == "6":
            print("Saliendo...")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
"""Pruebas unitarias para el algoritmo de Prim (solo bodegas y centros)."""
import os
import unittest

from algoritmos.prim import prim, TIPOS_PRIM
from estructuras.grafo import Grafo
from modelos.entidades import Arista, Nodo

DATOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos")


def cargar(nodos, aristas):
    return Grafo.desde_csv(os.path.join(DATOS, nodos), os.path.join(DATOS, aristas))


def grafo_troncal_conectado():
    """
    Red de prueba con 1 bodega, 3 centros y 1 punto de entrega (que debe ignorarse).
    MST esperado entre B01, C01, C02, C03:
      B01-C01 (4), C01-C02 (2), C02-C03 (3) -> costo total = 9.0
    """
    g = Grafo()
    g.agregar_nodo(Nodo("B01", "Bodega Norte", "bodega", 0, 0))
    g.agregar_nodo(Nodo("C01", "Centro 1", "centro", 1, 0))
    g.agregar_nodo(Nodo("C02", "Centro 2", "centro", 2, 0))
    g.agregar_nodo(Nodo("C03", "Centro 3", "centro", 3, 0))
    g.agregar_nodo(Nodo("P01", "Punto Entrega", "punto_entrega", 4, 0))

    g.agregar_arista(Arista("B01", "C01", 4.0, 100))
    g.agregar_arista(Arista("B01", "C02", 10.0, 100))
    g.agregar_arista(Arista("C01", "C02", 2.0, 100))
    g.agregar_arista(Arista("C02", "C03", 3.0, 100))
    g.agregar_arista(Arista("C01", "C03", 8.0, 100))
    # Arista hacia punto_entrega: Prim NO debe incluirla
    g.agregar_arista(Arista("C03", "P01", 1.0, 100))
    return g


class TestPrim(unittest.TestCase):
    def test_costo_total_y_exclusion_puntos_entrega(self):
        g = grafo_troncal_conectado()
        res = prim(g)

        self.assertEqual(res["costo_total"], 9.0)
        self.assertEqual(len(res["aristas"]), 3)   # 4 nodos troncal -> 3 aristas
        self.assertFalse(res["es_bosque"])
        self.assertEqual(len(res["componentes"]), 1)

        # Verificar que P01 no aparece en ninguna arista ni componente
        for u, v, _ in res["aristas"]:
            self.assertNotEqual(u, "P01")
            self.assertNotEqual(v, "P01")

    def test_caso_desconectado_genera_bosque(self):
        g = Grafo()
        # Componente 1: B01 -- C01 (costo 5.0)
        g.agregar_nodo(Nodo("B01", "Bodega 1", "bodega", 0, 0))
        g.agregar_nodo(Nodo("C01", "Centro 1", "centro", 1, 0))
        g.agregar_arista(Arista("B01", "C01", 5.0, 100))

        # Componente 2: B02 -- C02 (costo 7.5)
        g.agregar_nodo(Nodo("B02", "Bodega 2", "bodega", 10, 0))
        g.agregar_nodo(Nodo("C02", "Centro 2", "centro", 11, 0))
        g.agregar_arista(Arista("B02", "C02", 7.5, 100))

        # Componente 3: C03 aislado (sin aristas)
        g.agregar_nodo(Nodo("C03", "Centro Aislado", "centro", 20, 0))

        res = prim(g)

        self.assertTrue(res["es_bosque"])
        self.assertEqual(len(res["componentes"]), 3)
        self.assertEqual(len(res["aristas"]), 2)
        self.assertEqual(res["costo_total"], 12.5)

    def test_cierre_de_via_desconecta_y_forma_bosque(self):
        g = grafo_troncal_conectado()
        # Cerramos las dos vías que conectan a C03
        g.cerrar_via("C02", "C03")
        g.cerrar_via("C01", "C03")

        res = prim(g)

        self.assertTrue(res["es_bosque"])
        self.assertEqual(len(res["componentes"]), 2)
        self.assertEqual(res["costo_total"], 6.0)  # B01-C01 (4) + C01-C02 (2)

    def test_red_desconectada_csv_proyecto(self):
        g = cargar("casos_borde/desconectado_nodos.csv", "casos_borde/desconectado_aristas.csv")
        res = prim(g)

        nodos_troncal = [n for n in g.nodos.values() if n.tipo in TIPOS_PRIM]
        # Propiedad matemática de todo bosque: |E| = |V| - número de componentes
        self.assertEqual(len(res["aristas"]), len(nodos_troncal) - len(res["componentes"]))
        self.assertTrue(res["es_bosque"])

    def test_red_quito_propiedades_basicas(self):
        g = cargar("nodos.csv", "aristas.csv")
        res = prim(g)

        nodos_troncal = {id_n for id_n, n in g.nodos.items() if n.tipo in TIPOS_PRIM}
        self.assertEqual(len(res["aristas"]), len(nodos_troncal) - len(res["componentes"]))
        for u, v, costo in res["aristas"]:
            self.assertIn(u, nodos_troncal)
            self.assertIn(v, nodos_troncal)
            self.assertGreaterEqual(costo, 0)


if __name__ == "__main__":
    unittest.main()
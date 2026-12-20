"""Pruebas unitarias para el algoritmo de Kruskal (solo bodegas y centros)."""
import os
import unittest

from algoritmos.kruskal import kruskal
from algoritmos.prim import prim
from estructuras.grafo import Grafo
from modelos.entidades import Arista, Nodo

DATOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos")


def cargar(nodos, aristas):
    return Grafo.desde_csv(os.path.join(DATOS, nodos), os.path.join(DATOS, aristas))


class TestKruskal(unittest.TestCase):
    def test_taller_clase_6_bodegas(self):
        """Red troncal de 6 bodegas del taller: 5 tramos y costo total 13."""
        g = Grafo()
        for i in range(1, 7):
            g.agregar_nodo(Nodo(f"B{i}", f"Bodega {i}", "bodega", 0, 0))

        tramos = [
            ("B1", "B2", 4), ("B1", "B3", 2), ("B2", "B3", 1),
            ("B2", "B4", 5), ("B3", "B5", 8), ("B2", "B5", 3),
            ("B4", "B5", 2), ("B4", "B6", 6), ("B5", "B6", 3),
        ]
        for u, v, costo in tramos:
            g.agregar_arista(Arista(u, v, costo, 100))

        res = kruskal(g)
        self.assertEqual(len(res["aristas"]), 5)
        self.assertEqual(res["costo_total"], 11)
        self.assertFalse(res["es_bosque"])

    def test_equivalencia_con_prim_en_quito(self):
        """Kruskal y Prim deben obtener el mismo costo total y número de componentes."""
        g = cargar("nodos.csv", "aristas.csv")
        res_k = kruskal(g)
        res_p = prim(g)

        self.assertEqual(res_k["costo_total"], res_p["costo_total"])
        self.assertEqual(len(res_k["aristas"]), len(res_p["aristas"]))
        self.assertEqual(len(res_k["componentes"]), len(res_p["componentes"]))

    def test_caso_desconectado_bosque(self):
        g = cargar("casos_borde/desconectado_nodos.csv", "casos_borde/desconectado_aristas.csv")
        res_k = kruskal(g)
        res_p = prim(g)

        self.assertTrue(res_k["es_bosque"])
        self.assertEqual(res_k["costo_total"], res_p["costo_total"])


if __name__ == "__main__":
    unittest.main()
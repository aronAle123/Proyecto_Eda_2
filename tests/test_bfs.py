"""Pruebas de BFS."""
import os
import unittest

from algoritmos.bfs import bfs, ruta_menos_paradas
from estructuras.grafo import Grafo
from modelos.entidades import Arista, Nodo

DATOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos")


def cargar(nodos, aristas):
    return Grafo.desde_csv(os.path.join(DATOS, nodos), os.path.join(DATOS, aristas))


def grafo_de_clase():
    """Ejercicio de clase, no dirigido: cada arista se agrega en los dos sentidos."""
    g = Grafo()
    for v in "ABCDEF":
        g.agregar_nodo(Nodo(v, v, "punto_entrega", 0, 0))
    for u, v in ("AB", "AC", "BD", "CE", "DF", "EF"):
        g.agregar_arista(Arista(u, v, 1, 1))
        g.agregar_arista(Arista(v, u, 1, 1))
    return g


class TestBFS(unittest.TestCase):
    def setUp(self):
        self.guia = cargar("red_guia/nodos.csv", "red_guia/aristas.csv")

    def test_ejercicio_de_clase(self):
        g = grafo_de_clase()
        d, padre = bfs(g, "A")
        self.assertEqual(d, {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 3})
        self.assertEqual(padre, {"A": None, "B": "A", "C": "A", "D": "B", "E": "C", "F": "D"})
        self.assertEqual(ruta_menos_paradas(g, "A", "F"), ["A", "B", "D", "F"])

    def test_ruta_de_la_guia(self):
        self.assertEqual(ruta_menos_paradas(self.guia, "B01", "P01"), ["B01", "C02", "P01"])

    def test_origen_igual_a_destino(self):
        self.assertEqual(ruta_menos_paradas(self.guia, "B01", "B01"), ["B01"])

    def test_via_cerrada_cambia_la_ruta(self):
        self.guia.cerrar_via("B01", "C02")
        self.assertEqual(ruta_menos_paradas(self.guia, "B01", "P01"),
                         ["B01", "C01", "C02", "P01"])

    def test_cierre_deja_sin_ruta(self):
        self.guia.cerrar_via("C02", "P01")
        self.assertIsNone(ruta_menos_paradas(self.guia, "B01", "P01"))

    def test_nodo_inexistente(self):
        with self.assertRaises(ValueError):
            ruta_menos_paradas(self.guia, "Z99", "P01")
        with self.assertRaises(ValueError):
            ruta_menos_paradas(self.guia, "B01", "Z99")

    def test_respeta_el_sentido_de_las_vias(self):
        g = cargar("casos_borde/sin_ruta_nodos.csv", "casos_borde/sin_ruta_aristas.csv")
        self.assertIsNone(ruta_menos_paradas(g, "B01", "P01"))

    def test_destino_aislado(self):
        g = cargar("casos_borde/aislado_nodos.csv", "casos_borde/aislado_aristas.csv")
        self.assertIsNone(ruta_menos_paradas(g, "B01", "P02"))

    def test_red_de_quito(self):
        d, _ = bfs(cargar("nodos.csv", "aristas.csv"), "B01")
        self.assertEqual(len(d), 30)            # todos menos la Zona Aislada
        self.assertNotIn("P25", d)


if __name__ == "__main__":
    unittest.main()
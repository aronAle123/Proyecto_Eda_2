"""Pruebas del grafo (lista de adyacencia) y de la matriz de adyacencia."""
import os
import unittest

from estructuras.grafo import Grafo
from estructuras.matriz_adyacencia import MatrizAdyacencia
from modelos.entidades import Arista

DATOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos")

REDES = {
    "quito": ("nodos.csv", "aristas.csv"),
    "guia": ("red_guia/nodos.csv", "red_guia/aristas.csv"),
    "aislado": ("casos_borde/aislado_nodos.csv", "casos_borde/aislado_aristas.csv"),
    "desconectado": ("casos_borde/desconectado_nodos.csv", "casos_borde/desconectado_aristas.csv"),
    "sin_ruta": ("casos_borde/sin_ruta_nodos.csv", "casos_borde/sin_ruta_aristas.csv"),
}


def cargar(nombre):
    n, a = REDES[nombre]
    return Grafo.desde_csv(os.path.join(DATOS, n), os.path.join(DATOS, a))


class TestGrafoDirigido(unittest.TestCase):
    def setUp(self):
        self.g = cargar("guia")

    def test_tamano(self):
        self.assertEqual(self.g.num_nodos(), 8)
        self.assertEqual(self.g.num_aristas(), 9)

    def test_es_dirigido(self):
        # La guía solo define B01 -> C01; el regreso NO debe crearse solo
        self.assertIsNotNone(self.g.obtener_arista("B01", "C01"))
        self.assertIsNone(self.g.obtener_arista("C01", "B01"))

    def test_vecinos(self):
        self.assertEqual(sorted(self.g.vecinos("B01")), ["C01", "C02"])
        self.assertEqual(self.g.vecinos("P04"), [])  # Centro Histórico no tiene salidas

    def test_cerrar_y_abrir_via(self):
        self.g.cerrar_via("C02", "P01")
        self.assertNotIn("P01", self.g.vecinos("C02"))
        self.assertIn("P01", self.g.vecinos("C02", solo_activas=False))
        self.g.abrir_via("C02", "P01")
        self.assertIn("P01", self.g.vecinos("C02"))

    def test_arista_duplicada(self):
        with self.assertRaises(ValueError):
            self.g.agregar_arista(Arista("B01", "C01", 5, 400))

    def test_nodo_aislado(self):
        g = cargar("aislado")
        self.assertTrue(g.es_aislado("P02"))
        self.assertFalse(g.es_aislado("P01"))


class TestListaYMatrizCoinciden(unittest.TestCase):
    def test_mismas_vias_en_todas_las_redes(self):
        for nombre in REDES:
            with self.subTest(red=nombre):
                g = cargar(nombre)
                m = MatrizAdyacencia(g)
                for o in g.nodos:
                    self.assertEqual(sorted(g.vecinos(o, solo_activas=False)),
                                     sorted(m.vecinos(o, solo_activas=False)))
                    for d in g.nodos:
                        # Misma vía (mismo objeto: mismo costo, capacidad y estado) o ninguna
                        self.assertIs(g.obtener_arista(o, d), m.obtener_arista(o, d))

    def test_cierre_se_refleja_en_la_matriz(self):
        g = cargar("guia")
        m = MatrizAdyacencia(g)
        g.cerrar_via("B01", "C01")
        self.assertFalse(m.existe_arista("B01", "C01", solo_activas=True))
        self.assertTrue(m.existe_arista("B01", "C01", solo_activas=False))

    def test_costo_cero_no_es_inexistente(self):
        g = cargar("guia")
        g.obtener_arista("B01", "C01").costo_distancia = 0
        m = MatrizAdyacencia(g)
        self.assertTrue(m.existe_arista("B01", "C01"))    # existe aunque cueste 0
        self.assertFalse(m.existe_arista("C01", "B01"))   # esta sí no existe

    def test_tamano_matriz(self):
        m = MatrizAdyacencia(cargar("quito"))
        self.assertEqual(m.num_celdas(), 31 * 31)


if __name__ == "__main__":
    unittest.main()

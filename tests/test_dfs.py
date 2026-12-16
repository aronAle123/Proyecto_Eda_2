"""Pruebas de DFS: tiempos d/f, alcanzables, componentes, aislados y ciclos."""
import unittest

from algoritmos.dfs import alcanzables, componentes, dfs, encontrar_ciclo, nodos_aislados
from tests.test_bfs import cargar, grafo_de_clase


class TestDFS(unittest.TestCase):
    def setUp(self):
        self.guia = cargar("red_guia/nodos.csv", "red_guia/aristas.csv")
        self.quito = cargar("nodos.csv", "aristas.csv")
        self.desconectado = cargar("casos_borde/desconectado_nodos.csv",
                                   "casos_borde/desconectado_aristas.csv")

    def test_ejercicio_de_clase(self):
        d, f, _ = dfs(grafo_de_clase(), "A")
        tiempos = {v: (d[v], f[v]) for v in d}
        self.assertEqual(tiempos, {"A": (1, 12), "B": (2, 11), "D": (3, 10),
                                   "F": (4, 9), "E": (5, 8), "C": (6, 7)})

    def test_dfs_completo_visita_todo(self):
        d, f, _ = dfs(self.quito)
        self.assertEqual(len(d), 31)
        self.assertEqual(max(f.values()), 2 * 31)   # el último t es 2|V|

    def test_alcanzables(self):
        # Desde B01 se llega a todos menos a B02
        self.assertEqual(sorted(alcanzables(self.guia, "B01")),
                         ["B01", "C01", "C02", "P01", "P02", "P03", "P04"])

    def test_origen_inexistente(self):
        with self.assertRaises(ValueError):
            alcanzables(self.guia, "Z99")

    def test_componentes(self):
        self.assertEqual(componentes(self.desconectado), [["B01", "P01"], ["B02", "P02"]])
        self.assertEqual(len(componentes(self.guia)), 1)
        self.assertEqual(len(componentes(self.quito)), 2)

    def test_nodos_aislados(self):
        self.assertEqual(nodos_aislados(self.quito), ["P25"])
        self.assertEqual(nodos_aislados(self.guia), [])

    def test_cerrar_una_via_aisla_un_nodo(self):
        self.guia.cerrar_via("C02", "P02")
        self.assertEqual(nodos_aislados(self.guia), ["P02"])

    def test_red_sin_ciclos(self):
        self.assertIsNone(encontrar_ciclo(self.guia))

    def test_encuentra_un_ciclo(self):
        self.assertEqual(encontrar_ciclo(self.desconectado), ["B01", "P01", "B01"])

    def test_ciclo_desaparece_al_cerrar_vias(self):
        self.desconectado.cerrar_via("P01", "B01")
        self.desconectado.cerrar_via("P02", "B02")
        self.assertIsNone(encontrar_ciclo(self.desconectado))


if __name__ == "__main__":
    unittest.main()
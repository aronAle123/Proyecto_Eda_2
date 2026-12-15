"""Pruebas del cargador. Ejecutar desde la carpeta del proyecto: python -m unittest -v"""
import os
import tempfile
import unittest

from modelos.cargador_csv import cargar_red, ErrorDatos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos")


def _archivo_temporal(contenido):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(contenido)
    f.close()
    return f.name


NODOS_OK = "id_nodo,nombre,tipo,x,y\nB01,Bodega,bodega,0,0\nP01,Entrega,punto_entrega,1,1\n"
ENC_ARISTAS = "origen,destino,costo_distancia,capacidad_max,activa\n"


class TestCargaRedesReales(unittest.TestCase):
    def test_red_quito(self):
        nodos, aristas = cargar_red(os.path.join(DATOS, "nodos.csv"), os.path.join(DATOS, "aristas.csv"))
        self.assertEqual(len(nodos), 31)
        self.assertEqual(len(aristas), 97)

    def test_red_guia(self):
        nodos, aristas = cargar_red(os.path.join(DATOS, "red_guia", "nodos.csv"),
                                    os.path.join(DATOS, "red_guia", "aristas.csv"))
        self.assertEqual(len(nodos), 8)
        self.assertEqual(len(aristas), 9)


class TestValidaciones(unittest.TestCase):
    def _cargar(self, nodos, aristas):
        return cargar_red(_archivo_temporal(nodos), _archivo_temporal(aristas))

    def test_id_repetido(self):
        with self.assertRaises(ErrorDatos):
            self._cargar(NODOS_OK + "B01,Otra,bodega,2,2\n", ENC_ARISTAS)

    def test_tipo_invalido(self):
        with self.assertRaises(ErrorDatos):
            self._cargar("id_nodo,nombre,tipo,x,y\nX01,Raro,tienda,0,0\n", ENC_ARISTAS)

    def test_extremo_inexistente(self):
        with self.assertRaises(ErrorDatos):
            self._cargar(NODOS_OK, ENC_ARISTAS + "B01,Z99,3,100,true\n")

    def test_distancia_negativa(self):
        with self.assertRaises(ErrorDatos):
            self._cargar(NODOS_OK, ENC_ARISTAS + "B01,P01,-3,100,true\n")

    def test_valor_no_numerico(self):
        with self.assertRaises(ErrorDatos):
            self._cargar(NODOS_OK, ENC_ARISTAS + "B01,P01,tres,100,true\n")

    def test_via_repetida(self):
        with self.assertRaises(ErrorDatos):
            self._cargar(NODOS_OK, ENC_ARISTAS + "B01,P01,3,100,true\nB01,P01,4,90,true\n")

    def test_costo_cero_es_valido(self):
        # La guía pide distinguir una vía de costo 0 de una vía inexistente
        _, aristas = self._cargar(NODOS_OK, ENC_ARISTAS + "B01,P01,0,100,true\n")
        self.assertEqual(aristas[0].costo_distancia, 0)

    def test_sentido_inverso_es_otra_via(self):
        _, aristas = self._cargar(NODOS_OK, ENC_ARISTAS + "B01,P01,3,100,true\nP01,B01,3,100,false\n")
        self.assertEqual(len(aristas), 2)
        self.assertFalse(aristas[1].activa)


if __name__ == "__main__":
    unittest.main()

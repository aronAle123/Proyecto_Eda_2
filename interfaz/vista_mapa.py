"""
Dibuja la red (nodos y vías dirigidas) sobre el mapa.
Basado en VistaMapa del proyecto original QuitoExpressFinal:
  - Red de Quito: misma imagen de fondo y misma conversión de coordenadas
    (x + 175, y * 0.72 + 60), así los nodos caen en su barrio.
  - Otras redes (guía, casos borde): no tienen mapa, se escalan al área disponible.
Solo dibuja lo que le pasan: no ejecuta algoritmos.
"""
import math
import os

import pygame

from interfaz import widgets as w

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _asset(nombre):
    return os.path.join(RAIZ, "assets", nombre)


class VistaMapa:
    RADIO = {"bodega": 13, "centro": 12, "punto_entrega": 6}

    def __init__(self, area):
        self.area = pygame.Rect(area)
        self.fondo = None
        self.mapa = None
        self.grafo = None
        self.usar_mapa = False
        self.pos = {}
        self.fuente_letra = None

    # ---------- configuración ----------
    def cargar_imagenes(self):
        self.fuente_letra = pygame.font.SysFont("arial", 14, bold=True)
        self.fuente_letra_chica = pygame.font.SysFont("arial", 10, bold=True)
        try:
            self.fondo = pygame.transform.smoothscale(
                pygame.image.load(_asset("Mapa0.png")).convert(), (1100, 780))
            self.mapa = pygame.transform.smoothscale(
                pygame.image.load(_asset("Mapa1.png")).convert(), (550, 590))
        except (pygame.error, FileNotFoundError):
            self.fondo = self.mapa = None   # sin imágenes se dibuja sobre fondo liso

    def set_grafo(self, grafo, usar_mapa):
        self.grafo = grafo
        self.usar_mapa = usar_mapa and self.fondo is not None
        self.pos = self._calcular_posiciones()

    def _calcular_posiciones(self):
        nodos = self.grafo.nodos
        if self.usar_mapa:
            # misma transformación que el proyecto original
            return {i: (n.x + 175, n.y * 0.72 + 60) for i, n in nodos.items()}
        xs = [n.x for n in nodos.values()]
        ys = [n.y for n in nodos.values()]
        ancho = (max(xs) - min(xs)) or 1
        alto = (max(ys) - min(ys)) or 1
        margen = 120
        escala = min((self.area.w - 2 * margen) / ancho, (self.area.h - 2 * margen) / alto)
        return {i: (self.area.x + margen + (n.x - min(xs)) * escala,
                    self.area.y + margen + (n.y - min(ys)) * escala)
                for i, n in nodos.items()}

    def nodo_en(self, punto, radio=16):
        for id_nodo, (x, y) in self.pos.items():
            if (punto[0] - x) ** 2 + (punto[1] - y) ** 2 <= radio ** 2:
                return id_nodo
        return None

    # ---------- dibujo ----------
    def dibujar(self, pantalla, fuente, resultado):
        """resultado: diccionario que arma la app con lo que hay que resaltar."""
        if self.usar_mapa:
            pantalla.blit(self.fondo, (0, 0))
            pantalla.blit(self.mapa, (313, 16))
        else:
            pygame.draw.rect(pantalla, w.COLOR_FONDO_MAPA, self.area)
        self._dibujar_vias(pantalla, resultado)
        self._dibujar_nodos(pantalla, fuente, resultado)

    def _dibujar_vias(self, pantalla, r):
        pintadas = r.get("aristas_color", {})        # (u, v) -> color, sin importar el sentido
        dibujadas = set()
        for arista in self.grafo.todas_las_aristas():
            u, v = arista.origen, arista.destino
            par = tuple(sorted((u, v)))
            doble = self.grafo.obtener_arista(v, u) is not None
            if doble and par in dibujadas:
                continue
            dibujadas.add(par)

            color, ancho = w.COLOR_VIA, 2
            if not arista.activa:
                color = w.COLOR_VIA_CERRADA
            if par in pintadas:
                color, ancho = pintadas[par], 5
            a, b = self.pos[u], self.pos[v]
            pygame.draw.line(pantalla, color, a, b, ancho)
            if not doble:                             # sentido único: flecha
                self._flecha(pantalla, a, b, v, color)

    def _flecha(self, pantalla, a, b, destino, color):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        r = self.RADIO[self.grafo.nodos[destino].tipo] + 3
        punta = (b[0] - r * math.cos(ang), b[1] - r * math.sin(ang))
        lado = 10
        p1 = (punta[0] - lado * math.cos(ang - 0.45), punta[1] - lado * math.sin(ang - 0.45))
        p2 = (punta[0] - lado * math.cos(ang + 0.45), punta[1] - lado * math.sin(ang + 0.45))
        pygame.draw.polygon(pantalla, color, [punta, p1, p2])

    def _dibujar_nodos(self, pantalla, fuente, r):
        """
        Cada tipo tiene forma, color y letra propios, y NO cambian con los resultados:
          bodega = cuadrado naranja con "B", centro = rombo azul con "C",
          punto de entrega = círculo gris pequeño.
        El color de un resultado (componente, árbol, ruta) se dibuja como un ANILLO alrededor.
        """
        color_resultado = r.get("nodos_color", {})
        etiquetas = r.get("etiquetas", {})
        origen, destino = r.get("origen"), r.get("destino")
        for id_nodo, (x, y) in self.pos.items():
            nodo = self.grafo.nodos[id_nodo]
            radio = self.RADIO[nodo.tipo]

            if id_nodo in color_resultado:            # anillo del resultado
                pygame.draw.circle(pantalla, color_resultado[id_nodo], (x, y), radio + 6)
                pygame.draw.circle(pantalla, (255, 255, 255), (x, y), radio + 2)

            dibujar_forma_tipo(pantalla, nodo.tipo, (x, y), radio, self.fuente_letra)

            if id_nodo in (origen, destino):
                color = w.COLOR_ACENTO if id_nodo == origen else w.COLOR_RUTA
                pygame.draw.circle(pantalla, color, (x, y), radio + 10, 3)

            texto = f"{id_nodo} {nodo.nombre}" if not self.usar_mapa else id_nodo
            if id_nodo in etiquetas:
                texto += f"  [{etiquetas[id_nodo]}]"
            render = fuente.render(texto, True, w.COLOR_TEXTO_OSCURO)
            fondo = render.get_rect(midtop=(x, y + radio + 8)).inflate(6, 2)
            pygame.draw.rect(pantalla, (255, 255, 255), fondo, border_radius=4)
            pantalla.blit(render, render.get_rect(center=fondo.center))


def dibujar_forma_tipo(pantalla, tipo, centro, radio, fuente_letra=None):
    """Dibuja la forma de un tipo de nodo. También la usa la leyenda del panel."""
    x, y = centro
    borde = (30, 30, 30)
    if tipo == "bodega":
        rect = pygame.Rect(0, 0, radio * 2, radio * 2)
        rect.center = (x, y)
        pygame.draw.rect(pantalla, w.COLOR_BODEGA, rect, border_radius=3)
        pygame.draw.rect(pantalla, borde, rect, width=2, border_radius=3)
        letra = "B"
    elif tipo == "centro":
        puntos = [(x, y - radio - 2), (x + radio + 2, y), (x, y + radio + 2), (x - radio - 2, y)]
        pygame.draw.polygon(pantalla, w.COLOR_CENTRO, puntos)
        pygame.draw.polygon(pantalla, borde, puntos, width=2)
        letra = "C"
    else:
        pygame.draw.circle(pantalla, w.COLOR_ENTREGA, (x, y), radio)
        pygame.draw.circle(pantalla, borde, (x, y), radio, width=1)
        letra = None
    if letra and fuente_letra:
        render = fuente_letra.render(letra, True, (255, 255, 255))
        pantalla.blit(render, render.get_rect(center=(x, y + 1)))

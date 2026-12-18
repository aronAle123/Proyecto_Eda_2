"""
Componentes visuales reutilizables (botones y colores).
Basado en la clase Boton y la paleta del proyecto original QuitoExpressFinal.
Solo dibuja: no calcula nada del grafo.
"""
import pygame

# Paleta (tomada del proyecto original)
COLOR_FONDO_MAPA = (237, 239, 243)
COLOR_PANEL = (20, 22, 26)
COLOR_PANEL_TARJETA = (33, 35, 40)
COLOR_TEXTO_CLARO = (243, 245, 248)
COLOR_TEXTO_GRIS = (154, 161, 172)
COLOR_TEXTO_OSCURO = (26, 26, 26)
COLOR_ACENTO = (255, 107, 53)
COLOR_BOTON = (44, 46, 51)
COLOR_BORDE = (70, 74, 82)
COLOR_EXITO = (143, 227, 168)
COLOR_ERROR = (240, 149, 149)

# Nodos por tipo
COLOR_BODEGA = (255, 107, 53)
COLOR_CENTRO = (41, 121, 255)
COLOR_ENTREGA = (120, 126, 138)

# Vías
COLOR_VIA = (150, 156, 168)
COLOR_VIA_CERRADA = (20, 20, 20)
COLOR_RUTA = (41, 121, 255)
COLOR_CICLO = (214, 40, 40)

# Un color por componente o por árbol del bosque
COLORES_GRUPOS = [
    (46, 160, 67), (155, 89, 182), (230, 126, 34),
    (26, 188, 156), (231, 76, 60), (241, 196, 15), (52, 152, 219),
]


class Boton:
    def __init__(self, rect, texto, accion=None):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.accion = accion          # texto que identifica qué hace el botón
        self.seleccionado = False
        self.activo = True

    def dibujar(self, pantalla, fuente):
        if not self.activo:
            fondo, texto, borde = COLOR_PANEL_TARJETA, COLOR_TEXTO_GRIS, COLOR_PANEL_TARJETA
        elif self.seleccionado:
            fondo, texto, borde = COLOR_ACENTO, (255, 255, 255), COLOR_ACENTO
        else:
            fondo, texto, borde = COLOR_BOTON, COLOR_TEXTO_CLARO, COLOR_BORDE
        pygame.draw.rect(pantalla, fondo, self.rect, border_radius=8)
        pygame.draw.rect(pantalla, borde, self.rect, width=1, border_radius=8)
        render = fuente.render(self.texto, True, texto)
        pantalla.blit(render, render.get_rect(center=self.rect.center))

    def click_en(self, pos):
        return self.activo and self.rect.collidepoint(pos)

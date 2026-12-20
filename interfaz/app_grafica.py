"""
Interfaz gráfica del Hito 1 (Pygame).

Ejecutar desde la raíz del proyecto:
    python -m interfaz.app_grafica

La interfaz solo recoge clics y dibuja. Los cálculos los hacen los módulos de
algoritmos/ (BFS, DFS, Prim), igual que en la consola.
"""
import os

import pygame

from algoritmos.bfs import bfs, ruta_menos_paradas
from algoritmos.dfs import dfs, componentes, nodos_aislados, encontrar_ciclo, alcanzables
from algoritmos.prim import prim
from estructuras.grafo import Grafo
from interfaz import widgets as w
from interfaz.vista_mapa import VistaMapa, dibujar_forma_tipo
from modelos.cargador_csv import ErrorDatos
from algoritmos.kruskal import kruskal

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos")

ANCHO_MAPA, ALTO = 1100, 780
ANCHO_PANEL = 340
ANCHO = ANCHO_MAPA + ANCHO_PANEL

# clave -> (nombre en pantalla, nodos.csv, aristas.csv, ¿dibujar sobre el mapa de Quito?)
REDES = {
    "quito": ("Quito", "nodos.csv", "aristas.csv", True),
    "guia": ("Guía (8 nodos)", "red_guia/nodos.csv", "red_guia/aristas.csv", False),
    "aislado": ("Aislado", "casos_borde/aislado_nodos.csv", "casos_borde/aislado_aristas.csv", False),
    "desconectado": ("Desconectado", "casos_borde/desconectado_nodos.csv",
                     "casos_borde/desconectado_aristas.csv", False),
    "sin_ruta": ("Sin ruta", "casos_borde/sin_ruta_nodos.csv", "casos_borde/sin_ruta_aristas.csv", False),
}


class AppGrafica:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("QuitoExpress 2.0 – Hito 1")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.fuente = pygame.font.SysFont("arial", 13)
        self.fuente_media = pygame.font.SysFont("arial", 15)
        self.fuente_titulo = pygame.font.SysFont("arial", 20, bold=True)
        self.fuente_mono = pygame.font.SysFont("consolas,couriernew,monospace", 13)

        self.vista = VistaMapa((0, 0, ANCHO_MAPA, ALTO))
        self.vista.cargar_imagenes()
        self._crear_botones()

        self.grafo = None
        self.red = None
        self.origen = None
        self.destino = None
        self.resultado = {}
        self.lineas = []        # texto del panel de resultados
        self.scroll = 0
        self.cambiar_red("quito")

    # ---------- botones ----------
    def _crear_botones(self):
        x0 = ANCHO_MAPA + 16
        ancho = ANCHO_PANEL - 32
        self.botones_red = []
        claves = list(REDES)
        for i, clave in enumerate(claves):
            fila, col = divmod(i, 3)
            ancho_b = (ancho - 16) // 3
            rect = (x0 + col * (ancho_b + 8), 70 + fila * 38, ancho_b, 30)
            self.botones_red.append(w.Boton(rect, REDES[clave][0], clave))

        y = 168
        mitad = (ancho - 8) // 2
        self.botones_alg = [
            w.Boton((x0, y, mitad, 34), "BFS", "bfs"),
            w.Boton((x0 + mitad + 8, y, mitad, 34), "DFS completo", "dfs"),
            w.Boton((x0, y + 42, mitad, 34), "Prim", "prim"),
            w.Boton((x0 + mitad + 8, y + 42, mitad, 34), "Kruskal", "kruskal"),
            w.Boton((x0, y + 84, mitad, 30), "DFS origen", "dfs_origen"),
            w.Boton((x0 + mitad + 8, y + 84, mitad, 30), "Limpiar", "limpiar"),
        ]

    # ---------- acciones ----------
    def cambiar_red(self, clave):
        nombre, f_nodos, f_aristas, usar_mapa = REDES[clave]
        try:
            self.grafo = Grafo.desde_csv(os.path.join(DATOS, f_nodos), os.path.join(DATOS, f_aristas))
        except ErrorDatos as e:
            self.lineas = ["Error al cargar la red:", str(e)]
            return
        self.red = clave
        self.vista.set_grafo(self.grafo, usar_mapa)
        for b in self.botones_red:
            b.seleccionado = b.accion == clave
        self.limpiar()
        self.lineas = [f"Red {nombre}: {self.grafo.num_nodos()} nodos, {self.grafo.num_aristas()} vías.",
                       "", "Clic izquierdo: origen y luego destino.",
                       "Clic derecho: quitar selección."]

    def limpiar(self):
        self.origen = self.destino = None
        self.resultado = {}
        self.lineas = []
        self.scroll = 0

    def clic_en_mapa(self, pos, boton_mouse):
        if boton_mouse == 3:
            self.origen = self.destino = None
            self.resultado = {}
            return
        nodo = self.vista.nodo_en(pos)
        if nodo is None:
            return
        if self.origen is None or self.destino is not None:
            self.origen, self.destino = nodo, None
        elif nodo != self.origen:
            self.destino = nodo
        self.resultado = {}

    def _nombre(self, id_nodo):
        return f"{id_nodo} ({self.grafo.nodos[id_nodo].nombre})"

    def ejecutar(self, accion):
        self.scroll = 0
        if accion == "limpiar":
            self.limpiar()
        elif accion in ("bfs", "dfs_origen") and self.origen is None:
            self.lineas = ["Primero elige un origen con clic izquierdo."]
        elif accion == "bfs":
            self._mostrar_bfs()
        elif accion == "dfs":
            self._mostrar_dfs_completo()
        elif accion == "dfs_origen":
            self._mostrar_dfs_origen()
        elif accion == "prim":
            self._mostrar_prim()
        elif accion == "kruskal":
            self._mostrar_kruskal() 

    def _mostrar_bfs(self):
        d, _ = bfs(self.grafo, self.origen)
        r = {"origen": self.origen, "destino": self.destino,
             "etiquetas": {v: f"d={d[v]}" for v in d}}
        self.lineas = [f"BFS desde {self._nombre(self.origen)}",
                       f"Nodos alcanzados: {len(d)} de {self.grafo.num_nodos()}", ""]
        if self.destino:
            ruta = ruta_menos_paradas(self.grafo, self.origen, self.destino)
            if ruta is None:
                self.lineas.append(f"No existe ruta activa hacia {self._nombre(self.destino)}.")
            else:
                r["aristas_color"] = {tuple(sorted(p)): w.COLOR_RUTA for p in zip(ruta, ruta[1:])}
                r["nodos_color"] = {v: w.COLOR_RUTA for v in ruta}
                km = sum(self.grafo.obtener_arista(a, b).costo_distancia for a, b in zip(ruta, ruta[1:]))
                self.lineas += [f"Ruta con menos paradas ({len(ruta) - 1} tramos, {km:g} km):"]
                self.lineas += [f"  {i}. {self._nombre(v)}" for i, v in enumerate(ruta)]
        else:
            self.lineas.append("Elige un destino para ver la ruta.")
            self.lineas += ["", "Nivel (d) de cada nodo:"]
            self.lineas += [f"  {v}: d={d[v]}" for v in sorted(d, key=lambda x: (d[x], x))]
        self.resultado = r

    def _mostrar_dfs_completo(self):
        d, f, padre = dfs(self.grafo)
        grupos = componentes(self.grafo)
        aislados = nodos_aislados(self.grafo)
        ciclo = encontrar_ciclo(self.grafo)
        color_de = {}
        for i, grupo in enumerate(grupos):
            for v in grupo:
                color_de[v] = w.COLORES_GRUPOS[i % len(w.COLORES_GRUPOS)]
        aristas = {tuple(sorted((padre[v], v))): color_de[v] for v in d if padre[v]}
        if ciclo:
            for a, b in zip(ciclo, ciclo[1:]):
                aristas[tuple(sorted((a, b)))] = w.COLOR_CICLO
        self.resultado = {"nodos_color": color_de, "aristas_color": aristas,
                          "etiquetas": {v: f"{d[v]}/{f[v]}" for v in d}}
        self.lineas = ["DFS completo (tiempos d/f)",
                       f"Componentes: {len(grupos)}",
                       f"Aislados: {', '.join(aislados) if aislados else 'ninguno'}",
                       f"Ciclo: {' -> '.join(ciclo) if ciclo else 'ninguno'} (en rojo)", "",
                       "V      P      d    f"]
        for v in sorted(d, key=lambda x: d[x]):
            self.lineas.append(f"{v:<6} {padre[v] or '-':<6} {d[v]:<4} {f[v]}")
        self.lineas += ["", "Componentes:"]
        self.lineas += [f"  {i + 1}. {', '.join(g)}" for i, g in enumerate(grupos)]

    def _mostrar_dfs_origen(self):
        llegan = set(alcanzables(self.grafo, self.origen))
        aislados = set(nodos_aislados(self.grafo))
        sin_acceso = [v for v in sorted(self.grafo.nodos) if v not in llegan and v not in aislados]
        colores = {v: w.COLORES_GRUPOS[0] for v in llegan}
        colores.update({v: w.COLOR_CICLO for v in sin_acceso})
        colores.update({v: (200, 200, 200) for v in aislados})
        self.resultado = {"origen": self.origen, "nodos_color": colores}
        self.lineas = [f"DFS desde {self._nombre(self.origen)}", "",
                       f"Alcanzables (verde): {len(llegan)}",
                       f"Sin acceso desde el origen (rojo): {', '.join(sin_acceso) or 'ninguno'}",
                       f"Aislados (gris claro): {', '.join(sorted(aislados)) or 'ninguno'}", "",
                       "Sin acceso = tiene vías, pero no se llega",
                       "desde este origen. Aislado = no tiene vías."]

    def _mostrar_prim(self):
        res = prim(self.grafo)
        color_de = {}
        for i, arbol in enumerate(res["componentes"]):
            for v in arbol:
                color_de[v] = w.COLORES_GRUPOS[i % len(w.COLORES_GRUPOS)]
        aristas = {tuple(sorted((u, v))): color_de[u] for u, v, _ in res["aristas"]}
        self.resultado = {"nodos_color": color_de, "aristas_color": aristas}
        tipo = "Bosque (red troncal desconectada)" if res["es_bosque"] else "Árbol de expansión mínima"
        self.lineas = ["Prim: red troncal (bodegas y centros)", tipo,
                       f"Costo total: {res['costo_total']:g} km", "",
                       f"Árboles: {len(res['componentes'])}"]
        self.lineas += [f"  {i + 1}. {', '.join(a)}" for i, a in enumerate(res["componentes"])]
        self.lineas += ["", "Vías elegidas:"]
        self.lineas += [f"  {u} -- {v}  ({c:g} km)" for u, v, c in res["aristas"]]

    def _mostrar_kruskal(self):
        res = kruskal(self.grafo)
        color_de = {}
        for i, arbol in enumerate(res["componentes"]):
            for v in arbol:
                color_de[v] = w.COLORES_GRUPOS[i % len(w.COLORES_GRUPOS)]
        aristas = {tuple(sorted((u, v))): color_de[u] for u, v, _ in res["aristas"]}
        self.resultado = {"nodos_color": color_de, "aristas_color": aristas}
        tipo = "Bosque (red troncal desconectada)" if res["es_bosque"] else "Árbol de expansión mínima"
        self.lineas = ["Kruskal: red troncal (bodegas y centros)", tipo,
                       f"Costo total: {res['costo_total']:g} km", "",
                       f"Árboles: {len(res['componentes'])}"]
        self.lineas += [f"  {i + 1}. {', '.join(a)}" for i, a in enumerate(res["componentes"])]
        self.lineas += ["", "Vías elegidas:"]
        self.lineas += [f"  {u} -- {v}  ({c:g} km)" for u, v, c in res["aristas"]]

    # ---------- dibujo del panel ----------
    def dibujar_panel(self):
        x0 = ANCHO_MAPA
        pygame.draw.rect(self.pantalla, w.COLOR_PANEL, (x0, 0, ANCHO_PANEL, ALTO))
        self.pantalla.blit(self.fuente_titulo.render("QuitoExpress 2.0", True, w.COLOR_TEXTO_CLARO),
                           (x0 + 16, 14))
        self.pantalla.blit(self.fuente.render("Red:", True, w.COLOR_TEXTO_GRIS), (x0 + 16, 48))
        for b in self.botones_red + self.botones_alg:
            b.dibujar(self.pantalla, self.fuente_media)

        y = 300
        sel = [f"Origen: {self._nombre(self.origen) if self.origen else '—'}",
               f"Destino: {self._nombre(self.destino) if self.destino else '—'}"]
        for t in sel:
            self.pantalla.blit(self.fuente_media.render(t, True, w.COLOR_TEXTO_CLARO), (x0 + 16, y))
            y += 22

        caja = pygame.Rect(x0 + 12, y + 10, ANCHO_PANEL - 24, ALTO - y - 70)
        pygame.draw.rect(self.pantalla, w.COLOR_PANEL_TARJETA, caja, border_radius=8)
        self.pantalla.set_clip(caja.inflate(-12, -12))
        ty = caja.y + 8 - self.scroll
        visibles = self._ajustar_lineas(self.lineas, caja.w - 24)
        for linea in visibles:
            self.pantalla.blit(self.fuente_mono.render(linea, True, w.COLOR_TEXTO_CLARO), (caja.x + 10, ty))
            ty += 17
        self.pantalla.set_clip(None)
        self.caja_resultados = caja
        self.alto_contenido = len(visibles) * 17 + 16

        self._dibujar_leyenda(x0 + 16, ALTO - 52)

    def _ajustar_lineas(self, lineas, ancho):
        """Parte las líneas largas para que quepan en el panel."""
        salida = []
        for linea in lineas:
            sangria = " " * (len(linea) - len(linea.lstrip()) + 2)
            while self.fuente_mono.size(linea)[0] > ancho:
                corte = len(linea)
                while corte > 1 and self.fuente_mono.size(linea[:corte])[0] > ancho:
                    corte -= 1
                espacio = linea.rfind(" ", 0, corte)
                if espacio > len(sangria):
                    corte = espacio
                salida.append(linea[:corte])
                linea = sangria + linea[corte:].lstrip()
            salida.append(linea)
        return salida

    def _dibujar_nombre_bajo_cursor(self):
        """Al pasar el mouse sobre un nodo muestra su nombre completo."""
        pos = pygame.mouse.get_pos()
        if pos[0] >= ANCHO_MAPA:
            return
        nodo = self.vista.nodo_en(pos)
        if nodo is None:
            return
        n = self.grafo.nodos[nodo]
        texto = f"{nodo}: {n.nombre} ({n.tipo.replace('_', ' ')})"
        render = self.fuente_media.render(texto, True, w.COLOR_TEXTO_CLARO)
        caja = render.get_rect(topleft=(pos[0] + 14, pos[1] + 10)).inflate(12, 8)
        caja.right = min(caja.right, ANCHO_MAPA - 4)
        pygame.draw.rect(self.pantalla, w.COLOR_PANEL, caja, border_radius=6)
        self.pantalla.blit(render, render.get_rect(center=caja.center))

    def _dibujar_leyenda(self, x, y):
        items = [("Bodega", "bodega"), ("Centro", "centro"), ("Entrega", "punto_entrega")]
        for nombre, tipo in items:
            dibujar_forma_tipo(self.pantalla, tipo, (x + 9, y + 8), 8, self.vista.fuente_letra_chica)
            self.pantalla.blit(self.fuente.render(nombre, True, w.COLOR_TEXTO_GRIS), (x + 22, y))
            x += 95
        self.pantalla.blit(self.fuente.render("Flecha = un sentido · Anillo de color = resultado",
                                              True, w.COLOR_TEXTO_GRIS), (ANCHO_MAPA + 16, y + 24))

    def dibujar(self):
        self.pantalla.fill(w.COLOR_FONDO_MAPA)
        res = dict(self.resultado)
        res.setdefault("origen", self.origen)
        res.setdefault("destino", self.destino)
        self.vista.dibujar(self.pantalla, self.fuente, res)
        self._dibujar_nombre_bajo_cursor()
        self.dibujar_panel()
        pygame.display.flip()

    # ---------- bucle principal ----------
    def manejar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button in (1, 3):
            if evento.pos[0] < ANCHO_MAPA:
                self.clic_en_mapa(evento.pos, evento.button)
                return
            for b in self.botones_red:
                if b.click_en(evento.pos):
                    self.cambiar_red(b.accion)
                    return
            for b in self.botones_alg:
                if b.click_en(evento.pos):
                    self.ejecutar(b.accion)
                    return
        elif evento.type == pygame.MOUSEWHEEL and hasattr(self, "caja_resultados"):
            maximo = max(0, self.alto_contenido - self.caja_resultados.h)
            self.scroll = min(maximo, max(0, self.scroll - evento.y * 30))

    def ejecutar_bucle(self):
        reloj = pygame.time.Clock()
        corriendo = True
        while corriendo:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    corriendo = False
                else:
                    self.manejar_evento(evento)
            self.dibujar()
            reloj.tick(30)
        pygame.quit()


def main():
    AppGrafica().ejecutar_bucle()


if __name__ == "__main__":
    main()

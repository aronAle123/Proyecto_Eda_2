# QuitoExpress 2.0 – Optimizador de red logística urbana

Proyecto integrador de **Estructura de Datos y Algoritmos II (ICCD442)** – EPN, FIS, periodo 2026-B.

Modela la red de bodegas, centros de distribución y puntos de entrega de Quito como un grafo dirigido propio y aplica BFS, DFS, Prim, Dijkstra, flujo máximo (Edmonds-Karp) y la mochila 0/1, contrastando la complejidad teórica con mediciones reales.

Basado en los datos (zonas, coordenadas y distancias) de [QuitoExpressFinal](https://github.com/aronAle123/QuitoExpressFinal), proyecto anterior de aronAle123. El código de esta versión es nuevo.

## Requisitos

- Python 3.10 o superior
- pygame (solo para la interfaz gráfica): `pip install -r requirements.txt`

Todos los comandos se ejecutan desde la raíz del proyecto, con `python -m`.

## Interfaz gráfica (demo)

```
python -m interfaz.app_grafica
```

Mapa de Quito, red de la guía y casos borde; BFS, DFS (tabla d/f) y Prim. Guía de uso: `documentacion/GUIA_INTERFAZ.md`.

## Consola (respaldo)

```
python -m interfaz.consola
```

## Ejecutar las pruebas

Desde esta carpeta:

```
python -m unittest -v
```

## Estructura

| Carpeta | Contenido |
|---|---|
| `datos/` | Archivos CSV: red de Quito, red de 8 nodos de la guía y casos borde |
| `modelos/` | `Nodo`, `Arista` y el cargador/validador de CSV |
| `estructuras/` | `Grafo` (lista de adyacencia) y `MatrizAdyacencia` |
| `algoritmos/` | BFS, DFS, Prim, Dijkstra, Edmonds-Karp |
| `optimizacion/` | Mochila voraz y exacta |
| `simulacion/` | Cierres de vías y vehículos |
| `interfaz/` | Interfaz Pygame |
| `benchmark/` | Scripts de medición de tiempo y memoria |
| `tests/` | Pruebas automáticas |
| `documentacion/` | Decisiones del equipo, evidencias e informe |

## Formato de datos

`nodos.csv`: `id_nodo, nombre, tipo, x, y`
- `tipo`: `bodega`, `centro` o `punto_entrega`
- `x`, `y`: posición en el mapa, en píxeles

`aristas.csv`: `origen, destino, costo_distancia, capacidad_max, activa`
- Cada fila es **un solo sentido**; una vía de doble sentido ocupa dos filas
- `costo_distancia`: kilómetros
- `capacidad_max`: paquetes por hora
- `activa`: `true` o `false`

## Equipo

- Kike y Aaron: datos y estructuras
- Jade: BFS y DFS
- Karla: MST (Prim) y consola

## Uso de IA

Se usó Claude (Anthropic) como apoyo para la planificación, la estructura inicial y la explicación del código. Se declara también en el informe técnico.

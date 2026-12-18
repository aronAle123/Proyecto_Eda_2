# Guía de uso – Interfaz gráfica (Hito 1)

Interfaz en Pygame para mostrar en vivo BFS, DFS y Prim sobre la red de Quito, la red de la guía y los casos borde. Solo dibuja y recoge clics: los cálculos los hacen los módulos de `algoritmos/`.

## 1. Instalar y abrir

Desde la **raíz del proyecto** (la carpeta que tiene `algoritmos/`, `datos/`, `interfaz/`...):

```
pip install -r requirements.txt
python -m interfaz.app_grafica
```

Importante: usar `python -m ...`. Con `python interfaz/app_grafica.py` sale `ModuleNotFoundError: No module named 'algoritmos'`.

En PyCharm: Run → Edit Configurations → **+ Python** → en "script path" cambiar a **Module name** y escribir `interfaz.app_grafica`; "Working directory" = raíz del proyecto.

## 2. La pantalla

| Zona | Qué hay |
|---|---|
| Izquierda | Mapa con nodos y vías. **Bodega** = cuadrado naranja con "B". **Centro** = rombo azul con "C". **Punto de entrega** = círculo gris pequeño. La forma de cada tipo nunca cambia |
| Anillos de color | Resultado del algoritmo: componente del DFS, árbol de Prim o nodos de la ruta del BFS. El anillo naranja grueso marca el origen y el azul el destino |
| Vías | Línea sin flecha = doble sentido. Línea con flecha = un solo sentido. Línea negra = vía cerrada |
| Derecha, arriba | Botones para elegir la red: Quito, Guía, Aislado, Desconectado, Sin ruta |
| Derecha, centro | Botones de algoritmos: BFS, Prim, DFS completo, DFS desde origen, Limpiar |
| Derecha, abajo | Origen y destino elegidos y el panel de resultados (se desplaza con la rueda del mouse) |

En la red de Quito el mapa muestra solo el ID de cada nodo. Pasa el mouse sobre un nodo para ver su nombre y tipo.

## 3. Uso con el mouse

- **Clic izquierdo** en un nodo: primero marca el **origen** (anillo naranja), el segundo clic marca el **destino** (anillo azul). Un tercer clic empieza de nuevo con un origen nuevo.
- **Clic derecho** en el mapa: quita origen y destino.
- **Rueda del mouse** sobre el panel: desplaza los resultados.

## 4. Qué hace cada botón

| Botón | Necesita | Muestra |
|---|---|---|
| **BFS** | Origen (y destino opcional) | Con destino: la ruta con menos paradas en azul, con tramos y km. Sin destino: el nivel `d` de cada nodo. Si no hay ruta, lo dice |
| **DFS completo** | Nada | Cada componente de un color, las vías del árbol DFS, la etiqueta `[d/f]` en cada nodo, la tabla V · P · d · f, los aislados y un ciclo en rojo |
| **DFS desde origen** | Origen | Verde = alcanzable. Rojo = sin acceso desde el origen (tiene vías pero no se llega). Gris claro = aislado (sin vías) |
| **Prim** | Nada | Red troncal entre bodegas y centros. Cada árbol del bosque de un color, costo total en km y vías elegidas |
| **Limpiar** | — | Borra resultados y selección |

## 5. Guion rápido para la demo

1. **Guía (8 nodos)** → origen B01, destino P01 → **BFS**: B01 → C02 → P01, 2 tramos.
2. **DFS completo**: tabla d/f; B02 aparece como nueva raíz (15/16).
3. **Prim**: árbol de 21 km.
4. **Quito** → origen P04 (Carcelén), destino P10 (La Mariscal) → **BFS**: P04 → C01 → C02 → P10.
5. **DFS completo**: 2 componentes; P25 (Zona Aislada) sola.
6. **Prim**: bosque de 2 árboles (norte y sur), 18 km.
7. **Sin ruta** → origen B01, destino P01 → **BFS**: "No existe ruta". Luego **DFS desde origen**: P01 en rojo (sin acceso).
8. **Aislado** → **DFS completo**: P02 aparece como aislado.
9. **Desconectado** → **Prim**: bosque de 2 árboles de un nodo.

Si algo falla, la consola sigue disponible: `python -m interfaz.consola`.

## 6. Archivos

| Archivo | Qué hace |
|---|---|
| `interfaz/app_grafica.py` | Ventana, botones, clics y panel de resultados. Llama a `algoritmos/` |
| `interfaz/vista_mapa.py` | Dibuja nodos, vías y flechas. Para Quito usa el mapa y la misma conversión de coordenadas del proyecto original (x + 175, y · 0.72 + 60) |
| `interfaz/widgets.py` | Botón y colores, tomados del proyecto original |
| `assets/Mapa0.png`, `assets/Mapa1.png` | Imágenes del mapa del proyecto original |

No se modificó ningún archivo existente: datos, modelos, estructuras, algoritmos, consola y pruebas quedan igual.

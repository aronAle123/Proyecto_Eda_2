# Decisiones del equipo – QuitoExpress 2.0 (Hito 1)

## Red de Quito
- Base: las 31 zonas y 52 conexiones del repo original (`datos_zonas.py`), migradas a `datos/`.
- **Bodegas (2):** B01 Local A - Norte, B02 Local B - Sur.
- **Centros de distribución (4):** C01 Cotocollao, C02 Iñaquito, C03 La Magdalena, C04 Chillogallo.
- **Puntos de entrega (25):** P01–P25. P25 = Zona Aislada (caso borde: nodo sin conexiones).
- IDs tipo B01/C01/P01 para evitar problemas con tildes, ñ y espacios.

## Formato de archivos
- `nodos.csv`: `id_nodo, nombre, tipo, x, y` (x, y = píxeles del mapa; no tocar).
- `aristas.csv`: `origen, destino, costo_distancia (km), capacidad_max, activa`.
- Cada fila es **un solo sentido**. Doble vía = dos filas.

## Vías de un solo sentido (5)
- La Libertad → Centro Histórico
- Itchimbía → Centro Histórico
- Centro Histórico → La Magdalena
- Chimbacalle → La Ferroviaria
- Guamaní → Turubamba

La red sigue siendo fuertemente conexa (salvo Zona Aislada).

## Capacidad (paquetes/hora), por niveles
- Troncal (bodega/centro ↔ bodega/centro): 300–450
- Centro o bodega ↔ barrio: 150–250
- Barrio ↔ barrio y todo lo del Centro Histórico: 50–120
- Todas las vías comienzan activas.

## Pendiente
- [ ] Llenar `documentacion/tabla_distancias_reales.csv` con km de Google Maps y tipo de vía real (repartir entre integrantes).
- [ ] Recalcular capacidades según el tipo de vía real.
- [ ] Ejecutar el QuitoExpress original y documentar con capturas.

## Casos borde (`datos/casos_borde/`)
- `aislado_*`: un nodo sin conexiones.
- `desconectado_*`: dos componentes separadas.
- `sin_ruta_*`: el destino existe pero no se puede llegar (solo hay vía P01 → C01).

"""Entidades básicas de la red logística: nodos y aristas (vías dirigidas)."""
from dataclasses import dataclass

TIPOS_VALIDOS = ("bodega", "centro", "punto_entrega")


@dataclass
class Nodo:
    id_nodo: str      # Ej.: "B01"
    nombre: str       # Ej.: "Local A - Norte"
    tipo: str         # bodega | centro | punto_entrega
    x: float          # Coordenada en el mapa (píxeles)
    y: float


@dataclass
class Arista:
    """Una vía en UN solo sentido: de origen a destino."""
    origen: str
    destino: str
    costo_distancia: float  # km
    capacidad_max: int      # paquetes por hora
    activa: bool = True     # False = vía cerrada

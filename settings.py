import os

BASE = os.path.dirname(os.path.abspath(__file__))


def ruta(*partes):
    """Ruta absoluta dentro de la carpeta assets/."""
    return os.path.join(BASE, "assets", *partes)


ANCHO, ALTO = 960, 640
FPS = 60
TILE = 32
TOTAL_NIVELES = 5
VIDAS_INICIALES = 3
HP_MAX = 100
MUNICION_INICIAL = 12
VEL_JUGADOR = 190          # pixeles por segundo
GID_MURO = 2               # tile "muro" dentro de tileset.png (1 = piso, 3 = piso decorado)
RADIO_DETECCION = 170      # enemigo con maquina de estados
RADIO_PERDIDA = 280        # mayor que la deteccion, para que no "parpadee"

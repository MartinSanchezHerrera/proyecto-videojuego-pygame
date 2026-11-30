import pygame
from settings import ruta

ESTADOS = ["quieto", "caminar", "saltar", "atacar", "dano"]
_cache = {}


def cargar_animaciones(nombre):
    """Lee assets/sprites/<nombre>_<estado>.png (tira horizontal de cuadros cuadrados)."""
    if nombre in _cache:
        return _cache[nombre]
    anims = {}
    for estado in ESTADOS:
        hoja = pygame.image.load(ruta("sprites", f"{nombre}_{estado}.png")).convert_alpha()
        lado = hoja.get_height()
        n = hoja.get_width() // lado
        anims[estado] = [hoja.subsurface((i * lado, 0, lado, lado)).copy() for i in range(n)]
    _cache[nombre] = anims
    return anims


class Animador:
    def __init__(self, nombre, fps=8):
        self.anims = cargar_animaciones(nombre)
        self.estado = "quieto"
        self.t = 0.0
        self.fps = fps

    def set(self, estado):
        if estado != self.estado:
            self.estado = estado
            self.t = 0.0

    def actualizar(self, dt):
        self.t += dt

    def frame(self, izquierda=False):
        cuadros = self.anims[self.estado]
        img = cuadros[int(self.t * self.fps) % len(cuadros)]
        return pygame.transform.flip(img, True, False) if izquierda else img

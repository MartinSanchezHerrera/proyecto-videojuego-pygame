import math
import pygame
from settings import ruta

_imgs = {}


class Item:
    """clase: botiquin | municion | llave | powerup"""

    def __init__(self, clase, x, y):
        self.clase = clase
        self.rect = pygame.Rect(x + 4, y + 4, 24, 24)
        if clase not in _imgs:
            _imgs[clase] = pygame.image.load(ruta("sprites", f"item_{clase}.png")).convert_alpha()
        self.img = _imgs[clase]
        self.t = (x + y) % 10

    def dibujar(self, pant, cam, tiempo):
        flota = math.sin(tiempo * 4 + self.t) * 3
        pant.blit(self.img, (self.rect.centerx - 16 - cam[0], self.rect.centery - 16 - cam[1] + flota))

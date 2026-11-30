import os
import pygame
from settings import ruta


class Audio:
    """Efectos en assets/sounds/ y musica en assets/music/ (acepta mp3, ogg o wav)."""

    def __init__(self):
        self.vol = 0.6
        self.sfx = {}
        try:
            pygame.mixer.init()
            self.ok = True
        except pygame.error:
            self.ok = False

    def _buscar(self, carpeta, nombre):
        for ext in (".mp3", ".ogg", ".wav"):
            p = ruta(carpeta, nombre + ext)
            if os.path.exists(p):
                return p
        return None

    def sonido(self, nombre):
        if not self.ok:
            return
        if nombre not in self.sfx:
            p = self._buscar("sounds", nombre)
            try:
                self.sfx[nombre] = pygame.mixer.Sound(p) if p else None
            except pygame.error:
                self.sfx[nombre] = None
        s = self.sfx[nombre]
        if s:
            s.set_volume(self.vol)
            s.play()

    def musica(self, nombre):
        if not self.ok:
            return
        p = self._buscar("music", nombre) if nombre else None
        if p:
            try:
                pygame.mixer.music.load(p)
                pygame.mixer.music.set_volume(self.vol)
                pygame.mixer.music.play(-1)
                return
            except pygame.error:
                pass
        pygame.mixer.music.stop()

    def cambiar_volumen(self, delta):
        self.vol = round(max(0.0, min(1.0, self.vol + delta)), 2)
        if self.ok:
            pygame.mixer.music.set_volume(self.vol)

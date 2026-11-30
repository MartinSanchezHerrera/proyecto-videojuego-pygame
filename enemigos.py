import math
import pygame
from settings import RADIO_DETECCION, RADIO_PERDIDA
from sprites import Animador

TIPOS = {
    "slime":      dict(hp=2, vel=60,  dano=10),
    "murcielago": dict(hp=2, vel=110, dano=10),
    "esqueleto":  dict(hp=3, vel=80,  dano=15),
    "fantasma":   dict(hp=3, vel=90,  dano=15),
    "demonio":    dict(hp=5, vel=85,  dano=20),
}


class Enemigo:
    """Tres patrullajes: 'ab' (A<->B), 'waypoints' (ruta de Tiled) y 'estados' (PATROL/CHASE/RETURN)."""
    TAM = (24, 24)

    def __init__(self, d, rutas):
        self.sprite = d["sprite"]
        cfg = TIPOS[self.sprite]
        self.hp_max = self.hp = cfg["hp"]
        self.vel = cfg["vel"]
        self.dano = cfg["dano"]
        self.patrulla = d["patrulla"]
        self.pos = [d["x"] + 4, d["y"] + 4]
        self.vivo = True
        self.izq = False
        self.dano_t = 0.0
        self.espera = 0.0
        self.t_retorno = 0.0
        self.estado = "PATROL"
        self.retorno = None
        self.anim = Animador(self.sprite)

        cx, cy = self.pos[0] + 12, self.pos[1] + 12
        if d.get("ruta") and d["ruta"] in rutas:
            self.puntos = list(rutas[d["ruta"]])          # patrulla por waypoints
            self.pos = [self.puntos[0][0] - 12, self.puntos[0][1] - 12]
            self.pausa = 0.0
        else:                                              # patrulla A <-> B
            dist = d.get("distancia", 160)
            b = (cx + dist, cy) if d.get("eje", "x") == "x" else (cx, cy + dist)
            self.puntos = [(cx, cy), b]
            self.pausa = 0.4
        self.idx = 1 if len(self.puntos) > 1 else 0

    @property
    def centro(self):
        return self.pos[0] + 12, self.pos[1] + 12

    @property
    def rect(self):
        return pygame.Rect(round(self.pos[0]), round(self.pos[1]), *self.TAM)

    def _ir_a(self, obj, vel, dt, nivel=None):
        cx, cy = self.centro
        vx, vy = obj[0] - cx, obj[1] - cy
        d = math.hypot(vx, vy)
        if d < 3:
            return True
        paso = min(vel * dt, d)
        dx, dy = vx / d * paso, vy / d * paso
        if abs(dx) > 0.01:
            self.izq = dx < 0
        if nivel:
            nivel.mover(self.pos, self.TAM, dx, dy)
        else:
            self.pos[0] += dx
            self.pos[1] += dy
        return False

    def actualizar(self, dt, jugador, nivel):
        self.anim.actualizar(dt)
        self.dano_t = max(0.0, self.dano_t - dt)
        pc = jugador.rect.center
        cx, cy = self.centro
        dist = math.hypot(pc[0] - cx, pc[1] - cy)
        moviendo = True

        if self.patrulla == "estados":
            if self.estado == "PATROL" and dist < RADIO_DETECCION:
                self.estado = "CHASE"
                self.retorno = (cx, cy)
            elif self.estado == "CHASE" and dist > RADIO_PERDIDA:
                self.estado = "RETURN"
                self.t_retorno = 0.0
            elif self.estado == "RETURN" and dist < RADIO_DETECCION:
                self.estado = "CHASE"

        if self.estado == "CHASE":
            self._ir_a(pc, self.vel * 1.7, dt, nivel)
        elif self.estado == "RETURN":
            self.t_retorno += dt
            if self._ir_a(self.retorno, self.vel, dt, nivel) or self.t_retorno > 4:
                self.estado = "PATROL"
        else:
            if self.espera > 0:
                self.espera -= dt
                moviendo = False
            elif self._ir_a(self.puntos[self.idx], self.vel, dt):
                self.idx = (self.idx + 1) % len(self.puntos)
                self.espera = self.pausa

        if self.dano_t > 0:
            est = "dano"
        elif dist < 40:
            est = "atacar"
        elif moviendo:
            est = "caminar"
        else:
            est = "quieto"
        self.anim.set(est)

    def recibir_dano(self, n):
        self.hp -= n
        self.dano_t = 0.25
        if self.hp <= 0:
            self.vivo = False

    def dibujar(self, pant, cam):
        cx, cy = self.centro
        pant.blit(self.anim.frame(self.izq), (cx - 16 - cam[0], cy - 16 - cam[1]))
        if self.hp < self.hp_max:
            x, y = cx - 14 - cam[0], cy - 22 - cam[1]
            pygame.draw.rect(pant, (60, 0, 0), (x, y, 28, 4))
            pygame.draw.rect(pant, (80, 220, 80), (x, y, 28 * self.hp / self.hp_max, 4))

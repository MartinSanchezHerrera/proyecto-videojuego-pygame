import math
import pygame
from settings import HP_MAX, VEL_JUGADOR
from sprites import Animador

PISTOLA = pygame.Surface((16, 8), pygame.SRCALPHA)
pygame.draw.rect(PISTOLA, (70, 70, 80), (0, 1, 15, 5))
pygame.draw.rect(PISTOLA, (40, 40, 50), (2, 5, 4, 3))


class Bala:
    def __init__(self, x, y, dx, dy):
        self.pos = [x, y]
        self.vel = (dx * 520, dy * 520)
        self.rect = pygame.Rect(0, 0, 8, 8)
        self.rect.center = (x, y)
        self.viva = True
        self.t = 0.0

    def actualizar(self, dt, nivel):
        self.pos[0] += self.vel[0] * dt
        self.pos[1] += self.vel[1] * dt
        self.rect.center = (round(self.pos[0]), round(self.pos[1]))
        self.t += dt
        if nivel.choca(self.rect) or self.t > 1.5:
            self.viva = False

    def dibujar(self, pant, cam):
        pygame.draw.circle(pant, (255, 230, 80), (self.rect.centerx - cam[0], self.rect.centery - cam[1]), 4)


class Jugador:
    TAM = (22, 22)

    def __init__(self, x, y):
        self.pos = [x + 5, y + 5]
        self.anim = Animador("jugador")
        self.hp = HP_MAX
        self.invul = self.salto = self.ataque = self.cooldown = self.turbo = self.dano_t = 0.0
        self.mira = (1.0, 0.0)
        self.izq = False
        self.moviendo = False
        self.balas = []

    @property
    def rect(self):
        return pygame.Rect(round(self.pos[0]), round(self.pos[1]), *self.TAM)

    def actualizar(self, dt, teclas, nivel, mouse_mundo):
        dx = int(teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - int(teclas[pygame.K_a] or teclas[pygame.K_LEFT])
        dy = int(teclas[pygame.K_s] or teclas[pygame.K_DOWN]) - int(teclas[pygame.K_w] or teclas[pygame.K_UP])
        self.moviendo = bool(dx or dy)
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        vel = VEL_JUGADOR * (1.6 if self.turbo > 0 else 1)
        nivel.mover(self.pos, self.TAM, dx * vel * dt, dy * vel * dt)

        cx, cy = self.rect.center
        vx, vy = mouse_mundo[0] - cx, mouse_mundo[1] - cy
        d = math.hypot(vx, vy)
        if d > 1:
            self.mira = (vx / d, vy / d)
            self.izq = vx < 0

        for t in ("invul", "salto", "ataque", "cooldown", "turbo", "dano_t"):
            setattr(self, t, max(0.0, getattr(self, t) - dt))

        if self.dano_t > 0:
            est = "dano"
        elif self.salto > 0:
            est = "saltar"
        elif self.ataque > 0:
            est = "atacar"
        elif self.moviendo:
            est = "caminar"
        else:
            est = "quieto"
        self.anim.set(est)
        self.anim.actualizar(dt)

    def disparar(self, estado, audio):
        if self.cooldown > 0 or estado.municion <= 0:
            return
        estado.municion -= 1
        self.cooldown = 0.25
        self.ataque = 0.2
        cx, cy = self.rect.center
        self.balas.append(Bala(cx + self.mira[0] * 14, cy + self.mira[1] * 14, *self.mira))
        audio.sonido("disparo")

    def saltar(self, audio):
        """El salto es un brinco que esquiva el dano por 0.45 s."""
        if self.salto <= 0:
            self.salto = 0.45
            audio.sonido("salto")

    def recibir_dano(self, cantidad, audio):
        if self.invul > 0 or self.salto > 0:
            return False
        self.hp -= cantidad
        self.invul = 1.0
        self.dano_t = 0.3
        audio.sonido("dano")
        return True

    def dibujar(self, pant, cam):
        cx, cy = self.rect.center
        elev = 0
        if self.salto > 0:
            p = 1 - self.salto / 0.45
            elev = -math.sin(math.pi * p) * 14
        if not (self.invul > 0 and int(self.invul * 12) % 2 == 0):
            img = self.anim.frame(self.izq)
            pant.blit(img, (cx - 16 - cam[0], cy - 16 - cam[1] + elev))
        # pistola que sigue al mouse
        ang = math.degrees(math.atan2(self.mira[1], self.mira[0]))
        pis = pygame.transform.flip(PISTOLA, False, True) if self.mira[0] < 0 else PISTOLA
        pis = pygame.transform.rotate(pis, -ang)
        r = pis.get_rect(center=(cx + self.mira[0] * 12 - cam[0], cy + self.mira[1] * 12 - cam[1] + elev + 2))
        pant.blit(pis, r)

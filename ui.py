import pygame
from settings import ANCHO, ALTO, HP_MAX, TOTAL_NIVELES


class UI:
    def __init__(self):
        self.f_g = pygame.font.Font(None, 72)
        self.f_m = pygame.font.Font(None, 36)
        self.f_p = pygame.font.Font(None, 26)

    def texto(self, pant, txt, fuente, color=(255, 255, 255), centro=None, topleft=None, derecha=None):
        img = fuente.render(txt, True, color)
        r = img.get_rect()
        if centro:
            r.center = centro
        elif derecha:
            r.topright = derecha
        else:
            r.topleft = topleft
        pant.blit(img, r)

    def corazon(self, pant, x, y, c=(230, 50, 70)):
        pygame.draw.circle(pant, c, (x + 5, y + 5), 5)
        pygame.draw.circle(pant, c, (x + 13, y + 5), 5)
        pygame.draw.polygon(pant, c, [(x, y + 7), (x + 18, y + 7), (x + 9, y + 18)])

    def hud(self, pant, estado, jugador, nivel):
        panel = pygame.Surface((ANCHO, 58), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        pant.blit(panel, (0, 0))
        for i in range(estado.vidas):
            self.corazon(pant, 10 + i * 24, 6)
        # barra de vida
        pygame.draw.rect(pant, (70, 20, 20), (130, 9, 160, 14))
        pygame.draw.rect(pant, (80, 220, 90), (130, 9, 160 * max(0, jugador.hp) / HP_MAX, 14))
        pygame.draw.rect(pant, (255, 255, 255), (130, 9, 160, 14), 1)
        self.texto(pant, f"Nivel {estado.nivel}/{TOTAL_NIVELES}   {estado.tiempo_texto()}", self.f_m, centro=(ANCHO // 2 + 60, 16))
        self.texto(pant, f"Puntaje {estado.puntaje}", self.f_m, derecha=(ANCHO - 12, 6))
        linea = (f"Municion: {estado.municion}    Llaves: {estado.llaves}/{nivel.llaves_req}    "
                 f"Enemigos: {estado.enemigos_restantes}/{estado.enemigos_total}    Muertes: {estado.muertes}")
        self.texto(pant, linea, self.f_p, topleft=(10, 35))
        if jugador.turbo > 0:
            self.texto(pant, f"TURBO {jugador.turbo:0.1f}s", self.f_p, (255, 170, 40), derecha=(ANCHO - 12, 35))

    def aviso(self, pant, txt):
        img = self.f_p.render(txt, True, (255, 255, 255))
        fondo = pygame.Surface((img.get_width() + 24, 34), pygame.SRCALPHA)
        fondo.fill((0, 0, 0, 170))
        r = fondo.get_rect(center=(ANCHO // 2, ALTO - 36))
        pant.blit(fondo, r)
        pant.blit(img, img.get_rect(center=r.center))

    def tablero(self, pant, titulo, color, estado, pie, extra=None):
        vel = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        vel.fill((0, 0, 0, 170))
        pant.blit(vel, (0, 0))
        caja = pygame.Rect(0, 0, 560, 470)
        caja.center = (ANCHO // 2, ALTO // 2)
        pygame.draw.rect(pant, (25, 28, 40), caja, border_radius=14)
        pygame.draw.rect(pant, color, caja, 3, border_radius=14)
        self.texto(pant, titulo, self.f_g, color, centro=(ANCHO // 2, caja.top + 50))
        filas = [
            ("Nivel actual", f"{estado.nivel} / {TOTAL_NIVELES}"),
            ("Vidas restantes", str(estado.vidas)),
            ("Muertes", str(estado.muertes)),
            ("Enemigos eliminados", str(estado.eliminados)),
            ("Enemigos restantes (nivel)", str(estado.enemigos_restantes)),
            ("Puntaje", str(estado.puntaje)),
            ("Tiempo", estado.tiempo_texto()),
        ]
        y = caja.top + 105
        for nombre, valor in filas:
            self.texto(pant, nombre, self.f_m, (200, 200, 210), topleft=(caja.left + 50, y))
            self.texto(pant, valor, self.f_m, (255, 255, 255), derecha=(caja.right - 50, y))
            y += 38
        if extra:
            self.texto(pant, extra, self.f_p, (255, 220, 120), centro=(ANCHO // 2, caja.bottom - 68))
        self.texto(pant, pie, self.f_p, (170, 170, 185), centro=(ANCHO // 2, caja.bottom - 28))

    def inicio(self, pant, t):
        pant.fill((18, 20, 30))
        self.texto(pant, "ESCAPE DE LA MAZMORRA", self.f_g, (255, 210, 80), centro=(ANCHO // 2, 170))
        self.texto(pant, "Proyecto final - Creacion de Videojuegos", self.f_m, (170, 180, 210), centro=(ANCHO // 2, 225))
        ayuda = ["WASD / flechas: mover", "Mouse: apuntar    Clic o F: disparar", "ESPACIO: saltar (esquiva dano)",
                 "P o ESC: pausa (ajusta volumen)", "Consigue llaves, elimina enemigos y llega a la salida verde"]
        for i, l in enumerate(ayuda):
            self.texto(pant, l, self.f_p, (210, 210, 220), centro=(ANCHO // 2, 320 + i * 30))
        if int(t * 2) % 2 == 0:
            self.texto(pant, "Presiona ENTER para jugar", self.f_m, (120, 230, 140), centro=(ANCHO // 2, 520))

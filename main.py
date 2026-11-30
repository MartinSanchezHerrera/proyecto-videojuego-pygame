import sys
import math
import pygame
from settings import *
from estado import Estado
from audio import Audio
from nivel import Nivel
from jugador import Jugador
from enemigos import Enemigo
from items import Item
from ui import UI


class Juego:
    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Proyecto final - Creacion de Videojuegos")
        self.reloj = pygame.time.Clock()
        self.audio = Audio()
        self.ui = UI()
        self.estado = Estado()
        self.modo = "inicio"          # inicio | jugando | pausa | gameover | victoria
        self.nivel = None
        self.jugador = None
        self.enemigos = []
        self.items = []
        self.aviso = ""
        self.aviso_t = 0.0
        self.cam = (0, 0)
        self.t = 0.0

    # ---------- flujo ----------
    def avisar(self, txt, seg=3):
        self.aviso, self.aviso_t = txt, seg

    def nueva_partida(self):
        self.estado.nuevo_juego()
        self.cargar_nivel(1)
        self.modo = "jugando"

    def cargar_nivel(self, n, tras_muerte=False):
        e = self.estado
        self.nivel = Nivel(n)
        e.nivel = n
        e.reiniciar_nivel(tras_muerte)
        self.jugador = Jugador(*self.nivel.spawn)
        self.enemigos = [Enemigo(d, self.nivel.rutas) for d in self.nivel.enemigos_data]
        self.items = [Item(d["clase"], d["x"], d["y"]) for d in self.nivel.items_data]
        e.enemigos_total = e.enemigos_restantes = len(self.enemigos)
        self.avisar(self.nivel.mensaje, 8)
        self.audio.musica(self.nivel.musica)

    def morir(self):
        e = self.estado
        e.vidas -= 1
        e.muertes += 1
        if e.vidas <= 0:
            self.modo = "gameover"
            self.audio.musica(None)
            self.audio.sonido("gameover")
        else:
            self.cargar_nivel(e.nivel, tras_muerte=True)
            self.avisar("Perdiste una vida: el nivel se reinicia y pierdes llaves y municion", 4)

    def pasar_nivel(self):
        e = self.estado
        e.puntaje += 500
        if e.nivel >= TOTAL_NIVELES:
            self.modo = "victoria"
            self.audio.musica(None)
            self.audio.sonido("victoria")
        else:
            self.audio.sonido("puerta")
            self.cargar_nivel(e.nivel + 1)

    def aplicar_item(self, it):
        e, j = self.estado, self.jugador
        if it.clase == "botiquin":
            j.hp = min(HP_MAX, j.hp + 35)
        elif it.clase == "municion":
            e.municion += 8
        elif it.clase == "llave":
            e.llaves += 1
        elif it.clase == "powerup":
            j.turbo = 6.0
        e.puntaje += 25
        self.audio.sonido("item")

    # ---------- eventos ----------
    def eventos(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type != pygame.KEYDOWN:
                continue
            k = ev.key
            if self.modo == "inicio":
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.nueva_partida()
            elif self.modo == "jugando":
                if k in (pygame.K_ESCAPE, pygame.K_p):
                    self.modo = "pausa"
                elif k == pygame.K_SPACE:
                    self.jugador.saltar(self.audio)
            elif self.modo == "pausa":
                if k in (pygame.K_ESCAPE, pygame.K_p):
                    self.modo = "jugando"
                elif k in (pygame.K_LEFT, pygame.K_MINUS, pygame.K_KP_MINUS):
                    self.audio.cambiar_volumen(-0.1)
                elif k in (pygame.K_RIGHT, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    self.audio.cambiar_volumen(0.1)
                elif k == pygame.K_q:
                    self.audio.musica(None)
                    self.modo = "inicio"
            elif self.modo in ("gameover", "victoria"):
                if k == pygame.K_r:
                    self.nueva_partida()
                elif k == pygame.K_RETURN:
                    self.modo = "inicio"

    # ---------- logica ----------
    def actualizar(self, dt):
        self.t += dt
        if self.modo != "jugando":
            return
        e, j, n = self.estado, self.jugador, self.nivel
        e.tiempo += dt
        self.aviso_t = max(0.0, self.aviso_t - dt)

        # camara
        cx = max(0, min(n.ancho - ANCHO, j.rect.centerx - ANCHO // 2))
        cy = max(0, min(n.alto - ALTO, j.rect.centery - ALTO // 2))
        self.cam = (cx, cy)
        mx, my = pygame.mouse.get_pos()
        mouse_mundo = (mx + cx, my + cy)

        j.actualizar(dt, pygame.key.get_pressed(), n, mouse_mundo)
        if pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_f]:
            j.disparar(e, self.audio)
        for b in j.balas:
            b.actualizar(dt, n)
        for en in self.enemigos:
            en.actualizar(dt, j, n)

        # balas -> enemigos
        for b in j.balas:
            for en in self.enemigos:
                if b.viva and en.vivo and b.rect.colliderect(en.rect):
                    b.viva = False
                    en.recibir_dano(1)
                    if en.vivo:
                        self.audio.sonido("golpe")
                    else:
                        e.puntaje += 100
                        e.eliminados += 1
                        e.enemigos_restantes -= 1
                        self.audio.sonido("enemigo_muere")
        j.balas = [b for b in j.balas if b.viva]
        self.enemigos = [en for en in self.enemigos if en.vivo]

        # enemigos -> jugador
        for en in self.enemigos:
            if en.rect.colliderect(j.rect) and j.recibir_dano(en.dano, self.audio):
                vx, vy = j.rect.centerx - en.centro[0], j.rect.centery - en.centro[1]
                d = math.hypot(vx, vy) or 1
                n.mover(j.pos, j.TAM, vx / d * 18, vy / d * 18)

        # items
        for it in self.items[:]:
            if j.rect.colliderect(it.rect):
                self.aplicar_item(it)
                self.items.remove(it)

        if j.hp <= 0:
            self.morir()
            return

        # meta
        if n.meta and j.rect.colliderect(n.meta):
            if self.meta_abierta():
                self.pasar_nivel()
            else:
                self.avisar(self.requisitos_meta(), 2)

    def meta_abierta(self):
        n, e = self.nivel, self.estado
        return e.llaves >= n.llaves_req and (not n.matar or e.enemigos_restantes == 0)

    def requisitos_meta(self):
        n, e = self.nivel, self.estado
        faltan = []
        if e.llaves < n.llaves_req:
            faltan.append(f"te faltan {n.llaves_req - e.llaves} llave(s)")
        if n.matar and e.enemigos_restantes > 0:
            faltan.append(f"quedan {e.enemigos_restantes} enemigo(s)")
        return "La salida esta cerrada: " + " y ".join(faltan)

    # ---------- dibujo ----------
    def dibujar_mundo(self):
        n, cam = self.nivel, self.cam
        self.pantalla.fill((0, 0, 0))
        self.pantalla.blit(n.superficie, (-cam[0], -cam[1]))
        if n.meta:
            color = (60, 200, 90) if self.meta_abierta() else (200, 60, 60)
            r = n.meta.move(-cam[0], -cam[1])
            pygame.draw.rect(self.pantalla, color, r, border_radius=4)
            pygame.draw.rect(self.pantalla, (20, 20, 20), r.inflate(-12, -8), border_radius=3)
            pygame.draw.rect(self.pantalla, (255, 255, 255), r, 2, border_radius=4)
        for it in self.items:
            it.dibujar(self.pantalla, cam, self.t)
        for en in self.enemigos:
            en.dibujar(self.pantalla, cam)
        for b in self.jugador.balas:
            b.dibujar(self.pantalla, cam)
        self.jugador.dibujar(self.pantalla, cam)
        self.ui.hud(self.pantalla, self.estado, self.jugador, n)
        if self.aviso_t > 0 and self.aviso:
            self.ui.aviso(self.pantalla, self.aviso)

    def dibujar(self):
        if self.modo == "inicio":
            self.ui.inicio(self.pantalla, self.t)
        else:
            self.dibujar_mundo()
            if self.modo == "pausa":
                self.ui.tablero(self.pantalla, "PAUSA", (240, 200, 80), self.estado,
                                "P/ESC continuar   |   Q salir al menu",
                                extra=f"Volumen: {int(self.audio.vol * 100)}%  (flechas izq/der o - / +)")
            elif self.modo == "gameover":
                self.ui.tablero(self.pantalla, "GAME OVER", (230, 70, 70), self.estado,
                                "R reintentar   |   ENTER menu")
            elif self.modo == "victoria":
                self.ui.tablero(self.pantalla, "VICTORIA", (90, 230, 120), self.estado,
                                "R jugar de nuevo   |   ENTER menu",
                                extra="Completaste los 5 niveles")
        pygame.display.flip()

    def correr(self):
        while True:
            dt = min(self.reloj.tick(FPS) / 1000, 0.05)
            self.eventos()
            self.actualizar(dt)
            self.dibujar()


if __name__ == "__main__":
    Juego().correr()

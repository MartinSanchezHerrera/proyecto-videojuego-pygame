import pygame
import pytmx
from settings import TILE, GID_MURO, ruta


class Nivel:
    """Carga un .tmx con pytmx y expone muros, spawn, meta, enemigos, items y rutas."""

    def __init__(self, numero):
        self.numero = numero
        self.tmx = pytmx.load_pygame(ruta("maps", f"nivel{numero}.tmx"))
        self.ancho = self.tmx.width * TILE
        self.alto = self.tmx.height * TILE
        self.mensaje = self.tmx.properties.get("mensaje", "")
        self.musica = self.tmx.properties.get("musica", f"nivel{numero}")
        self.superficie = pygame.Surface((self.ancho, self.alto))
        self.muros = set()
        self.rutas = {}
        self.spawn = (TILE, TILE)
        self.meta = None
        self.llaves_req = 0
        self.matar = False
        self.enemigos_data = []
        self.items_data = []
        self._construir()

    def _construir(self):
        # pytmx renumera los gids internamente; tiledgidmap traduce el id de Tiled al de pytmx
        gid_muro = self.tmx.tiledgidmap.get(GID_MURO, -1)
        for capa in self.tmx.visible_layers:
            if isinstance(capa, pytmx.TiledTileLayer):
                for x, y, img in capa.tiles():
                    self.superficie.blit(img, (x * TILE, y * TILE))
                for x, y, gid in capa.iter_data():
                    if gid == gid_muro:
                        self.muros.add((x, y))
        for o in self.tmx.objects:
            p = o.properties or {}
            if o.name == "spawn":
                self.spawn = (o.x, o.y)
            elif o.name == "meta":
                self.meta = pygame.Rect(o.x, o.y, TILE, TILE)
                self.llaves_req = p.get("llaves", 0)
                self.matar = p.get("matar", False)
            elif o.name == "enemigo":
                self.enemigos_data.append(dict(p, x=o.x, y=o.y))
            elif o.name == "item":
                self.items_data.append(dict(p, x=o.x, y=o.y))
            elif o.name and o.name.startswith("ruta") and o.points:
                self.rutas[o.name] = [(px, py) for px, py in o.points]

    def choca(self, rect):
        x0, x1 = rect.left // TILE, (rect.right - 1) // TILE
        y0, y1 = rect.top // TILE, (rect.bottom - 1) // TILE
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                if (tx, ty) in self.muros:
                    return True
                if tx < 0 or ty < 0 or tx >= self.tmx.width or ty >= self.tmx.height:
                    return True
        return False

    def mover(self, pos, tam, dx, dy):
        """Mueve pos (lista [x, y] float) por ejes separados contra los muros."""
        bx = by = False
        r = pygame.Rect(round(pos[0]), round(pos[1]), *tam)
        pos[0] += dx
        r.x = round(pos[0])
        if self.choca(r):
            pos[0] -= dx
            bx = True
        pos[1] += dy
        r.x, r.y = round(pos[0]), round(pos[1])
        if self.choca(r):
            pos[1] -= dy
            by = True
        return bx, by

"""Ejecuta UNA vez:  python generar_assets.py
Crea sprites, tileset, 5 mapas .tmx (para pytmx / Tiled), efectos de sonido y musica."""
import os
import math
import random
import struct
import wave
from html import escape

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
from settings import ruta, TILE

pygame.init()
for carpeta in ("sprites", "tiles", "maps", "sounds", "music"):
    os.makedirs(ruta(carpeta), exist_ok=True)

# ====================== SPRITES ======================
FRAMES = {"quieto": 2, "caminar": 4, "saltar": 2, "atacar": 3, "dano": 2}
PERSONAJES = {
    "jugador":    (70, 130, 230),
    "slime":      (80, 200, 90),
    "murcielago": (150, 80, 190),
    "esqueleto":  (225, 225, 215),
    "fantasma":   (130, 210, 235),
    "demonio":    (210, 50, 50),
}


def dibujar(forma, color, estado, i):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    dy = {"quieto": [0, -1], "caminar": [0, -2, 0, -2], "saltar": [-5, -9],
          "atacar": [0, -2, 0], "dano": [0, 0]}[estado][i]
    dx = (-2, 2)[i] if estado == "dano" else 0
    c = (255, 255, 255) if (estado == "dano" and i == 0) else color
    cx, cy = 16 + dx, 17 + dy
    pygame.draw.ellipse(s, (0, 0, 0, 80), (8, 25, 16, 5))
    pies = True
    if forma == "slime":
        pygame.draw.ellipse(s, c, (cx - 12, cy - 5, 24, 16 + (i % 2) * 2))
        pies = False
    elif forma == "murcielago":
        ala = 6 if i % 2 == 0 else -2
        pygame.draw.polygon(s, c, [(cx - 5, cy), (cx - 15, cy - ala), (cx - 12, cy + 6)])
        pygame.draw.polygon(s, c, [(cx + 5, cy), (cx + 15, cy - ala), (cx + 12, cy + 6)])
        pygame.draw.circle(s, c, (cx, cy), 7)
        pies = False
    elif forma == "esqueleto":
        pygame.draw.rect(s, c, (cx - 8, cy - 9, 16, 20), border_radius=3)
    elif forma == "fantasma":
        pygame.draw.circle(s, c, (cx, cy - 3), 10)
        pygame.draw.polygon(s, c, [(cx - 10, cy + 9), (cx - 6, cy + 4), (cx - 2, cy + 9), (cx + 2, cy + 4),
                                   (cx + 6, cy + 9), (cx + 10, cy + 4), (cx + 10, cy - 3), (cx - 10, cy - 3)])
        pies = False
    elif forma == "demonio":
        pygame.draw.polygon(s, (120, 20, 20), [(cx - 9, cy - 6), (cx - 6, cy - 15), (cx - 2, cy - 8)])
        pygame.draw.polygon(s, (120, 20, 20), [(cx + 9, cy - 6), (cx + 6, cy - 15), (cx + 2, cy - 8)])
        pygame.draw.circle(s, c, (cx, cy), 10)
    else:  # jugador
        pygame.draw.circle(s, c, (cx, cy), 10)
        pygame.draw.rect(s, (40, 70, 150), (cx - 7, cy + 4, 14, 7), border_radius=2)
    if pies:
        pygame.draw.rect(s, (40, 40, 40), (cx - 7, cy + 9 + (i % 2) * 2, 5, 3))
        pygame.draw.rect(s, (40, 40, 40), (cx + 2, cy + 9 + ((i + 1) % 2) * 2, 5, 3))
    oy = cy - 2
    for ox in (-4, 4):
        pygame.draw.circle(s, (255, 255, 255), (cx + ox, oy), 3)
        pygame.draw.circle(s, (0, 0, 0), (cx + ox + 1, oy), 1)
    if estado == "atacar":
        pygame.draw.rect(s, (255, 210, 40), (cx + 6, cy + 1, (4, 9, 14)[i], 4))
    return s


for nombre, color in PERSONAJES.items():
    for estado, n in FRAMES.items():
        hoja = pygame.Surface((32 * n, 32), pygame.SRCALPHA)
        for i in range(n):
            hoja.blit(dibujar(nombre, color, estado, i), (i * 32, 0))
        pygame.image.save(hoja, ruta("sprites", f"{nombre}_{estado}.png"))


def item(nombre):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    if nombre == "botiquin":
        pygame.draw.rect(s, (245, 245, 245), (5, 7, 22, 18), border_radius=4)
        pygame.draw.rect(s, (220, 40, 40), (14, 10, 4, 12))
        pygame.draw.rect(s, (220, 40, 40), (10, 14, 12, 4))
    elif nombre == "municion":
        for k in range(3):
            pygame.draw.rect(s, (230, 190, 50), (7 + k * 7, 9, 5, 14), border_radius=2)
            pygame.draw.rect(s, (160, 110, 40), (7 + k * 7, 9, 5, 5), border_radius=2)
    elif nombre == "llave":
        pygame.draw.circle(s, (255, 205, 40), (11, 16), 6, 3)
        pygame.draw.rect(s, (255, 205, 40), (16, 14, 12, 4))
        pygame.draw.rect(s, (255, 205, 40), (23, 18, 3, 5))
    else:  # powerup
        pts = []
        for k in range(10):
            r = 11 if k % 2 == 0 else 5
            a = math.pi / 2 + k * math.pi / 5
            pts.append((16 + r * math.cos(a), 16 - r * math.sin(a)))
        pygame.draw.polygon(s, (90, 240, 120), pts)
    pygame.image.save(s, ruta("sprites", f"item_{nombre}.png"))


for n in ("botiquin", "municion", "llave", "powerup"):
    item(n)

# ====================== TILESET ======================
ts = pygame.Surface((TILE * 4, TILE))
pygame.draw.rect(ts, (52, 58, 66), (0, 0, 32, 32))
pygame.draw.rect(ts, (58, 65, 74), (0, 0, 16, 16))
pygame.draw.rect(ts, (58, 65, 74), (16, 16, 16, 16))
pygame.draw.rect(ts, (110, 70, 60), (32, 0, 32, 32))
for yy in (8, 16, 24):
    pygame.draw.line(ts, (70, 40, 35), (32, yy), (63, yy), 2)
for yy, off in ((0, 16), (8, 8), (16, 16), (24, 8)):
    pygame.draw.line(ts, (70, 40, 35), (32 + off, yy), (32 + off, yy + 8), 2)
pygame.draw.rect(ts, (52, 58, 66), (64, 0, 32, 32))
pygame.draw.lines(ts, (40, 45, 52), False, [(70, 6), (78, 14), (74, 22), (86, 28)], 2)
pygame.draw.rect(ts, (90, 50, 70), (96, 0, 32, 32))
pygame.draw.rect(ts, (130, 80, 100), (98, 2, 28, 28), 2)
pygame.image.save(ts, ruta("tiles", "tileset.png"))

# ====================== MAPAS .TMX ======================
W, H = 40, 24


def E_ab(sprite, x, y, eje, dist):
    return dict(sprite=sprite, patrulla="ab", x=x, y=y, eje=eje, distancia=dist)


def E_st(sprite, x, y, eje, dist):
    d = E_ab(sprite, x, y, eje, dist)
    d["patrulla"] = "estados"
    return d


def E_wp(sprite, ruta_):
    return dict(sprite=sprite, patrulla="waypoints", ruta=ruta_)


NIVELES = [
    dict(  # 1: tutorial
        msg="WASD mover | Clic o F disparar | ESPACIO saltar | Llega a la puerta (se pone verde)",
        paredes=[(12, 1, 1, 14), (24, 9, 1, 14)],
        spawn=(3, 3), meta=(36, 20, 0, False),
        enemigos=[E_ab("slime", 16, 4, "x", 192), E_ab("slime", 30, 12, "y", 192),
                  E_ab("murcielago", 5, 18, "x", 224)],
        rutas={},
        items=[("municion", 6, 6), ("botiquin", 20, 18), ("municion", 30, 5), ("municion", 8, 19)]),
    dict(  # 2: llave
        msg="Recoge la llave dorada para abrir la salida. Cuidado con los enemigos",
        paredes=[(1, 8, 28, 1), (11, 15, 28, 1)],
        spawn=(3, 20), meta=(36, 3, 1, False),
        enemigos=[E_ab("murcielago", 14, 18, "x", 256), E_wp("esqueleto", "ruta_1"),
                  E_ab("murcielago", 33, 5, "y", 96), E_ab("slime", 12, 4, "x", 192)],
        rutas={"ruta_1": [(14, 11), (26, 11), (26, 13), (14, 13)]},
        items=[("llave", 6, 3), ("botiquin", 8, 12), ("municion", 30, 18), ("municion", 20, 4),
               ("municion", 4, 13)]),
    dict(  # 3: eliminar a todos
        msg="Elimina a TODOS los enemigos para abrir la salida",
        paredes=[(10, 5, 2, 4), (10, 15, 2, 4), (20, 8, 2, 8), (30, 5, 2, 4), (30, 15, 2, 4)],
        spawn=(3, 12), meta=(36, 12, 0, True),
        enemigos=[E_ab("slime", 7, 6, "y", 224), E_ab("murcielago", 14, 12, "x", 128),
                  E_wp("fantasma", "ruta_1"), E_wp("esqueleto", "ruta_2"),
                  E_st("demonio", 34, 10, "y", 160)],
        rutas={"ruta_1": [(15, 3), (26, 3), (26, 20), (15, 20)],
               "ruta_2": [(5, 18), (18, 18), (18, 21), (5, 21)]},
        items=[("municion", 6, 12), ("botiquin", 16, 12), ("municion", 25, 12), ("municion", 35, 4),
               ("botiquin", 35, 20), ("powerup", 4, 6)]),
    dict(  # 4: dos llaves
        msg="Hacen falta 2 llaves. El demonio te persigue si te acercas",
        paredes=[(1, 7, 25, 1), (14, 14, 25, 1)],
        spawn=(3, 3), meta=(36, 20, 2, False),
        enemigos=[E_st("demonio", 18, 3, "x", 224), E_wp("esqueleto", "ruta_1"),
                  E_ab("fantasma", 20, 18, "x", 320), E_ab("murcielago", 36, 9, "y", 96),
                  E_ab("slime", 4, 19, "x", 192)],
        rutas={"ruta_1": [(6, 10), (30, 10), (30, 12), (6, 12)]},
        items=[("llave", 34, 3), ("llave", 6, 18), ("botiquin", 12, 3), ("municion", 28, 11),
               ("municion", 10, 20), ("botiquin", 30, 20), ("municion", 22, 4), ("powerup", 20, 11)]),
    dict(  # 5: final
        msg="Nivel final: recoge 2 llaves y elimina a todos los enemigos",
        paredes=[(18, 9, 4, 6), (8, 4, 1, 5), (8, 15, 1, 5), (31, 4, 1, 5), (31, 15, 1, 5)],
        spawn=(3, 12), meta=(36, 12, 2, True),
        enemigos=[E_ab("slime", 5, 5, "y", 224), E_ab("murcielago", 12, 6, "x", 320),
                  E_wp("esqueleto", "ruta_1"), E_wp("fantasma", "ruta_2"),
                  E_st("demonio", 34, 8, "y", 192), E_st("demonio", 28, 16, "y", 160)],
        rutas={"ruta_1": [(14, 8), (25, 8), (25, 15), (14, 15)],
               "ruta_2": [(26, 3), (36, 3), (36, 21), (26, 21)]},
        items=[("llave", 20, 3), ("llave", 20, 20), ("municion", 5, 12), ("municion", 15, 12),
               ("municion", 26, 12), ("municion", 35, 6), ("botiquin", 4, 20), ("botiquin", 35, 18),
               ("powerup", 24, 12)]),
]


def props(**kw):
    out = ""
    for k, v in kw.items():
        if isinstance(v, bool):
            t, val = "bool", str(v).lower()
        elif isinstance(v, int):
            t, val = "int", str(v)
        else:
            t, val = "string", escape(str(v), quote=True)
        out += f'<property name="{k}" type="{t}" value="{val}"/>'
    return f"<properties>{out}</properties>" if out else ""


def escribir_tmx(n, lv):
    rnd = random.Random(n)
    grid = [[3 if rnd.random() < 0.10 else 1 for _ in range(W)] for _ in range(H)]
    muros = [(0, 0, W, 1), (0, H - 1, W, 1), (0, 0, 1, H), (W - 1, 0, 1, H)] + lv["paredes"]
    for (x, y, w, h) in muros:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                grid[yy][xx] = 2
    csv = ",\n".join(",".join(map(str, fila)) for fila in grid)
    obj, oid = [], 1

    def nuevo():
        nonlocal oid
        oid += 1
        return oid - 1

    sx, sy = lv["spawn"]
    obj.append(f'<object id="{nuevo()}" name="spawn" x="{sx * TILE}" y="{sy * TILE}" width="32" height="32"/>')
    mx, my, ll, matar = lv["meta"]
    obj.append(f'<object id="{nuevo()}" name="meta" x="{mx * TILE}" y="{my * TILE}" width="32" height="32">'
               f'{props(llaves=ll, matar=matar)}</object>')
    for nombre, pts in lv["rutas"].items():
        c = [(a * TILE + 16, b * TILE + 16) for a, b in pts]
        rel = " ".join(f"{px - c[0][0]},{py - c[0][1]}" for px, py in c)
        obj.append(f'<object id="{nuevo()}" name="{nombre}" x="{c[0][0]}" y="{c[0][1]}">'
                   f'<polyline points="{rel}"/></object>')
    for d in lv["enemigos"]:
        d = dict(d)
        if d["patrulla"] == "waypoints":
            a, b = lv["rutas"][d["ruta"]][0]
            d["x"], d["y"] = a, b
        x, y = d.pop("x") * TILE, d.pop("y") * TILE
        obj.append(f'<object id="{nuevo()}" name="enemigo" x="{x}" y="{y}" width="32" height="32">{props(**d)}</object>')
    for clase, x, y in lv["items"]:
        obj.append(f'<object id="{nuevo()}" name="item" x="{x * TILE}" y="{y * TILE}" width="32" height="32">'
                   f'{props(clase=clase)}</object>')
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<map version="1.10" tiledversion="1.10.2" orientation="orthogonal" renderorder="right-down" width="{W}" height="{H}" tilewidth="{TILE}" tileheight="{TILE}" infinite="0" nextlayerid="3" nextobjectid="{oid}">
 {props(mensaje=lv["msg"], musica=f"nivel{n}")}
 <tileset firstgid="1" name="tileset" tilewidth="{TILE}" tileheight="{TILE}" tilecount="4" columns="4">
  <image source="../tiles/tileset.png" width="{TILE * 4}" height="{TILE}"/>
 </tileset>
 <layer id="1" name="piso" width="{W}" height="{H}">
  <data encoding="csv">
{csv}
</data>
 </layer>
 <objectgroup id="2" name="objetos">
  {chr(10).join("  " + o for o in obj).strip()}
 </objectgroup>
</map>
'''
    with open(ruta("maps", f"nivel{n}.tmx"), "w", encoding="utf-8") as f:
        f.write(xml)


for i, lv in enumerate(NIVELES, 1):
    escribir_tmx(i, lv)

# ====================== SONIDO ======================
RATE = 22050


def guardar(path, muestras):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, m)) * 32767)) for m in muestras))


def barrido(f0, f1, dur, vol=0.5, forma="seno"):
    n, fase, out = int(RATE * dur), 0.0, []
    for i in range(n):
        t = i / n
        fase += 2 * math.pi * (f0 + (f1 - f0) * t) / RATE
        v = math.sin(fase)
        if forma == "cuadrada":
            v = 1.0 if v > 0 else -1.0
        elif forma == "ruido":
            v = random.uniform(-1, 1)
        out.append(v * vol * (1 - t))
    return out


def nota(f, dur, vol=0.3):
    n = int(RATE * dur)
    return [math.sin(2 * math.pi * f * i / RATE) * vol * (1 - i / n) ** 1.5 for i in range(n)]


sfx = {
    "disparo": barrido(900, 200, 0.12, 0.5, "ruido"),
    "dano": barrido(220, 90, 0.25, 0.5, "cuadrada"),
    "golpe": barrido(400, 250, 0.08, 0.4, "cuadrada"),
    "enemigo_muere": barrido(500, 80, 0.3, 0.5),
    "salto": barrido(300, 650, 0.15, 0.4),
    "item": nota(660, 0.08) + nota(990, 0.14),
    "puerta": nota(392, 0.1) + nota(523, 0.1) + nota(784, 0.18),
    "victoria": sum((nota(f, 0.22, 0.4) for f in (523, 659, 784, 1047)), []) + nota(1047, 0.5, 0.4),
    "gameover": sum((nota(f, 0.3, 0.4) for f in (392, 330, 262, 196)), []) + nota(131, 0.7, 0.4),
}
for nombre, datos in sfx.items():
    guardar(ruta("sounds", f"{nombre}.wav"), datos)

escalas = {1: [262, 330, 392, 523], 2: [220, 262, 330, 440], 3: [196, 247, 294, 392],
           4: [233, 277, 349, 466], 5: [175, 208, 262, 349]}
patron = [0, 1, 2, 3, 2, 1, 2, 1]
for n, esc in escalas.items():
    musica = []
    for _ in range(4):
        for p in patron:
            musica += nota(esc[p], 0.25, 0.22)
    guardar(ruta("music", f"nivel{n}.wav"), musica)

print("Listo: assets generados en", ruta())

"""Animaciones del clima estilo ZERO (master del panel — 02-12).

Cada cara es una funcion que devuelve [(256 pixels rgb, delay_ms)] con el formato
exacto de faces.FACES, asi el panel las lista, las previsualiza y las lanza como
una cara normal (cmd face, nombre con prefijo wx_). Edicion: Chele retoca aqui o
pedir cambios a ZERO; tras editar, `python divo.py install` y reiniciar daemon.
"""
import math

NONE = (0, 0, 0); WHITE = (255, 255, 255); DIM = (74, 85, 104)
CYAN = (0, 229, 255); AMBER = (255, 179, 0); MAGENTA = (255, 61, 166)
GREEN = (0, 255, 156); RED = (255, 23, 68); SOFT = (255, 222, 120)


def grid(c=NONE):
    return [[c for _ in range(16)] for _ in range(16)]


def dot(g, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        g[y][x] = c


def flat(g):
    return [c for row in g for c in row]


def _cloud(g, y0=2, dim=False):
    c = DIM if dim else (120, 130, 150)
    for (x, y) in [(4, y0+1), (5, y0), (6, y0), (7, y0+1), (9, y0+1), (10, y0), (11, y0), (12, y0+1),
                   (3, y0+2), (4, y0+2), (5, y0+2), (6, y0+2), (7, y0+2), (8, y0+2), (9, y0+2),
                   (10, y0+2), (11, y0+2), (12, y0+2), (13, y0+2), (4, y0+3), (5, y0+3),
                   (10, y0+3), (11, y0+3)]:
        dot(g, x, y, c)


def _castle(g, y0=8, c=DIM, x0=4):
    for y in range(y0, 16):
        for x in range(x0, x0+4):
            dot(g, x, y, c)
    for x in (x0, x0+2):
        dot(g, x, y0-1, c)
    for x in range(x0-4, x0+8):
        if 0 <= x < 16:
            dot(g, x, y0+4, c); dot(g, x, y0+5, c)
            if (x - (x0-4)) % 2 == 0:
                dot(g, x, y0+3, c)
    for y in range(y0+3, 16):
        dot(g, x0-4, y, c); dot(g, x0+7, y, c)


def _house(g, c=DIM, x0=2, win=None):
    for x in range(x0, x0+4):
        dot(g, x, 11, c)
    dot(g, x0, 10, c); dot(g, x0+3, 10, c)
    for (x, y) in [(x0+1, 12), (x0+2, 12), (x0+1, 13), (x0+2, 13)]:
        dot(g, x, y, c)
    if win:
        dot(g, x0+2, 12, win)


def _pines(g, c=DIM):
    for (bx, h) in ((2, 4), (5, 3), (12, 4), (15, 3)):
        for j in range(h):
            for x in range(bx - j//2 - 1, bx + j//2 + 2):
                if 0 <= x < 16:
                    dot(g, x, 14-j, c)


def sol():
    out = []
    for k in range(8):
        g = grid()
        for x in range(16):
            dot(g, x, 13, GREEN if (x + k//4) % 2 else (0, 200, 120))
            dot(g, x, 14, (0, 120, 80)); dot(g, x, 15, (0, 90, 60))
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx*dx + dy*dy <= 4:
                    dot(g, 8+dx, 4+dy, AMBER)
        for i in range(8):
            a = math.radians(45*i + k*45)
            x = int(8 + 6*math.cos(a)); y = int(4 + 6*math.sin(a))
            if 0 <= x < 16 and 0 <= y < 16:
                dot(g, x, y, WHITE)
        out.append((flat(g), 320))
    return out


def lluvia():
    out = []
    for k in range(6):
        g = grid(); _house(g, c=DIM, win=AMBER); _cloud(g, y0=2)
        for x0, seed in ((4, 0), (7, 2), (11, 1), (14, 3)):
            for j in range(3):
                y = 7 + (k + j*2 + seed) % 7
                dot(g, x0, y, CYAN)
        out.append((flat(g), 300))
    return out


def tormenta():
    out = []
    for k in range(8):
        g = grid(); _castle(g, y0=7, c=(58, 50, 84), x0=5); _cloud(g, y0=2, dim=True)
        for x0, seed in ((4, 1), (11, 0), (14, 2)):
            for j in range(3):
                y = 7 + (k + j*2 + seed) % 7
                dot(g, x0, y, CYAN)
        if k in (2, 3, 6, 7):
            for (x, y) in [(8, 6), (7, 7), (7, 8), (8, 8), (8, 9), (9, 10), (9, 11)]:
                dot(g, x, y, AMBER)
        out.append((flat(g), 260))
    return out


def nieve():
    out = []
    for k in range(7):
        g = grid(); _pines(g, c=(70, 90, 110)); _cloud(g, y0=1, dim=True)
        for x0, seed in ((3, 0), (6, 2), (9, 1), (12, 3), (14, 1)):
            for j in range(2):
                y = 6 + (k + j*3 + seed) % 8
                x = x0 + (0 if (k+j) % 2 == 0 else 1)
                if y >= 12 and x0 in (3, 6):
                    y = 15
                dot(g, x, y, WHITE)
        out.append((flat(g), 340))
    return out


def niebla():
    out = []
    for k in range(6):
        g = grid()
        for (x, y) in [(3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (2, 4), (4, 4)]:
            dot(g, x, y, (215, 222, 232))
        dot(g, 3, 3, (255, 255, 255))
        _house(g, c=(120, 128, 146), x0=10, win=(255, 200, 120))
        for band, y in enumerate((6, 8, 10, 12)):
            off = k + band*2
            c = (175, 183, 197) if band < 2 else (140, 148, 164)
            for x in range(16):
                if (x+off) % 5 < 3:
                    dot(g, x, y, c)
                elif (x+off) % 5 == 3:
                    dot(g, x, y, (110, 118, 134))
        out.append((flat(g), 450))
    return out


def bruma():
    out = []
    for k in range(6):
        g = grid()
        for (x, y) in [(11, 2), (12, 2), (10, 3), (11, 3), (12, 3), (10, 4), (12, 4), (11, 5)]:
            dot(g, x, y, (170, 180, 200))
        _house(g, c=(50, 58, 84), x0=2, win=AMBER)
        for band, y in enumerate((7, 9, 11, 13)):
            off = k + band*3
            c = (84, 94, 122) if band % 2 else (64, 74, 102)
            for x in range(16):
                if (x+off) % 6 < 3:
                    dot(g, x, y, c)
        out.append((flat(g), 520))
    return out


def noche():
    stars = [(1, 1), (4, 3), (13, 2), (2, 8), (11, 7), (14, 10), (6, 12)]
    out = []
    for k in range(6):
        g = grid()
        _castle(g, y0=10, c=(40, 46, 64), x0=5)
        for (x, y) in [(9, 2), (10, 2), (9, 3), (8, 3), (8, 4), (8, 5), (9, 6), (10, 6)]:
            dot(g, x, y, WHITE)
        for i, (x, y) in enumerate(stars):
            on = (k+i) % 3 != 0
            dot(g, x, y, SOFT if on else DIM)
        for x in range(16):
            if x % 3 == 0:
                dot(g, x, 15, (30, 34, 52))
        out.append((flat(g), 400))
    return out


def amanecer():
    out = []
    for k in range(6):
        g = grid()
        _house(g, c=(80, 60, 90), x0=1, win=AMBER if k > 2 else None)
        top = 11 - k//2
        for (x, y) in [(10, top), (11, top), (9, top+1), (10, top+1), (11, top+1), (12, top+1),
                       (8, top+2), (9, top+2), (10, top+2), (11, top+2), (12, top+2), (13, top+2)]:
            dot(g, x, y, AMBER)
        for (x, y) in [(10, top), (11, top)]:
            dot(g, x, y, SOFT)
        for x in range(16):
            dot(g, x, 14, MAGENTA if x % 3 else RED)
        dot(g, 3, 7, SOFT); dot(g, 4, 6, SOFT)
        out.append((flat(g), 380))
    return out


FACES = {"sol": sol, "lluvia": lluvia, "tormenta": tormenta, "nieve": nieve,
         "niebla": niebla, "bruma": bruma, "noche": noche, "amanecer": amanecer}

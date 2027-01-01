"""Le monde : un nombre, la seed, et tout se calcule."""
import random
from functools import cache

from blocs import AIR, CRISTAL, EAU, FEUILLES, HERBE, LAMPE, PIERRE, SABLE, SOCLE, TERRE, TRONC, VIDE

SEED = 7
H = 64                # hauteur du monde
MER = 17


@cache
def piquet(a, b, n):
    return random.Random(f"{SEED} {a} {b} {n}").random()


def bruit(x, z, taille, n):
    a, t = divmod(x, taille)
    b, u = divmod(z, taille)
    t, u = t / taille, u / taille
    t, u = t * t * (3 - 2 * t), u * u * (3 - 2 * u)
    p, q = piquet(a, b, n), piquet(a, b + 1, n)
    p += (piquet(a + 1, b, n) - p) * t
    q += (piquet(a + 1, b + 1, n) - q) * t
    return p + (q - p) * u


def relief(x, z):
    return int(9 + bruit(x, z, 70, 1) ** 2 * 36 + bruit(x, z, 24, 2) * 9 + bruit(x, z, 9, 3) * 2.5)


monde = {}
a_refaire = set()      # les morceaux à redessiner
lampes = set()         # celles que tu as posées


def morceau(cx, cz):
    if (cx, cz) in monde:
        return monde[cx, cz]
    m = monde[cx, cz] = bytearray(256 * H)
    r = random.Random(f"{SEED} {cx} {cz}")
    for z in range(16):
        for x in range(16):
            wx, wz = cx * 16 + x, cz * 16 + z
            h = relief(wx, wz)
            dessus = SABLE if h <= MER + 1 else HERBE
            sous = SABLE if h <= MER + 1 else TERRE
            pile = bytearray([SOCLE] + [PIERRE] * (h - 4) + [sous] * 3 + [dessus] + [EAU] * (MER - h))
            galerie = 0.075 - abs(bruit(wx, wz, 30, 4) - 0.5)
            if galerie > 0 and h > MER:
                milieu = 5 + bruit(wx, wz, 40, 5) * 34
                for y in range(max(2, int(milieu - galerie * 45)), min(h + 1, int(milieu + galerie * 45) + 1)):
                    pile[y] = AIR
            pile += bytes(H - len(pile))
            m[z * 16 + x::256] = pile
    for _ in range(14):
        x, y, z = r.randrange(1, 15), r.randrange(3, 30), r.randrange(1, 15)
        for _ in range(5):
            i = (y * 16 + z) * 16 + x
            if m[i] == PIERRE:
                m[i] = CRISTAL
            x, y, z = min(15, max(0, x + r.choice((-1, 0, 1)))), max(2, y + r.choice((-1, 0, 1))), min(15, max(0, z + r.choice((-1, 0, 1))))
    for _ in range(int(bruit(cx * 16, cz * 16, 48, 6) * 6)):
        arbre(m, r, r.randrange(3, 13), r.randrange(3, 13))
    return m


def arbre(m, r, x, z):
    y = H - 1
    while y > 0 and m[(y * 16 + z) * 16 + x] == AIR:
        y -= 1
    haut = r.randrange(4, 8)
    if m[(y * 16 + z) * 16 + x] != HERBE or y + haut + 4 >= H:
        return
    for dy in range(-2, 3):
        for dz in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dz * dz + dy * dy * 2.2 < 8.5 + r.random() * 2:
                    i = ((y + haut + dy) * 16 + z + dz) * 16 + x + dx
                    if m[i] == AIR:
                        m[i] = FEUILLES
    for k in range(1, haut + 1):
        m[((y + k) * 16 + z) * 16 + x] = TRONC


def lire(x, y, z):
    if y < 0:
        return SOCLE
    if y >= H:
        return AIR
    return morceau(x >> 4, z >> 4)[(y * 16 + (z & 15)) * 16 + (x & 15)]


def ecrire(x, y, z, bloc):
    (lampes.add if bloc == LAMPE else lampes.discard)((x, y, z))
    morceau(x >> 4, z >> 4)[(y * 16 + (z & 15)) * 16 + (x & 15)] = bloc
    a_refaire.update(((x + a) >> 4, (z + b) >> 4) for a in (-1, 1) for b in (-1, 1))


def sommet(x, z):
    return max(y for y in range(H) if y == 0 or lire(x, y, z) not in VIDE)

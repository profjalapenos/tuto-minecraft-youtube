"""Du monde aux triangles : on ne dessine que les faces qu'on peut voir."""
from array import array

import pyray as rl

from blocs import AIR, BLOCS, EAU, SOCLE, VIDE
from monde import H, MER, morceau

VUE = 7               # en morceaux de 16 blocs
# pour chaque face : la direction, sa clarté, et ses 4 coins dans l'ordre
FACES = [((1, 0, 0), 0.80, ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1))), ((-1, 0, 0), 0.72, ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0))),
         ((0, 1, 0), 1.00, ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0))), ((0, -1, 0), 0.50, ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
         ((0, 0, 1), 0.88, ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))), ((0, 0, -1), 0.64, ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)))]
PAS = (1, 324, 18)    # pour avancer d'un bloc en x, y, z dans un morceau agrandi de 1 tout autour
OMBRE = (0.46, 0.66, 0.84, 1.0)


def coin_voisins(direction, coin):
    axe = [abs(d) for d in direction].index(1)
    n = direction[axe] * PAS[axe]
    a, b = [(1 if coin[k] else -1) * PAS[k] for k in range(3) if k != axe]
    return n + a, n + b, n + a + b


GRAPHE = [(d[0] * PAS[0] + d[1] * PAS[1] + d[2] * PAS[2], d, c, coins, [coin_voisins(d, k) for k in coins]) for d, c, coins in FACES]
EPS = 0.0008


def uv(tuile):
    u, v = tuile % 8 / 8, tuile // 8 / 5
    return u + EPS, v + EPS, u + 1 / 8 - EPS, v + 1 / 5 - EPS


UV = [uv(i) for i in range(40)]
SANS_EAU = bytes(0 if i in VIDE else 1 for i in range(256))
formes = {}


def envoie(sommets, images, couleurs, indices):
    if not indices:
        return None
    m = rl.ffi.new("struct Mesh *")
    m.vertexCount, m.triangleCount = len(sommets) // 3, len(indices) // 3
    for champ, sorte, donnees in (("vertices", "float *", sommets), ("texcoords", "float *", images), ("colors", "unsigned char *", couleurs), ("indices", "unsigned short *", indices)):
        taille = len(donnees) * donnees.itemsize
        memoire = rl.mem_alloc(taille)
        rl.ffi.memmove(memoire, donnees, taille)
        setattr(m, champ, rl.ffi.cast(sorte, memoire))
    rl.upload_mesh(m, False)
    return m


def construit(cx, cz):
    p = bytearray(b"\0" * 324 * (H + 2))
    p[:324] = bytes([SOCLE]) * 324
    for dz, z0, z1, ou in ((-1, 15, 16, 0), (0, 0, 16, 1), (1, 0, 1, 17)):
        for dx, x0, x1, debut in ((-1, 15, 16, 0), (0, 0, 16, 1), (1, 0, 1, 17)):
            m = morceau(cx + dx, cz + dz)
            for y in range(H):
                for z in range(z0, z1):
                    i, j = (y * 16 + z) * 16, ((y + 1) * 18 + ou + z - z0) * 18 + debut
                    p[j:j + x1 - x0] = m[i + x0:i + x1]
    plein = p.translate(SANS_EAU)
    toit = [len(plein[k::324].rstrip(b"\0")) - 1 for k in range(324)]
    solide, eau = [(array("f"), array("f"), array("B"), array("H")) for _ in range(2)]
    ox, oz = cx * 16 - 1, cz * 16 - 1
    for z in range(1, 17):
        for x in range(1, 17):
            for i in range(z * 18 + x + 324, (toit[z * 18 + x] + 1) * 324, 324):
                if not plein[i]:
                    continue
                b = BLOCS[p[i]]
                for saut, d, clarte, coins, voisins in GRAPHE:
                    j = i + saut
                    if plein[j]:
                        continue
                    y = i // 324 - 1
                    prof = toit[j % 324] - j // 324
                    ciel = 255 if prof < 0 else int(255 * max(0.05, 0.78 - 0.05 * prof))
                    u0, v0, u1, v1 = UV[b.dessus if d[1] > 0 else b.dessous if d[1] < 0 else b.cote]
                    som, img, coul, ind = solide
                    n = len(som) // 3
                    o = []
                    for (a, h, c), (s1, s2, s3) in zip(coins, voisins):
                        som.extend((ox + x + a, y + h, oz + z + c))
                        s1, s2 = plein[i + s1], plein[i + s2]
                        o.append(0 if s1 and s2 else 3 - s1 - s2 - plein[i + s3])
                        coul.extend((int(255 * clarte * OMBRE[o[-1]]), ciel, b.lueur, 255))
                    tour = (x * 7 + z * 13 + x * z * 3) % 4 * 2 if d[1] else 0
                    img.extend(((u0, v1, u1, v1, u1, v0, u0, v0) * 2)[tour:tour + 8])
                    ind.extend((n, n + 1, n + 2, n, n + 2, n + 3) if o[0] + o[2] >= o[1] + o[3] else (n + 1, n + 2, n + 3, n + 1, n + 3, n))
            i = (MER + 1) * 324 + z * 18 + x
            if p[i] == EAU and p[i + 324] == AIR:
                som, img, coul, ind = eau
                n = len(som) // 3
                u0, v0, u1, v1 = UV[11]
                for a, h, c in FACES[2][2]:
                    som.extend((ox + x + a, MER + 0.86, oz + z + c))
                    coul.extend((255, 255 if toit[z * 18 + x] <= MER else 120, 0, 175))
                img.extend((u0, v1, u1, v1, u1, v0, u0, v0))
                ind.extend((n, n + 1, n + 2, n, n + 2, n + 3))
    for vieux in formes.get((cx, cz), ()):
        if vieux:
            rl.unload_mesh(vieux[0])
    formes[cx, cz] = envoie(*solide), envoie(*eau)


def suivant(cx, cz):
    """Le morceau le plus proche qui manque encore."""
    manque = [(a * a + b * b, cx + a, cz + b) for a in range(-VUE, VUE + 1) for b in range(-VUE, VUE + 1) if a * a + b * b <= VUE * VUE + 1 and (cx + a, cz + b) not in formes]
    return min(manque)[1:] if manque else None

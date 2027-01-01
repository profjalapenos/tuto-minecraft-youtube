"""Dessiner une boîte, un objet, une icône."""
import pyray as rl

from blocs import BLOCS, BOMBE, BRAISE, OBJETS, PIMENT, POUDRE, SABRES
from fenetre import ATLAS
from triangles import FACES, UV

def boite(centre, taille, tuiles, lueur=0, ciel=255, clair=1.0):
    if isinstance(tuiles, int):
        tuiles = (tuiles,) * 6
    rl.rl_set_texture(ATLAS.id)
    rl.rl_begin(rl.RL_QUADS)
    for (_, c, coins), t in zip(FACES, tuiles):
        u0, v0, u1, v1 = UV[t]
        rl.rl_color4ub(int(255 * c * clair), ciel, lueur, 255)
        for (a, b, k), (u, v) in zip(coins, ((u0, v1), (u1, v1), (u1, v0), (u0, v0))):
            rl.rl_tex_coord2f(u, v)
            rl.rl_vertex3f(centre[0] + (a - 0.5) * taille[0], centre[1] + (b - 0.5) * taille[1], centre[2] + (k - 0.5) * taille[2])
    rl.rl_end()
    rl.rl_set_texture(0)


def six(bloc):
    b = BLOCS[bloc]
    return b.cote, b.cote, b.dessus, b.dessous, b.cote, b.cote


def dessine_objet(o, ciel=255, lueur=0):
    """Un bloc, un sabre, une pioche, un piment, une braise, dessiné autour de (0, 0, 0)."""
    if o < 20:
        return boite((0, 0, 0), (1, 1, 1), six(o), BLOCS[o].lueur, ciel)
    t, e = OBJETS[o].tuile, max(lueur, OBJETS[o].lueur)
    if o == PIMENT:
        for x, y, g in ((0.1, 0.22, 0.34), (0.02, 0, 0.3), (-0.12, -0.2, 0.22), (-0.26, -0.34, 0.13)):
            boite((x, y, 0), (g, 0.26, g), t, e, ciel)
        boite((0.16, 0.44, 0), (0.1, 0.24, 0.1), 16, e, ciel)
    elif o == BRAISE:
        boite((0, -0.08, 0), (0.6, 0.44, 0.52), t, e, ciel)
        boite((0.1, 0.2, 0.05), (0.34, 0.24, 0.3), t, e, ciel)
    elif o == POUDRE:
        for x, y, z, g in ((0, -0.2, 0, 0.5), (0.08, 0.04, 0.05, 0.34), (-0.04, 0.24, 0, 0.18)):
            boite((x, y, z), (g, 0.24, g), t, e, ciel)
    elif o == BOMBE:
        for a, b in ((0.62, 0.4), (0.4, 0.62)):
            boite((0, 0, 0), (a, b, a), t, e, ciel)
        boite((0, 0, 0), (0.5, 0.5, 0.5), t, e, ciel)
        boite((0, 0.4, 0), (0.09, 0.2, 0.09), 23, 255, ciel)
    elif o in SABRES:      # une lame courbe, en quatre morceaux
        boite((0, -0.56, 0), (0.12, 0.36, 0.12), 31, 0, ciel)
        boite((0.03, -0.35, 0), (0.42, 0.08, 0.2), 31, 0, ciel)
        for x, y, g in ((0, -0.16, 0.2), (0.03, 0.14, 0.22), (0.1, 0.42, 0.2), (0.2, 0.65, 0.13)):
            boite((x, y, 0), (g, 0.31, 0.07), t, e, ciel)
    else:                  # une pioche
        boite((0, -0.14, 0), (0.11, 1.1, 0.11), 31, 0, ciel)
        boite((0, 0.42, 0), (0.3, 0.2, 0.2), t, e, ciel)
        for c in (-1, 1):
            boite((c * 0.26, 0.38, 0), (0.24, 0.16, 0.15), t, e, ciel)
            boite((c * 0.44, 0.28, 0), (0.15, 0.16, 0.11), t, e, ciel)

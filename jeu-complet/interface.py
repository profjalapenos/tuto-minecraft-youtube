"""Les textes, les icônes, l'atelier."""
import pyray as rl

from blocs import BRAISE, BRIQUE, CRISTAL, FEUILLES, HERBE, LAMPE, OBJETS, PIERRE, PLANCHES, RECETTES, SABLE, TERRE, TRONC, fiche
from lumiere import LUMIERE, regle
from dessin import dessine_objet

def icone(o):
    cible = rl.load_render_texture(96, 96)
    rl.begin_texture_mode(cible)
    rl.clear_background((0, 0, 0, 0))
    rl.begin_mode_3d(rl.Camera3D((3, 2.5, 3) if o < 20 else (0, 0, 5), (0, 0, 0), (0, 1, 0), 1.75, rl.CAMERA_ORTHOGRAPHIC))
    regle("oeil", 0, 0, 0), regle("jour", 1), regle("portee", 900), regle("nb", 0)
    rl.begin_shader_mode(LUMIERE)
    rl.rl_push_matrix()
    if o >= BRAISE:
        rl.rl_rotatef(-40, 0, 0, 1)
    dessine_objet(o)
    rl.rl_pop_matrix()
    rl.end_shader_mode()
    rl.end_mode_3d()
    rl.end_texture_mode()
    return cible


ICONES = {o: icone(o) for o in [HERBE, TERRE, PIERRE, SABLE, TRONC, FEUILLES, PLANCHES, CRISTAL, BRIQUE, LAMPE] + list(OBJETS)}


def montre(o, x, y, t, teinte=rl.WHITE):
    rl.draw_texture_pro(ICONES[o].texture, (0, 0, 96, -96), (x, y, t, t), (0, 0), 0, teinte)


def ecrit(texte, x, y, t=20, c=(255, 246, 228, 255), centre=False):
    if centre:
        x -= rl.measure_text(texte, t) // 2
    rl.draw_text(texte, int(x) + 2, int(y) + 2, t, (0, 0, 0, c[3] * 2 // 3))
    rl.draw_text(texte, int(x), int(y), t, c)


def fenetre_atelier(joueur, l, h, clic):
    """L'atelier : une ligne par recette. Renvoie la recette cliquée."""
    x, y, large, ligne = l // 2 - 330, h // 2 - len(RECETTES) * 26 + 16, 660, 52
    souris, choix = rl.get_mouse_position(), None
    rl.draw_rectangle(0, 0, l, h, (12, 8, 20, 150))
    rl.draw_rectangle_rounded((x - 18, y - 62, large + 36, len(RECETTES) * ligne + 80), 0.05, 8, (34, 25, 44, 245))
    ecrit("Atelier", x, y - 46, 30, (255, 190, 90, 255))
    ecrit("E pour fermer", x + large - 150, y - 38, 20, (180, 170, 190, 255))
    for k, (o, n, cout) in enumerate(RECETTES):
        yk, ok = y + k * ligne, joueur.peut(cout)
        dessus = x <= souris.x <= x + large and yk <= souris.y < yk + ligne - 6
        if dessus and clic:
            choix = RECETTES[k]
        rl.draw_rectangle_rounded((x, yk, large, ligne - 6), 0.3, 6, (255, 170, 80, 90) if dessus and ok else (255, 255, 255, 26 if ok else 10))
        gris = 255 if ok else 90
        montre(o, x + 10, yk + 1, 44, (255, 255, 255, gris))
        ecrit(fiche(o).nom + (f"  x{n}" if n > 1 else ""), x + 66, yk + 13, 20, (255, 246, 228, gris))
        for j, (c, m) in enumerate(cout.items()):
            xj = x + 350 + j * 104
            montre(c, xj, yk + 5, 36, (255, 255, 255, gris))
            ecrit(f"{joueur.sac.get(c, 0)}/{m}", xj + 40, yk + 13, 20, (150, 230, 140, 255) if joueur.sac.get(c, 0) >= m else (240, 120, 100, 255))
    return choix

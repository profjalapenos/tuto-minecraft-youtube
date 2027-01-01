# /// script
# requires-python = ">=3.10"
# dependencies = ["raylib"]
# ///
"""La boucle du jeu : uv run jeu.py"""
import math
import random

import pyray as rl

from blocs import (
    AIR, BLOCS, BOMBE, CONSEILS, CRISTAL, EAU, FEUILLES, HERBE, LAME_VOLCAN, MATIERES, PIMENT, PIOCHES, SABLE, SABRES,
    SOCLE, VIDE, fiche, recolte,
)
from monde import H, MER, a_refaire, ecrire, lampes, lire, sommet
from fenetre import ATLAS
from triangles import VUE, construit, formes, suivant
from lumiere import IDENTITE, LUMIERE, MATIERE, astres, ciel, couleur, eclaire, fondu, regle
from dessin import boite, dessine_objet
from sons import joue
from effets import eclate, eclats, flammes
from vivants import Bombe, Boumignon, Braisard, Butin, connus, Joueur, Pimousse
from interface import ecrit, fenetre_atelier, montre

JOURNEE = 420         # secondes


def depart():
    x, z = 28, 82        # une colline au-dessus du lac, avec la seed 7
    return Joueur(x + 0.5, sommet(x, z) + 1, z + 0.5)


joueur = depart()
creatures, butins, bombes, avis = [], [], [], []
secousse = 0             # la caméra qui tremble après une explosion
heure = 0.06
casse, avance = None, 0
prochain_pas = 0
atelier = False
mort = 0                 # secondes avant de revenir


def annonce(texte):
    avis.append([texte, 2.2])
    del avis[:-4]


def libre(x, y, z):
    return lire(x, y, z) == AIR == lire(x, y + 1, z) and lire(x, y - 1, z) not in VIDE + (FEUILLES,)


def explose(x, y, z, rayon, degats, creuse=True, sauf=None):
    """Creuse une boule dans le monde et repousse tout le monde, moins fort de loin."""
    global secousse
    joue("boum", 1)
    n = math.ceil(rayon)
    for a in range(-n, n + 1) if creuse else ():
        for b in range(-n, n + 1):
            for c in range(-n, n + 1):
                bx, by, bz = math.floor(x) + a, math.floor(y) + b, math.floor(z) + c
                if math.hypot(a, b, c) > rayon + random.uniform(-0.5, 0.2) or not 0 < by < H:
                    continue
                bloc = lire(bx, by, bz)
                if bloc in VIDE + (SOCLE,):
                    continue
                noye = by <= MER and EAU in [lire(bx + i, by + j, bz + k) for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))]
                ecrire(bx, by, bz, EAU if noye else AIR)
                tombe = recolte(bloc, 3)
                if tombe and random.random() < 0.35:
                    butins.append(Butin(bx + 0.5, by + 0.3, bz + 0.5, tombe))
                if random.random() < 0.25:
                    eclate((bx, by, bz), bloc, 3)
    for v in [joueur] + creatures:
        d = math.dist((x, y, z), (v.x, v.y + v.haut / 2, v.z))
        if d < rayon * 2 and v is not sauf and v.vie > 0:
            v.subit(max(1, round(degats * (1 - d / rayon / 2))), v.x - x, v.z - z)
    flammes(x, y, z, int(rayon * 30))
    secousse = max(secousse, min(1, 5 / (1 + math.dist((x, y, z), joueur.yeux()))))


def combien(sorte):
    return sum(isinstance(m, sorte) for m in creatures)


def apparition(jour):
    """Essaie de faire apparaître une créature autour de toi, jamais trop près."""
    a, d = random.random() * math.tau, random.uniform(15, 34)
    x, z = math.floor(joueur.x + math.cos(a) * d), math.floor(joueur.z + math.sin(a) * d)
    y = sommet(x, z) + 1
    if jour > 0.5 and libre(x, y, z) and lire(x, y - 1, z) in (HERBE, SABLE):
        sorte, maximum = random.choice(((Boumignon, 6), (Pimousse, 5)))
        if combien(sorte) < maximum:
            creatures.append(sorte(x + 0.5, y, z + 0.5))
    if jour > 0.25 or random.random() < 0.3:        # le jour, les Braisards restent sous terre
        y = math.floor(joueur.y) + random.randint(-7, 7)
        if not 1 < y < sommet(x, z) - 2:
            return
    if libre(x, y, z) and combien(Braisard) < 8 and all(math.dist(p, (x, y, z)) > 9 for p in lampes):
        creatures.append(Braisard(x + 0.5, y, z + 0.5))


for _ in range(60):      # le monde est déjà habité quand tu arrives
    apparition(1)
fini = False
while not fini and not rl.window_should_close():
    dt = min(rl.get_frame_time(), 0.05)
    heure = (heure + dt / JOURNEE) % 1
    jour, haut_ciel, horizon = ciel(heure)
    cx, cz = math.floor(joueur.x) >> 4, math.floor(joueur.z) >> 4
    for _ in range(1 if len(formes) > 20 else 4):
        manque = suivant(cx, cz)
        if manque:
            construit(*manque)
    for cle in [c for c in formes if max(abs(c[0] - cx), abs(c[1] - cz)) > VUE + 2]:
        for f in formes.pop(cle):
            if f:
                rl.unload_mesh(f[0])

    # --- l'atelier, quitter ---
    if rl.is_key_pressed(rl.KEY_E) and not mort or atelier and rl.is_key_pressed(rl.KEY_ESCAPE):
        atelier = not atelier
        (rl.enable_cursor if atelier else rl.disable_cursor)()
    elif rl.is_key_pressed(rl.KEY_ESCAPE):
        fini = True
    libre_de_bouger = not atelier and not mort
    clic, clic_droit = rl.is_mouse_button_pressed(rl.MOUSE_BUTTON_LEFT), rl.is_mouse_button_pressed(rl.MOUSE_BUTTON_RIGHT)

    # --- marcher, regarder ---
    av = co = 0
    if libre_de_bouger:
        souris = rl.get_mouse_delta()
        joueur.cap -= souris.x * 0.0026
        joueur.tangage = max(-1.55, min(1.55, joueur.tangage - souris.y * 0.0026))
        av = rl.is_key_down(rl.KEY_W) - rl.is_key_down(rl.KEY_S)
        co = rl.is_key_down(rl.KEY_A) - rl.is_key_down(rl.KEY_D)
        if rl.is_key_down(rl.KEY_SPACE):
            joueur.saute()
    court = av > 0 and rl.is_key_down(rl.KEY_LEFT_SHIFT)
    v = (7.2 if court else 4.6) * (0.55 if joueur.dans_eau() else 1) / (math.hypot(av, co) or 1)
    s, c = math.sin(joueur.cap), math.cos(joueur.cap)
    joueur.bouge((s * av + c * co) * v * dt, (c * av - s * co) * v * dt, dt)
    chute = joueur.vy
    joueur.tombe(dt)
    sous = lire(math.floor(joueur.x), math.floor(joueur.y - 0.1), math.floor(joueur.z))
    if sous in MATIERES and (joueur.marche > prochain_pas or joueur.au_sol and chute < -6):
        prochain_pas = joueur.marche + (2.6 if court else 2.1)
        joue("pas", min(1, 0.55 + 0.2 * court + max(0, -chute - 6) * 0.05), sous)

    # --- choisir ce qu'on tient : 9 cases visibles autour de la main ---
    cases = list(joueur.sac)
    premier = max(0, min(joueur.main - 4, len(cases) - 9))
    if libre_de_bouger and cases:
        joueur.main = (joueur.main - int(rl.get_mouse_wheel_move())) % len(cases)
        for k in range(min(9, len(cases))):
            if rl.is_key_pressed(rl.KEY_ONE + k):
                joueur.main = premier + k
    tenu, outil = joueur.tient(), joueur.outil()

    # --- taper ---
    bloc_vise, devant = joueur.vise()
    joueur.geste = max(0, joueur.geste - dt * 4)
    if libre_de_bouger and clic and joueur.geste < 0.35:
        joueur.geste = 1
        d, o = joueur.regard(), joueur.yeux()
        portee_coup = 3.8 if tenu in SABRES else 3
        touches = []
        for m in creatures:
            vers = (m.x - o[0], m.y + m.haut / 2 - o[1], m.z - o[2])
            le_long = sum(d[i] * vers[i] for i in range(3))
            if 0 < le_long < portee_coup and math.dist(vers, [d[i] * le_long for i in range(3)]) < (1.0 if tenu in SABRES else 0.75):
                touches.append((le_long, id(m), m))
        if touches:
            cible = min(touches)[2]
            joueur.frappe(cible, outil.degats)
            if tenu == LAME_VOLCAN:          # chaque coup fait une petite explosion, sans abîmer le sol
                explose(cible.x, cible.y + 0.5, cible.z, 1.8, 6, False, joueur)
            joue("coup")
            bloc_vise = None
        elif tenu in SABRES and not bloc_vise:
            joue("vide", 0.7)

    # --- creuser ---
    if libre_de_bouger and rl.is_mouse_button_down(rl.MOUSE_BUTTON_LEFT) and bloc_vise:
        if casse != bloc_vise:
            casse, avance = bloc_vise, 0
        b = lire(*casse)
        vitesse = (0.3, 1, 1.8, 3)[outil.pioche] if BLOCS[b].niveau else 1
        avance += dt * vitesse / BLOCS[b].dur
        if joueur.geste == 0:              # un son par coup de bras, pile en même temps
            joueur.geste = 1
        if joueur.geste == 1:
            joue("tape", 0.7, b)
        if avance >= 1:
            ecrire(*casse, EAU if casse[1] <= MER and EAU in [lire(casse[0] + i, casse[1] + j, casse[2] + k) for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))] else AIR)
            eclate(casse, b)
            joue("casse", 0.9, b)
            tombe = recolte(b, outil.pioche)
            if tombe:
                butins.append(Butin(casse[0] + 0.5, casse[1] + 0.3, casse[2] + 0.5, tombe))
            elif BLOCS[b].niveau > outil.pioche:
                annonce("Il faut une pioche en pierre" if BLOCS[b].niveau == 2 else "Il faut une pioche")
            casse, avance = None, 0
    else:
        casse, avance = None, 0

    # --- poser, manger ---
    if libre_de_bouger and clic_droit and tenu == PIMENT:
        if joueur.vie < joueur.vie_max:
            joueur.vie = min(joueur.vie_max, joueur.vie + 5)
            joueur.enleve(PIMENT)
            joueur.geste = 1
            joue("croque")
        else:
            annonce("Tu es déjà en pleine forme")
    elif libre_de_bouger and clic_droit and tenu == BOMBE:
        bombes.append(Bombe(joueur))
        joueur.enleve(BOMBE)
        joueur.geste = 1
        joue("vide", 0.8)
        joue("gonfle", 0.6)
    elif libre_de_bouger and clic_droit and tenu and tenu < 20 and devant and 0 < devant[1] < H - 1:
        ancien = lire(*devant)
        ecrire(*devant, tenu)
        if any(m.coince(m.x, m.y, m.z) for m in [joueur] + creatures):
            ecrire(*devant, ancien)
        else:
            joueur.enleve(tenu)
            joueur.geste = 1
            joue("tape", 0.9, tenu, 0.85)

    # --- les créatures, les objets par terre ---
    if random.random() < dt * 3:
        apparition(jour)
    for m in creatures:
        m.vit(joueur, dt, jour)
        if m.boum:
            explose(m.x, m.y + 0.5, m.z, 2.7, 15)
        if m.vie <= 0:
            bloc = {Braisard: CRISTAL, Boumignon: SABLE, Pimousse: FEUILLES}[type(m)]
            eclate((m.x - 0.5, m.y, m.z - 0.5), bloc, 26)
            joue("casse", 0.9, bloc)
            for o, n in [] if m.perdu else m.lache():
                butins.append(Butin(m.x, m.y + 0.4, m.z, o, n))
    creatures = [m for m in creatures if m.vie > 0 and m.distance(joueur) < 60]
    for b in [b for b in bombes if b.vit(dt)]:
        bombes.remove(b)
        explose(b.x, b.y + 0.2, b.z, 3.2, 16)
    reste_a_terre = []
    for b in butins:
        if b.vit(joueur, dt):
            joueur.prend(b.objet, b.combien)
            annonce(f"+{b.combien} {fiche(b.objet).nom}")
            joue("prend", 0.6)
        elif b.age < 300 or b.distance(joueur) < 30:
            reste_a_terre.append(b)
    butins = reste_a_terre
    for e in eclats:
        e[4] -= 14 * dt
        for i in range(3):
            e[i] += e[i + 3] * dt
        e[6] -= dt
    eclats[:] = [e for e in eclats if e[6] > 0]
    avis = [[t, r - dt] for t, r in avis if r > dt]

    # --- mourir : ton sac reste sur place ---
    if mort:
        mort = max(0, mort - dt)
        if not mort:
            joueur, prochain_pas = depart(), 0
            creatures = [m for m in creatures if m.distance(joueur) > 15]
    elif joueur.vie <= 0:
        for o, n in joueur.sac.items():
            butins.append(Butin(joueur.x, joueur.y + 0.5, joueur.z, o, n))
        joueur.sac, mort = {}, 3
        if atelier:
            atelier = False
            rl.disable_cursor()

    # --- redessiner les morceaux qui ont changé ---
    for cle in a_refaire:
        if cle in formes:
            construit(*cle)
    a_refaire.clear()

    # --- l'image ---
    l, h = rl.get_screen_width(), rl.get_screen_height()
    o, d = joueur.yeux(), joueur.regard()
    balance = math.sin(joueur.marche * 3) * 0.035
    o = (o[0], o[1] + abs(balance) - (1.1 if mort else 0), o[2])
    secousse = max(0, secousse - dt * 1.6)
    d = tuple(v + random.uniform(-0.06, 0.06) * secousse for v in d)
    camera = rl.Camera3D(o, tuple(o[i] + d[i] for i in range(3)), (0, 1, 0), 78 if court else 70, rl.CAMERA_PERSPECTIVE)
    noye = lire(*(math.floor(a) for a in o)) == EAU
    portee = 9 if noye else VUE * 16 - 6
    brume = fondu((0.02, 0.06, 0.12), (0.12, 0.42, 0.52), jour) if noye else horizon
    rl.begin_drawing()
    rl.clear_background(couleur(brume))
    if not noye:
        ligne = int(h / 2 + math.tan(joueur.tangage) * h / 2 / math.tan(math.radians(camera.fovy / 2)))
        rl.draw_rectangle_gradient_v(0, ligne - int(h * 0.85), l, int(h * 0.85), couleur(haut_ciel), couleur(horizon))
        rl.draw_rectangle(0, 0, l, max(0, ligne - int(h * 0.85)), couleur(haut_ciel))
    rl.begin_mode_3d(camera)
    if not noye:
        astres(heure, jour, o)
    regle("oeil", *o), regle("jour", jour), regle("portee", portee), regle("brume", *brume), eclaire(o)
    proches = [f for (a, b), f in formes.items() if ((a * 16 + 8 - o[0]) * s + (b * 16 + 8 - o[2]) * c) > -16]
    for f, _ in proches:
        if f:
            rl.draw_mesh(f[0], MATIERE, IDENTITE)
    rl.begin_shader_mode(LUMIERE)
    for m in creatures + butins + bombes:
        m.dessine()
    for x, y, z, _, _, _, reste, tuile, lueur, gros in eclats:
        boite((x, y, z), (gros * min(1, reste * 3),) * 3, tuile, lueur)
    if casse and avance > 0.05:
        boite([a + 0.5 for a in casse], (1.004,) * 3, 19 + min(3, int(avance * 4)), 0)
    rl.end_shader_mode()
    for _, f in proches:
        if f:
            rl.draw_mesh(f[0], MATIERE, IDENTITE)
    if bloc_vise and libre_de_bouger:
        rl.draw_cube_wires([a + 0.5 for a in bloc_vise], 1.006, 1.006, 1.006, (20, 14, 30, 170))
    rl.end_mode_3d()

    # la main : toute petite et tout près de l'œil, pour ne jamais rentrer dans un mur
    if not mort:
        rl.begin_mode_3d(rl.Camera3D((0, 0, 0), (0, 0, 1), (0, 1, 0), 60, rl.CAMERA_PERSPECTIVE))
        regle("oeil", 0, 0, 0), regle("portee", 900), regle("nb", 0)
        ombre = 255 if joueur.y + 1 >= sommet(math.floor(joueur.x), math.floor(joueur.z)) else 90
        rl.begin_shader_mode(LUMIERE)
        coup = math.sin(joueur.geste * math.pi)
        rl.rl_push_matrix()
        rl.rl_scalef(0.15, 0.15, 0.15)
        rl.rl_translatef(-0.62 + coup * 0.24 + balance, -0.42 - abs(balance) + coup * 0.12, 1.15 + coup * 0.15)
        rl.rl_rotatef(24 - coup * 25, 0, 1, 0)
        rl.rl_rotatef(-14 + coup * 40, 1, 0, 0)
        boite((0, -0.19, -0.2), (0.16, 0.16, 0.7), 15, 0, ombre)
        if tenu and tenu < 20:
            rl.rl_translatef(0, 0, 0.1)
            rl.rl_scalef(0.27, 0.27, 0.27)
            dessine_objet(tenu, ombre)
        elif tenu:
            grand = tenu in SABRES + PIOCHES
            rl.rl_translatef(0, 0.12 if grand else 0.02, 0.1)
            rl.rl_rotatef(68 if grand else 20, 0, 1, 0)
            rl.rl_rotatef(-24 if grand else 0, 0, 0, 1)
            taille = 0.62 if grand else 0.4
            rl.rl_scalef(taille, taille, taille)
            dessine_objet(tenu, ombre)
        rl.rl_pop_matrix()
        rl.end_shader_mode()
        rl.end_mode_3d()

    # --- l'interface ---
    for m in creatures:
        if 0 < m.vie < m.vie_max and m.distance(joueur) < 14 and (m.x - o[0]) * s + (m.z - o[2]) * c > 0.5:
            p = rl.get_world_to_screen((m.x, m.y + m.haut + 0.45, m.z), camera)
            rl.draw_rectangle_rounded((p.x - 32, p.y, 64, 9), 1, 6, (24, 18, 34, 190))
            rl.draw_rectangle_rounded((p.x - 30, p.y + 2, max(5, 60 * m.vie / m.vie_max), 5), 1, 6, (255, 150, 60, 255))
    if joueur.touche > 0:
        rl.draw_rectangle(0, 0, l, h, (200, 30, 20, int(150 * joueur.touche)))
    if libre_de_bouger:
        rl.draw_rectangle(l // 2 - 9, h // 2 - 1, 18, 2, (255, 255, 255, 210))
        rl.draw_rectangle(l // 2 - 1, h // 2 - 9, 2, 18, (255, 255, 255, 210))
    cases = list(joueur.sac)
    premier = max(0, min(joueur.main - 4, len(cases) - 9))
    visibles = cases[premier:premier + 9]
    y0 = h // 2 - len(visibles) * 29
    for k, b in enumerate(visibles):
        choisi = premier + k == joueur.main
        x0 = l - (92 if choisi else 74)
        rl.draw_rectangle_rounded((x0, y0 + k * 58, 110, 52), 0.5, 8, (255, 246, 228, 235) if choisi else (24, 18, 34, 150))
        montre(b, x0 + 8, y0 + k * 58 + 4, 44)
        if joueur.sac[b] > 1:
            nombre = str(joueur.sac[b])
            ecrit(nombre, l - 10 - rl.measure_text(nombre, 20), y0 + k * 58 + 29)
    if tenu in joueur.sac:
        nom = fiche(tenu).nom
        ecrit(nom, l - 108 - rl.measure_text(nom, 20), y0 + (joueur.main - premier) * 58 + 16)
    vie = max(0, joueur.vie) / joueur.vie_max
    rl.draw_rectangle_rounded((62, h - 58, 236, 22), 1, 8, (24, 18, 34, 170))
    if vie > 0:
        rl.draw_rectangle_rounded((65, h - 55, 230 * vie, 16), 1, 8, couleur(fondu((0.98, 0.72, 0.25), (0.91, 0.22, 0.16), vie)))
    rl.draw_texture_pro(ATLAS, (32, 32, 16, 16), (20, h - 78, 56, 56), (0, 0), 0, rl.WHITE)
    for k, (texte, reste) in enumerate(reversed(avis)):
        ecrit(texte, 66, h - 96 - k * 26, 20, (255, 246, 228, int(255 * min(1, reste))))
    conseil = next((t for o, t in CONSEILS if o not in connus), None)
    if conseil and libre_de_bouger:
        large = rl.measure_text(conseil, 20)
        rl.draw_rectangle_rounded((l // 2 - large // 2 - 18, 18, large + 36, 38), 0.6, 8, (24, 18, 34, 160))
        ecrit(conseil, l // 2, 27, centre=True)
    if atelier:
        choix = fenetre_atelier(joueur, l, h, clic)
        if choix and joueur.fabrique(*choix):
            joue("forge")
            annonce(f"+{choix[1]} {fiche(choix[0]).nom}")
    if mort:
        rl.draw_rectangle(0, 0, l, h, (30, 6, 10, 170))
        ecrit("Tu t'es éteint", l // 2, h // 2 - 50, 50, (255, 170, 90, 255), True)
        ecrit("Ton sac est resté là où tu es tombé", l // 2, h // 2 + 20, 20, centre=True)
    rl.end_drawing()
rl.close_window()

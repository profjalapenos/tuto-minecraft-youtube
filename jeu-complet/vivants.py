"""Tout ce qui bouge : le joueur, les créatures, les objets par terre."""
import math
import random

import pyray as rl

from blocs import BOMBE, BRAISE, CRISTAL, EAU, OBJETS, PIMENT, PIOCHES, POUDRE, SABRES, SOCLE, VIDE, Objet
from monde import lire, sommet
from dessin import boite, dessine_objet
from sons import joue
from effets import eclate

class Vivant:
    large, haut, vie_max = 0.3, 1.8, 20

    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z
        self.vy = 0
        self.recul = [0, 0]
        self.vie = self.vie_max
        self.au_sol = False
        self.marche = 0      # la distance parcourue, pour balancer les jambes
        self.touche = 0      # secondes depuis le dernier coup reçu

    def coince(self, x, y, z):
        r = self.large
        return any(lire(a, b, c) not in VIDE
                   for a in range(math.floor(x - r), math.floor(x + r) + 1)
                   for b in range(math.floor(y), math.floor(y + self.haut) + 1)
                   for c in range(math.floor(z - r), math.floor(z + r) + 1))

    def dans_eau(self):
        return lire(math.floor(self.x), math.floor(self.y + 0.5), math.floor(self.z)) == EAU

    def bouge(self, dx, dz, dt):
        """Renvoie False s'il y a un mur."""
        dx += self.recul[0] * dt
        dz += self.recul[1] * dt
        self.recul = [v * max(0, 1 - 7 * dt) for v in self.recul]
        libre = True
        if self.coince(self.x + dx, self.y, self.z):
            libre = False
        else:
            self.x += dx
        if self.coince(self.x, self.y, self.z + dz):
            libre = False
        else:
            self.z += dz
        self.marche += math.hypot(dx, dz) if self.au_sol else 0
        self.touche = max(0, self.touche - dt)
        return libre

    def tombe(self, dt):
        mouille = self.dans_eau()
        self.vy = max(self.vy - (9 if mouille else 27) * dt, -3 if mouille else -40)
        dy = self.vy * dt
        self.au_sol = False
        if self.coince(self.x, self.y + dy, self.z):
            if dy < 0:
                bas = math.floor(self.y + dy) + 1
                if not self.coince(self.x, bas, self.z):
                    self.y = bas
                self.au_sol = True
                if self.vy < -15:
                    self.subit(int((-self.vy - 13) * 0.8))
            self.vy = 0
        else:
            self.y += dy

    def saute(self):
        if self.dans_eau():
            self.vy = 4
        elif self.au_sol:
            self.vy = 8.6

    def subit(self, degats, dx=0, dz=0):
        self.vie -= degats
        self.touche = 0.35
        d = math.hypot(dx, dz) or 1
        self.recul = [dx / d * 9, dz / d * 9]
        if dx or dz:
            self.vy = 5

    def frappe(self, autre, degats):
        autre.subit(degats, autre.x - self.x, autre.z - self.z)

    def distance(self, autre):
        return math.dist((self.x, self.y, self.z), (autre.x, autre.y, autre.z))


class Joueur(Vivant):
    def __init__(self, x, y, z):
        super().__init__(x, y, z)
        self.cap, self.tangage = 1.57, -0.15
        self.geste = 0
        self.sac = {}        # objet : combien. Vide au départ
        self.main = 0        # la case choisie

    def tient(self):
        """L'objet en main, ou None à mains nues."""
        self.main = max(0, min(self.main, len(self.sac) - 1))
        return list(self.sac)[self.main] if self.sac else None

    def outil(self):
        o = self.tient()
        return OBJETS[o] if o in OBJETS else Objet("Main", 15)

    def prend(self, o, n=1):
        if o in SABRES + PIOCHES:      # un outil neuf va devant, et dans la main
            self.sac = {o: n, **self.sac}
            self.main = 0
        else:
            self.sac[o] = self.sac.get(o, 0) + n
        connus.add(o)

    def enleve(self, o, n=1):
        self.sac[o] -= n
        if self.sac[o] <= 0:
            del self.sac[o]

    def peut(self, cout):
        return all(self.sac.get(o, 0) >= n for o, n in cout.items())

    def fabrique(self, objet, combien, cout):
        if not self.peut(cout):
            return False
        for o, n in cout.items():
            self.enleve(o, n)
        self.prend(objet, combien)
        return True

    def yeux(self):
        return self.x, self.y + 1.62, self.z

    def regard(self):
        c = math.cos(self.tangage)
        return math.sin(self.cap) * c, math.sin(self.tangage), math.cos(self.cap) * c

    def vise(self, portee=5):
        """Avance dans le regard jusqu'à toucher un bloc : (le bloc, la case vide juste avant)."""
        o, d = self.yeux(), self.regard()
        avant = None
        for k in range(int(portee * 40)):
            c = tuple(math.floor(o[i] + d[i] * k / 40) for i in range(3))
            if c != avant:
                if lire(*c) not in VIDE:
                    return c, avant
                avant = c
        return None, None


class Creature(Vivant):
    """Ce que toutes les créatures ont en commun."""
    butin = ()           # (objet, chance, minimum, maximum)
    boum = False         # elle vient d'exploser
    perdu = False        # partie sans être battue : elle ne lâche rien

    def __init__(self, x, y, z):
        super().__init__(x, y, z)
        self.cap = random.random() * 6
        self.repos = 0

    def dehors(self):
        return self.y >= sommet(math.floor(self.x), math.floor(self.z))

    def avance(self, vitesse, dt):
        if not self.bouge(math.sin(self.cap) * vitesse * dt, math.cos(self.cap) * vitesse * dt, dt) or self.dans_eau():
            self.saute()
        self.tombe(dt)

    def lache(self):
        """Tire au sort ce qui tombe : une fois par ligne du butin."""
        return [(o, random.randint(mini, maxi)) for o, chance, mini, maxi in self.butin if random.random() < chance]

    def flane(self, dt):
        if random.random() < dt / 3:
            self.cap = random.random() * 6.28


    def dessine(self):
        rl.rl_push_matrix()
        rl.rl_translatef(self.x, self.y, self.z)
        rl.rl_rotatef(math.degrees(self.cap), 0, 1, 0)
        self.corps(math.sin(self.marche * 4.5), 255 if self.touche > 0.2 else 0, 255 if self.dehors() else 60)
        rl.rl_pop_matrix()


class Pimousse(Creature):
    """Une bête à carapace de mousse. Elle porte un plant de piment sur le dos, et elle a peur de toi quand tu la tapes."""
    large, haut, vie_max = 0.4, 0.9, 8
    butin = ((PIMENT, 1.0, 1, 3),)

    def vit(self, joueur, dt, jour):
        self.repos -= dt
        if self.touche > 0:
            self.repos = 5
        if self.repos > 0:
            self.cap = math.atan2(self.x - joueur.x, self.z - joueur.z)
        else:
            self.flane(dt)
        self.avance(3.6 if self.repos > 0 else 0.6, dt)

    def corps(self, pas, lueur, ciel):
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            boite((a * 0.28, 0.12, b * 0.26 + a * b * pas * 0.07), (0.18, 0.24, 0.18), 25, lueur, ciel)
        boite((0, 0.38, -0.04), (0.8, 0.36, 0.86), 24, lueur, ciel)
        boite((0, 0.6, -0.04), (0.56, 0.16, 0.6), 24, lueur, ciel)
        boite((0, 0.42 + pas * 0.02, 0.54), (0.36, 0.34, 0.32), (25, 25, 25, 25, 26, 25), lueur, ciel)
        boite((0, 0.82, -0.06), (0.07, 0.34, 0.07), 16, lueur, ciel)
        for x, y, z in ((0.14, 0.88, 0), (-0.13, 0.8, 0.06), (0.02, 0.92, -0.17)):
            boite((x, y, z), (0.1, 0.2, 0.1), 27, max(lueur, 40), ciel)


class Boumignon(Creature):
    """Un champignon à grosses joues. Trop près de toi, il gonfle et il explose. La nuit, il s'enterre."""
    large, haut, vie_max = 0.42, 1.25, 10
    butin = ((POUDRE, 0.8, 1, 2), (PIMENT, 0.1, 1, 1))
    gonfle = 0           # de 0 à 1 : à 1, boum

    def vit(self, joueur, dt, jour):
        d = self.distance(joueur)
        avant = self.gonfle
        if joueur.vie > 0 and d < (4.5 if self.gonfle else 2.4):
            self.gonfle += dt / 1.4
        else:
            self.gonfle = max(0, self.gonfle - dt * 1.5)
        if self.gonfle and not avant:
            joue("gonfle", 0.9)
        if d < 13 and joueur.vie > 0:
            self.cap = math.atan2(joueur.x - self.x, joueur.z - self.z)
        else:
            self.flane(dt)
        self.avance(0 if self.gonfle else 2.7 if d < 13 else 0.8, dt)
        if self.gonfle >= 1:
            self.vie, self.perdu, self.boum = 0, True, True
        elif jour < 0.2 and (self.au_sol or self.dans_eau()):
            self.vie, self.perdu = 0, True

    def corps(self, pas, lueur, ciel):
        g = self.gonfle
        t = 1 + g * 0.5 + math.sin(g * g * 60) * 0.05 * (g > 0)
        lueur = max(lueur, int(170 * g * (math.sin(g * g * 60) > 0)))
        for x, z in ((-0.17, 0.12), (0.17, 0.12), (0, -0.18)):
            boite((x, 0.07, z + pas * 0.07 * (1 if x else -1)), (0.17, 0.16, 0.2), 33, lueur, ciel)
        boite((0, 0.45, 0.04), (0.66 * t, 0.66, 0.6 * t), (33, 33, 33, 33, 34, 33), lueur, ciel)
        boite((0, 0.86 + g * 0.08, -0.12), (0.96 * t, 0.2 * t, 0.86 * t), 32, lueur, ciel)
        boite((0, 1.03 + g * 0.16, -0.16), (0.74 * t, 0.2 * t, 0.68 * t), 32, lueur, ciel)
        boite((0, 1.17 + g * 0.24, -0.18), (0.42 * t, 0.12 * t, 0.4 * t), 32, lueur, ciel)


class Braisard(Creature):
    """Un bout de charbon qui a pris vie. Il sort la nuit, vit dans les grottes, et le soleil l'éteint."""
    large, haut, vie_max = 0.4, 1.3, 14
    butin = ((BRAISE, 0.75, 1, 2), (CRISTAL, 0.15, 1, 1))

    def vit(self, joueur, dt, jour):
        self.repos -= dt
        d = self.distance(joueur)
        if d < 18 and joueur.vie > 0:
            self.cap = math.atan2(joueur.x - self.x, joueur.z - self.z)
        else:
            self.flane(dt)
        self.avance(0 if d < 1.2 else 2.9 if d < 18 else 0.9, dt)
        if jour > 0.75 and self.dehors():
            self.vie -= 4 * dt
            self.perdu = self.vie <= 0 and self.touche == 0
            if random.random() < dt * 12:
                eclate((self.x - 0.5, self.y + 0.5, self.z - 0.5), SOCLE, 1)
        if d < 1.6 and self.repos < 0 and joueur.vie > 0:
            self.frappe(joueur, 3)
            self.repos = 0.9
            joue("aie")

    def corps(self, pas, lueur, ciel):
        lueur = max(lueur, 90)
        boite((0, 0.78 + abs(pas) * 0.05, 0), (0.86, 0.8, 0.72), (13, 13, 13, 13, 14, 13), lueur, ciel)
        for c in (-1, 1):
            boite((c * 0.22, 0.2, c * pas * 0.2), (0.24, 0.4, 0.26), 13, lueur, ciel)
            boite((c * 0.55, 0.72, 0.1 - c * pas * 0.18), (0.2, 0.46, 0.24), 13, lueur, ciel)
            boite((c * 0.28, 1.28 + abs(pas) * 0.05, 0.05), (0.14, 0.26, 0.14), 14, 220, ciel)


class Bombe(Vivant):
    """Tu la lances, elle rebondit un peu, et elle explose."""
    large, haut = 0.2, 0.4

    def __init__(self, joueur):
        x, y, z = joueur.yeux()
        super().__init__(x, y - 0.3, z)
        d = joueur.regard()
        self.vx, self.vy, self.vz = d[0] * 13, d[1] * 13 + 3, d[2] * 13
        self.meche = 1.8

    def vit(self, dt):
        """Renvoie True quand la mèche est finie."""
        self.meche -= dt
        frein = max(0, 1 - (5 if self.au_sol else 0.4) * dt)
        self.vx, self.vz = self.vx * frein, self.vz * frein
        if not self.bouge(self.vx * dt, self.vz * dt, dt):
            self.vx, self.vz = -self.vx * 0.3, -self.vz * 0.3
        self.tombe(dt)
        if self.meche <= 0:
            return True

    def subit(self, *_):
        pass

    def dessine(self):
        t = 0.55 + 0.12 * (math.sin(self.meche * self.meche * 14) > 0)
        rl.rl_push_matrix()
        rl.rl_translatef(self.x, self.y + 0.2, self.z)
        rl.rl_scalef(t, t, t)
        dessine_objet(BOMBE, 255, 200 if t > 0.6 else 0)
        rl.rl_pop_matrix()


class Butin(Vivant):
    """Un objet par terre. Il tombe, il tourne, et il vient vers toi."""
    large, haut = 0.14, 0.28

    def __init__(self, x, y, z, objet, combien=1):
        super().__init__(x, y, z)
        self.objet, self.combien = objet, combien
        self.age = 0
        self.vy = 3.5
        self.recul = [random.uniform(-2, 2), random.uniform(-2, 2)]

    def vit(self, joueur, dt):
        """Renvoie True quand il est ramassé."""
        self.age += dt
        d = math.dist((self.x, self.y, self.z), (joueur.x, joueur.y + 0.6, joueur.z))
        proche = self.age > 0.5 and joueur.vie > 0
        v = 6 * dt / d if proche and 0.1 < d < 2.4 else 0
        self.bouge((joueur.x - self.x) * v, (joueur.z - self.z) * v, dt)
        self.tombe(dt)
        return proche and d < 1.1

    def subit(self, *_):
        pass                # un objet ne se fait pas mal en tombant

    def dessine(self):
        rl.rl_push_matrix()
        rl.rl_translatef(self.x, self.y + 0.22 + math.sin(self.age * 3) * 0.05, self.z)
        rl.rl_rotatef(self.age * 80, 0, 1, 0)
        t = 0.26 if self.objet < 20 else 0.5
        rl.rl_scalef(t, t, t)
        dessine_objet(self.objet, 255 if self.y >= sommet(math.floor(self.x), math.floor(self.z)) else 90)
        rl.rl_pop_matrix()


connus = set()           # tout ce que tu as déjà eu, pour les conseils

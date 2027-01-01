from math import dist, floor
import pyray as rl

HERBE = 1
PIERRE = 2
SEED = 7
TAILLE = 48
VOISINS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0),
           (0, -1, 0), (0, 0, 1), (0, 0, -1)]


class Monde:
    def __init__(self):
        self.blocs = {}
        self.cubes = {}
        self.cubes[HERBE] = rl.load_model("herbe.obj")
        self.cubes[PIERRE] = rl.load_model("pierre.obj")
        self.fabrique()
        self.trie()

    def fabrique(self):
        bruit = rl.gen_image_perlin_noise(TAILLE, TAILLE, SEED * 100, 0, 2)
        for x in range(TAILLE):
            for z in range(TAILLE):
                haut = rl.get_image_color(bruit, x, z).r // 16
                for y in range(-32, haut):
                    self.blocs[x, y, z] = PIERRE
                self.blocs[x, haut, z] = HERBE

    def visible(self, case):
        x, y, z = case
        for a, b, c in VOISINS:
            if (x + a, y + b, z + c) not in self.blocs:
                return True
        return False

    def trie(self):
        self.vus = [case for case in self.blocs if self.visible(case)]

    def dessine(self):
        for x, y, z in self.vus:
            cube = self.cubes[self.blocs[x, y, z]]
            rl.draw_model(cube, (x + 0.5, y + 0.5, z + 0.5), 1, rl.WHITE)

    def libre(self, x, y, z):
        pieds = (floor(x), floor(y), floor(z))
        tete = (floor(x), floor(y + 1), floor(z))
        return pieds not in self.blocs and tete not in self.blocs

    def vise(self, camera):
        vide = None
        for i in range(45):
            p = rl.vector3_lerp(camera.position, camera.target, i / 10)
            case = (floor(p.x), floor(p.y), floor(p.z))
            if case in self.blocs:
                return case, vide
            vide = case
        return None, None

    def casse(self, case):
        del self.blocs[case]
        self.trie()

    def pose(self, case):
        self.blocs[case] = PIERRE
        self.trie()

    def explose(self, x, y, z):
        touches = [case for case in self.blocs if dist(case, (x, y, z)) < 3]
        for case in touches:
            del self.blocs[case]
        self.trie()

import pyray as rl

HERBE = 1
PIERRE = 2
SEED = 7
TAILLE = 48


class Monde:
    def __init__(self):
        self.blocs = {}
        self.fabrique()

    def fabrique(self):
        bruit = rl.gen_image_perlin_noise(TAILLE, TAILLE, SEED * 100, 0, 2)
        for x in range(TAILLE):
            for z in range(TAILLE):
                haut = rl.get_image_color(bruit, x, z).r // 16
                for y in range(haut):
                    self.blocs[x, y, z] = PIERRE
                self.blocs[x, haut, z] = HERBE

    def dessine(self):
        for x, y, z in self.blocs:
            vert = (0, 90 + y * 11, 40, 255)
            rl.draw_cube((x, y, z), 1, 1, 1, vert)

from math import dist
import pyray as rl
from vivant import Vivant


class Creature(Vivant):
    couleur = rl.PINK
    vitesse = -3
    meche = 1.5

    def distance(self, joueur):
        return dist((self.x, self.y, self.z), (joueur.x, joueur.y, joueur.z))

    def bouge(self, dt, joueur):
        x, z = self.x, self.z
        pas = self.vitesse * dt / self.distance(joueur)
        self.marche(x + (joueur.x - x) * pas, z + (joueur.z - z) * pas)
        if self.x == x or self.z == z:
            self.saute()
        self.gravite(dt)

    def dessine(self):
        centre = (self.x, self.y + 0.5, self.z)
        rl.draw_cube(centre, 0.8, 1, 0.8, self.couleur)
        rl.draw_cube_wires(centre, 0.8, 1, 0.8, rl.BLACK)


class Boumignon(Creature):
    couleur = rl.PURPLE
    vitesse = 2

    def bouge(self, dt, joueur):
        if self.distance(joueur) > 3:
            self.meche = 1.5
            super().bouge(dt, joueur)
        else:
            self.meche -= dt
            if self.meche <= 0:
                self.monde.explose(self.x, self.y, self.z)

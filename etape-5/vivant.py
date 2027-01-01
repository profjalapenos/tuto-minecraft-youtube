class Vivant:
    def __init__(self, monde, x, y, z):
        self.monde = monde
        self.x, self.y, self.z = x, y, z
        self.chute = 0

    def marche(self, x, z):
        if self.monde.libre(x, self.y, self.z):
            self.x = x
        if self.monde.libre(self.x, self.y, z):
            self.z = z

    def gravite(self, dt):
        self.chute += 25 * dt
        y = self.y - self.chute * dt
        if self.monde.libre(self.x, y, self.z):
            self.y = y
        else:
            self.chute = 0

    def saute(self):
        if not self.monde.libre(self.x, self.y - 0.1, self.z):
            self.chute = -8.5

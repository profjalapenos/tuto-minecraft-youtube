import pyray as rl
from vivant import Vivant


class Joueur(Vivant):
    camera = rl.Camera3D((24, 30, 24), (24, 30, 25), (0, 1, 0), 70, 0)

    def bouge(self, dt):
        rl.update_camera(self.camera, rl.CAMERA_FIRST_PERSON)
        self.marche(self.camera.position.x, self.camera.position.z)
        if rl.is_key_down(rl.KEY_SPACE):
            self.saute()
        self.gravite(dt)
        if self.y < -40:
            self.x, self.y, self.z = 24, 30, 24
        self.regarde()

    def regarde(self):
        yeux = rl.Vector3(self.x, self.y + 1.6, self.z)
        regard = rl.vector3_subtract(self.camera.target, self.camera.position)
        self.camera.position = yeux
        self.camera.target = rl.vector3_add(yeux, regard)

    def clique(self):
        bloc, vide = self.monde.vise(self.camera)
        if bloc and rl.is_mouse_button_pressed(rl.MOUSE_BUTTON_LEFT):
            self.monde.casse(bloc)
        if vide and rl.is_mouse_button_pressed(rl.MOUSE_BUTTON_RIGHT):
            self.monde.pose(vide)
            if not self.monde.libre(self.x, self.y, self.z):
                self.monde.casse(vide)

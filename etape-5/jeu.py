import pyray as rl
from monde import Monde
from joueur import Joueur

rl.init_window(1280, 720, "Mon monde")
rl.set_target_fps(60)
rl.disable_cursor()

monde = Monde()
joueur = Joueur(monde, 24, 30, 24)

while not rl.window_should_close():
    dt = rl.get_frame_time()
    joueur.bouge(dt)
    joueur.clique()

    rl.begin_drawing()
    rl.clear_background(rl.SKYBLUE)
    rl.begin_mode_3d(joueur.camera)
    monde.dessine()
    rl.end_mode_3d()
    rl.draw_circle(640, 360, 3, rl.WHITE)
    rl.end_drawing()

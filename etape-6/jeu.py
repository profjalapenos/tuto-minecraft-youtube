from random import choice, randrange
import pyray as rl
from monde import Monde
from joueur import Joueur
from creatures import Boumignon, Creature

rl.init_window(1280, 720, "Mon monde")
rl.set_target_fps(60)
rl.disable_cursor()

monde = Monde()
joueur = Joueur(monde, 24, 30, 24)
creatures = []

while not rl.window_should_close():
    dt = rl.get_frame_time()
    joueur.bouge(dt)
    joueur.clique()
    for c in creatures:
        c.bouge(dt, joueur)
    creatures = [c for c in creatures if c.meche > 0]
    if len(creatures) < 6:
        sorte = choice([Creature, Boumignon])
        creatures.append(sorte(monde, randrange(48), 40, randrange(48)))

    rl.begin_drawing()
    rl.clear_background(rl.SKYBLUE)
    rl.begin_mode_3d(joueur.camera)
    monde.dessine()
    for c in creatures:
        c.dessine()
    rl.end_mode_3d()
    rl.draw_circle(640, 360, 3, rl.WHITE)
    rl.end_drawing()

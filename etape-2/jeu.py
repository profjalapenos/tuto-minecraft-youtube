import pyray as rl
from monde import Monde

rl.init_window(1280, 720, "Mon monde")
rl.set_target_fps(60)

monde = Monde()
camera = rl.Camera3D((24, 34, -14), (24, 6, 24), (0, 1, 0), 60, 0)

while not rl.window_should_close():
    rl.begin_drawing()
    rl.clear_background(rl.SKYBLUE)
    rl.begin_mode_3d(camera)
    monde.dessine()
    rl.end_mode_3d()
    rl.end_drawing()

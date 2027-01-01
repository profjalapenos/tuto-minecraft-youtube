import pyray as rl

rl.init_window(1280, 720, "Mon monde")
rl.set_target_fps(60)

while not rl.window_should_close():
    rl.begin_drawing()
    rl.clear_background(rl.SKYBLUE)
    rl.end_drawing()

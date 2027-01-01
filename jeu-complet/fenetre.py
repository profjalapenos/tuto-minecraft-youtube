"""On ouvre la fenêtre et on charge le pack de textures."""
import pyray as rl

PACK = "automne"      # ou "bonbon"
rl.set_trace_log_level(rl.LOG_WARNING)
rl.set_config_flags(rl.FLAG_MSAA_4X_HINT | rl.FLAG_VSYNC_HINT | rl.FLAG_WINDOW_RESIZABLE)
rl.init_window(1280, 720, "Mon monde")
rl.set_target_fps(60)
rl.disable_cursor()
rl.set_exit_key(rl.KEY_NULL)
ATLAS = rl.load_texture(f"packs/{PACK}.png")

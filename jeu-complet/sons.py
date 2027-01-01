"""Les sons : un par matière, quatre versions chacun."""
import random

import pyray as rl

from blocs import MATIERES

rl.init_audio_device()
SONS = {}              # quatre versions de chaque son, pour ne jamais entendre deux fois le même
for n in ["coup", "aie", "vide", "croque", "prend", "forge", "boum", "gonfle"] + [f"{a}_{m}" for a in ("casse", "tape", "pas") for m in set(MATIERES.values())]:
    SONS[n] = [rl.load_sound(f"sons/{n}_{v}.wav") for v in range(4)]


def joue(nom, volume=0.8, bloc=None, ton=1.0):
    if bloc:
        nom += "_" + MATIERES[bloc]
    son = SONS[nom].pop(random.randrange(3))      # jamais le dernier joué
    SONS[nom].append(son)
    rl.set_sound_pitch(son, ton * random.uniform(0.94, 1.06))
    rl.set_sound_volume(son, volume * random.uniform(0.85, 1))
    rl.play_sound(son)

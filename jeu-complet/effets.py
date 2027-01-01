"""Les éclats et les flammes."""
import math
import random

from blocs import BLOCS

eclats = []


def eclate(c, bloc, n=16):
    for _ in range(n):
        eclats.append([*(c[i] + random.uniform(0.15, 0.85) for i in range(3)), random.uniform(-2, 2), random.uniform(1, 4.5), random.uniform(-2, 2), random.uniform(0.4, 0.8), BLOCS[bloc].cote, BLOCS[bloc].lueur, 0.13])


def flammes(x, y, z, n):
    for _ in range(n):
        a, b, v = random.random() * math.tau, random.uniform(-0.5, 1.4), random.uniform(2, 9)
        feu = random.random() < 0.65
        eclats.append([x, y, z, math.cos(a) * math.cos(b) * v, math.sin(b) * v + 2, math.sin(a) * math.cos(b) * v, random.uniform(0.3, 0.9), 37 if feu else 35, 255 if feu else 60, random.uniform(0.12, 0.34)])

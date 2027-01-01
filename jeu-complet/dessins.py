# refait les textures et les sons du jeu, sans aucun paquet : python dessins.py
import array, math, os, random, struct, wave, zlib

T, COLS, RANGS = 16, 8, 5

def png(chemin, img):
    h, l = len(img), len(img[0])
    brut = b"".join(b"\0" + b"".join(bytes(p) for p in ligne) for ligne in img)
    bout = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(chemin, "wb").write(b"\x89PNG\r\n\x1a\n" + bout(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0)) + bout(b"IDAT", zlib.compress(brut, 9)) + bout(b"IEND", b""))

def hexa(c, a=255): return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), a)

def nuage(r, pas):  # un bruit doux qui se raccorde d'un bloc à l'autre
    n = T // pas; g = [[r.random() for _ in range(n)] for _ in range(n)]
    def f(x, y):
        a, b, t, u = x // pas, y // pas, x % pas / pas, y % pas / pas
        m = lambda p, q, k: p + (q - p) * k
        return m(m(g[b % n][a % n], g[b % n][(a + 1) % n], t), m(g[(b + 1) % n][a % n], g[(b + 1) % n][(a + 1) % n], t), u)
    return f

def matiere(seed, tons, gros=4, fin=0.45):
    r = random.Random(seed); a, b = nuage(r, gros), nuage(r, 2); tons = [hexa(t) for t in tons]
    v = [[a(x, y) * (1 - fin) + b(x, y) * fin * 0.6 + r.random() * fin * 0.4 for x in range(T)] for y in range(T)]
    tri = sorted(sum(v, []))
    return [[tons[min(len(tons) - 1, tri.index(v[y][x]) * len(tons) // 256)] for x in range(T)] for y in range(T)]

def fissure(n):
    r = random.Random(9); im = [[(0, 0, 0, 0)] * T for _ in range(T)]
    for k in range(n):
        x, y, a = 8, 8, k * 2.4 + r.random()
        for _ in range(4 + n):
            im[int(y) % T][int(x) % T] = (20, 12, 30, 190); a += r.uniform(-0.7, 0.7); x += math.cos(a); y += math.sin(a)
    return im

def pack(nom, herbe, terre, pierre, sable, ecorce, feuille, bois, lueur, eau):
    H, TE, P = matiere(1, herbe), matiere(2, terre), matiere(3, pierre, 8, 0.35)
    r = random.Random(5)
    for y in range(T):  # la pierre : des couches couchées, pas des cailloux
        if y % 5 == 4:
            for x in range(T):
                if r.random() < 0.72: P[y][x] = hexa(pierre[0])
    for x, y in ((4, 11),): H[y][x] = hexa("#fff3c4"); H[y][(x + 1) % T] = hexa("#ffd36b")
    HC = [l[:] for l in TE]
    for x in range(T):
        d = 3 + int(2.6 * abs(math.sin(x * 1.1)) + r.random() * 1.6)
        for y in range(d): HC[y][x] = H[y][x] if y < d - 1 else hexa(herbe[0])
    E = matiere(6, ecorce, 4, 0.3); E = [[E[y // 3][x] for x in range(T)] for y in range(T)]
    for x, y in ((3, 4), (10, 11)):
        for a in range(3): E[y][x + a] = hexa(ecorce[0]); E[y + 1][x + a] = hexa(ecorce[0])
    B = [[hexa(bois[2 if int(math.hypot(x - 7.5, y - 7.5)) % 3 else 1]) if math.hypot(x - 7.5, y - 7.5) < 7.2 else hexa(ecorce[1]) for x in range(T)] for y in range(T)]
    F = matiere(7, feuille, 4, 0.7)
    PL = matiere(8, bois, 8, 0.4); PL = [[hexa(bois[0]) if y % 4 == 3 or (x == (3 if (y // 4) % 2 else 11)) else PL[y // 2 * 2][x // 4 * 4 // 2] for x in range(T)] for y in range(T)]
    C = [l[:] for l in P]
    for cx, cy, h in ((4, 11, 6), (7, 13, 9), (11, 9, 5), (12, 14, 4)):
        for k in range(h):
            for a in range(-1, 2):
                if abs(a) + k < h and 0 <= cy - k < T: C[cy - k][cx + a] = hexa(lueur[1 if a == 0 else 0 if a > 0 else 2])
    BR = matiere(10, terre[1:], 4, 0.6)
    BR = [[hexa(sable[1]) if y % 4 == 3 or (x + (y // 4 % 2) * 4) % 8 == 7 else BR[y][x] for x in range(T)] for y in range(T)]
    A = [[(*hexa(eau[1 if math.sin(x * 0.785 + math.sin(y * 0.785) * 1.4) > 0.75 else 0])[:3], 255) for x in range(T)] for y in range(T)]
    SO = matiere(12, ["#1b1626", "#2a2238", "#3a304c"], 4)
    # la créature : du charbon, avec la braise qui passe dans les fentes
    M = matiere(13, ["#1d1a22", "#2a2630", "#38323f", "#463f4d"], 4, 0.5)
    for x, y in ((2, 3), (3, 4), (4, 4), (5, 5), (11, 10), (12, 10), (12, 11), (13, 12), (6, 13), (7, 12)): M[y][x] = hexa("#ff7a2b")
    V = [l[:] for l in M]
    for x in (2, 3, 4, 5, 10, 11, 12, 13):
        for y in (5, 6, 7): V[y][x] = hexa("#ffd35c" if y > 5 else "#ff8a2b")
    for x in (5, 10): V[7][x] = V[6][x] = hexa("#fff6d8")
    for x in range(3, 13): V[11 + (x % 2)][x] = hexa("#ff7a2b")
    MA, MN = matiere(14, ["#2f6b3a", "#3a7f45", "#479652"], 4, 0.4), matiere(15, ["#5d9f3a", "#6fb546", "#82c957"], 4, 0.3)
    LA = [[hexa(lueur[1]) if 3 < x < 12 and 3 < y < 12 else hexa(bois[0]) if x in (0, 15) or y in (0, 15) else hexa(lueur[0]) for x in range(T)] for y in range(T)]
    PI = "................|...........gg...|..........gg....|........rrgg....|.......rrrrr....|......rrrrrr....|......rrwrrr....|.....rrwrrr.....|.....rrwrrr.....|....rrrrrr......|...rrrrrr.......|..rrrrrr........|.rrrrr..........|.rrr............|................|................".split("|")
    PI = [[{"r": hexa("#e8352b"), "g": hexa("#4f9d3c"), "w": hexa("#ff9b84")}.get(c, (0, 0, 0, 0)) for c in l] for l in PI]
    # la Pimousse : une carapace de mousse en écailles, et une bonne bouille
    CA = matiere(21, ["#3d6b34", "#4f8440", "#659d4e", "#7fb562"], 4, 0.5)
    for y in range(T):
        for x in range(T):
            if (y % 8 == 0 and 1 < (x + y // 8 * 4) % 8 < 7) or ((x + y // 8 * 4) % 8 in (0, 7) and y % 8 > 1): CA[y][x] = hexa("#2c5028")
    VP = matiere(22, ["#c9a27a", "#d8b48c", "#e6c7a0"], 4, 0.4)
    for x in (3, 4, 11, 12):
        for y in (5, 6, 7): VP[y][x] = hexa("#2a1c1c")
    VP[5][3] = VP[5][11] = hexa("#ffffff")
    for x in (1, 2, 13, 14): VP[9][x] = VP[10][x] = hexa("#f08a7a")
    for x, y in ((6, 10), (7, 11), (8, 11), (9, 10)): VP[y][x] = hexa("#6b3a34")
    # le Boumignon : chapeau prune à pastilles jaunes, joues roses, l'air pas tranquille
    CH = matiere(30, ["#5b2470", "#6f2f88", "#843c9e"], 4, 0.4)
    for cx, cy, g in ((3, 4, 2.3), (11, 3, 1.6), (8, 10, 2.6), (14, 12, 1.7), (2, 13, 1.4)):
        for y in range(T):
            for x in range(T):
                e = math.hypot(min(abs(x - cx), T - abs(x - cx)), y - cy)
                if e < g: CH[y][x] = hexa("#ffe27a" if e < g - 0.8 else "#f0b94a")
    PIED = ["#ddc7b8", "#ead8ca", "#f6e8dc"]; VB = matiere(31, PIED, 4, 0.4)
    for x in (3, 4, 11, 12):
        for y in (4, 5, 6, 7, 8): VB[y][x] = hexa("#2b1636")
    VB[4][3] = VB[4][11] = VB[5][3] = VB[5][11] = hexa("#ffffff")
    for x, y in ((2, 2), (3, 2), (4, 3), (13, 2), (12, 2), (11, 3)): VB[y][x] = hexa("#7a4a86")
    for x in (0, 1, 2, 13, 14, 15):
        for y in (9, 10, 11): VB[y][x] = hexa("#ff9db0")
    for x, y in ((7, 11), (8, 11), (6, 12), (9, 12), (7, 13), (8, 13)): VB[y][x] = hexa("#7d2f4a")
    BO = matiere(33, ["#3d1a52", "#54256e", "#6c3389"], 4, 0.4)
    for x in range(T): BO[7][x] = hexa("#ffd35c"); BO[8][x] = hexa("#f0a93c")
    tuiles = [H, HC, TE, P, matiere(4, sable, 4, 0.5), E, B, F, PL, C, BR, A, SO, M, V, MA, MN, LA, PI, fissure(2), fissure(4), fissure(6), fissure(9),
              matiere(20, ["#5a1f1a", "#a8321c", "#ff6a22", "#ffb23c", "#ffe68a"], 4, 0.5), CA, matiere(22, ["#c9a27a", "#d8b48c", "#e6c7a0"], 4, 0.4), VP,
              matiere(24, ["#b81f1f", "#d92b24", "#ee4a34"], 8, 0.3), PL, matiere(25, ["#7c849c", "#969eb6", "#b4bbd0", "#d3d8e6"], 8, 0.25),
              matiere(26, ["#ff5a1c", "#ff8a2b", "#ffc24a", "#fff0b0"], 8, 0.35), matiere(27, ["#4a2c22", "#5c382a", "#704634"], 4, 0.4),
              CH, matiere(31, PIED, 4, 0.4), VB, matiere(32, ["#6a2f8f", "#9a4fc4", "#d48af0", "#fff0ff"], 2, 0.8), BO, matiere(34, ["#c21f3a", "#ff5a2b", "#ffb03c", "#fff6c8"], 4, 0.5)]
    im = [[(0, 0, 0, 0)] * (T * COLS) for _ in range(T * RANGS)]
    for i, t in enumerate(tuiles):
        for y in range(T): im[i // COLS * T + y][i % COLS * T:(i % COLS + 1) * T] = t[y]
    os.makedirs("packs", exist_ok=True); png(f"packs/{nom}.png", im)

pack("automne", ["#2a7f74", "#35978a", "#43ab98", "#5cc0a8"], ["#7a3f35", "#8f4d3e", "#a35c48", "#b56d54"], ["#545a78", "#666d8d", "#767e9f", "#8790b0"],
     ["#e0b9a4", "#eccab4", "#f5dac5"], ["#3b2740", "#4c3350", "#5e4263"], ["#c9543f", "#e06f49", "#f08f56", "#f9b46a"], ["#9a6236", "#bf8147", "#d79a58", "#e5b06c"],
     ["#38c9c1", "#b9fff2", "#1f8f9c"], ["#2f9fb8", "#6fd3dc"])
pack("bonbon", ["#d873ab", "#e88bbd", "#f3a5ce", "#fbc2de"], ["#6a4a8f", "#7c5aa3", "#8f6cb6", "#a07ec6"], ["#5f7fc4", "#7391d3", "#87a4e0", "#9db7ec"],
     ["#f7e3a1", "#fdeebb", "#fff6d3"], ["#7a3b52", "#944a64", "#ad5c78"], ["#4fc9a4", "#6fdcb7", "#92ebca", "#b8f7de"], ["#c97b9b", "#e39ab6", "#f1b3ca", "#fbcddd"],
     ["#ffb52e", "#fff2b0", "#e08a1a"], ["#8a7bea", "#c0b5ff"])

# ---------- les sons : des petits grains de bruit, des résonances et un choc sourd, dosés selon la matière ----------
F = 44100

def bande(x, f, q):  # ne garde que les fréquences autour de f
    w = 2 * math.pi * min(f, F * 0.45) / F; a = math.sin(w) / (2 * q); c = -2 * math.cos(w); x1 = x2 = y1 = y2 = 0; s = []
    for v in x:
        y = (a * v - a * x2 - c * y1 - (1 - a) * y2) / (1 + a); x2, x1, y2, y1 = x1, v, y1, y; s.append(y)
    return s

def ajoute(s, x, t=0.0, g=1.0):
    k = int(t * F); s.extend([0.0] * (k + len(x) - len(s)))
    for i, v in enumerate(x): s[k + i] += v * g
    return s

def grains(r, duree, nb, bas, haut, q, long):  # le crissement : l'herbe, le sable, les débris
    s = []
    for _ in range(nb):
        n = int(F * long * r.uniform(0.5, 1.7)); g = r.uniform(0.25, 1) ** 1.5
        x = [r.gauss(0, 1) * min(1, k / 25) * math.exp(-5 * k / n) for k in range(n)]
        t = duree * r.random() ** 1.5; ajoute(s, bande(x, r.uniform(bas, haut), q), t, g * (1 - 0.7 * t / duree))
    return s

def modes(r, liste):  # la résonance : le bois, la pierre, le cristal
    s = []
    for f, d, g in liste:
        f *= r.uniform(0.96, 1.04); ajoute(s, [math.sin(2 * math.pi * f * k / F) * math.exp(-k / F / d) * min(1, k / 12) for k in range(int(F * d * 6))], 0, g)
    return s

def choc(f0, f1, d):  # le coup sourd
    p = 0; s = []
    for k in range(int(F * d * 6)):
        p += 2 * math.pi * (f1 + (f0 - f1) * math.exp(-k / F / (d * 0.5))) / F; s.append(math.sin(p) * math.exp(-k / F / d) * min(1, k / 40))
    return s

def doux(x, f):  # enlève l'aigu
    a = 1 - math.exp(-2 * math.pi * f / F); y = 0; s = []
    for v in x: y += (v - y) * a; s.append(y)
    return s

FRAPPES = {
    "herbe": lambda r: ajoute(grains(r, 0.10, 34, 1500, 4600, 1.1, 0.008), choc(170, 110, 0.018), 0, 0.07),
    "terre": lambda r: ajoute(grains(r, 0.08, 20, 320, 1500, 0.9, 0.013), choc(210, 120, 0.028), 0, 0.17),
    "sable": lambda r: ajoute(grains(r, 0.14, 80, 2200, 6500, 0.8, 0.006), choc(170, 110, 0.018), 0, 0.10),
    "pierre": lambda r: ajoute(ajoute(grains(r, 0.05, 12, 1300, 3900, 2.2, 0.008), modes(r, [(520, 0.020, 0.5), (1120, 0.014, 0.4), (2050, 0.010, 0.3)])), choc(260, 150, 0.018), 0, 0.28),
    "bois": lambda r: ajoute(ajoute(grains(r, 0.02, 5, 800, 2400, 1.5, 0.006), modes(r, [(178, 0.050, 0.8), (395, 0.034, 0.6), (670, 0.022, 0.35), (1060, 0.013, 0.2)])), choc(200, 140, 0.02), 0, 0.2),
    "feuilles": lambda r: grains(r, 0.17, 46, 2600, 8000, 0.9, 0.007),
    "cristal": lambda r: ajoute(grains(r, 0.03, 6, 3000, 7000, 2.0, 0.005), modes(r, [(1870, 0.13, 0.4), (2790, 0.10, 0.3), (4130, 0.07, 0.2), (5480, 0.05, 0.12)])),
}
AIGU = {"herbe": 5200, "terre": 2600, "sable": 6500, "pierre": 5200, "bois": 3800, "feuilles": 7500, "cristal": 9000}

def ecrit_son(nom, x, force, crete=0.85):
    x = x[:]; m = sum(x) / len(x); x = [v - m for v in x]
    fort = max(math.sqrt(sum(v * v for v in x[k:k + 1300]) / 1300) for k in range(0, max(1, len(x) - 1300), 600))  # le volume ressenti, sur 30 ms
    g = min(force / fort, 1.6 * crete / max(abs(v) for v in x)); n = len(x); fin = min(n, 700)
    x = [crete * math.tanh(v * g / crete) * min(1, (n - 1 - k) / fin) for k, v in enumerate(x)]
    with wave.open(f"sons/{nom}.wav", "w") as w: w.setparams((1, 2, F, 0, "NONE", "")); w.writeframes(array.array("h", [int(32000 * v) for v in x]).tobytes())

def sons():
    os.makedirs("sons", exist_ok=True)
    for mat, frappe in FRAPPES.items():
        for v in range(4):
            r = random.Random(f"{mat} {v}")
            ecrit_son(f"tape_{mat}_{v}", doux(frappe(r), AIGU[mat]), 0.20)
            s = []                                                      # casser : ça cède, puis les morceaux retombent
            for t, g in ((0, 1), (r.uniform(0.045, 0.06), 0.75), (r.uniform(0.10, 0.13), 0.5), (r.uniform(0.18, 0.23), 0.28)): ajoute(s, frappe(r), t, g)
            ajoute(s, choc(210, 100, 0.035), 0, {"feuilles": 0, "cristal": 0.08, "sable": 0.06, "herbe": 0.07}.get(mat, 0.16))
            ecrit_son(f"casse_{mat}_{v}", doux(s, AIGU[mat]), 0.26)
            s = ajoute(frappe(r), frappe(r), r.uniform(0.05, 0.065), 0.55)  # un pas : le talon, puis la pointe
            ecrit_son(f"pas_{mat}_{v}", doux(doux(s, AIGU[mat] * 0.6), AIGU[mat] * 0.8), 0.13)
    for v in range(4):
        r = random.Random(f"coup {v}")
        ecrit_son(f"coup_{v}", doux(ajoute(ajoute(choc(300, 120, 0.04), grains(r, 0.025, 14, 500, 2600, 0.8, 0.016), 0, 2.4), choc(160, 80, 0.04), 0.012, 0.4), 4500), 0.30)
        ecrit_son(f"aie_{v}", doux(ajoute(choc(330, 130, 0.06), grains(r, 0.04, 14, 300, 1300, 0.8, 0.02), 0, 2.0), 2600), 0.30)
        n = int(F * 0.2); x = [r.gauss(0, 1) for _ in range(n)]; s = []     # le sabre dans le vide : un souffle qui monte et redescend
        for f, c in ((500, 0.3), (850, 0.42), (1350, 0.52), (900, 0.64), (550, 0.76)): ajoute(s, [y * math.exp(-((k / n - c) / 0.13) ** 2) for k, y in enumerate(bande(x, f * r.uniform(0.92, 1.08), 1.6))])
        ecrit_son(f"vide_{v}", s, 0.12)
        s = []
        for t, g in ((0, 1), (0.13, 0.8), (0.25, 0.6)): ajoute(s, grains(r, 0.06, 18, 900, 3600, 1.4, 0.009), t, g)
        ecrit_son(f"croque_{v}", doux(s, 4500), 0.20)
        ecrit_son(f"prend_{v}", ajoute(modes(r, [(520, 0.035, 0.7), (1040, 0.02, 0.2)]), modes(r, [(780, 0.05, 0.7), (1560, 0.025, 0.2)]), 0.045), 0.16)
        s = []
        for t, g in ((0, 0.8), (0.17, 1)): ajoute(ajoute(s, modes(r, [(840, 0.12, 0.4), (1370, 0.10, 0.3), (2210, 0.07, 0.25), (3350, 0.04, 0.15)]), t, g), choc(210, 110, 0.03), t, g * 0.6)
        ecrit_son(f"forge_{v}", doux(s, 6000), 0.20)
        n = int(F * 1.1); b = [r.gauss(0, 1) for _ in range(n)]            # l'explosion : un claquement, un grondement, des débris
        s = [y * math.exp(-k / F / 0.22) for k, y in enumerate(doux(b, 420))]; m = max(map(abs, s)); s = [y / m for y in s]
        ajoute(s, choc(210, 42, 0.16), 0, 0.8); ajoute(s, grains(r, 0.03, 20, 700, 3500, 0.7, 0.02), 0, 1.6); ajoute(s, grains(r, 0.8, 60, 400, 2600, 1.2, 0.012), 0.12, 0.5)
        ecrit_son(f"boum_{v}", doux(s, 5200), 0.42, 0.95)
        n = int(F * 1.3); x = [r.gauss(0, 1) for _ in range(n)]; s = []     # il gonfle : l'air siffle de plus en plus aigu
        for k in range(8):
            c = k / 7; ajoute(s, [y * math.exp(-((i / n - c) / 0.11) ** 2) * (0.35 + 0.65 * i / n) for i, y in enumerate(bande(x, 700 * 4.2 ** c * r.uniform(0.96, 1.04), 6))])
        ecrit_son(f"gonfle_{v}", s, 0.16)
sons()

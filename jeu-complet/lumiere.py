"""Le jour, la nuit, la brume, les lampes."""
import math

import pyray as rl

from monde import lampes, piquet
from fenetre import ATLAS

SOMMET = """#version 330
in vec3 vertexPosition; in vec2 vertexTexCoord; in vec4 vertexColor;
uniform mat4 mvp; centroid out vec2 uv; out vec4 c; out vec3 ou;
void main() { uv = vertexTexCoord; c = vertexColor; ou = vertexPosition; gl_Position = mvp * vec4(vertexPosition, 1.0); }"""
PIXEL = """#version 330
centroid in vec2 uv; in vec4 c; in vec3 ou; out vec4 sortie;
uniform sampler2D texture0; uniform vec3 oeil; uniform vec3 brume; uniform float jour; uniform float portee;
uniform vec3 lampes[16]; uniform float nb;
void main() {
  vec4 t = texture(texture0, uv); if (t.a < 0.1) discard;
  float soleil = c.g * mix(0.34, 1.0, jour), lueur = c.b;
  float feu = 0.0; for (int i = 0; i < int(nb); i++) feu = max(feu, 1.0 - distance(ou, lampes[i]) / 10.0);
  feu = feu * feu * (3.0 - 2.0 * feu) * (1.0 - soleil * 0.8);
  float pres = 0.5 * max(0.0, 1.0 - distance(ou, oeil) / 11.0) * (1.0 - soleil);
  vec3 teinte = mix(vec3(0.62, 0.72, 1.15), vec3(1.05, 1.0, 0.94), clamp(jour * c.g + lueur, 0.0, 1.0));
  vec3 col = t.rgb * (c.r * (max(soleil, max(pres, 0.09)) * teinte + feu * vec3(1.05, 0.92, 0.74)) + lueur * vec3(0.95, 0.9, 0.85) * (1.0 - soleil * 0.6));
  float f = smoothstep(portee * 0.45, portee, distance(ou.xz, oeil.xz));
  sortie = vec4(mix(col, brume, f), t.a * mix(c.a, 1.0, f));
}"""


def fondu(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def ciel(heure):
    """(clarté, haut du ciel, horizon) ; heure de 0 à 1, midi à 0.25, minuit à 0.75."""
    s = math.sin(heure * math.tau)
    jour = min(1, max(0, s * 2.6 + 0.35))
    haut = fondu((0.03, 0.03, 0.11), (0.30, 0.55, 0.86), jour)
    bas = fondu((0.09, 0.08, 0.20), (0.75, 0.87, 0.93), jour)
    soir = max(0, 1 - abs(s) * 3.4)
    return jour, fondu(haut, (0.36, 0.26, 0.52), soir * 0.6), fondu(bas, (0.99, 0.60, 0.42), soir * 0.85)


def regle(nom, *valeurs):
    genre = {1: rl.SHADER_UNIFORM_FLOAT, 3: rl.SHADER_UNIFORM_VEC3}[len(valeurs)]
    nombres = rl.ffi.new("float[]", valeurs)
    rl.set_shader_value(LUMIERE, rl.get_shader_location(LUMIERE, nom), rl.ffi.cast("float *", nombres), genre)


def eclaire(o):
    """Envoie les 16 lampes les plus proches."""
    pres = sorted(lampes, key=lambda p: math.dist(p, o))[:16]
    regle("nb", len(pres))
    if pres:
        nombres = rl.ffi.new("float[]", [v + 0.5 for p in pres for v in p])
        rl.set_shader_value_v(LUMIERE, rl.get_shader_location(LUMIERE, "lampes"), rl.ffi.cast("float *", nombres), rl.SHADER_UNIFORM_VEC3, len(pres))


def couleur(c, a=255):
    return int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), a


def astres(heure, jour, o):
    rl.rl_disable_depth_mask()
    a = heure * math.tau
    d = (math.cos(a) * 0.9, math.sin(a), 0.42)
    pose = lambda k, r: tuple(o[i] + d[i] * k * r for i in range(3))
    for r, t in ((46, 26), (36, 50), (27, 255)):
        rl.draw_sphere(pose(1, 400), r, (255, 236, 180, t))
    # la planète voisine, avec son anneau, en face du soleil
    p = pose(-1, 400)
    rl.draw_sphere(p, 40, (214, 150, 190, 255))
    rl.draw_sphere_ex((p[0], p[1] - 3, p[2]), 39.5, 12, 24, (190, 122, 176, 255))
    rl.rl_push_matrix()
    rl.rl_translatef(*p)
    rl.rl_rotatef(68, 1, 0.3, 0.2)
    rl.rl_disable_backface_culling()
    for r in range(56, 74, 3):
        rl.draw_circle_3d((0, 0, 0), r, (0, 0, 1), 0, (255, 220, 200, 200))
    rl.rl_enable_backface_culling()
    rl.rl_pop_matrix()
    if jour < 0.6:
        for x, y, z in ETOILES:
            rl.draw_cube((o[0] + x, o[1] + y, o[2] + z), 1.6, 1.6, 1.6, (255, 255, 255, int(220 * (0.6 - jour) / 0.6)))
    rl.rl_draw_render_batch_active()
    rl.rl_enable_depth_mask()


ETOILES = []
for i in range(170):
    a, b = piquet(i, 0, 99) * 6.28, piquet(i, 1, 99) * 1.4
    ETOILES.append((math.cos(a) * math.cos(b) * 420, math.sin(b) * 420, math.sin(a) * math.cos(b) * 420))
LUMIERE = rl.load_shader_from_memory(SOMMET, PIXEL)
MATIERE = rl.load_material_default()
MATIERE.shader = LUMIERE
rl.set_material_texture(MATIERE, rl.MATERIAL_MAP_ALBEDO, ATLAS)
IDENTITE = rl.matrix_identity()

# Vérification SageMath de l'animation « Les miroirs du JWST » (code propre à Coupole).  Recalcule ici, sans le code
# de Coupole :
#  (1) la tache d'Airy d'un disque plein (D = 6,5 m) et celle d'un anneau (Hubble, D = 2,4 m, ε = 0,33), aux cases de
#      l'image de l'animation (une case = λ / (N · PAS), N = 512, PAS = 5 cm, soit v = π D k / (N PAS)) ;
#  (2) la figure de diffraction EXACTE des 18 segments sans secondaire : transformée de Fourier d'un hexagone (intégrale
#      numérique) × facteur de réseau des 18 centres (théorème du décalage), le long des axes et des aigrettes ;
#  (3) le rapport de Strehl de segments déphasés en piston (exact : |Σ e^(iφₖ)|² / 18², segments de même surface) et
#      l'approximation de Maréchal exp(−σ²), avec les tirages de Park-Miller et Box-Muller refaits ici ;
#  (4) la chaîne paraxiale des miroirs (tableau 2 de McElwain et al. 2023), en rationnels exacts : focales primaire +
#      secondaire et du télescope, foyer intermédiaire, foyer final, f/D ;
#  (5) la largeur des bras déduite des 26,3 − 25,4 = 0,9 m² cachés (JDox) : aire exacte des intersections
#      bras ∩ hexagones (polyèdres de Sage), racine de A(w) = 0,9 ;
#  (6) quelques nombres : λ/D, case de l'image, Maréchal à 150 nm et 2 µm, diamètre équivalent à 25,4 m².
# Usage : sage outils/verif_anim/jwst_verif.sage   (écrit tests/jwst_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'jwst_sage.json'))
R = RealField(100)
PI = R(pi)
SEC = R(648000) / PI
N, PAS = 512, R('0.05')
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) Airy et anneau
def J1(x):
    return R(bessel_J(1, R(x)))
def amp(v, e):
    if v == 0:
        return R(1)
    a = 2 * J1(v) / v
    if e > 0:
        a -= e ** 2 * 2 * J1(e * v) / (e * v)
    return a / (1 - e ** 2)
out['airy_65'] = {str(k): float(amp(PI * R('6.5') * k / (N * PAS), 0) ** 2) for k in range(0, 41)}
out['anneau_24_033'] = {str(k): float(amp(PI * R('2.4') * k / (N * PAS), R('0.33')) ** 2) for k in range(0, 41)}

# ---------------------------------------------------------------- (2) 18 hexagones, figure exacte
F = R('1.32'); G = R('0.007'); P = F + G
RH = F / sqrt(R(3))                                     # rayon circonscrit d'un segment
def centres():
    c = []
    for k in range(6):
        a = (90 - 60 * k) * PI / 180
        c.append((P * cos(a), P * sin(a)))
    for k in range(12):
        a = (90 - 30 * k) * PI / 180
        r = 2 * P if k % 2 == 0 else sqrt(R(3)) * P
        c.append((r * cos(a), r * sin(a)))
    return c
C = centres()
A_HEX = 3 * sqrt(R(3)) / 2 * RH ** 2                   # = (√3/2) F²
def tf_hex(u, v):
    """∫∫ e^(−2iπ(ux + vy)) sur l'hexagone à plat en haut (|y| ≤ F/2, |x| ≤ RH − |y|/√3) ; réel (symétrique)."""
    u, v = float(u), float(v)
    def larg(y):
        a = float(RH) - abs(y) / sqrt(3.0)
        return 2 * a if u == 0 else sin(2 * pi.n() * u * a) / (pi.n() * u)
    val, err = numerical_integral(lambda y: cos(2 * pi.n() * v * y) * larg(y), -float(F) / 2, float(F) / 2,
                                  eps_abs=1e-14, eps_rel=1e-12, max_points=200)
    return R(val)
def intensite_18(qx, qy):
    u, v = R(qx) / (N * PAS), R(qy) / (N * PAS)
    af_re = sum(cos(2 * PI * (u * cx + v * cy)) for cx, cy in C)
    af_im = -sum(sin(2 * PI * (u * cx + v * cy)) for cx, cy in C)
    f = tf_hex(u, v)
    return float((f ** 2) * (af_re ** 2 + af_im ** 2) / (18 * A_HEX) ** 2)
points = [(k, 0) for k in range(0, 41, 2)] + [(0, k) for k in range(2, 41, 2)]
# aigrettes des bords des segments (perpendiculaires aux bords : 90°, 30°, 150°) et taches du réseau (0°, 60°)
for a in (30, 60, 150):
    for r in (8, 16, 24, 32):
        points.append((round(float(r * cos(a * pi / 180))), round(float(r * sin(a * pi / 180)))))
out['hex18'] = {'%d,%d' % (qx, qy): intensite_18(qx, qy) for qx, qy in points}
out['aire_hex'] = float(A_HEX)
out['aire_18'] = float(18 * A_HEX)

# ---------------------------------------------------------------- (3) Strehl en piston
M31 = 2 ** 31 - 1
class Hasard:
    def __init__(self, g):
        self.x = g % M31 or 1
    def __call__(self):
        self.x = (16807 * self.x) % M31
        return R(self.x) / M31
    def gauss(self):
        u1 = self(); u2 = self()
        return sqrt(-2 * log(u1)) * cos(2 * PI * u2)
def tirage(g, sigma):
    h = Hasard(g)
    p = [sigma * h.gauss() for _ in range(18)]
    t = [sigma / 2 * h.gauss() for _ in range(18)]
    l = [sigma / 2 * h.gauss() for _ in range(18)]
    return p, t, l
out['strehl_piston'] = []
for g, sigma, lam in ((1, 20, 2), (2, 40, 2), (3, 20, '0.6'), (4, 150, 4), (5, 300, 2)):
    p, _, _ = tirage(g, R(sigma))
    lam_nm = R(lam) * 1000
    phi = [2 * PI * 2 * x / lam_nm for x in p]           # différence de marche = 2 × piston de surface
    re = sum(cos(f) for f in phi); im = sum(sin(f) for f in phi)
    exact = (re ** 2 + im ** 2) / 18 ** 2
    mo = sum(phi) / 18
    var = sum((f - mo) ** 2 for f in phi) / 18
    out['strehl_piston'].append({'graine': int(g), 'sigma': float(sigma), 'lambda': float(R(lam)),
                                 'pistons': [float(x) for x in p], 'exact': float(exact),
                                 'marechal': float(exp(-var)), 'sigma_ddm_nm': float(sqrt(var) * lam_nm / (2 * PI))})
out['tirage_7_20'] = [[float(x) for x in v] for v in tirage(7, R(20))]

# ---------------------------------------------------------------- (4) chaîne paraxiale (rationnels exacts)
def Q(s):
    """Décimal écrit en texte → rationnel exact."""
    s = str(s)
    signe = -1 if s.startswith('-') else 1
    e, _, f = s.lstrip('-').partition('.')
    return signe * QQ(Integer(e + f)) / 10 ** len(f)
R1, R2, R3 = Q('15.8797'), Q('1.7789'), Q('3.0162')
z1, z2, z3, z4 = Q(0), Q('7.169'), Q('-0.7963'), Q('1.0478')
f1, f2, f3 = R1 / 2, R2 / 2, R3 / 2
a2 = f1 - (z2 - z1)
b2 = 1 / (1 / a2 - 1 / f2)
zi = z2 - b2
a3 = zi - z3
b3 = 1 / (1 / f3 - 1 / a3)
zf = z4 - (b3 - (z4 - z3))
efl12 = f1 * b2 / a2
efl = efl12 * b3 / a3
out['chaine'] = {k: float(v) for k, v in (('f1', f1), ('b2', b2), ('m2', b2 / a2), ('z_inter', zi), ('b3', b3),
                                         ('m3', b3 / a3), ('z_foyer', zf), ('efl12', efl12), ('efl', efl),
                                         ('f_nombre', efl / Q('6.6')))}
out['chaine']['ecart_efl12'] = float(efl12 / Q('59.4') - 1)
out['chaine']['ecart_efl'] = float(efl / Q('131.4') - 1)
# rayon marginal du primaire (6,6052/2 m) : hauteurs sur le secondaire et le pointage fin (comparées aux tailles publiées)
h = Q('3.3026')
y_s = h * (f1 - z2) / f1                                   # paraxial (flèche négligée)
y_t = y_s * (z3 - zi) / (z2 - zi)
y_f = y_t * (z3 + b3 - z4) / b3
out['chaine']['y_secondaire'] = float(y_s)
out['chaine']['y_fsm'] = float(abs(y_f))

# ---------------------------------------------------------------- (5) largeur des bras
def hexagone(cx, cy):
    return Polyhedron(vertices=[(RDF(cx + RH * cos(k * PI / 3)), RDF(cy + RH * sin(k * PI / 3))) for k in range(6)],
                      base_ring=RDF)
HEX = [hexagone(cx, cy) for cx, cy in C]
def bras(a_deg, w):
    a = R(a_deg) * PI / 180
    ux, uy = cos(a), sin(a)
    nx, ny = -uy, ux
    L = R('3.5')
    pts = [(s * ux + t * nx, s * uy + t * ny) for s in (0, L) for t in (-w / 2, w / 2)]
    return Polyhedron(vertices=[(RDF(x), RDF(y)) for x, y in pts], base_ring=RDF)
def aire_cachee(w):
    w = R(w)
    tot = R(0)
    for a in (90, 240, -60):
        b = bras(a, w)
        for hx in HEX:
            i = b.intersection(hx)
            if i.dim() == 2:
                tot += R(i.volume())
    return tot
out['bras'] = {'aire_0.1': float(aire_cachee('0.1')), 'aire_0.125': float(aire_cachee('0.125')),
               'aire_0.15': float(aire_cachee('0.15'))}
w_ded = find_root(lambda w: float(aire_cachee(w)) - 0.9, 0.05, 0.25, xtol=1e-6)
out['bras']['largeur_deduite'] = float(w_ded)

# ---------------------------------------------------------------- (6) nombres
out['nombres'] = {'ld_2um_mas': float(R('2e-6') / R('6.5') * SEC * 1000),
                  'pixel_2um_mas': float(R('2e-6') / (N * PAS) * SEC * 1000),
                  'marechal_150nm_2um': float(exp(-(2 * PI * 150 / 2000) ** 2)),
                  'd_eq_25_4': float(2 * sqrt(R('25.4') / PI)),
                  'hubble_anneau': float(PI * R('1.2') ** 2 * (1 - R('0.33') ** 2))}
with open(SORTIE, 'w') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ('airy_65', 'anneau_24_033', 'hex18')}, indent=1))

# Vérification SageMath de l'animation « Simulation numérique : pas de temps et stabilité » (code propre à Coupole).
# Recalcule ici, sans le code de Coupole :
#  (1) l'oscillateur harmonique (ω = 1) : matrice exacte d'un pas de chaque schéma (Euler explicite, Euler
#      symplectique, saute-mouton, RK4), déterminant, valeurs propres ; énergie d'Euler explicite multipliée exactement
#      par 1 + h² à chaque pas ; seuils de stabilité h = 2 (schémas symplectiques) et h = 2√2 (RK4, |R(ih)|² =
#      1 − h⁶/72 + h⁸/576) ; rayons spectraux en des pas de contrôle ;
#  (2) l'orbite de Kepler (GM = 1, a = 1) : solution exacte par l'équation de Kepler (100 bits), énergie −1/2 ;
#      intégrations de contrôle des quatre schémas en 100 bits (états après n pas, écart à la solution exacte après une
#      période) ; ordres de convergence mesurés (pentes entre N = 256 et 1 024) ;
#  (3) l'advection : facteurs d'amplification de von Neumann en symbolique (|g|² des schémas décentré amont,
#      Lax-Friedrichs, Lax-Wendroff, FTCS), conditions de stabilité (0 ≤ C ≤ 1 ; FTCS jamais) ; quelques pas exacts en
#      rationnels sur une petite grille ;
#  (4) le coût d'une simulation explicite : N^(d+1), 1 000^(1/4) (cours : « ×5,6 »).
# Usage : sage outils/verif_anim/simulation_num_verif.sage   (écrit tests/simulation_num_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'simulation_num_sage.json'))
R = RealField(100)
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) oscillateur
h = var('h', domain='positive')
A = matrix(SR, [[0, 1], [-1, 0]])
I2 = identity_matrix(SR, 2)
M = {'euler': I2 + h * A,
     'symplectique': matrix(SR, [[1, h], [0, 1]]) * matrix(SR, [[1, 0], [-h, 1]]),     # v d'abord, puis x
     'leapfrog': matrix(SR, [[1, 0], [-h / 2, 1]]) * matrix(SR, [[1, h], [0, 1]]) * matrix(SR, [[1, 0], [-h / 2, 1]]),
     'rk4': I2 + h * A + (h * A) ** 2 / 2 + (h * A) ** 3 / 6 + (h * A) ** 4 / 24}
osc = {}
for k, m in M.items():
    m = m.simplify_full()
    osc[k] = {'matrice': [[str(m[i, j].expand()) for j in range(2)] for i in range(2)],
              'det': str(m.det().simplify_full().expand()), 'trace': str(m.trace().simplify_full().expand())}
z = var('z')
R4 = 1 + z + z ** 2 / 2 + z ** 3 / 6 + z ** 4 / 24
mod2 = (R4.subs(z=I * h) * R4.subs(z=-I * h)).expand()
osc['rk4']['module_carre'] = str(mod2)
osc['rk4']['seuil'] = [str(s.rhs()) for s in solve(mod2 == 1, h) if s.rhs() > 0]
# schémas symplectiques : det = 1, valeurs propres de module 1 tant que |trace| ≤ 2
for k in ('symplectique', 'leapfrog'):
    tr = M[k].trace().simplify_full()
    osc[k]['seuil'] = [str(s.rhs()) for s in solve(tr == -2, h) if s.rhs() > 0]
osc['euler']['energie_par_pas'] = str(((M['euler'].transpose() * M['euler'])[0, 0]).expand())
osc['euler']['matrice_energie'] = str((M['euler'].transpose() * M['euler']).simplify_full())
def rayon(k, hv):
    m = M[k].subs(h=hv).change_ring(QQbar) if hv in QQ else M[k].subs(h=hv).change_ring(CDF)
    return max(abs(e) for e in m.eigenvalues())
ray = []
for hv in (QQ(1) / 10, QQ(19) / 10, QQ(21) / 10, QQ(28) / 10, QQ(29) / 10, 2 * pi / 3, 2 * pi / 2):
    ray.append([float(hv)] + [float(rayon(k, hv)) for k in ('euler', 'symplectique', 'leapfrog', 'rk4')])
osc['rayons'] = ray
out['oscillateur'] = osc

# ---------------------------------------------------------------- (2) Kepler en 100 bits
TWO_PI = 2 * R(pi)
def kepler_E(Mv, e):
    E = Mv + R('0.85') * e * (1 if sin(Mv) >= 0 else -1)
    for _ in range(100):
        d = (E - e * sin(E) - Mv) / (1 - e * cos(E))
        E -= d
        if abs(d) < R(2) ** -95:
            break
    return E
def exact(sys_, e, t):
    if sys_ == 'kepler':
        E = kepler_E(R(t) - TWO_PI * floor(R(t) / TWO_PI), R(e))
        c, s = cos(E), sin(E)
        f = sqrt(1 - R(e) ** 2)
        ed = 1 / (1 - R(e) * c)
        return (c - R(e), f * s, -s * ed, f * c * ed)
    return (cos(R(t)), R(0), -sin(R(t)), R(0))
def acc(sys_, x, y):
    if sys_ == 'kepler':
        r3 = (x * x + y * y) ** R(1.5)
        return -x / r3, -y / r3
    return -x, -y
def pas(sch, sys_, s, hh):
    x, y, vx, vy = s
    if sch == 'euler':
        ax, ay = acc(sys_, x, y)
        return (x + hh * vx, y + hh * vy, vx + hh * ax, vy + hh * ay)
    if sch == 'symplectique':
        ax, ay = acc(sys_, x, y)
        vx, vy = vx + hh * ax, vy + hh * ay
        return (x + hh * vx, y + hh * vy, vx, vy)
    if sch == 'leapfrog':
        ax, ay = acc(sys_, x, y)
        vx, vy = vx + hh / 2 * ax, vy + hh / 2 * ay
        x, y = x + hh * vx, y + hh * vy
        ax, ay = acc(sys_, x, y)
        return (x, y, vx + hh / 2 * ax, vy + hh / 2 * ay)
    def f(s_):
        a = acc(sys_, s_[0], s_[1])
        return (s_[2], s_[3], a[0], a[1])
    k1 = f(s)
    k2 = f(tuple(s[i] + hh / 2 * k1[i] for i in range(4)))
    k3 = f(tuple(s[i] + hh / 2 * k2[i] for i in range(4)))
    k4 = f(tuple(s[i] + hh * k3[i] for i in range(4)))
    return tuple(s[i] + hh / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4))
def depart(sys_, e):
    e = R(e)
    return (1 - e, R(0), R(0), sqrt((1 + e) / (1 - e))) if sys_ == 'kepler' else (R(1), R(0), R(0), R(0))
def energie(sys_, s):
    x, y, vx, vy = s
    return (vx ** 2 + vy ** 2) / 2 - 1 / sqrt(x ** 2 + y ** 2) if sys_ == 'kepler' else (vx ** 2 + vy ** 2 + x ** 2 + y ** 2) / 2
def integre(sch, sys_, e, N, n):
    s = depart(sys_, e)
    hh = TWO_PI / N
    for _ in range(n):
        s = pas(sch, sys_, s, hh)
    return s
def ecart(sys_, e, s, t):
    x, y, vx, vy = exact(sys_, e, t)
    return sqrt((s[0] - x) ** 2 + (s[1] - y) ** 2) if sys_ == 'kepler' else sqrt((s[0] - x) ** 2 + (s[2] - vx) ** 2)
cas = []
for sys_, e, N, n in (('kepler', 0.5, 64, 64), ('kepler', 0.0, 32, 100), ('kepler', 0.8, 200, 150),
                      ('oscillateur', 0.0, 20, 20), ('oscillateur', 0.0, 3, 9), ('kepler', 0.3, 1000, 1000)):
    for sch in ('euler', 'symplectique', 'leapfrog', 'rk4'):
        s = integre(sch, sys_, e, N, n)
        cas.append({'systeme': sys_, 'e': e, 'N': N, 'n': n, 'schema': sch, 'etat': [float(v) for v in s],
                    'energie': float(energie(sys_, s)), 'ecart': float(ecart(sys_, e, s, TWO_PI * n / N))})
out['cas'] = cas
out['exact'] = [[e, t, [float(v) for v in exact('kepler', e, t)]] for e, t in ((0.5, 1.0), (0.9, 3.0), (0.2, 10.0), (0.0, 0.5))]
out['energie_kepler'] = float(energie('kepler', depart('kepler', R('0.6'))))
pentes = {}
for sch in ('euler', 'symplectique', 'leapfrog', 'rk4'):
    e1 = ecart('kepler', R('0.3'), integre(sch, 'kepler', R('0.3'), 256, 256), TWO_PI)
    e2 = ecart('kepler', R('0.3'), integre(sch, 'kepler', R('0.3'), 1024, 1024), TWO_PI)
    pentes[sch] = float(log(e1 / e2) / log(4))
out['pentes_kepler_e03'] = pentes

# ---------------------------------------------------------------- (3) advection : von Neumann
Cn, th = var('Cn th', domain='real')
eit = cos(th) - I * sin(th)            # e^{−iθ} (voisin de gauche)
G = {'amont': 1 - Cn * (1 - eit),
     'lax_friedrichs': cos(th) - I * Cn * sin(th),
     'lax_wendroff': 1 - I * Cn * sin(th) - Cn ** 2 * (1 - cos(th)),
     'ftcs': 1 - I * Cn * sin(th)}
vn = {}
for k, g in G.items():
    m2 = (g.real() ** 2 + g.imag() ** 2).simplify_full().trig_reduce()
    vn[k] = {'module_carre': str(m2), 'moins_un': str((m2 - 1).factor())}
out['von_neumann'] = vn
def gmax(k, c):
    return max(float(abs(G[k].subs(Cn=c, th=R(pi) * j / 720).n(80))) for j in range(721))
out['amplification_max'] = [[k, c, gmax(k, c)] for k in G for c in (0.25, 0.5, 0.9, 1.0, 1.1, 1.5)]
# pas exacts en rationnels : grille de 8 cases, créneau, C = 1/2 et 6/5
def pas_adv(k, u, c):
    n = len(u)
    up = [u[(i + 1) % n] for i in range(n)]
    um = [u[(i - 1) % n] for i in range(n)]
    if k == 'amont':
        return [u[i] - c * (u[i] - um[i]) for i in range(n)]
    if k == 'lax_friedrichs':
        return [(up[i] + um[i]) / 2 - c / 2 * (up[i] - um[i]) for i in range(n)]
    if k == 'lax_wendroff':
        return [u[i] - c / 2 * (up[i] - um[i]) + c ** 2 / 2 * (up[i] - 2 * u[i] + um[i]) for i in range(n)]
    return [u[i] - c / 2 * (up[i] - um[i]) for i in range(n)]
adv = []
for c in (QQ(1) / 2, QQ(6) / 5, QQ(1)):
    for k in G:
        u = [QQ(0), QQ(1), QQ(1), QQ(0), QQ(0), QQ(0), QQ(0), QQ(0)]
        for _ in range(5):
            u = pas_adv(k, u, c)
        adv.append({'schema': k, 'C': float(c), 'u5': [float(x) for x in u], 'masse': float(sum(u))})
out['advection_exacte'] = adv

# ---------------------------------------------------------------- (4) coût
out['cout'] = {'gain_1000_3d': float(R(1000) ** (R(1) / 4)), 'gain_1000_2d': float(R(1000) ** (R(1) / 3)),
               'gain_1000_1d': float(R(1000) ** (R(1) / 2)), 'doubler_3d': 2 ** 4}
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('oscillateur', 'pentes_kepler_e03', 'von_neumann', 'cout')}, indent=1, default=str))

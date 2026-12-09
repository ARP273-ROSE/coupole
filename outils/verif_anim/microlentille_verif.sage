# Vérification SageMath de l'animation « Microlentille gravitationnelle » (code propre à Coupole).  Recalcule ici,
# sans le code de Coupole :
#  (1) l'amplification de Paczyński A(u) = (u² + 2)/(u √(u² + 4)) aux valeurs du cours (III.13 : A(0,15) = 6,7,
#      A(0,3) = 3,4, A(0,6) = 1,9), les deux images θ± (racines de θ − 1/θ = u, résolues symboliquement) et leurs éclats
#      A± = (A ± 1)/2 (dérivée de l'application des lentilles) ;
#  (2) le rayon d'Einstein θ_E = √(4GM/c² (D_S − D_L)/(D_L D_S)) (constantes UAI 2015), R_E en ua, μ = θ_E/t_E ;
#      l'exemple publié OGLE-2005-BLG-390 (Beaulieu et al. 2006, Nature 439, 437) : A(u₀ = 0,359) contre A_max = 3,0 ;
#  (3) la lentille double : le polynôme de degré 5 est OBTENU ICI par le calcul formel (z̄ éliminé de l'équation des
#      lentilles, numérateur développé), ses racines à 100 bits, le tri des images par l'équation des lentilles, les
#      éclats 1/|det J| ; et une vérification sans polynôme : le nombre d'images et l'amplification d'une lentille de
#      q → 0 retombent sur Paczyński ;
#  (4) les courbes critiques (polynôme de degré 4 obtenu ici) : det J = 0 en chaque point, caustiques ;
#  (5) la source finie : aire des images par contours de 2 000 points du bord, contrôlée par une grille polaire fine
#      (100 × 400 points) ; lentille seule : contours de 40 points et intégrale de Sage ;
#  (6) la courbe d'OGLE-2005-BLG-390 avec la même règle (taille de la source prise en compte à moins de 3ρ + 0,005 de
#      la caustique, 128 angles par courbe critique) : amplifications en des instants de contrôle, écart maximal dû à la planète.
# Usage : sage outils/verif_anim/microlentille_verif.sage   (écrit tests/microlentille_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'microlentille_sage.json'))
R = RealField(100)
CC100 = ComplexField(100)
PI = R(pi)
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) Paczyński
def A(u):
    u = R(u)
    return (u ** 2 + 2) / (u * sqrt(u ** 2 + 4))
out['paczynski'] = [[u, float(A(u))] for u in (0.001, 0.05, 0.15, 0.3, 0.359, 0.6, 1.0, 1.5, 3.0)]
out['cours'] = {str(u): float(A(u)) for u in (0.15, 0.3, 0.6)}
th, uu = var('th uu')
sols = solve(th - 1 / th == uu, th)
img = []
for u in (0.1, 0.5, 1.0, 2.0):
    tp = max(R(s.rhs().subs(uu=u)) for s in sols)
    tm = min(R(s.rhs().subs(uu=u)) for s in sols)
    # éclat d'une image d'une lentille ponctuelle : |(θ/u) dθ/du| = 1/|1 − θ⁻⁴|
    ap, am = 1 / abs(1 - tp ** -4), 1 / abs(1 - tm ** -4)
    img.append({'u': u, 'tp': float(tp), 'tm': float(tm), 'ap': float(ap), 'am': float(am),
                'a': float(A(u)), 'somme_moins_a': float(ap + am - A(u))})
out['images'] = img

# ---------------------------------------------------------------- (2) rayon d'Einstein
GM = R('1.3271244e20'); GMT = R('3.986004e14'); CL = R(299792458); PC = R('3.0856775814913673e16')
UA = R(149597870700); MAS = R(648000000) / PI
def theta_e(M, dl, ds):
    dl, ds = R(dl) * 1000 * PC, R(ds) * 1000 * PC
    return sqrt(4 * GM * R(M) / CL ** 2 * (ds - dl) / (dl * ds)) * MAS
cas = []
for M, dl, ds, te in ((0.3, 4.0, 8.0, 20.0), (0.22, 6.6, 8.5, 11.03), (1.0, 1.0, 8.0, 50.0), (0.05, 7.5, 8.0, 3.0)):
    t = theta_e(M, dl, ds)
    cas.append({'cas': [M, dl, ds, te], 'theta_mas': float(t), 'r_e_ua': float(t / MAS * R(dl) * 1000 * PC / UA),
                'mu': float(t / (R(te) / R('365.25')))})
out['einstein'] = cas
out['terres_par_soleil'] = float(GM / GMT)
out['ogle'] = {'a_max_paczynski': float(A(0.359)), 'a_max_publie': 3.0, 'rho': float(R('0.282') / R('11.03')),
               'alpha_deg': float(R('2.756') * 180 / PI), 'planete_terres': float(R('7.6e-5') * R('0.22') * GM / GMT)}

# ---------------------------------------------------------------- (3) lentille double : polynôme obtenu ici
z, zb, ze, zeb, m1, m2, z1, z2 = var('z zb ze zeb m1 m2 z1 z2')
# z̄ tiré de l'équation conjuguée (z₁, z₂ réels) : z̄ = ζ̄ + m₁/(z − z₁) + m₂/(z − z₂)
zb_de_z = zeb + m1 / (z - z1) + m2 / (z - z2)
eq = (z - m1 / (zb - z1) - m2 / (zb - z2) - ze).subs(zb=zb_de_z)
num = (eq.numerator()).expand()
def lentilles(q, s):
    q, s = R(q), R(s)
    return 1 / (1 + q), q / (1 + q), s * q / (1 + q), -s / (1 + q)
_COEFS = {}
def coefficients(q, s):
    """Coefficients du polynôme (fonctions rapides de ζ, ζ̄) pour une lentille (q, s) donnée."""
    if (q, s) not in _COEFS:
        a1, a2, p1, p2 = lentilles(q, s)
        e = num.subs(m1=a1, m2=a2, z1=p1, z2=p2)
        _COEFS[(q, s)] = [fast_callable(e.coefficient(z, k), vars=[ze, zeb], domain=CC100) for k in range(7)]
    return _COEFS[(q, s)]
def polynome(q, s, zeta):
    zeta = CC100(zeta)
    P = PolynomialRing(CC100, 'x')
    return P([f(zeta, zeta.conjugate()) for f in coefficients(q, s)])
def images(q, s, zeta):
    a1, a2, p1, p2 = lentilles(q, s)
    zeta = CC100(zeta)
    pol = polynome(q, s, zeta)
    res = []
    for r, _ in pol.roots():
        rb = r.conjugate()
        e = abs(zeta - (r - a1 / (rb - p1) - a2 / (rb - p2)))
        if e < 1e-12:
            der = a1 / (rb - p1) ** 2 + a2 / (rb - p2) ** 2
            res.append((r, 1 / abs(1 - abs(der) ** 2)))
    return pol.degree(), res
dbl = []
for q, s, zeta in ((1e-3, 1.2, CC100(0.3, 0.1)), (1e-3, 1.2, CC100(0.95, -0.05)), (7.6e-5, 1.61, CC100(-0.95, 0.02)),
                   (1e-2, 1.0, CC100(0.05, 0.02)), (1e-2, 0.7, CC100(-0.4, 0.3)), (1e-4, 2.0, CC100(1.4, -0.6))):
    d, ims = images(q, s, zeta)
    dbl.append({'q': q, 's': s, 'zeta': [float(zeta.real()), float(zeta.imag())], 'degre': int(d),
                'n_images': len(ims), 'a': float(sum(a for _, a in ims)),
                'images': sorted([[float(r.real()), float(r.imag())] for r, _ in ims])})
out['double'] = dbl
# q → 0 : Paczyński
d, ims = images(1e-12, 1.5, CC100(0.3, 0.1))
out['q_nul'] = {'a': float(sum(a for _, a in ims)), 'paczynski': float(A(abs(CC100(0.3, 0.1))))}

# ---------------------------------------------------------------- (4) courbes critiques (polynôme obtenu ici)
ph = var('ph')
crit = (m1 * (z - z2) ** 2 + m2 * (z - z1) ** 2 - exp(I * ph) * (z - z1) ** 2 * (z - z2) ** 2).expand()
N_PHI = 128
def critiques(q, s):
    a1, a2, p1, p2 = lentilles(q, s)
    P = PolynomialRing(CC100, 'x')
    zs, caus = [], []
    for k in range(N_PHI):
        phi = 2 * PI * (k + R('0.5')) / N_PHI
        e = crit.subs(m1=a1, m2=a2, z1=p1, z2=p2, ph=phi)
        pol = P([CC100(e.coefficient(z, j)) for j in range(5)])
        for r, _ in pol.roots():
            rb = r.conjugate()
            zs.append(r)
            caus.append(r - a1 / (rb - p1) - a2 / (rb - p2))
    return zs, caus
zs, caus = critiques(1e-3, 1.2)
a1, a2, p1, p2 = lentilles(1e-3, 1.2)
detmax = max(abs(1 - abs(a1 / (r.conjugate() - p1) ** 2 + a2 / (r.conjugate() - p2) ** 2) ** 2) for r in zs)
out['critiques'] = {'q': 1e-3, 's': 1.2, 'n': len(zs), 'det_max': float(detmax),
                    'caustique_xmax': float(max(c.real() for c in caus)), 'caustique_xmin': float(min(c.real() for c in caus)),
                    'caustique_ymax': float(max(c.imag() for c in caus)),
                    'premiers': sorted([[float(r.real()), float(r.imag())] for r in zs[:4]])}

# ---------------------------------------------------------------- (5) source finie
# (a) contours des images de 2 000 points du bord (racines du polynôme formel, en CDF), chaque racine reliée à la plus
#     proche de sa position prolongée, aire de Green signée (rapportée à l'aire du polygone du bord) + raccords sur les
#     courbes critiques, intervalles où une image naît ou meurt redécoupés 8 × 8 fois ; lentille seule : 40 points,
#     images exactes, comme Coupole ;
# (b) contrôle indépendant : moyenne de l'amplification ponctuelle sur une grille polaire fine (100 × 400 points).
import numpy as np
def coefs_cdf(q, s, zeta):
    return [complex(f(CC100(zeta), CC100(zeta).conjugate())) for f in coefficients(q, s)]
def racines_cdf(q, s, zeta):
    c = coefs_cdf(q, s, zeta)[::-1]          # du plus haut degré au plus bas
    while abs(c[0]) == 0:
        c = c[1:]
    return np.roots(c)
def lien(a, b):
    return 0.5 * (a.real * b.imag - a.imag * b.real)
def apparier(avant, apres):
    d = sorted((abs(avant[i] - apres[j]), i, j) for i in range(5) for j in range(5))
    out, ui, uj = [None] * 5, set(), set()
    for _, i, j in d:
        if i in ui or j in uj:
            continue
        out[i] = apres[j]; ui.add(i); uj.add(j)
    return out
def contour_double(q, s, zc, rho, nb=40, nsous=8, prof=2):
    a1, a2, p1, p2 = [float(x) for x in lentilles(q, s)]
    def etat(w, z):
        zb = z.conjugate()
        der = abs(a1 / (zb - p1) ** 2 + a2 / (zb - p2) ** 2)
        reel = abs(w - (z - a1 / (zb - p1) - a2 / (zb - p2))) < 1e-6 * (1 + der)
        return reel, (1 if der < 1 else -1)
    def suivre(ws, z0=None, z1=None):
        Z = [list(z0) if z0 is not None else list(racines_cdf(q, s, ws[0]))]
        for k in range(1, len(ws)):
            neuves = list(z1) if (k == len(ws) - 1 and z1 is not None) else list(racines_cdf(q, s, ws[k]))
            prevu = Z[k - 1] if k == 1 else [2 * Z[k - 1][t] - Z[k - 2][t] for t in range(5)]
            Z.append(apparier(prevu, neuves))
        return Z
    def local(zk, zk1, rk, rk1, sk, sk1):
        tot = sum(sk[t] * lien(zk[t], zk1[t]) for t in range(5) if rk[t] and rk1[t])
        fins = [t for t in range(5) if rk[t] and not rk1[t]]
        debs = [t for t in range(5) if rk1[t] and not rk[t]]
        for pts, z, sg, nais in ((fins, zk, sk, False), (debs, zk1, sk1, True)):
            paires = sorted((abs(z[a] - z[b]), a, b) for i, a in enumerate(pts) for b in pts[i + 1:] if sg[a] != sg[b])
            pris = set()
            for _, a, b in paires:
                if a in pris or b in pris:
                    continue
                pris.update((a, b))
                pos, neg = (a, b) if sg[a] > 0 else (b, a)
                tot += lien(z[neg], z[pos]) if nais else lien(z[pos], z[neg])
            pts[:] = [t for t in pts if t not in pris]
        paires = sorted((abs(zk[a] - zk1[b]), a, b) for a in fins for b in debs)
        pa, pb = set(), set()
        for _, a, b in paires:
            if a in pa or b in pb:
                continue
            pa.add(a); pb.add(b)
            tot += sk[a] * lien(zk[a], zk1[b])
        return tot
    def contrib(ws, Z, p):
        E = [[etat(ws[k], Z[k][t]) for t in range(5)] for k in range(len(ws))]
        tot = 0.0
        for k in range(len(ws) - 1):
            rk, rk1 = [e[0] for e in E[k]], [e[0] for e in E[k + 1]]
            sk, sk1 = [e[1] for e in E[k]], [e[1] for e in E[k + 1]]
            if rk != rk1 and p > 0:
                sous = [ws[k] + (ws[k + 1] - ws[k]) * j / nsous for j in range(nsous + 1)]
                tot += contrib(sous, suivre(sous, Z[k], Z[k + 1]), p - 1)
            else:
                tot += local(Z[k], Z[k + 1], rk, rk1, sk, sk1)
        return tot
    zc = complex(zc)
    bord = [zc + rho * np.exp(2j * np.pi * k / nb) for k in range(nb + 1)]
    return contrib(bord, suivre(bord), prof) / (0.5 * nb * rho ** 2 * np.sin(2 * np.pi / nb))
def contour_seul(zc, rho, nb=40):
    zc = complex(zc)
    aire = 0.0
    pts = []
    for k in range(nb + 1):
        w = zc + rho * np.exp(2j * np.pi * k / nb)
        u = max(abs(w), 1e-12); r = np.sqrt(u * u + 4)
        pts.append((w / u * (u + r) / 2, w / u * (u - r) / 2))
    for k in range(nb):
        aire += lien(pts[k][0], pts[k + 1][0]) - lien(pts[k][1], pts[k + 1][1])
    return aire / (0.5 * nb * rho ** 2 * np.sin(2 * np.pi / nb))
def a_point_cdf(q, s, zeta):
    a1, a2, p1, p2 = [float(x) for x in lentilles(q, s)]
    tot = 0.0
    for z in racines_cdf(q, s, zeta):
        zb = z.conjugate()
        der = abs(a1 / (zb - p1) ** 2 + a2 / (zb - p2) ** 2)
        if abs(zeta - (z - a1 / (zb - p1) - a2 / (zb - p2))) < 1e-6 * (1 + der):
            tot += 1 / abs(1 - der ** 2)
    return tot
def grille_fine(q, s, zc, rho, na=100, nb=400):
    tot = 0.0
    for k in range(na):
        r = rho * np.sqrt((k + 0.5) / na)
        for j in range(nb):
            w = complex(zc) + r * np.exp(2j * np.pi * (j + 0.5 * (k % 2)) / nb)
            tot += float(A(abs(w))) if q is None else a_point_cdf(q, s, w)
    return tot / (na * nb)
# lentille seule : intégrale de Sage (A ne dépend que de |ζ|) en coordonnées polaires
def seul_integrale(u, rho):
    f = lambda r: float(r) * numerical_integral(lambda ph: float(A(sqrt(u ** 2 + r ** 2 + 2 * u * r * cos(ph)))),
                                                0, float(pi), eps_rel=1e-10, max_points=200)[0]
    return 2 * numerical_integral(f, 0, float(rho), eps_rel=1e-9, max_points=200)[0] / (float(pi) * float(rho) ** 2)
fin = []
for zc, rho in ((0.01, 0.02), (0.03, 0.02), (0.05, 0.02), (0.0, 0.05)):
    fin.append({'q': None, 's': 0, 'zeta': [float(zc), 0.0], 'rho': float(rho), 'a_contour': float(contour_seul(zc, rho)),
                'a_integrale': float(seul_integrale(zc, rho)), 'a_point': float(A(max(zc, 1e-12)))})
# lentille double : contours de 2 000 points (sans les règles de redécoupage de Coupole, qui n'est donc pas refaite
# ici à l'identique) contrôlés par la grille fine ; cas difficiles : source sur la grande caustique centrale près d'une
# pointe (q = 0,01, s = 1), petite caustique de planète entière dans la source
for q, s, zc, rho in ((7.6e-5, 1.61, complex(-0.95, -0.02), 0.02557), (1e-3, 1.2, complex(0.37, 0.0), 0.01),
                      (1e-2, 1.0, complex(0.0, 0.02), 0.03), (1e-2, 1.0, complex(-0.05, 0.0), 0.05),
                      (1.345e-4, 1.284, complex(-0.51567, 0.00201), 0.013483)):
    a2000 = contour_double(q, s, zc, rho, 2000)
    ag = grille_fine(q, s, zc, rho)
    fin.append({'q': float(q), 's': float(s), 'zeta': [zc.real, zc.imag], 'rho': float(rho),
                'a_contour_2000': float(a2000), 'a_grille_fine': float(ag), 'ecart_grille': float(a2000 / ag - 1)})
out['source_finie'] = fin

# ---------------------------------------------------------------- (6) OGLE-2005-BLG-390
U0, TE, Q, S = 0.359, 11.03, 7.6e-5, 1.610
ALPHA, RHO = float(R('2.756') * 180 / PI), 0.282 / 11.03
_, caus = critiques(Q, S)
caus = [complex(c) for c in caus]
def traj(tau):
    a = ALPHA * np.pi / 180
    return complex(tau * np.cos(a) - U0 * np.sin(a), tau * np.sin(a) + U0 * np.cos(a))
def a_ogle(tau, nb=40):
    zeta = traj(tau)
    if min(abs(zeta - c) for c in caus) < 3 * RHO + 0.005:
        return contour_double(Q, S, zeta, RHO, nb), True
    return a_point_cdf(Q, S, zeta), False
cour = []
for t in (-1.0, 0.0, 0.5, 0.88, 0.9, 0.915, 0.93, 0.94, 0.95, 1.2):
    a, f = a_ogle(t, 2000)
    cour.append({'tau': t, 'a': float(a), 'fini': bool(f), 'seul': float(A(abs(traj(t))))})
out['ogle_courbe'] = cour
ecarts = []
for k in range(41):
    t = 0.86 + 0.0025 * k
    a, _ = a_ogle(t, 400)
    ecarts.append((a / float(A(abs(traj(t)))) - 1, t))
emax = max(ecarts, key=lambda x: abs(x[0]))
out['ogle_ecart_max'] = {'ecart': float(emax[0]), 'tau': float(emax[1]), 'jours_apres_t0': float(emax[1] * TE)}

with open(SORTIE, 'w') as f:
    json.dump(out, f, indent=1, default=lambda x: int(x) if x in ZZ else float(x))
print(json.dumps({k: out[k] for k in ('cours', 'ogle', 'q_nul', 'ogle_ecart_max')}, indent=1, default=float))
print('source finie', json.dumps(fin, indent=0, default=float))
print('ogle', [(c['tau'], round(c['a'], 5), c['fini']) for c in cour])
print('critiques det max', out['critiques']['det_max'])
print('écrit', SORTIE)

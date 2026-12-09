# Vérification SageMath de l'animation « Foyers et trains de miroirs » (code propre à Coupole).  Recalcule ici, sans le
# code de Coupole, à partir des seules valeurs publiées par l'ESO :
#  (1) la chaîne paraxiale d'un télescope du VLT (VLT Report 58, Merkle, Delabre et Enard 1989, tableaux 1, 2, 14) en
#      rationnels exacts : focales Nasmyth et Cassegrain (M2 avancé de 28,2 mm), position des foyers, de M3, rapports
#      f/D, échelles (comparées à VLT-SPE-ESO-10000-2723, 2005, tableaux 2 et 3) ;
#  (2) le train coudé (VLT Report 61, Avila et al. 1990, tableau 4) : distances entre miroirs recalculées à partir des
#      coordonnées publiées, grandissement 399/120, échelle ;
#  (3) les transmissions Rⁿ (1, 2, 3 et 8 réflexions), la cohérence de R = 0,85 avec les 72 % et 61 % du Report 58, la
#      réflectivité de l'argent protégé qu'on en déduit (75 % au Nasmyth) et l'obstruction de M2 ;
#  (4) le tracé EXACT de rayons méridiens (intersections avec les coniques par les racines d'un polynôme, en 100 bits)
#      pour le Newton, le Cassegrain classique et le Ritchey-Chrétien du VLT : aberration transverse au plan focal
#      paraxial, étalement, coma d'un paraboloïde 3θ/(16 N²), coniques du RC (formules du 3ᵉ ordre de Schroeder,
#      résolution exacte « ni sphérique ni coma » et valeurs publiées) ;
#  (5) la rotation de champ d'une monture alt-azimutale (VLT Report 63, Avila et Wirenstrand 1991) : dérivées de la
#      hauteur, de l'azimut et de l'angle parallactique (dérivation symbolique), taux aux foyers Cassegrain, Nasmyth et
#      coudé, tableau 1 du Report 63 refait, rotations pendant une pose (intégrale numérique).
# Usage : sage outils/verif_anim/foyers_verif.sage   (écrit tests/foyers_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'foyers_sage.json'))
R = RealField(100)
PI = R(pi)
SEC = R(648000) / PI                         # secondes d'arc par radian
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) chaîne paraxiale, en rationnels exacts
R1, R2 = QQ(288) / 10, QQ(455357) / 100000          # m (Report 58, tableau 2)
D12 = QQ(123964) / 10000                            # m
DEP_CASS = QQ(282) / 10000                          # m (tableau 14)
M3_NASMYTH, M3_CASS = QQ(68) / 10, QQ(5)            # m
D_EFF, PUP_CASS = QQ(8), QQ(8115) / 1000            # m
f1, f2 = R1 / 2, R2 / 2
def chaine(d):
    a2 = f1 - d
    b2 = 1 / (1 / a2 - 1 / f2)
    m = b2 / a2
    return {'a2': a2, 'b2': b2, 'm': m, 'efl': f1 * m, 'z_foyer': d - b2}
n_, c_ = chaine(D12), chaine(D12 + DEP_CASS)
z_m3 = n_['z_foyer'] + M3_NASMYTH
out['chaine'] = {
    'f1': float(f1), 'f2': float(f2),
    'nasmyth': {k: float(v) for k, v in n_.items()}, 'cassegrain': {k: float(v) for k, v in c_.items()},
    'z_m3': float(z_m3), 'z_cass_attendu': float(z_m3 - M3_CASS),
    'ecart_cass_mm': float(1000 * (c_['z_foyer'] - (z_m3 - M3_CASS))),
    'f_nasmyth': float(n_['efl'] / D_EFF), 'f_cass_8115': float(c_['efl'] / PUP_CASS), 'f_cass_8000': float(c_['efl'] / D_EFF),
    'f_primaire': float(f1 / D_EFF),
    'echelle_nasmyth_um': float(R(n_['efl']) * 10 ** 6 / SEC), 'echelle_cass_um': float(R(c_['efl']) * 10 ** 6 / SEC),
    'ecart_nasmyth_publie': float(n_['efl'] / 120 - 1), 'ecart_cass_publie': float(c_['efl'] / QQ(108827) * 1000 - 1),
}

# ---------------------------------------------------------------- (2) train coudé (Report 61, tableau 4, en mm)
COUDE = [('M3', 0, 2500), ('M4', 6100, 2500), ('M5', 6100, -6097), ('M6', 5654, -2928), ('M7', -1446, -10815),
         ('M8', 0, -7503), ('foyer', 0, -13060)]
PUBLIEES = [6100, 8597, 3200, 10612, 3614, 5556]
dist = [float(sqrt(R((COUDE[i + 1][1] - COUDE[i][1]) ** 2 + (COUDE[i + 1][2] - COUDE[i][2]) ** 2)))
        for i in range(len(COUDE) - 1)]
out['coude'] = {'distances_mm': dist, 'publiees_mm': PUBLIEES,
                'ecart_max_mm': max(abs(a - b) for a, b in zip(dist, PUBLIEES)),
                'grandissement': float(QQ(399) / 120), 'echelle_um': float(R(399) * 10 ** 6 / SEC),
                'f_fois_d': float(QQ(499) / 10 * 8),
                'm3_y_calcule_mm': float(1000 * z_m3)}

# ---------------------------------------------------------------- (3) transmissions
R_AL = QQ(85) / 100
R_AG = sqrt(R(75) / 85)                               # déduite : 0,85 × R_Ag² = 0,75 (Report 58, § 13)
REV = {'al_visible': R(R_AL), 'al_neuf': R('0.90'), 'ag_visible': R_AG, 'al_10um': R('0.987'), 'ag_10um': R('0.991')}
out['transmission'] = {k: {str(n): float(r ** n) for n in (1, 2, 3, 8)} for k, r in REV.items()}
out['transmission']['r_ag_deduit'] = float(R_AG)
out['transmission']['racines_report58'] = {'cass_72': float(R('0.72') ** (1 / R(2))), 'nasmyth_61': float(R('0.61') ** (1 / R(3)))}
out['obstruction'] = float((R('1.116') / 8) ** 2)

# ---------------------------------------------------------------- (4) tracé exact de rayons méridiens
# surface : x² − 2 R w + (1 + K) w² = 0, w = y − sommet ; rayon x = px + t ux, y = py + t uy.
def intersecte(px, py, ux, uy, sommet, Rc, K, decal=0):
    """Axe de la conique à l'abscisse `decal` (M2 décentré)."""
    if decal:
        x, y, vx, vy = intersecte(px - decal, py, ux, uy, sommet, Rc, K)
        return x + decal, y, vx, vy
    t = polygen(R, 't')
    w = (py - sommet) + t * uy
    pol = (px + t * ux) ** 2 - 2 * Rc * w + (1 + K) * w ** 2
    racines = [r for r in pol.roots(multiplicities=False) if r > 0] if pol.degree() > 1 else \
              [-pol[0] / pol[1]]
    # la nappe du sommet : le point le plus proche du sommet
    meilleur = min(racines, key=lambda r: abs((py - sommet) + r * uy))
    x, wv = px + meilleur * ux, (py - sommet) + meilleur * uy
    nx, ny = 2 * x, -2 * Rc + 2 * (1 + K) * wv
    nn = sqrt(nx ** 2 + ny ** 2)
    nx, ny = nx / nn, ny / nn
    s = ux * nx + uy * ny
    return x, sommet + wv, ux - 2 * s * nx, uy - 2 * s * ny

K1_PUB, K2_PUB = R('-1.00469'), R('-1.66926')
m_ = R(n_['m'])
b_ = -R(n_['z_foyer'])
beta = b_ / R(f1)
K1_3, K2_3 = (-1 - 2 * (1 + beta) / (m_ ** 2 * (m_ - beta)),
              -((m_ + 1) / (m_ - 1)) ** 2 - 2 * m_ * (m_ + 1) / ((m_ - beta) * (m_ - 1) ** 3))
K2_CLASS = -((m_ + 1) / (m_ - 1)) ** 2
Y0 = R(D12) + 1
def image_x(comb, p, theta, k1=None, k2=None, ec=0, de=0):
    """Abscisse au plan focal paraxial (nominal) du rayon de hauteur p sur la pupille (angle de champ θ en radians) ;
    M2 écarté de ec et décentré de de (m)."""
    ux, uy = sin(theta), -cos(theta)
    px = p - Y0 * tan(theta)
    if comb == 'newton':
        x, y, vx, vy = intersecte(px, Y0, ux, uy, 0, R(R1), -1)
        plan = R(f1)
    else:
        a1, a2 = {'cassegrain': (-1, K2_CLASS), 'rc': (K1_PUB, K2_PUB)}.get(comb, (k1, k2))
        x, y, vx, vy = intersecte(px, Y0, ux, uy, 0, R(R1), a1)
        x, y, vx, vy = intersecte(x, y, vx, vy, R(D12) + R(ec), R(R2), a2, R(de))
        plan = R(n_['z_foyer'])
    return x + (plan - y) * vx / vy
def eps(comb, p, theta, **k):
    d = R('0.001')
    ref = (image_x(comb, d, theta, **k) + image_x(comb, -d, theta, **k)) / 2
    return image_x(comb, p, theta, **k) - ref
ARCMIN = PI / (180 * 60)
PS = [R(-4), R('-2.5'), R('-0.6'), R('0.6'), R('2.5'), R(4)]
EFL = {'newton': R(f1), 'cassegrain': R(n_['efl']), 'rc': R(n_['efl'])}
NPT = 21
GRILLE = [s * (R('0.6') + (4 - R('0.6')) * k / (NPT - 1)) for s in (-1, 1) for k in range(NPT)]
ev = {}
for comb in ('newton', 'cassegrain', 'rc'):
    ev[comb] = {}
    for th in (0, 5, 10, 15):
        e = [eps(comb, p, th * ARCMIN) for p in PS]
        g = [eps(comb, p, th * ARCMIN) for p in GRILLE]
        # meilleur plan pour ce champ : droite des moindres carrés ôtée (matrices de Sage)
        M = matrix(R, [[1, p] for p in GRILLE])
        c0, c1 = (M.transpose() * M).solve_right(M.transpose() * vector(R, g))
        res = [v - c0 - c1 * p for p, v in zip(GRILLE, g)]
        ev[comb][str(th)] = {'eps_um': [float(1e6 * v) for v in e],
                             'etalement_um': float(1e6 * (max(g) - min(g))),
                             'etalement_sec': float((max(g) - min(g)) / EFL[comb] * SEC),
                             'etalement_net_um': float(1e6 * (max(res) - min(res))),
                             'etalement_net_sec': float((max(res) - min(res)) / EFL[comb] * SEC),
                             'mise_au_point_mm': float(-1000 * c1 * EFL[comb])}
out['eventails'] = {'p': [float(p) for p in PS], 'grille_n': NPT, 'cas': ev}
# coma d'un paraboloïde : longueur tangentielle 3θ/(16 N²) (Schroeder, Astronomical Optics, chap. 5-6) ; avec la pupille
# de 0,6 à 4 m, la partie paire de l'éventail va de (0,6/4)² à 1 fois cette longueur.
def coma_par(th_arcmin, N):
    return 3 * th_arcmin * 60 / (16 * N ** 2)
out['coma'] = {'newton_10': float(coma_par(10, R(f1) / 8)), 'cassegrain_10': float(coma_par(10, R(n_['efl']) / 8)),
               'facteur_pupille': float(1 - (R('0.6') / 4) ** 2)}
for comb, N in (('newton', R(f1) / 8), ('cassegrain', R(n_['efl']) / 8)):
    th = 2 * ARCMIN                                   # petit champ : le 3ᵉ ordre domine
    pair = (eps(comb, R(4), th) + eps(comb, R(-4), th)) / 2 - (eps(comb, R('0.6'), th) + eps(comb, R('-0.6'), th)) / 2
    out['coma'][comb + '_2_mesure_sec'] = float(pair / EFL[comb] * SEC)
    out['coma'][comb + '_2_theorie_sec'] = float(coma_par(2, N) * (1 - (R('0.6') / 4) ** 2))
# RC exact : K1, K2 tels que le rayon du bord (4 m) n'ait ni aberration sphérique ni coma (θ = 1′), par Newton 2D
def residus(k1, k2):
    return (eps('x', R(4), R(0), k1=k1, k2=k2),
            eps('x', R(4), ARCMIN, k1=k1, k2=k2) + eps('x', R(-4), ARCMIN, k1=k1, k2=k2))
k = vector(R, [K1_3, K2_3])
for it in range(12):
    f0 = vector(R, residus(*k))
    h = R('1e-12')
    J = matrix(R, 2, 2, [((vector(R, residus(k[0] + h, k[1])) - f0) / h)[i] if j == 0 else
                         ((vector(R, residus(k[0], k[1] + h)) - f0) / h)[i] for i in range(2) for j in range(2)])
    k = k - J.solve_right(f0)
out['rc'] = {'K1_3e_ordre': float(K1_3), 'K2_3e_ordre': float(K2_3), 'K1_exact': float(k[0]), 'K2_exact': float(k[1]),
             'K1_publie': float(K1_PUB), 'K2_publie': float(K2_PUB), 'K2_cassegrain_classique': float(K2_CLASS),
             'm': float(m_), 'beta': float(beta)}

# ---------------------------------------------------------------- (5) rotation de champ (monture alt-azimutale)
var('ph de H')
sin_a = sin(de) * sin(ph) + cos(de) * cos(H) * cos(ph)
a_ = arcsin(sin_a)
A_ = arctan2(cos(de) * sin(H), cos(de) * cos(H) * sin(ph) - sin(de) * cos(ph))      # depuis le sud, vers l'ouest
q_ = arctan2(cos(ph) * sin(H), sin(ph) * cos(de) - cos(ph) * sin(de) * cos(H))
da, dA, dq = diff(a_, H), diff(A_, H), diff(q_, H)
def vals(phi, dec, h):
    s = {ph: R(phi) * PI / 180, de: R(dec) * PI / 180, H: R(h) * PI / 12}
    a, A, q = R(a_.subs(s)), R(A_.subs(s)), R(q_.subs(s))
    return a, A, q, R(da.subs(s)), R(dA.subs(s)), R(dq.subs(s)), s
ecarts = []
for (phi, dec, h) in [(-24.6, -40, 1.0), (45, 20, -2.5), (-60, -10, 4.0), (10, 30, 0.3), (49.3, 60, -5.0)]:
    a, A, q, Da, DA, Dq, s = vals(phi, dec, h)
    php = R(phi) * PI / 180
    ecarts += [Da - (-sin(A) * cos(php)), Dq - cos(php) * cos(A) / cos(a), DA - (sin(php) + tan(a) * cos(A) * cos(php))]
out['rotation'] = {'formules_ecart_max': float(max(abs(e) for e in ecarts))}
OMEGA = R('7.292115e-5') * SEC                       # ″/s (IERS Conventions 2010, tableau 1.1)
out['rotation']['omega_sec'] = float(OMEGA)
def taux(foyer, phi, dec, h, w=OMEGA):
    a, A, q, Da, DA, Dq, s = vals(phi, dec, h)
    if foyer in ('primaire', 'cassegrain'):
        return -Dq * w
    if foyer == 'nasmyth':
        return (Dq + Da) * w
    return (-Dq - Da + DA) * w
# tableau 1 du Report 63 (ω₀ = 15″/s, Paranal −24°37′) : Cassegrain et Nasmyth à δ = −24°7′ et −25°7′, H = 0 ;
# coudé à H = −6 h
PAR = -(24 + R(37) / 60)
out['report63'] = {
    'cass_ON_min_par_s': float(taux('cassegrain', PAR, -(24 + R(7) / 60), 0, 15) / 60),
    'cass_OS_min_par_s': float(taux('cassegrain', PAR, -(25 + R(7) / 60), 0, 15) / 60),
    'nasmyth_ON_min_par_s': float(taux('nasmyth', PAR, -(24 + R(7) / 60), 0, 15) / 60),
    'coude_ON_sec_par_s': float(taux('coude', PAR, -(24 + R(7) / 60), -6, 15)),
    'coude_OS_sec_par_s': float(taux('coude', PAR, -(25 + R(7) / 60), -6, 15)),
    'publie': {'cass_ON': 26.03, 'cass_OS': -26.08, 'nasmyth_ON': -26.03, 'coude_ON': -23.21, 'coude_OS': -23.27}}
CAS = [('nasmyth', -24.62, -40.0, 1.0, 60.0), ('cassegrain', -24.62, -40.0, 1.0, 60.0), ('coude', -24.62, -40.0, 1.0, 60.0),
       ('nasmyth', 49.3, 20.0, -3.0, 120.0), ('coude', 49.3, 70.0, 2.5, 30.0), ('cassegrain', -24.62, -24.0, 0.05, 10.0),
       ('primaire', 30.0, 10.0, -1.5, 45.0)]
cas = []
for foyer, phi, dec, h, pose in CAS:
    a, A, q, Da, DA, Dq, s = vals(phi, dec, h)
    v = taux(foyer, phi, dec, h)
    # rotation pendant la pose : ∫ taux dt de H − T/2 à H + T/2 (dt = dH / ω, H en radians)
    g = lambda x: float(taux(foyer, phi, dec, x * 12 / pi.n()) / OMEGA)
    demi = R('7.292115e-5') * R(pose) * 30                 # rad d'angle horaire (temps de l'horloge)
    h0, h1 = R(h) * PI / 12 - demi, R(h) * PI / 12 + demi
    rot = numerical_integral(lambda x: g(x), float(h0), float(h1), eps_abs=1e-13, eps_rel=1e-12)[0] * 180 / pi.n()
    cas.append({'foyer': foyer, 'phi': phi, 'dec': dec, 'h': h, 'pose': pose, 'hauteur': float(a * 180 / PI),
                'azimut_sud': float(A * 180 / PI), 'parallactique': float(q * 180 / PI), 'taux_sec': float(v),
                'rotation_deg': float(rot)})
out['rotation']['cas'] = cas

# ---------------------------------------------------------------- (6) M2 déplacé (écartement, décentrement)
# foyer paraxial sur l'axe en rationnels exacts ; éventail au plan nominal (le détecteur ne bouge pas) en 100 bits
m2 = {'foyer_deplace_mm': {}, 'un_plus_m2': float(1 + n_['m'] ** 2), 'cas': []}
for ec in (QQ(1) / 1000, -QQ(1) / 1000, DEP_CASS, -QQ(3) / 100):
    m2['foyer_deplace_mm'][str(float(ec))] = float(1000 * (chaine(D12 + ec)['z_foyer'] - n_['z_foyer']))
m2['cass_par_m2_mm'] = float(1000 * (chaine(D12 + DEP_CASS)['z_foyer'] - (z_m3 - M3_CASS)))
for comb, th, ec, de in (('rc', 10, QQ(1) / 1000, 0), ('rc', 0, 0, QQ(1) / 1000), ('rc', 10, 0, -QQ(1) / 100),
                         ('cassegrain', 0, DEP_CASS, 0), ('rc', 7.5, QQ(1) / 100, QQ(3) / 1000)):
    k = {'ec': ec, 'de': de}
    d = R('0.001')
    th_r = R(th) * ARCMIN
    ref = (image_x(comb, d, th_r, **k) + image_x(comb, -d, th_r, **k)) / 2
    ref0 = (image_x(comb, d, th_r) + image_x(comb, -d, th_r)) / 2
    g = [image_x(comb, p, th_r, **k) - ref for p in GRILLE]
    M = matrix(R, [[1, p] for p in GRILLE])
    c0, c1 = (M.transpose() * M).solve_right(M.transpose() * vector(R, g))
    res = [v - c0 - c1 * p for p, v in zip(GRILLE, g)]
    efl = R(chaine(D12 + ec)['efl'])
    m2['cas'].append({'comb': comb, 'champ': float(th), 'ecart': float(ec), 'decentre': float(de),
                      'image_mm': float(1000 * ref), 'deplacement_image_mm': float(1000 * (ref - ref0)),
                      'etalement_um': float(1e6 * (max(g) - min(g))),
                      'etalement_net_um': float(1e6 * (max(res) - min(res))),
                      'etalement_net_sec': float((max(res) - min(res)) / efl * SEC),
                      'mise_au_point_mm': float(-1000 * c1 * efl)})
out['m2'] = m2
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('chaine', 'coude', 'rc', 'coma', 'report63', 'obstruction')}, indent=1, default=float))
print(json.dumps(out['eventails']['cas']['rc'], indent=0)[:1500])
print(out['rotation']['formules_ecart_max'], out['rotation']['omega_sec'])
print(json.dumps(out['m2'], indent=0))

# Vérification SageMath de l'animation « Télescopes X : l'incidence rasante » (code propre à Coupole).  Recalcule ici,
# sans le code de Coupole, à partir des seules données publiées :
#  (1) l'indice n = 1 − δ − iβ de l'or et de l'iridium : δ = rₑ λ² nₐ f₁/(2π), β = rₑ λ² nₐ f₂/(2π), facteurs f₁, f₂
#      de Henke (CXRO, fichiers au.nff et ir.nff, recopiés dans coupole/modules/anim/donnees/henke_au_ir.json),
#      interpolés linéairement en ln E ; rₑ (CODATA 2018), N_A, h, c, e exacts, masses atomiques CIAAW, masses
#      volumiques du CXRO.  Comparés aux sorties du calculateur en ligne du CXRO (« Index of refraction » et « Mirror
#      reflectivity », polarisation s, rugosité nulle), relevées le 9/12/2026 ;
#  (2) la réflectivité de Fresnel, en symbolique : sans absorption, R = 1 exactement sous l'angle critique cos θc = 1 − δ,
#      soit θc = √(2δ) (1 + O(δ)) ; en 100 bits avec absorption, comparée au CXRO ;
#  (3) l'optique de Wolter I : propriété focale du couple paraboloïde-hyperboloïde vérifiée symboliquement (loi de la
#      réflexion en un point quelconque), empilement des 58 coquilles de XMM-Newton (jeu constant par bissection),
#      angles rasants, surface géométrique et surface efficace (100 bits) comparées aux valeurs publiées par l'ESA ;
#      Chandra : coquilles des diamètres publiés, cônes de sortie comparés au tableau 4.1 du guide du CXC, surface
#      libre (1 145 cm²) et surface efficace (800, 400, 100 cm²) ;
#  (4) le masque codé : motif MURA d'ordre 53 à une dimension, corrélation M ⋆ G exactement 26 δ (entiers), ombre et
#      reconstruction d'une scène, résolution arctan(11,2 mm / 3 200 mm) d'IBIS (publiée : 12′).
# Usage : sage outils/verif_anim/rayons_x_verif.sage   (écrit tests/rayons_x_sage.json ; DONNEES = chemin du JSON de
# Henke si le script n'est pas lancé depuis le dépôt)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'rayons_x_sage.json'))
DONNEES = os.environ.get('DONNEES', os.path.join(ICI, '..', '..', 'coupole', 'modules', 'anim', 'donnees',
                                                  'henke_au_ir.json'))
R = RealField(100)
CC = ComplexField(100)
PI = R(pi)
ARCMIN = PI / 10800
out = {'sage': VERSION_SAGE}

RE = R('2.8179403262e-15')
NA = R('6.02214076e23')
HC = R('6.62607015e-34') * 299792458 / R('1.602176634e-19')
MAT = {'au': (R('19.32'), R('196.966570')), 'ir': (R('22.42'), R('192.217'))}
TAB = json.load(open(DONNEES))
out['hc_ev_nm'] = float(HC * 10 ** 9)

# ---------------------------------------------------------------- (1) indices
def facteurs(rev, e):
    t = TAB[rev]
    E = t['E']
    e = R(e)
    ks = [k for k in range(len(E)) if R(E[k]) <= e]
    i = min(max(ks) if ks else 0, len(E) - 2)
    u = (log(e) - log(R(E[i]))) / (log(R(E[i + 1])) - log(R(E[i])))
    return (R(t['f1'][i]) + u * (R(t['f1'][i + 1]) - R(t['f1'][i])),
            R(t['f2'][i]) + u * (R(t['f2'][i + 1]) - R(t['f2'][i])))
def indice(rev, e):
    rho, A = MAT[rev]
    na = rho * 1000 / (A / 1000) * NA
    lam = HC / R(e)
    f1, f2 = facteurs(rev, e)
    k = RE * lam ** 2 * na / (2 * PI)
    return k * f1, k * f2
CXRO_INDICE = {   # E (eV), δ, β : calculateur « Index of refraction » du CXRO, masses volumiques tabulées
    'au': [(500, 0.00486253947, 0.00476295082), (910.282104, 0.00241263048, 0.00133762381),
           (1657.22717, 0.000810541562, 0.000196065535), (3017.08838, 0.000275494007, 0.000132368034),
           (5492.80371, 0.000101413149, 1.906127e-05), (10000.002, 2.99120802e-05, 2.2081822e-06)],
    'ir': [(500, 0.00608178228, 0.00553380419), (910.282104, 0.00279792002, 0.00131878396),
           (1657.22717, 0.00085305667, 0.000215812164), (3017.08838, 0.000343463413, 0.000150884036),
           (5492.80371, 0.000118036616, 1.98345242e-05), (10000.002, 3.41632622e-05, 2.33967262e-06)]}
ind = {}
for rev, pts in CXRO_INDICE.items():
    ind[rev] = []
    for e, d, b in pts:
        dd, bb = indice(rev, e)
        ind[rev].append({'E': e, 'delta': float(dd), 'beta': float(bb), 'cxro_delta': d, 'cxro_beta': b,
                         'ecart_delta': float(abs(dd / d - 1)), 'ecart_beta': float(abs(bb / b - 1))})
out['indices'] = ind

# ---------------------------------------------------------------- (2) Fresnel
th, de = var('th de', domain='positive')
nn = 1 - de
w2 = nn ** 2 - cos(th) ** 2                      # sans absorption : w² < 0 ⇔ réflexion totale
seuil = solve(nn == cos(th), th)
out['fresnel'] = {
    'reflexion_totale_si': 'cos(th) > 1 - de',
    'theta_c_serie': str(taylor(arccos(1 - de), de, 0, 2)),
    'theta_c_sur_racine_2delta': str(taylor(arccos(1 - de) / sqrt(2 * de), de, 0, 2)),
}
def refl(rev, e, theta):
    d, b = indice(rev, e)
    n = CC(1 - d, -b)
    s = sin(R(theta))
    w = sqrt(n * n - cos(R(theta)) ** 2)
    return abs((s - w) / (s + w)) ** 2
CXRO_REFL_E = {   # angle rasant 0,5°, réflectivité selon E (calculateur « Mirror reflectivity » du CXRO, s, σ = 0)
    'au': [(100, 0.984777), (1090, 0.894550), (2080, 0.885855), (3070, 0.718987), (4060, 0.745688), (5050, 0.754674),
           (6040, 0.750048), (7030, 0.731411), (8020, 0.671040), (9010, 0.402206), (10000, 0.133420)],
    'ir': [(100, 0.983159), (1090, 0.907907), (2080, 0.651987), (3070, 0.762246), (4060, 0.785885), (5050, 0.795995),
           (6040, 0.796398), (7030, 0.785997), (8020, 0.755695), (9010, 0.656439), (10000, 0.253304)]}
CXRO_REFL_A = {   # (E, [(angle en degrés, R)])
    'au': [(1000, [(0.1, 0.977273), (0.4, 0.911760), (0.7, 0.849324), (1.0, 0.788923), (1.3, 0.729626), (1.6, 0.670558),
                   (1.9, 0.610853)]),
           (6400, [(0.1, 0.958833), (0.4, 0.817435), (0.7, 0.364362), (1.0, 2.871039e-02), (1.3, 7.546876e-03),
                   (1.6, 2.914636e-03), (1.9, 1.375441e-03)])],
    'ir': [(1000, [(0.1, 0.980891), (0.4, 0.925428), (0.7, 0.872060), (1.0, 0.819976), (1.3, 0.768429), (1.6, 0.716681),
                   (1.9, 0.663966)]),
           (6400, [(0.1, 0.965513), (0.4, 0.849110), (0.7, 0.555025), (1.0, 4.366167e-02), (1.3, 1.068343e-02),
                   (1.6, 4.026579e-03), (1.9, 1.877978e-03)])]}
refls = []
for rev in ('au', 'ir'):
    for e, r in CXRO_REFL_E[rev]:
        refls.append({'rev': rev, 'E': e, 'deg': 0.5, 'R': float(refl(rev, e, R('0.5') * PI / 180)), 'cxro': r})
    for e, pts in CXRO_REFL_A[rev]:
        for a, r in pts:
            refls.append({'rev': rev, 'E': e, 'deg': a, 'R': float(refl(rev, e, R(a) * PI / 180)), 'cxro': r})
out['reflectivites'] = refls
out['ecart_max_cxro'] = max(abs(x['R'] - x['cxro']) for x in refls)
out['angles_critiques_arcmin'] = {rev: [[e, float(sqrt(2 * indice(rev, e)[0]) / ARCMIN)] for e in (250, 1000, 2000, 5000, 8000, 10000)]
                                  for rev in ('au', 'ir')}

# ---------------------------------------------------------------- (3) Wolter I
# propriété focale, symbolique : paraboloïde r² = 4q(z − zv), foyer zp = zv + q ; un rayon parallèle à l'axe qui le
# frappe en (z₁, r₁) repart vers (zp, 0) (loi de la réflexion : la normale est bissectrice)
q, r1 = var('q r1', domain='positive')
zv = var('zv')
z1 = zv + r1 ** 2 / (4 * q)
nz, nr = -4 * q, 2 * r1                        # gradient de r² − 4q(z − zv)
dz, dr = -1, 0                                 # direction incidente
dot = dz * nz + dr * nr
rz, rr = dz - 2 * dot * nz / (nz ** 2 + nr ** 2), dr - 2 * dot * nr / (nz ** 2 + nr ** 2)
vers_foyer = (zv + q - z1) * rr - (0 - r1) * rz    # colinéarité de la direction réfléchie et de (zp − z₁, −r₁)
out['parabole_focale'] = bool(vers_foyer.simplify_full() == 0)
# hyperboloïde ((z − zc)/a)² − (r/b)² = 1, foyers zc ± c : un rayon dirigé vers le foyer zc − c qui frappe la branche
# z > zc repart vers zc + c (vérifié en un point quelconque paramétré par u = ch t)
a_, b_, t_ = var('a_ b_ t_', domain='positive')
c_ = sqrt(a_ ** 2 + b_ ** 2)
zh, rh = a_ * cosh(t_), b_ * sinh(t_)          # centre en 0
gz, gr = 2 * zh / a_ ** 2, -2 * rh / b_ ** 2
iz, ir_ = (-c_ - zh), (0 - rh)                 # vers le foyer −c
dot = iz * gz + ir_ * gr
oz, orr = iz - 2 * dot * gz / (gz ** 2 + gr ** 2), ir_ - 2 * dot * gr / (gz ** 2 + gr ** 2)
colin = (oz * (0 - rh) - orr * (c_ - zh))
out['hyperbole_focale'] = bool(colin.simplify_full().simplify_trig().canonicalize_radical() == 0)

def coquille(r0, F, L):
    r0, F, L = R(r0), R(F), R(L)
    al = atan(r0 / F) / 4
    q = r0 * tan(al) / 2
    zv = F - r0 ** 2 / (4 * q)
    zp = zv + q
    c = -zp / 2
    zc = zp / 2
    a = (sqrt(r0 ** 2 + (F - zp) ** 2) - sqrt(r0 ** 2 + F ** 2)) / 2
    return {'r0': r0, 'F': F, 'L': L, 'al': al, 'q': q, 'zv': zv, 'zp': zp, 'zc': zc, 'a': a, 'b2': c ** 2 - a ** 2,
            're': sqrt(r0 ** 2 + 4 * q * L)}
def coquille_entree(re_, F, L):
    re_, F, L = R(re_), R(F), R(L)
    f = lambda r0: sqrt(r0 ** 2 + 2 * r0 * tan(atan(r0 / F) / 4) * L) - re_
    return coquille(find_root(f, re_ * R('0.9'), re_), F, L)
def tracer(c, r):
    r = R(r)
    z1 = c['zv'] + r ** 2 / (4 * c['q'])
    a1 = atan(2 * c['q'] / r)
    dz, dr = c['zp'] - z1, -r
    n = sqrt(dz ** 2 + dr ** 2)
    dz, dr = dz / n, dr / n
    A = dz ** 2 / c['a'] ** 2 - dr ** 2 / c['b2']
    B = 2 * (z1 - c['zc']) * dz / c['a'] ** 2 - 2 * r * dr / c['b2']
    C = (z1 - c['zc']) ** 2 / c['a'] ** 2 - r ** 2 / c['b2'] - 1
    s = min(x for x in ((-B + sqrt(B ** 2 - 4 * A * C)) / (2 * A), (-B - sqrt(B ** 2 - 4 * A * C)) / (2 * A)) if x > 0)
    z2, r2 = z1 + s * dz, r + s * dr
    gz, gr = 2 * (z2 - c['zc']) / c['a'] ** 2, -2 * r2 / c['b2']
    a2 = arcsin(abs(dz * gz + dr * gr) / sqrt(gz ** 2 + gr ** 2))
    return {'z2': z2, 'r2': r2, 'a1': a1, 'a2': a2, 'sortie': atan2(r2, z2)}
XMM = {'F': 7500, 'L': 300, 'n': 58, 'rmin': 153, 'rmax': 350, 'tmin': R('0.47'), 'tmax': R('1.07')}
def ep(r):
    return XMM['tmin'] + (XMM['tmax'] - XMM['tmin']) * (r - XMM['rmin']) / (XMM['rmax'] - XMM['rmin'])
def empile(g):
    cs = [coquille_entree(XMM['rmin'], XMM['F'], XMM['L'])]
    for _ in range(XMM['n'] - 1):
        cs.append(coquille(cs[-1]['re'] + ep(cs[-1]['re']) + g, XMM['F'], XMM['L']))
    return cs
g = find_root(lambda g: empile(g)[-1]['re'] - XMM['rmax'], R(-1), R(5))
xmm = empile(g)
def anneaux(cs, epais):
    out_, bord = [], R(0)
    for c in cs:
        ri, ro = max(c['r0'], bord), c['re']
        for k in range(4):
            ra, rb = ri + (ro - ri) * k / 4, ri + (ro - ri) * (k + 1) / 4
            t = tracer(c, (ra + rb) / 2)
            out_.append((PI * (rb ** 2 - ra ** 2), t['a1'], t['a2']))
        bord = ro + (ep(ro) if epais else 0)
    return out_
def surface(an, rev, e):
    d, b = indice(rev, e)
    n = CC(1 - d, -b)
    def rf(th):
        s = sin(th)
        w = sqrt(n * n - cos(th) ** 2)
        return abs((s - w) / (s + w)) ** 2
    return sum(a * rf(a1) * rf(a2) for a, a1, a2 in an) / 100
an_x = anneaux(xmm, True)
cha = [coquille_entree(R(d) / 2, 10070, 840) for d in sorted([1230, 990, 870, 650])]
an_c = anneaux(cha, False)
out['xmm'] = {'jeu_mm': float(g), 'alpha_arcmin': [float(xmm[0]['al'] / ARCMIN), float(xmm[-1]['al'] / ARCMIN)],
              'r0_extremes': [float(xmm[0]['r0']), float(xmm[-1]['r0'])],
              'surface_geometrique': float(sum(a for a, _, _ in an_x) / 100),
              'surfaces': [[e, float(surface(an_x, 'au', e)), p] for e, p in ((150, 1900), (2000, 1500), (7000, 900), (10000, 350))],
              'publie_angle_arcmin': 30}
cones = []
for c in reversed(cha):
    th_ = tracer(c, c['re'] * (1 - R('1e-20')))
    tb = tracer(c, c['r0'] * (1 + R('1e-20')))
    cones.append([float(th_['sortie'] * 180 / PI), float(tb['sortie'] * 180 / PI)])
out['chandra'] = {'surface_geometrique': float(sum(a for a, _, _ in an_c) / 100), 'publie_surface_libre': 1145,
                  'surfaces': [[e, float(surface(an_c, 'ir', e)), p] for e, p in ((250, 800), (5000, 400), (8000, 100))],
                  'cones': cones, 'publie_cones_c': [3.42, 2.75, 2.42, 1.80], 'publie_cones_d': [3.50, 2.82, 2.49, 1.90],
                  'alpha_arcmin': [float(c['al'] / ARCMIN) for c in cha]}
# points de contrôle du tracé (coquilles quelconques)
ctl = []
for r0, F, L in ((153, 7500, 300), (300, 7500, 300), (600, 10070, 840), (40, 2000, 150)):
    c = coquille(r0, F, L)
    for fr in (R('0.1'), R('0.5'), R('0.9')):
        r = c['r0'] + fr * (c['re'] - c['r0'])
        t = tracer(c, r)
        ctl.append({'cas': [r0, F, L, float(r)], 'z2': float(t['z2']), 'r2': float(t['r2']), 'a1': float(t['a1']),
                    'a2': float(t['a2']), 'sortie': float(t['sortie']), 're': float(c['re'])})
out['traces'] = ctl

# ---------------------------------------------------------------- (4) masque codé
p = 53
rq = set((i * i) % p for i in range(1, p))
M = [0] + [1 if i in rq else 0 for i in range(1, p)]
G = [1] + [2 * x - 1 for x in M[1:]]
corr = [sum(M[i] * G[(i + k) % p] for i in range(p)) for k in range(p)]
out['masque'] = {'p': p, 'ouverts': sum(M), 'correlation': sorted(set(corr)), 'pic': corr[0],
                 'resolution_arcmin': float(atan(R('11.2') / 3200) / ARCMIN), 'publie_resolution_arcmin': 12,
                 'somme_G': sum(G)}
# scène exacte : deux sources (k = 3, 200 coups ; k = 10, 100 coups), fond 50 par pixel
src = [(3, 200), (10, 100)]
D = [50 + sum(f * M[(j + k) % p] for k, f in src) for j in range(p)]
C = [sum(D[j] * G[(j + k) % p] for j in range(p)) for k in range(p)]
out['masque']['scene'] = {'sources': src, 'fond': 50, 'D': D, 'correlation': C}
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('fresnel', 'xmm', 'chandra', 'masque', 'ecart_max_cxro', 'parabole_focale',
                                      'hyperbole_focale')}, indent=1, default=float)[:4000])

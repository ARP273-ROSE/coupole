# Vérification SageMath de l'animation « Lentilles, chromatisme et rapport f/D » (code propre à Coupole).  Recalcule
# ici, sans le code de Coupole, à partir des seules valeurs publiées :
#  (1) les indices de N-BK7 et de F2 par la formule de Sellmeier, coefficients du catalogue SCHOTT pour Zemax du
#      20 janvier 2017 (schott_2017-01-20b.agf), en rationnels exacts puis en 100 bits, aux raies g, F, e, d, C des fiches
#      SCHOTT ; constringence ν_d et dispersion partielle P_g,F comparées au catalogue (n_d = 1,5168 et 1,62004 ;
#      ν_d = 64,17 et 36,37) ;
#  (2) les foyers d'une lentille mince simple (f_d = 1 000 mm) aux cinq raies, l'écart F–C (≈ f/ν_d) ;
#  (3) le doublet achromatique accolé N-BK7 + F2 : courbures exactes (système linéaire), foyers, spectre secondaire,
#      longueur d'onde de focale minimale (racine de la dérivée), comparés à la formule classique
#      Δf/f ≈ (P₂ − P₁)/(ν₁ − ν₂) ;
#  (4) les taches colorées dans le plan du foyer d et la tache d'Airy ; la largeur à mi-hauteur de la tache d'Airy
#      (racine de (2 J₁(x)/x)² = 1/2) ;
#  (5) rapport f/D : 206 265″ = 648 000/π, l'exemple du cours (250 mm à f/8, pixel de 3,76 µm : 103″/mm et 0,39″),
#      part du flux d'une étoile gaussienne dans le pixel central (intégrale double exacte), cas de contrôle.
# Usage : sage outils/verif_anim/lentilles_verif.sage   (écrit tests/lentilles_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'lentilles_sage.json'))
R = RealField(100)
PI = R(pi)
SEC = R(648000) / PI
out = {'sage': VERSION_SAGE, 'sec_par_rad': float(SEC)}
def QQ(t):
    """Décimal écrit → rationnel exact (« 1.0396 » → 10396/10000)."""
    t = str(t)
    if '.' not in t:
        return Rational(t)
    e, f = t.split('.')
    return Integer(int(e + f)) / 10 ** len(f)

# ---------------------------------------------------------------- (1) Sellmeier, rationnels exacts
COEF = {'nbk7': ['1.03961212', '0.00600069867', '0.231792344', '0.0200179144', '1.01046945', '103.560653'],
        'f2': ['1.34533359', '0.00997743871', '0.209073176', '0.0470450767', '0.937357162', '111.886764']}
COEF = {k: [QQ(c) for c in v] for k, v in COEF.items()}
CATALOGUE = {'nbk7': (R('1.5168'), R('64.17')), 'f2': (R('1.62004'), R('36.37'))}
RAIES = {'g': QQ('435.8343'), 'F': QQ('486.1327'), 'e': QQ('546.0740'), 'd': QQ('587.5618'), 'C': QQ('656.2725')}
def n2(v, lam):
    b1, c1, b2, c2, b3, c3 = COEF[v]
    l2 = (lam / 1000) ** 2
    return 1 + b1 * l2 / (l2 - c1) + b2 * l2 / (l2 - c2) + b3 * l2 / (l2 - c3)
def n(v, lam):
    return sqrt(R(n2(v, QQ(lam))))
verres = {}
for v in ('nbk7', 'f2'):
    ni = {k: n(v, l) for k, l in RAIES.items()}
    nu = (ni['d'] - 1) / (ni['F'] - ni['C'])
    P = (ni['g'] - ni['F']) / (ni['F'] - ni['C'])
    verres[v] = {'n': {k: float(x) for k, x in ni.items()}, 'nu_d': float(nu), 'P_gF': float(P),
                 'ecart_nd_catalogue': float(ni['d'] - CATALOGUE[v][0]), 'ecart_nu_catalogue': float(nu - CATALOGUE[v][1]),
                 'n_400_750': [float(n(v, l)) for l in (400, 500, 600, 700, 750)]}
out['verres'] = verres

# ---------------------------------------------------------------- (2) lentilles simples
F_D = R(1000)
simples = {}
for v in ('nbk7', 'f2'):
    nd = n(v, RAIES['d'])
    K = 1 / ((nd - 1) * F_D)
    f = {k: 1 / ((n(v, l) - 1) * K) for k, l in RAIES.items()}
    simples[v] = {'f': {k: float(x) for k, x in f.items()}, 'ecart_fc': float(f['C'] - f['F']),
                  'f_sur_nu': float(F_D / verres[v]['nu_d'])}
out['simples'] = simples

# ---------------------------------------------------------------- (3) doublet achromatique accolé
k1, k2 = var('k1 k2')
nF1, nC1, nd1 = [n('nbk7', RAIES[x]) for x in 'FCd']
nF2, nC2, nd2 = [n('f2', RAIES[x]) for x in 'FCd']
M = matrix(R, [[nF1 - nC1, nF2 - nC2], [nd1 - 1, nd2 - 1]])
K1, K2 = M.solve_right(vector(R, [0, 1 / F_D]))
def f_doublet(lam):
    return 1 / ((n('nbk7', lam) - 1) * K1 + (n('f2', lam) - 1) * K2)
fdo = {k: f_doublet(l) for k, l in RAIES.items()}
# minimum de la focale : racine de la dérivée (Sellmeier dérivé symboliquement)
x = var('x')
def nsym(v, lam):
    b1, c1, b2, c2, b3, c3 = COEF[v]
    l2 = (lam / 1000) ** 2
    return sqrt(1 + b1 * l2 / (l2 - c1) + b2 * l2 / (l2 - c2) + b3 * l2 / (l2 - c3))
puissance = (nsym('nbk7', x) - 1) * K1 + (nsym('f2', x) - 1) * K2
lmin = find_root(diff(puissance, x), 450, 650)
P1, P2 = R(verres['nbk7']['P_gF']), R(verres['f2']['P_gF'])
nu1, nu2 = R(verres['nbk7']['nu_d']), R(verres['f2']['nu_d'])
out['doublet'] = {'K1': float(K1), 'K2': float(K2), 'f': {k: float(v) for k, v in fdo.items()},
                  'ecart_fc': float(fdo['C'] - fdo['F']), 'secondaire': float(fdo['F'] - F_D),
                  'lambda_min': float(lmin), 'f_min': float(f_doublet(QQ(lmin))),
                  'classique_g_moins_F': float(F_D * (P2 - P1) / (nu1 - nu2)),
                  'g_moins_F': float(fdo['g'] - fdo['F']),
                  'courbe': [[l, float(f_doublet(QQ(l)) - F_D)] for l in (400, 450, 500, 550, 600, 650, 700, 750)]}

# ---------------------------------------------------------------- (4) taches et Airy
D_MM = R(100)
def taches(fd):
    return {k: float(D_MM * abs(fd[k] - F_D) / fd[k] * 1000) for k in ('F', 'C')}
out['taches'] = {'nbk7': taches({k: R(v) for k, v in simples['nbk7']['f'].items()}),
                 'f2': taches({k: R(v) for k, v in simples['f2']['f'].items()}),
                 'doublet': taches(fdo), 'D_mm': float(D_MM), 'f_mm': float(F_D),
                 'airy_sec_100mm': float(R('2.44') * R(RAIES['d']) * R('1e-6') / D_MM * SEC)}
xa = find_root((2 * bessel_J(1, x) / x) ** 2 - 1 / 2, 1, 2)
out['airy_fwhm_lambda_sur_d'] = float(2 * R(xa) / PI)

# ---------------------------------------------------------------- (5) rapport f/D et échantillonnage
def pixel(p_um, f_mm):
    return SEC * R(p_um) / 1000 / R(f_mm)
def fwhm(seeing, lam, d):
    return sqrt(R(seeing) ** 2 + (R(out['airy_fwhm_lambda_sur_d']) * SEC * R(lam) * R('1e-6') / R(d)) ** 2)
def part(p, fw):
    # intégrale double exacte d'une gaussienne normalisée sur le carré [−p/2, p/2]²
    s = fw / (2 * sqrt(2 * log(R(2))))
    u = var('u')
    un = numerical_integral(exp(-u ** 2 / (2 * s ** 2)) / (s * sqrt(2 * PI)), -p / 2, p / 2)[0]
    return R(un) ** 2
cours = {'echelle_250_f8': float(SEC / 2000), 'pixel_376': float(pixel(3.76, 2000)),
         'vlt_nasmyth_sec_mm': float(SEC / (15 * 8200))}
cas = []
for d, nn, p, see, lam in ((250, 8, 3.76, 2.5, 550), (250, 4, 3.76, 2.5, 550), (8200, 15, 15, 0.8, 550),
                           (8200, 15, 15, 0.05, 2200), (80, 6, 9, 3.0, 656.3), (1000, 3, 2.4, 1.2, 400)):
    ps = pixel(p, d * nn)
    fw = fwhm(see, lam, d)
    cas.append({'d': d, 'n': nn, 'p': p, 'seeing': see, 'lam': lam, 'pixel': float(ps), 'fwhm': float(fw),
                'diffraction': float(SEC * R(lam) * R('1e-6') / R(d)), 'pixels_par_fwhm': float(fw / ps),
                'part_centrale': float(part(ps, fw)), 'eclairement': float(1 / R(nn) ** 2)})
out['fd'] = {'cours': cours, 'cas': cas}
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('verres', 'simples', 'doublet', 'taches')}, indent=1, default=float)[:3000])
print(out['airy_fwhm_lambda_sur_d'], out['fd']['cours'])

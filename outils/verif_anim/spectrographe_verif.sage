# Vérification SageMath de l'animation « Spectrographe et résolution spectrale » (code propre à Coupole).  Recalcule
# ici, sans le code de Coupole :
#  (1) le sinus intégral Si (sin_integral de Sage, 100 bits) aux points de contrôle, la largeur à mi-hauteur de sinc²
#      (0,885 9 δ) et le creux de deux sinc² égales séparées de δ (critère de Rayleigh : 8/π²) ;
#  (2) le profil instrumental (fente rectangulaire convoluée par sinc², intégrale NUMÉRIQUE de Sage, indépendante de la
#      forme fermée avec Si utilisée par Coupole) et sa largeur à mi-hauteur (racine) pour plusieurs fentes ;
#  (3) l'équation des réseaux m λ ρ = sin α + sin β pour les configurations de contrôle : angle de sortie, N, R = m N,
#      image de la fente Δλ = s cos α/(m ρ f_coll), dispersion linéaire, image de la fente sur le détecteur, fente sur le
#      ciel ; les exemples du cours (réseau de 1 200 traits/mm éclairé sur 5 cm : 60 000 traits, 0,01 nm à 600 nm ; CD au
#      pas de 1,6 µm : violet à 14,5°, rouge à 25,9°) ;
#  (4) les R nécessaires pour les paires de raies (NIST : Na I D2/D1, Hg I 577/579, Hα/[N II] 6583, [O II] 3726/3729 ;
#      cours II.54 : 499,84/500,16 nm), Δv = c/R, largeurs thermiques à 10⁴ K (CODATA 2018, masses IUPAC) ;
#  (5) le creux entre deux raies pour des profils donnés (minimum local du spectre recalculé par intégrales numériques).
# Usage : sage outils/verif_anim/spectrographe_verif.sage   (écrit tests/spectrographe_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'spectrographe_sage.json'))
R = RealField(100)
PI = R(pi)
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) Si, sinc², Rayleigh
X_SI = [0.1, 1.0, 1.99, 2.01, 3.0, 5.0, 10.0, 31.4, 100.0, 1234.5, 1e5]
out['si'] = [[x, float(sin_integral(R(x)))] for x in X_SI]
u = var('u')
def sinc2(v):
    v = R(v)
    return R(1) if v == 0 else (sin(PI * v) / (PI * v)) ** 2
fw_sinc = 2 * find_root(lambda v: sinc2(v) - R(1) / 2, R('0.1'), R('0.9'))
out['fwhm_sinc2'] = float(fw_sinc)
out['rayleigh_creux'] = float((sinc2(R(1) / 2) * 2) / (1 + sinc2(1)))
out['rayleigh_8_pi2'] = float(8 / PI ** 2)

# ---------------------------------------------------------------- (2) profil instrumental
def profil(x, a, d):
    x, a, d = R(x), R(a), R(d)
    f = lambda t: float(sinc2((x - t) / d))
    return R(numerical_integral(f, float(-a / 2), float(a / 2), eps_abs=1e-14, eps_rel=1e-13, max_points=500)[0]) / a
CAS_PROFIL = [(0.01, 1.0), (0.5, 1.0), (1.0, 1.0), (3.0, 1.0), (10.0, 1.0), (0.0783, 0.00982)]
prof = []
for a, d in CAS_PROFIL:
    p0 = profil(0, a, d)
    fw = 2 * find_root(lambda x: profil(x, a, d) - p0 / 2, 1e-9, float(a / 2 + d))
    prof.append({'a': a, 'd': d, 'p0': float(p0), 'fwhm': float(fw),
                 'valeurs': [[x, float(profil(x * d, a, d))] for x in (0.0, 0.3, 0.77, 1.5, 4.2)]})
out['profils'] = prof

# ---------------------------------------------------------------- (3) réseau
SEC = R(648000) / PI
def instrument(lam, rho, m, alpha, L, s, fcoll, fcam, dtel):
    lam, rho, alpha, L, s, fcoll, fcam, dtel = [R(v) for v in (lam, rho, alpha, L, s, fcoll, fcam, dtel)]
    al = alpha * PI / 180
    sb = m * rho * lam * R('1e-6') - sin(al)
    beta = arcsin(sb)
    N = rho * L
    a = s / 1000 * cos(al) / (m * rho * fcoll) * 10 ** 6
    W = L * cos(al)
    return {'beta': float(beta * 180 / PI), 'n': float(N), 'r_diff': float(m * N), 'delta': float(lam / (m * N)),
            'fente_nm': float(a), 'r_fente': float(lam / a), 'dispersion': float(cos(beta) / (m * rho * fcam) * 10 ** 6),
            'image_fente': float(s * fcam / fcoll * cos(al) / cos(beta)), 'faisceau': float(W),
            'f_tel': float(fcoll / W), 'fente_ciel': float(s / 1000 / (fcoll / W * dtel * 1000) * SEC)}
CAS_RESEAU = [(589.3, 1200, 1, 20, 50, 50, 500, 500, 8.2), (500.0, 600, 2, 30, 100, 30, 800, 400, 1.93),
              (656.3, 1800, 1, 45, 150, 20, 1000, 600, 8.2), (372.7, 300, 3, 10, 20, 200, 300, 250, 1.93)]
out['reseau'] = [{'cas': list(c), **instrument(*c)} for c in CAS_RESEAU]
out['cours'] = {'n_1200_5cm': 1200 * 50, 'dlambda_600': float(R(600) / (1200 * 50)),
                'cd_violet': float(arcsin(R('0.4') / R('1.6')) * 180 / PI),
                'cd_rouge': float(arcsin(R('0.7') / R('1.6')) * 180 / PI),
                'r1000_dl500': float(R(500) / 1000), 'r4000_dl500': float(R(500) / 4000)}

# ---------------------------------------------------------------- (4) paires, vitesses, largeurs thermiques
C = R('299792.458')
PAIRES = {'cours': ('499.84', '500.16'), 'sodium': ('588.995095', '589.592424'), 'mercure': ('576.9610', '579.0670'),
          'halpha': ('656.279', '658.345'), 'oii': ('372.6032', '372.8815')}
KB, UKG = R('1.380649e-23'), R('1.66053906660e-27')
MASSES = {'halpha': R('1.008'), 'oii': R('15.999')}
paires = {}
for k, (a, b) in PAIRES.items():
    l1, l2 = R(a), R(b)
    rn = (l1 + l2) / 2 / (l2 - l1)
    d = {'r_necessaire': float(rn), 'dv_kms': float(C / rn)}
    if k in MASSES:
        v = sqrt(8 * log(R(2)) * KB * R(10000) / (MASSES[k] * UKG))
        d['thermique_nm'] = float(l1 * v / (C * 1000))
        d['thermique_kms'] = float(v / 1000)
    paires[k] = d
out['paires'] = paires
out['instruments_dv'] = {k: float(C / R(r)) for k, r in (('spectro_ohp', 75000), ('narval', 65000), ('giraffe', 13000))}
out['nii_rapport'] = float((R('2.91e-3') + R('8.65e-6')) / (R('9.84e-4') + R('9.22e-7')))

# ---------------------------------------------------------------- (5) creux entre deux raies
SOURCES = {'cours': [('499.84', 1), ('500.16', 1)], 'sodium': [('588.995095', 1), ('589.592424', '0.5')],
           'mercure': [('576.9610', 1), ('579.0670', '0.9')],
           'halpha': [('654.805', R(1) / 3 / R('2.963')), ('656.279', 1), ('658.345', R(1) / 3)],
           'oii': [('372.6032', 1), ('372.8815', '1.5')]}
PAIRE_IDX = {'cours': (0, 1), 'sodium': (0, 1), 'mercure': (0, 1), 'halpha': (1, 2), 'oii': (0, 1)}
def spectre(src, x, a, d):
    return sum(R(i) * profil(R(x) - R(l), a, d) / R(d) for l, i in SOURCES[src])
CAS_CREUX = [('cours', 0.001, 0.5644), ('cours', 0.001, 0.1411), ('sodium', 0.3, 0.05), ('sodium', 0.55, 0.05),
             ('mercure', 1.5, 0.4), ('oii', 0.2, 0.05), ('halpha', 1.0, 0.3), ('cours', 0.25, 0.05)]
creux = []
for src, a, d in CAS_CREUX:
    i, j = PAIRE_IDX[src]
    l1, l2 = R(SOURCES[src][i][0]), R(SOURCES[src][j][0])
    s1, s2 = spectre(src, l1, a, d), spectre(src, l2, a, d)
    val, xm = find_local_minimum(lambda x: float(spectre(src, x, a, d)), float(l1), float(l2), tol=1e-12)
    creux.append({'source': src, 'a': a, 'd': d, 'creux': float(R(val) / min(s1, s2)), 'x_min': float(xm)})
out['creux'] = creux
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('fwhm_sinc2', 'rayleigh_creux', 'profils', 'cours', 'paires', 'creux')},
                 indent=1, default=float)[:4000])

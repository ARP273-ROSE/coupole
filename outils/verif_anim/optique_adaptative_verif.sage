# Vérification SageMath de l'animation « Optique adaptative et étoile laser » (code propre à Coupole).  Recalcule ici,
# sans le code de Coupole :
#  (1) la variance de fitting d'un correcteur idéal qui retire toutes les fréquences |f| ≤ 1/(2d) du spectre de
#      Kolmogorov Φ(f) = C r₀^(−5/3) f^(−11/3) : σ² = a (d/r₀)^(5/3), a = 2π (3/5) C 2^(5/3) (disque, exact) et
#      a = 8 (3/5) C 2^(5/3) ∫₀^(π/4) cos^(5/3) θ dθ (carré |fₓ|, |f_y| ≤ 1/(2d)), contrôlés par intégration numérique ;
#      comparés au 0,28 de Hardy (1998, miroir continu) ;
#  (2) la variance de fitting EXACTE attendue de l'écran que fabrique l'animation (grille FFT 512 × 512, filtre
#      kₓ² + k_y² ≤ kc²) : Σ_{|k| > kc} Φ(k Δf) Δf², pour un 8,2 m à 1 µm, r₀ = 12 cm à 500 nm, 10, 20 et 40 actionneurs ;
#  (3) la loi de Maréchal : Strehl exact d'une défocalisation pure de σ rad rms, [sin(√3 σ)/(√3 σ)]², contre exp(−σ²) ;
#  (4) τ₀ = 0,314 r₀/v et θ₀ = 0,314 r₀/h depuis la fonction de structure de Fried : 6,88 (v τ₀/r₀)^(5/3) = 1 rad²,
#      d'où 0,314 = 6,88^(−3/5) ; valeurs pour r₀ = 12 cm (500 nm), v = 10 m/s, h = 3 km, à 0,5 et 2,2 µm ;
#      (θ/θ₀)^(5/3) = 6,88 (θ h / r₀)^(5/3) ; exposant de λ des trois erreurs : (6/5)(5/3) = 2 ;
#  (5) géométrie de l'étoile laser : empreinte (1 − h/H) D dans une couche à h, H = 90 km ; recouvrement de deux
#      disques ; photons d'un laser de 22 W à 589 nm.
# Usage : sage outils/verif_anim/optique_adaptative_verif.sage   (écrit tests/optique_adaptative_sage.json)
import json, os
import numpy as np
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'optique_adaptative_sage.json'))
R = RealField(80)
PI = R(pi)
SEC = R(648000) / PI
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) coefficient de fitting
q = QQ(24) / 5 * gamma(QQ(6) / 5)
C = R(gamma(QQ(11) / 6) ** 2 * q ** (QQ(5) / 6) / (2 * pi ** (QQ(11) / 3)))
COEF_D = R(2 * q ** (QQ(5) / 6))
a_disque = 2 * PI * R(3) / 5 * C * R(2) ** (R(5) / 3)
J = R(numerical_integral(lambda t: cos(t) ** (5.0 / 3), 0, pi / 4)[0])
a_carre = 8 * R(3) / 5 * C * R(2) ** (R(5) / 3) * J
# contrôle : ∫_{f > fc} Φ 2π f df pour r₀ = 1, d = 1 (fc = 1/2), par intégration numérique
ctrl = R(numerical_integral(lambda f: float(C) * f ** (-11.0 / 3) * 2 * float(pi) * f, 0.5, 1e4)[0]) \
    + R(float(C) * 2 * float(pi) * 3 / 5 * 1e4 ** (-5.0 / 3))
out['fitting'] = {'C_spectre': float(C), 'a_disque': float(a_disque), 'a_disque_par_integrale': float(ctrl),
                  'a_carre': float(a_carre), 'a_hardy': 0.28,
                  'ecart_hardy_disque': float((a_disque - R('0.28')) / R('0.28'))}
print('fitting : disque', a_disque, ' (intégrale', ctrl, ')  carré', a_carre)

# ---------------------------------------------------------------- (2) fitting attendu de l'écran échantillonné
N = 512
D, R0, LAM = 8.2, 0.12, 1.0
r0l = R0 * (LAM / 0.5) ** 1.2
DX = max(min(r0l / 4, D / 128), D / 256)
k = np.where(np.arange(N) < N // 2, np.arange(N), np.arange(N) - N).astype(float)
KX, KY = np.meshgrid(k, k)
K2 = KX * KX + KY * KY
df = 1.0 / (N * DX)
PHI = np.zeros_like(K2)
PHI[K2 > 0] = float(C) * R0 ** (-5.0 / 3) * (np.sqrt(K2[K2 > 0]) * df) ** (-11.0 / 3)
grille = {}
for n_act in (10, 20, 40):
    kc = n_act / (2 * D) * N * DX
    kc2 = int(np.floor(kc * kc + 1e-9))
    attendu = float(np.sum(PHI[K2 > kc2]) * df ** 2) * (0.5 / LAM) ** 2
    formule = float(a_disque) * (D / n_act / r0l) ** (5.0 / 3)
    grille[str(n_act)] = {'kc': kc, 'kc2': kc2, 'variance_grille': attendu, 'formule_disque': formule,
                          'formule_hardy': 0.28 * (D / n_act / r0l) ** (5.0 / 3)}
out['grille'] = {'d': D, 'r0': R0, 'lambda': LAM, 'dx': DX, 'cas': grille}
print('grille :', grille)

# ---------------------------------------------------------------- (3) loi de Maréchal
mar = {}
for s in ('0.1', '0.2', '0.3', '0.5', '0.8'):
    s = R(s)
    u = sqrt(R(3)) * s
    mar[str(float(s))] = {'exact_defocalisation': float((sin(u) / u) ** 2), 'marechal': float(exp(-s ** 2)),
                          'un_moins_s2': float(1 - s ** 2)}
# vérification symbolique : sur le disque, ρ² est uniforme sur [0, 1] → ∫ e^{i a √3 (2u − 1)} du = sin(√3 a)/(√3 a)
a, uu = var('a uu')
integ = integrate(exp(I * a * sqrt(3) * (2 * uu - 1)), uu, 0, 1)
out['marechal'] = {'cas': mar, 'controle_symbolique': float(abs(integ.subs(a=0.3) - sin(sqrt(3) * 0.3) / (sqrt(3) * 0.3)))}
print('Maréchal :', mar)

# ---------------------------------------------------------------- (4) τ₀ et θ₀
coef = COEF_D ** (-R(3) / 5)
r0k = R('0.12') * (R('2.2') / R('0.5')) ** (R(6) / 5)
nb = {'coef_0314': float(coef), 'coef_D': float(COEF_D),
      'tau0_ms_500': float(R('0.314') * R('0.12') / 10 * 1000), 'tau0_ms_2200': float(R('0.314') * r0k / 10 * 1000),
      'theta0_sec_500_h3km': float(R('0.314') * R('0.12') / 3000 * SEC),
      'theta0_sec_2200_h3km': float(R('0.314') * r0k / 3000 * SEC),
      'r0_2200': float(r0k)}
# identité (θ/θ₀)^(5/3) = 6,88 (θh/r₀)^(5/3) avec le coefficient exact 6,88^(−3/5)
th, hh, rr = R('5') / SEC, R(3000), R('0.12')
nb['identite_aniso'] = float((th / (coef * rr / hh)) ** (R(5) / 3) - COEF_D * (th * hh / rr) ** (R(5) / 3))
nb['exposant_lambda'] = str(QQ(6) / 5 * QQ(5) / 3)
# bilan de référence du cours : 8,2 m en bande K, 20 × 20, 1 kHz
d_act = R('8.2') / 20
nb['vlt_k_20'] = {'fitting': float(R('0.28') * (d_act / r0k) ** (R(5) / 3)),
                  'temporel': float((R('0.001') / (R('0.314') * r0k / 10)) ** (R(5) / 3))}
nb['vlt_k_20']['strehl'] = float(exp(-(R(nb['vlt_k_20']['fitting']) + R(nb['vlt_k_20']['temporel']))))
nb['actionneurs_d_sur_r0_k'] = float((R('8.2') / r0k) ** 2)
out['nombres'] = nb
print('nombres :', nb)

# ---------------------------------------------------------------- (5) étoile laser
H = R(90000)
geo = {'alpha_h3km': float(1 - R(3000) / H), 'empreinte_8_2_h3km': float(R('8.2') * (1 - R(3000) / H)),
       'alpha_h10km': float(1 - R(10000) / H)}
def rec(r1, r2, s):
    r1, r2, s = R(r1), R(r2), R(s)
    a1 = r1 ** 2 * arccos((s ** 2 + r1 ** 2 - r2 ** 2) / (2 * s * r1))
    a2 = r2 ** 2 * arccos((s ** 2 + r2 ** 2 - r1 ** 2) / (2 * s * r2))
    a3 = sqrt((-s + r1 + r2) * (s + r1 - r2) * (s - r1 + r2) * (s + r1 + r2)) / 2
    return float((a1 + a2 - a3) / (PI * r1 ** 2))
# deux disques égaux : 2/π [acos(u) − u √(1 − u²)], u = s/2R (forme classique, autre écriture)
geo['recouvrement'] = {s: {'formule': rec(4.1, 4.1, s),
                           'forme_egale': float(2 / PI * (arccos(R(s) / R('8.2')) - R(s) / R('8.2')
                                                          * sqrt(1 - (R(s) / R('8.2')) ** 2)))}
                       for s in ('0.2', '0.873', '3.0', '7.5')}
geo['recouvrement_inegal'] = {'r1_4.1_r2_3_s_2': rec(4.1, 3.0, 2.0)}
hp = R('6.62607015e-34'); c0 = R(299792458)
geo['photons_22W_589nm'] = float(22 / (hp * c0 / R('589e-9')))
geo['eV_589nm'] = float(hp * c0 / R('589e-9') / R('1.602176634e-19'))
out['laser'] = geo
print('laser :', geo)

with open(SORTIE, 'w') as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False, default=float)
print('écrit', SORTIE)

# Vérification SageMath de l'animation « Seeing contre diffraction » (code propre à Coupole).  Recalcule ici, sans le
# code de Coupole :
#  (1) la constante C du spectre de Kolmogorov de la phase, Φ(f) = C r₀^(−5/3) f^(−11/3) (f en cycles par mètre), à
#      partir de la fonction de structure de Fried D(r) = 6,88 (r/r₀)^(5/3) : C = Γ(11/6)² [(24/5)Γ(6/5)]^(5/6) / (2π^(11/3)),
#      contrôlée par l'intégrale D(r) = 2 ∫∫ Φ(f) (1 − cos 2π f·r) d²f (intégration numérique de Sage) ;
#  (2) la fonction de structure MOYENNE exacte de l'écran que fabrique l'animation (grille FFT de 512 × 512, pas r₀/4,
#      plus 5 × 8 sous-harmoniques) : E[(φ(x + r) − φ(x))²] = Σ Φ(f) Δf² · 2 (1 − cos 2π fₓ r), à comparer à 6,88 (r/r₀)^(5/3) ;
#  (3) la largeur à mi-hauteur de la pose longue pour D ≫ r₀ : FTM exp(−3,44 (λf/r₀)^(5/3)), transformée de Hankel,
#      racine de I(θ) = I(0)/2 → 0,976 λ/r₀ (le « 0,98 λ/r₀ » du cours) ;
#  (4) le profil de la pose longue d'un télescope (FTM du disque × FTM atmosphérique) pour quelques D/r₀, et sa limite
#      D ≪ r₀ : la tache d'Airy [2 J₁(πθ)/(πθ)]² ;
#  (5) les premiers tirages de Park-Miller + Box-Muller (graine 5) ;
#  (6) quelques nombres du cours : seeing à 500 nm pour r₀ = 12 cm, r₀ et seeing à 2,2 µm, 1,22 λ/D d'un 8,2 m, D/r₀, τ₀.
# Usage : sage outils/verif_anim/seeing_verif.sage   (écrit tests/seeing_sage.json)
import json, os
import numpy as np
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'seeing_sage.json'))
R = RealField(80)
PI = R(pi)
SEC = R(648000) / PI
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) constantes
q = QQ(24) / 5 * gamma(QQ(6) / 5)
COEF_D = R(2 * q ** (QQ(5) / 6))
C = R(gamma(QQ(11) / 6) ** 2 * q ** (QQ(5) / 6) / (2 * pi ** (QQ(11) / 3)))
# D(r) = 2 C r₀^(−5/3) ∫₀^∞ 2π f^(−8/3) (1 − J₀(2π f r)) df = 2 C (2π)^(5/3) 2π ... ; avec x = 2π f r :
#      = 2 C · 2π · (2π)^(5/3) (r/r₀)^(5/3) ∫₀^∞ x^(−8/3) (1 − J₀(x)) dx
def g(x):
    x = float(x)
    return x ** (-8.0 / 3) * (1 - bessel_J(0, x)) if x > 1e-6 else 0.25 * x ** (-2.0 / 3)
I1 = numerical_integral(g, 0, 40, max_points=400)[0] + numerical_integral(g, 40, 4000, max_points=2000)[0] \
    + float(3 / 5 * 4000 ** (-5.0 / 3))            # queue : ∫ x^(−8/3) dx (J₀ moyen nul)
coef_integrale = float(2 * C * 2 * PI * (2 * PI) ** (R(5) / 3) * R(I1))
out['constantes'] = {'coef_D': float(COEF_D), 'C_spectre': float(C), 'coef_D_par_integrale': coef_integrale,
                     'coef_ftm': float(COEF_D / 2)}
print('6,88 :', COEF_D, ' C :', C, ' par l’intégrale :', coef_integrale)

# ---------------------------------------------------------------- (2) structure moyenne de l'écran
N, R0 = 512, 0.12
DX = R0 / 4
k = np.where(np.arange(N) < N // 2, np.arange(N), np.arange(N) - N).astype(float)
df = 1.0 / (N * DX)
FX, FY = np.meshgrid(k * df, k * df)
F = np.hypot(FX, FY)
PHI = np.zeros_like(F)
PHI[F > 0] = float(C) * R0 ** (-5.0 / 3) * F[F > 0] ** (-11.0 / 3)
sous = []
for p in range(1, 6):
    dfp = df / 3 ** p
    for iy in (-1, 0, 1):
        for ix in (-1, 0, 1):
            if ix or iy:
                fx, fy = ix * dfp, iy * dfp
                sous.append((fx, float(C) * R0 ** (-5.0 / 3) * float(sqrt(fx ** 2 + fy ** 2)) ** (-11.0 / 3) * dfp ** 2))
def structure_moyenne(d, avec_sous=True):
    r = d * DX
    s = float(np.sum(PHI * df ** 2 * 2 * (1 - np.cos(2 * np.pi * FX * r))))
    if avec_sous:
        s += sum(w * 2 * (1 - cos(2 * pi.n() * fx * r)) for fx, w in sous)
    return s
DEC = [int(1) << int(k) for k in range(8)]
out['structure'] = {'r0': R0, 'dx': DX, 'decalages': DEC,
                    'moyenne': [structure_moyenne(d) for d in DEC],
                    'sans_sous_harmoniques': [structure_moyenne(d, False) for d in DEC],
                    'fried': [float(COEF_D * (R(d * DX) / R0) ** (R(5) / 3)) for d in DEC]}
for d, a, b, c in zip(DEC, out['structure']['moyenne'], out['structure']['sans_sous_harmoniques'], out['structure']['fried']):
    print('r = %3d cases : écran %.4f (sans sous-harm. %.4f)  Fried %.4f  rapport %.4f' % (d, a, b, c, a / c))

# ---------------------------------------------------------------- (3) 0,976 λ/r₀
def i_atm(t):          # θ en λ/r₀ : ∫₀^∞ exp(−3,44 u^(5/3)) J₀(2π u θ) u du
    return numerical_integral(lambda u: exp(-float(COEF_D / 2) * u ** (5.0 / 3)) * bessel_J(0, 2 * pi.n() * u * t) * u,
                              0, 4.5, max_points=400)[0]
i0 = i_atm(0)
demi = find_root(lambda t: i_atm(t) - i0 / 2, 0.3, 0.7)
out['fwhm_seeing'] = 2 * demi
print('FWHM de la pose longue (D ≫ r₀) :', 2 * demi, 'λ/r₀')

# ---------------------------------------------------------------- (4) pose longue d'un télescope, limite d'Airy
def T(nu):
    return 2 / pi.n() * (arccos(nu) - nu * sqrt(1 - nu ** 2)) if nu < 1 else 0.0
def i_tel(t, dr):      # θ en λ/D, 1 = pic d'Airy
    umax = 1.0 if dr <= 4.5 else 4.5 / dr
    return 8 * numerical_integral(lambda u: T(u) * exp(-float(COEF_D / 2) * (u * dr) ** (5.0 / 3))
                                  * bessel_J(0, 2 * pi.n() * u * t) * u, 0, umax, max_points=400)[0]
out['norme_ftm'] = 8 * numerical_integral(lambda u: T(u) * u, 0, 1)[0]
cas = {}
for dr in (0.001, 0.5, 1.0, 4.0, 8.0, 68.0):
    thetas = [0, 0.25, 0.5, 1.0, 1.5, 2.5] if dr < 2 else [0, 0.1 * dr, 0.25 * dr, 0.5 * dr, 0.75 * dr, 1.2 * dr]
    pts = {str(round(t, 6)): i_tel(t, dr) for t in thetas}
    j = i_tel(0, dr)
    a = find_root(lambda t: i_tel(t, dr) - j / 2, 0.01, 0.6 + 1.2 * max(1, dr))
    cas[str(dr)] = {'points': pts, 'fwhm_lambda_sur_D': 2 * a}
    print('D/r₀ = %g : FWHM %.5f λ/D (%.5f λ/r₀), pic %.6f' % (dr, 2 * a, 2 * a / dr, j))
out['pose_longue'] = cas
airy = {}
for t in (0.0, 0.3, 0.6, 1.0, 1.3, 1.8, 2.5):
    v = pi.n() * t
    a = 1.0 if t == 0 else float((2 * bessel_J(1, v) / v) ** 2)
    airy[str(t)] = {'airy': a, 'pose_longue_D_sur_r0_0.001': i_tel(t, 0.001)}
out['limite_airy'] = airy
out['fwhm_airy'] = 2 * find_root(lambda t: (2 * bessel_J(1, pi.n() * t) / (pi.n() * t)) ** 2 - 0.5, 0.3, 0.7)

# ---------------------------------------------------------------- (5) tirages
M31 = 2 ** 31 - 1
x = 5
gs = []
for _ in range(20):
    x = 16807 * x % M31; u1 = R(x) / M31
    x = 16807 * x % M31; u2 = R(x) / M31
    gs.append(float(sqrt(-2 * log(u1)) * cos(2 * PI * u2)))
out['normales_5'] = gs

# ---------------------------------------------------------------- (6) nombres
fs = R(out['fwhm_seeing'])
r0k = R('0.12') * (R('2.2') / R('0.5')) ** (R(6) / 5)
out['nombres'] = {
    'seeing_500_r0_12cm_sec': float(fs * R('0.5e-6') / R('0.12') * SEC),
    'r0_2200_m': float(r0k),
    'seeing_2200_sec': float(fs * R('2.2e-6') / r0k * SEC),
    'rayleigh_82_2200_sec': float(R('1.2196698912665045') * R('2.2e-6') / R('8.2') * SEC),
    'd_sur_r0_vlt_500': float(R('8.2') / R('0.12')),
    'tau0_ms_r0_12cm_v10': float(R('0.314') * R('0.12') / 10 * 1000),
    'ld_1m_500_sec': float(R('0.5e-6') / 1 * SEC),
}
print(out['nombres'])
with open(SORTIE, 'w') as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False, default=float)
print('écrit', SORTIE)

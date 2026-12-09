"""Les aberrations optiques de Seidel (sans Qt, jumeau de ``src/calc/seidel.ts`` de Coupole Web).

Front d'onde du troisième ordre (J. C. Wyant et K. Creath, « Basic Wavefront Aberration Theory for Optical
Metrology », Applied Optics and Optical Engineering XI, Academic Press 1992, chap. 1, éq. 33 et tableau II) :

    W(H, ρ, θ) = W₀₄₀ ρ⁴ + W₁₃₁ H ρ³ cos θ + W₂₂₂ H² ρ² cos² θ + W₂₂₀ H² ρ² + W₃₁₁ H³ ρ cos θ   (+ W₀₂₀ ρ²)

sphérique, coma, astigmatisme, courbure de champ, distorsion (et défocalisation), en longueurs d'onde ; ρ : rayon
normalisé dans la pupille (1 au bord), θ compté depuis la direction du point du champ, H : hauteur normalisée dans le
champ (1 au bord).  Comme chez Wyant et Creath, x = ρ cos θ est la direction méridienne (celle du point du champ).

Rayons (Wyant et Creath, éq. 29) : ε = −(R/h) ∇W ; en angle, ε/R = −∇W/h ; avec W en λ et h = D/2, l'écart d'un rayon
à l'image gaussienne vaut −2 ∇W en unités de λ/D (d'où : sphérique 8 W₀₄₀ au foyer paraxial et 2 W₀₄₀ au cercle de
moindre diffusion, à W₀₂₀ = −1,5 W₀₄₀ ; coma tangentielle 6 W₁₃₁ H et sagittale 2 W₁₃₁ H ; focales astigmates de
8 W₂₂₂ H² ; distorsion : image déplacée de −2 W₃₁₁ H³, en barillet si W₃₁₁ > 0, fig. 34).

Écart type σ du front d'onde sur le disque unité (éq. 62 ; tableau VI) : par les polynômes de Zernike (tableaux III-V),
σ² = Z₈²/5 + Z₃²/3 + Z₄²/6 + Z₆²/8 (+ Z₁²/4 si l'on garde le basculement), avec Z₈ = W₀₄₀/6, Z₆ = W₁₃₁ H/3,
Z₄ = W₂₂₂ H²/2, Z₃ = W₀₄₀/2 + W₂₂₂ H²/4 + (W₂₂₀ H² + W₀₂₀)/2, Z₁ = 2 W₁₃₁ H/3 + W₃₁₁ H³.  Meilleur foyer (σ minimal,
« diffraction focus ») : Z₃ = 0, soit W₀₂₀ = −(W₀₄₀ + W₂₂₂ H²/2 + W₂₂₀ H²) ; pour la sphérique seule, −W₀₄₀.  Rapport de
Strehl ≈ exp(−(2πσ)²) (éq. 67 ; Maréchal : 0,8 pour σ = λ/14).  Vérifications : outils/verif_anim/seidel_verif.sage.

Tache de diffraction : transformée de Fourier du champ exp(−2iπW) dans une pupille de 128 cases de diamètre, plongée dans
une grille de 512 (``pupille.champ_focal``) : 4 cases par λ/D, image de ± 20 λ/D.  Elle n'est calculée que si |∇W|
reste sous 30 λ par rayon de pupille (sinon la grille ne suffit plus : la tache géométrique seule est montrée).

Ouverture : les coefficients réglés sont ceux d'un objectif ouvert à f/8 (N_REF) au bord du champ ; diaphragmer à
focale fixe multiplie W_klm par (8/N)^l (l : puissance de ρ) — hypothèse affichée.

Combinaisons de miroirs (D. J. Schroeder, Astronomical Optics, 2ᵉ éd., Academic Press 2000, chap. 5-6) : paraboloïde
sans sphérique mais avec coma (longueur tangentielle 3θ/(16 N²), ``trains_miroirs.coma_parabole_sec``) ; Cassegrain
classique : la même coma qu'un paraboloïde de même f/D ; Ritchey-Chrétien : sphérique et coma nulles (aplanétique),
astigmatisme et courbure de champ restent (cours, transparent II.41) ; anastigmat à trois miroirs : sphérique, coma,
astigmatisme et courbure corrigés (D. Korsch, Applied Optics 11, 2986, 1972) ; le JWST en est un (STScI, JDox,
« JWST Telescope » : « 3-mirror anastigmat design »).

Références générales (conventions de signe différentes, non reprises) : W. T. Welford, Aberrations of Optical Systems
(Adam Hilger, 1986) ; M. Born et E. Wolf, Principles of Optics, chap. 5 et 9."""
from __future__ import annotations

import math

import numpy as np

from . import pupille as P
from . import trains_miroirs as T

TERMES = ('w040', 'w131', 'w222', 'w220', 'w311')
PUISSANCE_RHO = {'w040': 4, 'w131': 3, 'w222': 2, 'w220': 2, 'w311': 1}
PUISSANCE_H = {'w040': 0, 'w131': 1, 'w222': 2, 'w220': 2, 'w311': 3}
N_REF = 8.0                  # f/D auquel les coefficients sont donnés
LAMBDA_NM = 550.0            # longueur d'onde (hypothèse affichée)
COEF_MAX = 2.0               # λ, bornes des réglages
DEFOCUS_MAX = 6.0

# ------------------------------------------------------------ grille de la FFT
R_CASES = 64                 # rayon de la pupille en cases
M_GRILLE = 2 * R_CASES + 4   # côté de la grille de la pupille
N_FFT = P.N                  # 512
CASES_PAR_LD = N_FFT / (2.0 * R_CASES)     # 4 cases de l'image par λ/D
DEMI = 80                    # image de 2 DEMI × 2 DEMI cases : ± 20 λ/D
DEMI_LD = DEMI / CASES_PAR_LD
GRAD_MAX = 30.0              # λ par rayon de pupille : au-delà, pas de FFT

# ------------------------------------------------------------ combinaisons de miroirs
COMBINAISONS = ('newton', 'cassegrain', 'rc', 'tma')
CORRIGEES = {'newton': ('w040',), 'cassegrain': ('w040',), 'rc': ('w040', 'w131'),
             'tma': ('w040', 'w131', 'w222', 'w220')}
VISEES = ('w040', 'w131', 'w222', 'w220')  # la distorsion n'est visée par aucune de ces formes de miroirs
ILLUSTRATION = 1.0           # λ au bord du champ pour chaque aberration qui reste (hypothèse affichée)
CHAMP_COMA = 10.0            # ′, exemple de la coma du paraboloïde


def effectifs(w: dict, h: float, n: float) -> dict:
    """Coefficients au point H du champ et au rapport f/D n : a = W₀₄₀ e⁴, c = W₁₃₁ H e³, s = W₂₂₂ H² e²,
    k = W₂₂₀ H² e², t = W₃₁₁ H³ e, avec e = N_REF / n (λ)."""
    e = N_REF / n
    return {'a': w['w040'] * e ** 4, 'c': w['w131'] * h * e ** 3, 's': w['w222'] * h * h * e * e,
            'k': w['w220'] * h * h * e * e, 't': w['w311'] * h ** 3 * e}


def front(co: dict, d: float, x, y):
    """W(x, y) en λ (x méridien), défocalisation d = W₀₂₀ comprise."""
    r2 = x * x + y * y
    return co['a'] * r2 * r2 + co['c'] * r2 * x + co['s'] * x * x + (co['k'] + d) * r2 + co['t'] * x


def gradient(co: dict, d: float, x, y):
    """(∂W/∂x, ∂W/∂y) en λ par rayon de pupille."""
    r2 = x * x + y * y
    kd = co['k'] + d
    gx = 4.0 * co['a'] * r2 * x + co['c'] * (r2 + 2.0 * x * x) + 2.0 * co['s'] * x + 2.0 * kd * x + co['t']
    gy = 4.0 * co['a'] * r2 * y + 2.0 * co['c'] * x * y + 2.0 * kd * y
    return gx, gy


def rayon(co: dict, d: float, x, y):
    """Écart (εx, εy) du rayon à l'image gaussienne, en λ/D : −2 ∇W."""
    gx, gy = gradient(co, d, x, y)
    return -2.0 * gx, -2.0 * gy


def zernike(co: dict, d: float) -> dict:
    """Coefficients de Zernike (forme de Wyant et Creath, tableau III, non normalisée) du même front d'onde, en λ."""
    a, c, s, k, t = co['a'], co['c'], co['s'], co['k'], co['t']
    return {'Z0': a / 3.0 + s / 4.0 + (k + d) / 2.0, 'Z1': 2.0 * c / 3.0 + t, 'Z3': a / 2.0 + s / 4.0 + (k + d) / 2.0,
            'Z4': s / 2.0, 'Z6': c / 3.0, 'Z8': a / 6.0}


def variance(co: dict, d: float, basculement: bool = False) -> float:
    """σ² (λ²) sur le disque unité ; basculement ôté sauf si basculement=True."""
    z = zernike(co, d)
    v = z['Z8'] ** 2 / 5.0 + z['Z3'] ** 2 / 3.0 + z['Z4'] ** 2 / 6.0 + z['Z6'] ** 2 / 8.0
    if basculement:
        v += z['Z1'] ** 2 / 4.0
    return v


def sigma(co: dict, d: float, basculement: bool = False) -> float:
    return math.sqrt(max(0.0, variance(co, d, basculement)))


def meilleur_foyer(co: dict) -> float:
    """W₀₂₀ qui rend σ minimal : −(W₀₄₀ + W₂₂₂ H²/2 + W₂₂₀ H²)."""
    return -(co['a'] + co['s'] / 2.0 + co['k'])


def marechal(s: float) -> float:
    """Rapport de Strehl approché exp(−(2πσ)²), σ en λ."""
    return math.exp(-(2.0 * math.pi * s) ** 2)


# ------------------------------------------------------------ tache géométrique
# quadrature exacte sur le disque pour les polynômes de degré ≤ 7 : Gauss-Legendre à 4 nœuds en u = ρ² sur [0, 1],
# 16 angles également répartis (moyenne sur le disque = ∫₀¹ ⟨f⟩_θ du)
_GL = ((0.0694318442029737, 0.1739274225687269), (0.3300094782075719, 0.3260725774312731),
       (0.6699905217924281, 0.3260725774312731), (0.9305681557970263, 0.1739274225687269))
N_THETA_QUAD = 16


def moments_tache(co: dict, d: float) -> dict:
    """Centre de gravité (λ/D) et rayon quadratique moyen (λ/D) de la tache géométrique, pupille uniformément
    éclairée (quadrature exacte)."""
    mx = my = m2 = 0.0
    for u, wu in _GL:
        r = math.sqrt(u)
        for j in range(N_THETA_QUAD):
            th = 2.0 * math.pi * j / N_THETA_QUAD
            ex, ey = rayon(co, d, r * math.cos(th), r * math.sin(th))
            q = wu / N_THETA_QUAD
            mx += q * ex
            my += q * ey
            m2 += q * (ex * ex + ey * ey)
    return {'cx': mx, 'cy': my, 'rms': math.sqrt(max(0.0, m2 - mx * mx - my * my))}


def grille_rayons(n_anneaux: int = 16, n_az: int = 48):
    """Points (x, y) de la pupille : le centre, puis n_anneaux anneaux à ρ = √(i/n) (même surface chacun ; ρ = 1 et
    ρ = 1/2 y sont si n est multiple de 4), n_az azimuts (0° et 90° compris si n_az est multiple de 4)."""
    xs, ys = [0.0], [0.0]
    for i in range(1, n_anneaux + 1):
        r = math.sqrt(i / n_anneaux)
        for j in range(n_az):
            th = 2.0 * math.pi * j / n_az
            xs.append(r * math.cos(th))
            ys.append(r * math.sin(th))
    return np.array(xs), np.array(ys)


def tache(co: dict, d: float, n_anneaux: int = 16, n_az: int = 48) -> dict:
    """Rayons (εx, εy en λ/D) et dimensions de la tache : largeurs en x et en y, plus grand écart à l'image
    gaussienne, plus grand |∇W| (λ par rayon de pupille)."""
    x, y = grille_rayons(n_anneaux, n_az)
    ex, ey = rayon(co, d, x, y)
    g = 0.5 * np.hypot(ex, ey)
    return {'ex': ex, 'ey': ey, 'largeur_x': float(ex.max() - ex.min()), 'largeur_y': float(ey.max() - ey.min()),
            'rayon_max': float(np.hypot(ex, ey).max()), 'grad_max': float(g.max())}


# ------------------------------------------------------------ tache de diffraction (FFT de pupille.py)
def _grille_pupille():
    v = (np.arange(M_GRILLE) - M_GRILLE / 2 + 0.5) / R_CASES        # centres des cases, en rayons de pupille
    X, Y = np.meshgrid(v, v)
    t = P.couverture((1.0 - np.hypot(X, Y)) * R_CASES * P.PAS)       # bord adouci (fraction couverte de la case)
    return X, Y, t


_PUPILLE = None


def pupille():
    global _PUPILLE
    if _PUPILLE is None:
        _PUPILLE = _grille_pupille()
    return _PUPILLE


def fft_possible(co: dict, d: float) -> bool:
    return tache(co, d, 8, 32)['grad_max'] <= GRAD_MAX


def psf(co: dict, d: float):
    """Tache image (2 DEMI × 2 DEMI cases, ligne = y vers le haut), rapportée au pic sans aberration : son maximum est
    le rapport de Strehl.  Centre (DEMI, DEMI) = image gaussienne ; 4 cases par λ/D."""
    X, Y, t = pupille()
    W = front(co, d, X, Y)
    E = t * np.exp(-2j * math.pi * W)          # signe : l'image tombe où vont les rayons (ε = −2 ∇W)
    F = P.champ_focal(E, DEMI, N_FFT)
    s = float(t.sum())
    return (F.real ** 2 + F.imag ** 2) / (s * s)


def strehl_fft(image) -> float:
    """Maximum de l'image (échantillonnée à λ/(4D) : sous-estime un peu un pic qui tombe entre deux cases)."""
    return float(np.max(image))


def strehl(co: dict, d: float) -> float:
    """Rapport de Strehl au foyer de diffraction du plan choisi : |Σ t e^{−2iπW′}|² / (Σ t)² sur la grille de la
    pupille, W′ = W moins son basculement des moindres carrés (Z₁ ρ cos θ) : l'intensité au centre de la tache
    recentrée (Wyant et Creath, éq. 64), sans l'échantillonnage de l'image."""
    X, Y, t = pupille()
    W = front(co, d, X, Y) - zernike(co, d)['Z1'] * X
    v = complex((t * np.exp(-2j * math.pi * W)).sum())
    s = float(t.sum())
    return abs(v) ** 2 / (s * s)


def coupe_x(image) -> list:
    """Coupe de l'image le long de x par son maximum : [(x en λ/D, intensité)]."""
    a = np.asarray(image)
    i = int(np.unravel_index(int(np.argmax(a)), a.shape)[0])
    return [((j - DEMI) / CASES_PAR_LD, float(a[i, j])) for j in range(a.shape[1])]


# ------------------------------------------------------------ le champ : grille, surfaces focales, distorsion
def rayon_champ(w: dict, n: float, d: float, hx: float, hy: float, x, y):
    """Rayons d'un point (hx, hy) du champ : le front d'onde est celui de H = √(hx² + hy²), tourné vers la direction
    du point (x méridien local) ; écarts (λ/D) dans le repère du champ."""
    h = math.hypot(hx, hy)
    co = effectifs(w, h, n)
    cp, sp = (hx / h, hy / h) if h > 0 else (1.0, 0.0)
    xl, yl = cp * x + sp * y, -sp * x + cp * y
    ex, ey = rayon(co, d, xl, yl)
    return cp * ex - sp * ey, sp * ex + cp * ey


def distorsion(w: dict, n: float, h: float) -> float:
    """Déplacement radial de l'image (λ/D) : −2 W₃₁₁ H³ (vers l'axe si W₃₁₁ > 0 : barillet)."""
    return -2.0 * effectifs(w, h, n)['t']


def surfaces_focales(w: dict, n: float, h: float) -> dict:
    """W₀₂₀ qui met au point chaque surface au point H du champ (Wyant et Creath, § V.D, fig. 33) : sagittale −W₂₂₀ H²,
    tangentielle −(W₂₂₀ + W₂₂₂) H², de Petzval −(W₂₂₀ − W₂₂₂/2) H², et le meilleur foyer (σ minimal)."""
    co = effectifs(w, h, n)
    return {'sagittale': -co['k'], 'tangentielle': -(co['k'] + co['s']), 'petzval': -(co['k'] - co['s'] / 2.0),
            'meilleure': meilleur_foyer(co)}


def illustration(comb: str) -> dict:
    """Coefficients d'illustration : ILLUSTRATION λ pour chaque aberration visée qui reste, 0 sinon (distorsion 0)."""
    return {k: (ILLUSTRATION if (k in VISEES and k not in CORRIGEES[comb]) else 0.0) for k in TERMES}


def coma_sec(comb: str, champ_arcmin: float, n: float) -> float:
    """Longueur tangentielle de la coma (″) : paraboloïde et Cassegrain classique 3θ/(16 N²) ; 0 pour les
    combinaisons aplanétiques."""
    if comb in ('newton', 'cassegrain'):
        return T.coma_parabole_sec(champ_arcmin, n)
    return 0.0


def ld_um(n: float, lam_nm: float = LAMBDA_NM) -> float:
    """λ/D au foyer, en µm : λ N."""
    return lam_nm * n / 1000.0

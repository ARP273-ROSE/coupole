"""Seeing contre diffraction : écran de phase de Kolmogorov, poses courtes (tavelures) et pose longue (sans Qt, jumeau
de ``src/calc/turbulence.ts`` de Coupole Web).

Écran de phase (méthode classique par transformée de Fourier : McGlamery 1976 ; sous-harmoniques de Lane, Glindemann
et Dainty 1992, sous la forme de Johansson et Gavel 1994 et de Schmidt 2010, § 9.3) :

    φ(x) = Re Σ c_f e^(−2iπ f·x),   c_f = (a + i b) √Φ(f) Δf,   a, b normales indépendantes,
    Φ(f) = C r₀^(−5/3) f^(−11/3)     (densité spectrale de Kolmogorov de la phase, f en cycles par mètre ; Noll 1976),

sur une grille de N × N cases de pas dx (Δf = 1 / (N dx)) calculée par une FFT, plus 5 × 8 sous-harmoniques
(Δf / 3 à Δf / 243) qui rendent les grandes échelles que la grille ne contient pas.  La constante C se déduit de
la fonction de structure de Fried (1966), D(r) = 6,88 (r / r₀)^(5/3) : C = Γ(11/6)² [(24/5) Γ(6/5)]^(5/6) / (2 π^(11/3))
≈ 0,0229 (le « 0,023 » de Noll ; vérifié sous SageMath : outils/verif_anim/seeing_verif.sage).

L'écran est calculé à LAMBDA_REF = 500 nm pour le r₀ de 500 nm ; à une autre longueur d'onde, la différence de marche
est la même et la phase vaut φ × 500 nm / λ, si bien que r₀ croît comme λ^(6/5) (Roddier 1981).  Le vent le déplace
d'un bloc (turbulence gelée de Taylor) : partie FFT périodique, lue avec interpolation linéaire, et sous-harmoniques
calculées exactement au point déplacé.

Pose courte : |TF(t e^(iφ))|² (FFT de pupille.py, grille de 512, élaguée), normalisée au pic de la même pupille sans
turbulence : son maximum est le rapport de Strehl instantané.  Pose longue théorique (Fried 1966, Roddier 1981) : FTM
du télescope × exp(−3,44 (λ f / r₀)^(5/3)), transformée de Hankel ; sa largeur à mi-hauteur tend vers 0,976 λ / r₀ pour
D ≫ r₀ (« 0,98 λ / r₀ ») et la tache d'Airy pour D ≪ r₀.  Temps de cohérence τ₀ = 0,314 r₀ / v (Roddier 1981).

Tirages : générateur de Park et Miller de pupille.py (Box-Muller, un tirage sur deux), vectorisé par sauts ; mêmes
nombres en Python et en TypeScript."""
from __future__ import annotations

import math

import numpy as np

from . import pupille as P

SEC_PAR_RAD = 648_000.0 / math.pi
N = 512                       # grille de l'écran et de la FFT de l'image
LAMBDA_REF = 0.5              # µm : longueur d'onde où r₀ est donné
COEF_D = 2.0 * (24.0 / 5.0 * math.gamma(6.0 / 5.0)) ** (5.0 / 6.0)          # 6,883 9 (Fried 1966)
C_SPECTRE = math.gamma(11.0 / 6.0) ** 2 * (24.0 / 5.0 * math.gamma(6.0 / 5.0)) ** (5.0 / 6.0) \
    / (2.0 * math.pi ** (11.0 / 3.0))                                          # 0,022 90 (Noll 1976 : 0,023)
COEF_FTM = COEF_D / 2.0       # 3,44 : FTM de pose longue exp(−3,44 (λf / r₀)^(5/3))
FWHM_SEEING = 0.9759          # largeur à mi-hauteur de la pose longue pour D ≫ r₀, en λ / r₀ (SageMath : 0,975 9)
COEF_TAU0 = 0.314             # τ₀ = 0,314 r₀ / v (Roddier 1981)
N_SOUS = 5                    # niveaux de sous-harmoniques (Δf/3 … Δf/243)
RALENTI = 0.02                # 1 s de l'animation = 20 ms de temps simulé


# ------------------------------------------------------------------ tirages
_SAUT = 4096
_MOD = 2_147_483_647
_PUISSANCES = None


def _puissances():
    global _PUISSANCES
    if _PUISSANCES is None:
        out, p = np.empty(_SAUT, dtype=np.int64), 1
        for k in range(_SAUT):
            p = p * 16807 % _MOD
            out[k] = p
        _PUISSANCES = out
    return _PUISSANCES


def uniformes(graine: int, n: int) -> np.ndarray:
    """Les n premiers tirages de P.Aleatoire(graine), calculés par blocs : x_(k) = 16807^k x₀ mod (2³¹ − 1)."""
    a = _puissances()
    x = graine % _MOD or 1
    out = np.empty(n, dtype=np.int64)
    for s in range(0, n, _SAUT):
        b = (a * x) % _MOD
        m = min(_SAUT, n - s)
        out[s:s + m] = b[:m]
        x = int(b[-1])
    return out / float(_MOD)


def normales(graine: int, n: int) -> np.ndarray:
    """Les n premiers P.Aleatoire(graine).gauss() (Box-Muller, cosinus seul)."""
    u = uniformes(graine, 2 * n)
    return np.sqrt(-2.0 * np.log(u[0::2])) * np.cos(2.0 * math.pi * u[1::2])


def frequences(n: int = N) -> np.ndarray:
    """Indices de fréquence dans l'ordre de la FFT : 0, 1, …, n/2 − 1, −n/2, …, −1."""
    k = np.arange(n)
    return np.where(k < n // 2, k, k - n).astype(float)


def spectre(f, r0: float):
    """Densité spectrale de Kolmogorov de la phase (rad² m²) à 500 nm ; 0 en f = 0."""
    f = np.asarray(f, dtype=float)
    out = np.zeros_like(f)
    nz = f > 0
    out[nz] = C_SPECTRE * r0 ** (-5.0 / 3.0) * f[nz] ** (-11.0 / 3.0)
    return out


_BASES: dict = {}


def base_ecran(graine: int, n: int = N):
    """Écran « réduit » d'une graine, le même pour tous les r₀ et tous les pas (Kolmogorov n'a pas d'échelle) :
    H = Re FFT[(a + ib) |k|^(−11/6)] (k : indices de fréquence) et les sous-harmoniques (uₓ, u_y en cycles par case,
    (a + ib) 3^(5p/6) |(i, j)|^(−11/6)).  L'écran vaut K × ceci, K = √C (r₀ Δf)^(−5/6) : changer r₀, D ou λ ne
    demande aucune nouvelle FFT.  Les deux dernières graines servies sont gardées."""
    cle = (graine, n)
    if cle in _BASES:
        return _BASES[cle]
    g = normales(graine, 2 * n * n + 2 * 8 * N_SOUS)
    k = frequences(n)
    KX, KY = np.meshgrid(k, k)
    kk = np.hypot(KX, KY)
    a = np.zeros_like(kk)
    a[kk > 0] = kk[kk > 0] ** (-11.0 / 6.0)
    H = np.fft.fft2((g[0:2 * n * n:2] + 1j * g[1:2 * n * n:2]).reshape(n, n) * a).real
    modes = []
    o = 2 * n * n
    for p in range(1, N_SOUS + 1):
        for iy in (-1, 0, 1):
            for ix in (-1, 0, 1):
                if ix == 0 and iy == 0:
                    continue
                amp = 3.0 ** (5.0 * p / 6.0) * math.hypot(ix, iy) ** (-11.0 / 6.0)
                modes.append((ix / (n * 3.0 ** p), iy / (n * 3.0 ** p), complex(g[o], g[o + 1]) * amp))
                o += 2
    if len(_BASES) >= 2:
        _BASES.pop(next(iter(_BASES)))
    _BASES[cle] = (H, modes)
    return _BASES[cle]


class Ecran:
    """Écran de phase de Kolmogorov (rad à 500 nm) : n × n cases de dx mètres, r₀ (m, à 500 nm), graine."""

    def __init__(self, graine: int, r0: float, dx: float, n: int = N):
        self.graine, self.r0, self.dx, self.n = graine, r0, dx, n
        self.H, modes = base_ecran(graine, n)
        self.K = math.sqrt(C_SPECTRE) * (r0 / (n * dx)) ** (-5.0 / 6.0)
        # sous-harmoniques : fréquences en cycles par mètre, amplitudes en radians
        self.modes = [(ux / dx, uy / dx, c * self.K) for ux, uy, c in modes]

    @property
    def haut(self) -> np.ndarray:
        """Partie FFT de l'écran (n × n, rad à 500 nm)."""
        return self.K * self.H

    def bas(self, x, y) -> np.ndarray:
        """Partie des sous-harmoniques aux points (x[j], y[i]) : tableau len(y) × len(x)."""
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        fx = np.array([m[0] for m in self.modes])
        fy = np.array([m[1] for m in self.modes])
        c = np.array([m[2] for m in self.modes])
        # Re[c e^(−2iπ fx x) e^(−2iπ fy y)] = (a cos_y + b sin_y) cos_x + (b cos_y − a sin_y) sin_x, c = a + ib :
        # un seul produit de matrices réelles (len(y) × 2K) · (2K × len(x))
        ax, ay = 2.0 * math.pi * np.outer(fx, x), 2.0 * math.pi * np.outer(y, fy)
        cy, sy = np.cos(ay), np.sin(ay)
        gauche = np.hstack([cy * c.real + sy * c.imag, cy * c.imag - sy * c.real])
        droite = np.vstack([np.cos(ax), np.sin(ax)])
        # par blocs de 32 lignes : sous ce seuil, la bibliothèque d'algèbre linéaire reste sur un seul fil (un produit
        # 258 × 80 × 258 d'un coup réveille tous les fils : 10 ms au lieu de 0,2 sur une machine chargée)
        return np.vstack([gauche[i:i + 32] @ droite for i in range(0, gauche.shape[0], 32)]) \
            if gauche.shape[0] else np.zeros((0, droite.shape[1]))

    def phase(self, x0: float, y0: float, m: int) -> np.ndarray:
        """Phase (rad à 500 nm) sur m × m points espacés de dx, le premier en (x0, y0) mètres (ligne = y)."""
        n, dx = self.n, self.dx
        u, v = x0 / dx, y0 / dx
        j0, i0 = math.floor(u), math.floor(v)
        fu, fv = u - j0, v - i0
        J = (j0 + np.arange(m + 1)) % n
        I = (i0 + np.arange(m + 1)) % n
        h = self.K * self.H[np.ix_(I, J)]
        haut = ((1 - fv) * ((1 - fu) * h[:-1, :-1] + fu * h[:-1, 1:]) + fv * ((1 - fu) * h[1:, :-1] + fu * h[1:, 1:]))
        xs = x0 + dx * np.arange(m)
        ys = y0 + dx * np.arange(m)
        return haut + self.bas(xs, ys)

    def complet(self) -> np.ndarray:
        """L'écran entier (n × n), sans déplacement : partie FFT + sous-harmoniques."""
        v = self.dx * np.arange(self.n)
        return self.haut + self.bas(v, v)


def structure(phi, decalages) -> list:
    """Fonction de structure mesurée le long de x : ⟨(φ(x + r) − φ(x))²⟩ pour chaque décalage (en cases), sur tout
    l'écran (périodique pour la partie FFT : on n'utilise que les paires qui ne passent pas le bord)."""
    out = []
    for d in decalages:
        d = int(d)
        diff = phi[:, d:] - phi[:, :-d]
        out.append(float(np.mean(diff * diff)))
    return out


# ------------------------------------------------------------------ télescope et échantillonnage
def r0_lambda(r0_500: float, lam_um: float) -> float:
    """r₀ (m) à la longueur d'onde λ : r₀ ∝ λ^(6/5)."""
    return r0_500 * (lam_um / LAMBDA_REF) ** 1.2


def pas_pupille(d: float, r0l: float) -> float:
    """Pas (m) de la pupille et de l'écran : r₀/4 (quatre cases par r₀, champ de l'image de 4 λ/r₀), au moins 32 cases
    sur le diamètre (tache d'Airy bien dessinée), au plus 256 (l'image reste échantillonnée à λ/2D)."""
    dx = min(r0l / 4.0, d / 32.0)
    return max(dx, d / 256.0)


def disque(d: float, dx: float) -> np.ndarray:
    """Transmission d'un disque de diamètre d échantillonné au pas dx (bords adoucis), m × m cases."""
    m = int(math.ceil(d / dx - 1e-9)) + 2
    v = (np.arange(m) - (m - 1) / 2.0) * dx
    X, Y = np.meshgrid(v, v)
    return np.clip(0.5 + (d / 2.0 - np.hypot(X, Y)) / dx, 0.0, 1.0)


def demi_image(d: float, r0l: float, dx: float, n: int = N) -> int:
    """Demi-côté (cases) de l'image calculée : ± 2,5 λ/r₀ et ± 6 λ/D, dans la limite de la grille."""
    ld = n * dx / d                   # λ/D en cases
    lr = n * dx / r0l                 # λ/r₀ en cases
    return int(min(n // 2, math.ceil(max(2.5 * lr, 6.0 * ld))))


def champ_tronque(r0l: float, dx: float, n: int = N) -> bool:
    """Vrai si l'image ne couvre pas ± 2 λ/r₀ (D/r₀ > 64 : 256 cases sur le diamètre ne suffisent plus)."""
    return 2.0 * n * dx / r0l > (n // 2) * 1.001


class Simulation:
    """Télescope de diamètre d (m) derrière l'écran de r₀ (m, à 500 nm), à la longueur d'onde λ (µm), vent v (m/s)."""

    def __init__(self, d: float, r0_500: float, lam_um: float, graine: int = 1, vent: float = 10.0):
        self.d, self.r0, self.lam, self.vent = d, r0_500, lam_um, vent
        self.r0l = r0_lambda(r0_500, lam_um)
        self.dx = pas_pupille(d, self.r0l)
        self.t = disque(d, self.dx)
        self.m = self.t.shape[0]
        self.somme_t = float(self.t.sum())
        self.demi = demi_image(d, self.r0l, self.dx)
        self.ecran = Ecran(graine, r0_500, self.dx)

    @property
    def pixel_sec(self) -> float:
        """Case de l'image (″) : λ / (N dx)."""
        return self.lam * 1e-6 / (N * self.dx) * SEC_PAR_RAD

    def phase(self, temps: float = 0.0) -> np.ndarray:
        """Phase (rad à λ) sur la pupille au temps donné (s) : l'écran a avancé de v·t selon x. La dernière est gardée
        (le panneau du front d'onde et la pose courte la demandent pour le même instant)."""
        cle = (self.vent, temps)
        if getattr(self, '_phase', None) is None or self._phase[0] != cle:
            self._phase = (cle, self.ecran.phase(-self.vent * temps, 0.0, self.m) * (LAMBDA_REF / self.lam))
        return self._phase[1]

    def pose_courte(self, temps: float = 0.0) -> np.ndarray:
        """Image instantanée (2 demi × 2 demi), 1 = pic sans turbulence (son maximum : Strehl instantané)."""
        E = self.t * np.exp(1j * self.phase(temps))
        F = P.champ_focal(E, self.demi, N)
        return (F.real ** 2 + F.imag ** 2) / (self.somme_t ** 2)

    def diffraction(self) -> np.ndarray:
        """Image de la même pupille sans turbulence."""
        F = P.champ_focal(self.t.astype(complex), self.demi, N)
        return (F.real ** 2 + F.imag ** 2) / (self.somme_t ** 2)


# ------------------------------------------------------------------ pose longue théorique
def j0(x):
    """Fonction de Bessel J₀ (Numerical Recipes, bessj0), sur un tableau."""
    x = np.asarray(x, dtype=float)
    ax = np.abs(x)
    y = x * x
    a1 = 57568490574.0 + y * (-13362590354.0 + y * (651619640.7 + y * (-11214424.18 + y * (77392.33017
                                                                                          + y * -184.9052456))))
    a2 = 57568490411.0 + y * (1029532985.0 + y * (9494680.718 + y * (59272.64853 + y * (267.8532712 + y))))
    petit = a1 / a2
    z = 8.0 / np.maximum(ax, 8.0)
    yy = z * z
    xx = np.maximum(ax, 8.0) - 0.785398164
    b1 = 1.0 + yy * (-0.1098628627e-2 + yy * (0.2734510407e-4 + yy * (-0.2073370639e-5 + yy * 0.2093887211e-6)))
    b2 = -0.1562499995e-1 + yy * (0.1430488765e-3 + yy * (-0.6911147651e-5 + yy * (0.7621095161e-6
                                                                                   - yy * 0.934935152e-7)))
    grand = np.sqrt(0.636619772 / np.maximum(ax, 8.0)) * (np.cos(xx) * b1 - z * np.sin(xx) * b2)
    return np.where(ax < 8.0, petit, grand)


def ftm_telescope(nu):
    """FTM d'une pupille circulaire pleine, ν = f / (D/λ) : (2/π)(acos ν − ν √(1 − ν²))."""
    nu = np.clip(np.asarray(nu, dtype=float), 0.0, 1.0)
    return 2.0 / math.pi * (np.arccos(nu) - nu * np.sqrt(1.0 - nu * nu))


N_HANKEL = 600


def pose_longue(theta, d_sur_r0: float):
    """Profil de la pose longue (1 = pic de la tache d'Airy) à θ exprimé en λ/D : 8 ∫₀¹ T(u) A(u) J₀(2π u θ) u du,
    A(u) = exp(−3,44 (u D/r₀)^(5/3)) (trapèzes sur N_HANKEL points, jusqu'où A tombe sous 10⁻¹⁸)."""
    th = np.atleast_1d(np.asarray(theta, dtype=float))
    umax = 1.0 if d_sur_r0 <= 4.5 else 4.5 / d_sur_r0
    u = np.linspace(0.0, umax, N_HANKEL + 1)
    w = ftm_telescope(u) * np.exp(-COEF_FTM * (u * d_sur_r0) ** (5.0 / 3.0)) * u
    w[0] *= 0.5
    w[-1] *= 0.5
    h = umax / N_HANKEL
    out = 8.0 * h * (j0(2.0 * math.pi * np.outer(th, u)) @ w)
    return out if np.ndim(theta) else float(out[0])


def fwhm_pose_longue(d_sur_r0: float) -> float:
    """Largeur à mi-hauteur de la pose longue théorique, en λ/D (dichotomie)."""
    i0 = pose_longue(0.0, d_sur_r0)
    a, b = 0.0, 0.6 + 1.2 * max(1.0, d_sur_r0)
    for _ in range(44):
        m = 0.5 * (a + b)
        if pose_longue(m, d_sur_r0) > 0.5 * i0:
            a = m
        else:
            b = m
    return a + b                       # 2 × (a + b)/2


_ANNEAUX: dict = {}


def profil_moyen(image) -> list:
    """Profil moyen sur des anneaux d'une case (comme pupille.moyenne_azimutale, mêmes nombres), indices des
    anneaux gardés pour chaque taille d'image : [(rayon en cases, intensité moyenne)]."""
    a = np.asarray(image)
    demi = a.shape[0] // 2
    if demi not in _ANNEAUX:
        v = np.arange(2 * demi) - demi
        k = np.floor(np.hypot(*np.meshgrid(v, v)) + 0.5).astype(int).ravel()
        _ANNEAUX[demi] = (k, np.bincount(k))
    k, nb = _ANNEAUX[demi]
    somme = np.bincount(k, weights=a.ravel())
    return [(float(r), float(somme[r] / nb[r])) for r in range(min(demi, len(nb))) if nb[r] > 0]


def fwhm_mesuree(image) -> float:
    """Largeur à mi-hauteur (cases) du profil moyen (anneaux d'une case) d'une image centrée ; 0 si indéfinie."""
    prof = profil_moyen(image)
    if not prof or prof[0][1] <= 0:
        return 0.0
    moitie = 0.5 * prof[0][1]
    for (r1, v1), (r2, v2) in zip(prof, prof[1:]):
        if v2 <= moitie < v1:
            return 2.0 * (r1 + (v1 - moitie) / (v1 - v2) * (r2 - r1))
    return 0.0


def tau0_ms(r0l: float, vent: float) -> float:
    """Temps de cohérence (ms) : 0,314 r₀ / v."""
    return 1000.0 * COEF_TAU0 * r0l / vent if vent > 0 else math.inf

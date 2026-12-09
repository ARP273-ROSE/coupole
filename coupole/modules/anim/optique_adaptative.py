"""Optique adaptative et étoile laser : boucle analyseur de Shack-Hartmann → calcul → miroir déformable, appliquée à
l'écran de Kolmogorov de « Seeing contre diffraction » (sans Qt, jumeau de ``src/calc/optique_adaptative.ts`` de
Coupole Web).

Modèle simulé (hypothèses signalées à l'écran et dans NOTICE) :
- une seule couche turbulente, figée (Taylor), à l'altitude h, poussée par le vent v (``turbulence.Ecran``) ;
- l'analyseur mesure sans bruit ni repliement ; le calcul reconstruit exactement la partie « basse » du front d'onde ;
- le miroir déformable à n × n actionneurs au pas d = D/n corrige toutes les fréquences spatiales |f| ≤ 1/(2d)
  (filtre idéal, disque de rayon 1/(2d) : partie FFT de l'écran filtrée ; les sous-harmoniques, toutes plus basses que
  1/(2d), sont corrigées entièrement) et rien au-delà ;
- la correction appliquée à l'instant t est celle mesurée à t − τ, τ = 1/f (une période de boucle) ;
- étoile guide naturelle à θ de la cible : elle sonde la couche décalée de θ·h ;
- étoile laser au-dessus de la pupille, dans la couche de sodium à H = 90 km : elle sonde la couche sur un cône, donc
  une empreinte réduite d'un facteur 1 − h/H (effet de cône) ; le basculement (tip-tilt) qu'elle mesure n'a pas de
  sens (le faisceau montant traverse la même turbulence) : il est retiré, et repris d'une étoile naturelle à θ (ou
  laissé tel quel si l'on n'en a pas).

Modèle classique (bilan d'erreur, comparé à la simulation) :
- fitting σ² = 0,28 (d/r₀)^(5/3) (miroir continu : Hardy 1998, p. 196) ; le filtre idéal circulaire donne
  2π (3/5) C 2^(5/3) = 0,274 (C : constante de Noll 1976, ``turbulence.C_SPECTRE`` ; vérifié sous SageMath) ;
- temporel σ² = (τ/τ₀)^(5/3), τ₀ = 0,314 r₀/v (Fried 1990 ; Roddier 1999) ;
- anisoplanétisme σ² = (θ/θ₀)^(5/3), θ₀ = 0,314 r₀/h (Fried 1982 ; une couche à h) ;
- Strehl ≈ exp(−σ²) (loi de Maréchal étendue).
Tous ces σ² varient comme λ⁻² (r₀ ∝ λ^(6/5)) : la correction est meilleure dans l'infrarouge.
"""
from __future__ import annotations

import math

import numpy as np

from . import pupille as P, turbulence as T

N = T.N
SEC_PAR_RAD = T.SEC_PAR_RAD
H_SODIUM = 90_000.0           # m : altitude moyenne de la couche de sodium (cours, III.27 ; épaisseur ≈ 10 km)
A_HARDY = 0.28                # fitting σ² = 0,28 (d/r₀)^(5/3), miroir continu (Hardy 1998, p. 196)
A_FILTRE = 2.0 * math.pi * 0.6 * T.C_SPECTRE * 2.0 ** (5.0 / 3.0)       # 0,274 1 : filtre idéal circulaire
COEF_THETA0 = 0.314           # θ₀ = 0,314 r₀ / h (Fried 1982)
COEF_TAU0 = T.COEF_TAU0       # τ₀ = 0,314 r₀ / v
N_ACT_MAX = 40
GUIDES = ('naturelle', 'laser')


def pas_oa(d: float, r0l: float) -> float:
    """Pas (m) de la pupille : r₀/4, au moins 128 cases sur le diamètre (≥ 3,2 cases par actionneur à 40 × 40), au
    plus 256."""
    return max(min(r0l / 4.0, d / 128.0), d / 256.0)


def coupure(n_act: int, d: float, dx: float, n: int = N) -> float:
    """Fréquence de coupure 1/(2 d_act) en indices de la grille FFT (Δf = 1/(n dx))."""
    return n_act / (2.0 * d) * n * dx


_BASSES: dict = {}


def base_basse(graine: int, kc2: int, n: int = N) -> np.ndarray:
    """Partie FFT réduite de l'écran, filtrée : Re FFT[(a + ib)|k|^(−11/6) · 1(kₓ² + k_y² ≤ kc2)].  Comme H = Re FFT[c]
    et que le masque est symétrique (k ↔ −k), c'est ifft2(fft2(H) · masque) : pas besoin de garder c.  Les deux
    dernières sont gardées."""
    cle = (graine, kc2, n)
    if cle in _BASSES:
        return _BASSES[cle]
    H, _ = T.base_ecran(graine, n)
    k = T.frequences(n)
    KX, KY = np.meshgrid(k, k)
    F = np.fft.fft2(H)
    F[KX * KX + KY * KY > kc2] = 0.0
    out = np.fft.ifft2(F).real
    if len(_BASSES) >= 2:
        _BASSES.pop(next(iter(_BASSES)))
    _BASSES[cle] = out
    return out


def echantillon(ecran: T.Ecran, Hg: np.ndarray, xs, ys) -> np.ndarray:
    """K · Hg interpolé (bilinéaire, périodique) aux points (xs[j], ys[i]) en mètres, plus les sous-harmoniques :
    tableau len(ys) × len(xs), rad à 500 nm."""
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    n, dx = ecran.n, ecran.dx
    u, v = xs / dx, ys / dx
    j0, i0 = np.floor(u), np.floor(v)
    fu, fv = u - j0, v - i0
    J0, I0 = j0.astype(np.int64) % n, i0.astype(np.int64) % n
    J1, I1 = (J0 + 1) % n, (I0 + 1) % n
    fu = fu[None, :]
    fv = fv[:, None]
    haut = (1 - fv) * ((1 - fu) * Hg[np.ix_(I0, J0)] + fu * Hg[np.ix_(I0, J1)]) \
        + fv * ((1 - fu) * Hg[np.ix_(I1, J0)] + fu * Hg[np.ix_(I1, J1)])
    return ecran.K * haut + ecran.bas(xs, ys)


def plan(w, t, X, Y):
    """Plan a + b x + c y ajusté à w par moindres carrés pondérés par t (équations normales, règle de Cramer)."""
    s0, sx, sy = float(np.sum(t)), float(np.sum(t * X)), float(np.sum(t * Y))
    sxx, syy, sxy = float(np.sum(t * X * X)), float(np.sum(t * Y * Y)), float(np.sum(t * X * Y))
    sw, swx, swy = float(np.sum(t * w)), float(np.sum(t * w * X)), float(np.sum(t * w * Y))
    return resoudre3(s0, sx, sy, sxx, syy, sxy, sw, swx, swy)


def resoudre3(s0, sx, sy, sxx, syy, sxy, sw, swx, swy):
    """[[s0 sx sy] [sx sxx sxy] [sy sxy syy]] (a b c) = (sw swx swy) ; (0, 0, 0) si le système est singulier."""
    det = s0 * (sxx * syy - sxy * sxy) - sx * (sx * syy - sxy * sy) + sy * (sx * sxy - sxx * sy)
    if abs(det) < 1e-300:
        return 0.0, 0.0, 0.0
    a = (sw * (sxx * syy - sxy * sxy) - sx * (swx * syy - sxy * swy) + sy * (swx * sxy - sxx * swy)) / det
    b = (s0 * (swx * syy - sxy * swy) - sw * (sx * syy - sxy * sy) + sy * (sx * swy - swx * sy)) / det
    c = (s0 * (sxx * swy - swx * sxy) - sx * (sx * swy - swx * sy) + sw * (sx * sxy - sxx * sy)) / det
    return a, b, c


def variance(w, t) -> float:
    """Variance pondérée par t (piston retiré)."""
    s = float(np.sum(t))
    if s <= 0:
        return 0.0
    moy = float(np.sum(t * w)) / s
    return float(np.sum(t * (w - moy) ** 2)) / s


def recouvrement(r1: float, r2: float, s: float) -> float:
    """Aire commune de deux disques (rayons r1, r2, centres à s), rapportée à l'aire du premier."""
    if r1 <= 0:
        return 0.0
    if s >= r1 + r2:
        return 0.0
    if s <= abs(r1 - r2):
        return min(1.0, (min(r1, r2) / r1) ** 2)
    a1 = r1 * r1 * math.acos((s * s + r1 * r1 - r2 * r2) / (2 * s * r1))
    a2 = r2 * r2 * math.acos((s * s + r2 * r2 - r1 * r1) / (2 * s * r2))
    a3 = 0.5 * math.sqrt(max(0.0, (-s + r1 + r2) * (s + r1 - r2) * (s - r1 + r2) * (s + r1 + r2)))
    return (a1 + a2 - a3) / (math.pi * r1 * r1)


def theta0_sec(r0l: float, h: float) -> float:
    """Angle isoplanétique (″) d'une couche à h mètres : 0,314 r₀ / h."""
    return COEF_THETA0 * r0l / h * SEC_PAR_RAD if h > 0 else math.inf


def modele(d: float, r0l: float, n_act: int, f_boucle: float, vent: float, theta_sec: float, h: float,
           guide: str = 'naturelle') -> dict:
    """Bilan classique (rad² à la longueur d'onde de r0l) : fitting, temporel, anisoplanétique (étoile naturelle
    seulement : avec le laser, l'effet de cône et le tip-tilt ne sont que simulés), total, Strehl exp(−σ²)."""
    fit = A_HARDY * (d / n_act / r0l) ** (5.0 / 3.0)
    tau0 = COEF_TAU0 * r0l / vent if vent > 0 else math.inf
    temp = (1.0 / f_boucle / tau0) ** (5.0 / 3.0) if vent > 0 else 0.0
    th0 = theta0_sec(r0l, h)
    aniso = (theta_sec / th0) ** (5.0 / 3.0) if guide == 'naturelle' else None
    total = fit + temp + (aniso or 0.0)
    return {'fitting': fit, 'temporel': temp, 'aniso': aniso, 'total': total, 'strehl': math.exp(-total),
            'tau0_ms': 1000.0 * tau0, 'theta0_sec': th0}


def strehl_lambda(total: float, lam: float, lams) -> list:
    """Strehl du modèle aux longueurs d'onde lams (µm), le σ² total valant `total` à lam : σ² ∝ λ⁻²."""
    return [math.exp(-total * (lam / x) ** 2) for x in lams]


class Systeme:
    """Télescope de diamètre d (m) avec optique adaptative : r₀ (m, à 500 nm), λ (µm), n × n actionneurs, fréquence de
    boucle (Hz), vent (m/s), étoile guide à θ (″), couche à h (m), guide 'naturelle' ou 'laser', tip-tilt pris sur
    une étoile naturelle (laser seulement), graine de l'écran."""

    def __init__(self, d: float, r0_500: float, lam: float, n_act: int = 20, f_boucle: float = 1000.0,
                 vent: float = 10.0, theta_sec: float = 0.0, h: float = 3000.0, guide: str = 'naturelle',
                 tt_naturel: bool = True, graine: int = 1):
        self.d, self.r0, self.lam, self.n_act = d, r0_500, lam, int(n_act)
        self.f_boucle, self.vent, self.theta_sec, self.h = f_boucle, vent, theta_sec, h
        self.guide, self.tt_naturel = guide, tt_naturel
        self.r0l = T.r0_lambda(r0_500, lam)
        self.dx = pas_oa(d, self.r0l)
        self.t = T.disque(d, self.dx)
        self.m = self.t.shape[0]
        self.somme_t = float(self.t.sum())
        self.demi = T.demi_image(d, self.r0l, self.dx)
        self.ecran = T.Ecran(graine, r0_500, self.dx)
        self.kc = coupure(self.n_act, d, self.dx)
        self.kc2 = int(math.floor(self.kc * self.kc + 1e-9))
        self.Hb = base_basse(graine, self.kc2)
        self.c = (self.m - 1) / 2.0 * self.dx
        self.xr = np.arange(self.m) * self.dx - self.c
        self.X, self.Y = np.meshgrid(self.xr, self.xr)
        self.alpha = 1.0 - h / H_SODIUM
        self.retard = 1.0 / f_boucle
        self.decal = theta_sec / SEC_PAR_RAD * h
        self.k = T.LAMBDA_REF / lam
        self._memo = {}

    def _garde(self, nom, temps, calcul):
        c = self._memo.get(nom)
        if c is None or c[0] != temps:
            c = (temps, calcul())
            self._memo[nom] = c
        return c[1]

    @property
    def pixel_sec(self) -> float:
        return self.lam * 1e-6 / (N * self.dx) * SEC_PAR_RAD

    @property
    def pas_act(self) -> float:
        return self.d / self.n_act

    # ------------------------------------------------------------ fronts d'onde (rad à λ)
    def phase(self, temps: float = 0.0) -> np.ndarray:
        """Front d'onde de la cible (sur l'axe)."""
        return self._garde('phase', temps, lambda: self.ecran.phase(-self.vent * temps, 0.0, self.m) * self.k)

    def mesure(self, temps: float = 0.0) -> np.ndarray:
        """Front d'onde vu par l'analyseur : étoile naturelle (couche décalée de θh) ou étoile laser (cône)."""
        def calcul():
            x0 = -self.vent * temps
            if self.guide == 'laser':
                a = self.alpha
                return echantillon(self.ecran, self.ecran.H, x0 + self.c + a * self.xr, self.c + a * self.xr) * self.k
            return self.ecran.phase(x0, self.decal, self.m) * self.k
        return self._garde('mesure', temps, calcul)

    def correction(self, temps: float = 0.0) -> np.ndarray:
        """Forme du miroir déformable à l'instant t : partie basse du front d'onde mesuré à t − τ (piston retiré)."""
        def calcul():
            x0 = -self.vent * (temps - self.retard)
            ix = x0 + np.arange(self.m) * self.dx
            iy = self.decal + np.arange(self.m) * self.dx
            if self.guide == 'laser':
                a = self.alpha
                w = echantillon(self.ecran, self.Hb, x0 + self.c + a * self.xr, self.c + a * self.xr) * self.k
                _, b, c = plan(w, self.t, self.X, self.Y)
                w = w - b * self.X - c * self.Y
                if self.tt_naturel:
                    ng = echantillon(self.ecran, self.Hb, ix, iy) * self.k
                    _, b, c = plan(ng, self.t, self.X, self.Y)
                    w = w + b * self.X + c * self.Y
            else:
                w = echantillon(self.ecran, self.Hb, ix, iy) * self.k
            return w - float(np.sum(self.t * w)) / self.somme_t
        return self._garde('correction', temps, calcul)

    def residu(self, temps: float = 0.0) -> np.ndarray:
        def calcul():
            r = self.phase(temps) - self.correction(temps)
            return r - float(np.sum(self.t * r)) / self.somme_t
        return self._garde('residu', temps, calcul)

    # ------------------------------------------------------------ analyseur de Shack-Hartmann
    def sous_pupilles(self):
        """Étiquette (0 … n² − 1) de la sous-pupille de chaque case et masque des sous-pupilles éclairées à 50 %."""
        if getattr(self, '_sp', None) is None:
            n = self.n_act
            p = np.clip(np.floor((self.xr + self.d / 2.0) / self.pas_act), 0, n - 1).astype(np.int64)
            lab = (p[:, None] * n + p[None, :]).ravel()
            s0 = np.bincount(lab, weights=self.t.ravel(), minlength=n * n)
            plein = (self.pas_act / self.dx) ** 2
            self._sp = (lab, s0 >= 0.5 * plein)
        return self._sp

    def pentes(self, temps: float = 0.0):
        """Pentes moyennes (rad/m à λ) du front d'onde mesuré dans chaque sous-pupille éclairée (plan ajusté) :
        [(centre x, centre y, pente x, pente y)] ; déplacement de la tache = pente × λ/(2π) (radians)."""
        def calcul():
            lab, ok = self.sous_pupilles()
            n = self.n_act
            t, X, Y = self.t.ravel(), self.X.ravel(), self.Y.ravel()
            w = self.mesure(temps).ravel()
            b = lambda v: np.bincount(lab, weights=v, minlength=n * n)
            s0, sx, sy = b(t), b(t * X), b(t * Y)
            sxx, syy, sxy = b(t * X * X), b(t * Y * Y), b(t * X * Y)
            sw, swx, swy = b(t * w), b(t * w * X), b(t * w * Y)
            out = []
            for q in range(n * n):
                if not ok[q]:
                    continue
                _, gx, gy = resoudre3(s0[q], sx[q], sy[q], sxx[q], syy[q], sxy[q], sw[q], swx[q], swy[q])
                i, j = divmod(q, n)
                out.append((-self.d / 2.0 + (j + 0.5) * self.pas_act, -self.d / 2.0 + (i + 0.5) * self.pas_act,
                            float(gx), float(gy)))
            return out
        return self._garde('pentes', temps, calcul)

    # ------------------------------------------------------------ images
    def _image(self, phi) -> np.ndarray:
        F = P.champ_focal(self.t * np.exp(1j * phi), self.demi, N)
        return (F.real ** 2 + F.imag ** 2) / (self.somme_t ** 2)

    def image_sans(self, temps: float = 0.0) -> np.ndarray:
        """Pose courte sans optique adaptative (1 = pic sans turbulence)."""
        return self._garde('image_sans', temps, lambda: self._image(self.phase(temps)))

    def image_avec(self, temps: float = 0.0) -> np.ndarray:
        """Pose courte avec optique adaptative."""
        return self._garde('image_avec', temps, lambda: self._image(self.residu(temps)))

    def decalage_sec(self, image) -> float:
        """Distance (″) du pic de l'image au centre (premier maximum, ordre des lignes)."""
        k = int(np.argmax(image))
        i, j = divmod(k, image.shape[1])
        return math.hypot(i - self.demi, j - self.demi) * self.pixel_sec

    def modele(self) -> dict:
        return modele(self.d, self.r0l, self.n_act, self.f_boucle, self.vent, self.theta_sec, self.h, self.guide)

    def recouvrement(self) -> float:
        """Part de l'empreinte de la cible dans la couche que sonde l'étoile guide (laser : disque αD centré)."""
        r = self.d / 2.0
        if self.guide == 'laser':
            return recouvrement(r, self.alpha * r, 0.0)
        return recouvrement(r, r, abs(self.decal))

    def actionneurs(self) -> int:
        """Nombre de sous-pupilles éclairées (une par actionneur, hypothèse)."""
        return int(np.sum(self.sous_pupilles()[1]))

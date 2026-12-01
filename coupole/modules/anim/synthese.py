"""Synthèse d'ouverture : imagerie par interférométrie radio (sans Qt, jumeau de ``src/calc/synthese.ts`` de Coupole
Web).

Chaque couple d'antennes (une ligne de base, vecteur b entre les deux antennes) mesure une composante de Fourier de
l'image du ciel : la visibilité V(u, v), à la fréquence spatiale (u, v) = projection de b sur le plan du ciel, en
longueurs d'onde.  N antennes donnent N(N − 1)/2 bases, donc N(N − 1) points du plan (u, v) (chaque point et son
symétrique, puisque le ciel est réel).  La rotation de la Terre fait tourner les bases vues de la source : chaque
point décrit un arc d'ellipse (super-synthèse).

Bases : antennes en coordonnées locales (E vers l'est, N vers le nord, sol plat), converties en composantes
équatoriales (X vers H = 0 dans l'équateur, Y vers l'est, Z vers le pôle) à la latitude φ, puis projetées
(Thompson, Moran et Swenson, « Interferometry and Synthesis in Radio Astronomy », 3ᵉ éd., Springer, 2017) :

    X = −sin φ · N,    Y = E,    Z = cos φ · N
    u = sin H · X + cos H · Y
    v = −sin δ cos H · X + sin δ sin H · Y + cos δ · Z

(H angle horaire, δ déclinaison de la source), divisés par λ.  Pas de mesure quand la source est sous l'horizon :
sin h = sin φ sin δ + cos φ cos δ cos H > 0.

Image : grille de N_GRILLE × N_GRILLE pixels couvrant un champ de largeur F ; la grille (u, v) a donc un pas
Δu = 1/F (F en radians) et s'étend jusqu'à ±N_GRILLE/2 · Δu.  Chaque mesure tombe dans la case la plus proche
(« gridding » au plus proche voisin, sans fonction de convolution) ; les cases reçoivent un poids (naturel : nombre de
mesures ; uniforme : 1 par case occupée ; robuste de Briggs entre les deux).  Le « dirty beam » est la transformée de
Fourier inverse des poids (réponse à une source ponctuelle), la « dirty image » celle des poids × la transformée du
modèle (le modèle échantillonné aux seules cases mesurées).  CLEAN de Högbom en option.

Second montage, l'optique de Fourier : une image est la somme unique de réseaux de franges ; garder le centre du plan
de Fourier garde les grandes structures, garder l'extérieur garde les détails."""
from __future__ import annotations

import math

import numpy as np

from .diffraction import FWHM_AIRY, SEC_PAR_RAD, airy

N_GRILLE = 128                   # pixels de l'image (et cases du plan (u, v)) par côté
PAS_H = 0.1                      # pas des mesures en angle horaire (heures)
VITESSE_H = 1.5                  # heures d'angle horaire par seconde d'animation (à la vitesse 1)
PAUSE_FIN = 1.5                  # secondes d'arrêt à H₁ avant de repartir de H₀

# Réseaux proposés (positions en km, est puis nord)
RESEAUX = ('deux', 'trois', 'ligne', 'anneau', 'aleatoire', 'y_d', 'y_c', 'y_b', 'y_a')
# Y « façon VLA » : plus grande distance entre antennes de chaque configuration, d'après le NRAO (VLA Observational
# Status Summary) : D 1,03 km, C 3,4 km, B 11,1 km, A 36,4 km.  Bras à 120°, 9 antennes par bras écartées en
# r = R (k/9)^1,5 (stylisé : ce ne sont pas les vraies stations), R = Bₘₐₓ/√3 (distance entre deux bouts de bras).
Y_BMAX = {'y_d': 1.03, 'y_c': 3.4, 'y_b': 11.1, 'y_a': 36.4}
Y_PUISSANCE = 1.5
Y_PAR_BRAS = 9
LIGNE = (0.0, 0.1, 0.25, 0.45, 0.7, 1.0, 1.4, 1.9)     # réseau linéaire est-ouest (km), écarts croissants
ANNEAU = (8, 1.0)                                      # 8 antennes sur un cercle de 1 km de rayon
ALEATOIRE = (12, 1.0, 2026)                            # 12 antennes dans un disque de 1 km, graine
D_ANTENNE = 25.0                                       # diamètre des antennes par défaut (m), comme au VLA

MODELES = ('point', 'couple', 'disque', 'gaussienne', 'radiogalaxie', 'nebuleuse')
PONDERATIONS = ('naturelle', 'uniforme', 'robuste')
MASQUES = ('tout', 'centre', 'exterieur')


class Aleatoire:
    """Générateur de Park et Miller (16807 x mod 2³¹ − 1) : mêmes tirages en Python et en JavaScript."""
    M = 2_147_483_647

    def __init__(self, graine: int):
        self.x = graine % self.M or 1

    def __call__(self) -> float:
        self.x = (16807 * self.x) % self.M
        return self.x / self.M


# ------------------------------------------------------------------ réseaux d'antennes
def reseau(cle: str) -> list:
    """Positions (E, N) en km des antennes du réseau `cle`."""
    if cle == 'deux':
        return [(1.0, 0.0), (0.0, 0.0)]
    if cle == 'trois':
        return [(1.0, 0.0), (0.0, 0.0), (0.0, 0.5)]
    if cle == 'ligne':
        m = (LIGNE[0] + LIGNE[-1]) / 2.0
        return [(x - m, 0.0) for x in LIGNE]
    if cle == 'anneau':
        n, r = ANNEAU
        return [(r * math.sin(2.0 * math.pi * k / n), r * math.cos(2.0 * math.pi * k / n)) for k in range(n)]
    if cle == 'aleatoire':
        n, r, graine = ALEATOIRE
        g = Aleatoire(graine)
        out = []
        for _ in range(n):
            rr = r * math.sqrt(g())
            t = 2.0 * math.pi * g()
            out.append((rr * math.cos(t), rr * math.sin(t)))
        return out
    if cle in Y_BMAX:
        R = Y_BMAX[cle] / math.sqrt(3.0)
        out = []
        for az in (0.0, 120.0, 240.0):
            a = math.radians(az)
            for k in range(1, Y_PAR_BRAS + 1):
                r = R * (k / Y_PAR_BRAS) ** Y_PUISSANCE
                out.append((r * math.sin(a), r * math.cos(a)))
        return out
    raise KeyError(cle)


def n_bases(n: int) -> int:
    """Nombre de lignes de base de n antennes (tournoi de ping-pong) : n(n − 1)/2."""
    return n * (n - 1) // 2


def bases(antennes) -> list:
    """Vecteurs de base (dE, dN) en km, de l'antenne i vers l'antenne j (i < j)."""
    out = []
    for i in range(len(antennes)):
        for j in range(i + 1, len(antennes)):
            out.append((antennes[j][0] - antennes[i][0], antennes[j][1] - antennes[i][1]))
    return out


def longueurs(antennes) -> tuple[float, float]:
    """Plus courte et plus longue base au sol (km) ; (0, 0) sous deux antennes."""
    ls = [math.hypot(e, n) for e, n in bases(antennes)]
    return (min(ls), max(ls)) if ls else (0.0, 0.0)


def xyz(e: float, n: float, lat: float) -> tuple[float, float, float]:
    """Base locale (E, N, sol plat) → composantes équatoriales (X, Y, Z) à la latitude lat (degrés)."""
    p = math.radians(lat)
    return -math.sin(p) * n, e, math.cos(p) * n


def uv(X: float, Y: float, Z: float, h: float, dec: float) -> tuple[float, float]:
    """(u, v) dans les unités de (X, Y, Z), angle horaire h en heures, déclinaison en degrés."""
    H = math.radians(15.0 * h)
    d = math.radians(dec)
    sh, ch, sd, cd = math.sin(H), math.cos(H), math.sin(d), math.cos(d)
    return sh * X + ch * Y, -sd * ch * X + sd * sh * Y + cd * Z


def sin_hauteur(lat: float, dec: float, h: float) -> float:
    p, d, H = math.radians(lat), math.radians(dec), math.radians(15.0 * h)
    return math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(H)


def instants(h0: float, h1: float) -> list:
    """Angles horaires des mesures, de h0 à h1 au pas PAS_H (une seule mesure si h1 ≤ h0 : instantané)."""
    if h1 <= h0:
        return [h0]
    n = max(1, math.ceil((h1 - h0) / PAS_H - 1e-9))
    return [h0 + (h1 - h0) * k / n for k in range(n + 1)]


def kilo_lambda(km: float, lam_mm: float) -> float:
    """Longueur en km → nombre de milliers de longueurs d'onde (kλ) pour λ en mm."""
    return km * 1000.0 / lam_mm


def echantillons(antennes, lat: float, dec: float, h0: float, h1: float, lam_mm: float, h_fin=None):
    """Mesures (u, v) en kλ : (u, v) de forme (n_bases, n_instants), masque des mesures valides (source levée et,
    pendant l'animation, H ≤ h_fin), instants."""
    ts = instants(h0, h1)
    bs = bases(antennes)
    p, d = math.radians(lat), math.radians(dec)
    sd, cd = math.sin(d), math.cos(d)
    Hs = [math.radians(15.0 * t) for t in ts]
    sh = np.array([math.sin(H) for H in Hs])
    ch = np.array([math.cos(H) for H in Hs])
    X = np.array([-math.sin(p) * n for _, n in bs]).reshape(-1, 1)
    Y = np.array([e for e, _ in bs], dtype=float).reshape(-1, 1)
    Z = np.array([math.cos(p) * n for _, n in bs]).reshape(-1, 1)
    U = (sh[None, :] * X + ch[None, :] * Y) * 1000.0 / lam_mm
    V = (-sd * ch[None, :] * X + sd * sh[None, :] * Y + cd * Z) * 1000.0 / lam_mm
    ok_t = np.array([sin_hauteur(lat, dec, t) > 0.0 and (h_fin is None or t <= h_fin + 1e-9) for t in ts], dtype=bool)
    M = np.broadcast_to(ok_t[None, :], U.shape).copy()
    return U.reshape(len(bs), len(ts)), V.reshape(len(bs), len(ts)), M, ts


# ------------------------------------------------------------------ grille (u, v)
def pas_uv(champ_sec: float) -> float:
    """Pas de la grille (u, v) en kλ pour un champ de champ_sec secondes d'arc : 1/F."""
    return 1.0 / (champ_sec / SEC_PAR_RAD) / 1000.0


def case(x: float) -> int:
    """Case la plus proche (arrondi au demi supérieur, identique en JavaScript)."""
    return math.floor(x + 0.5)


def couverture(U, V, M, champ_sec: float, n: int = N_GRILLE):
    """Nombre de mesures par case (tableau n × n, ligne = v, colonne = u, centre n/2) et nombre de mesures (en
    comptant les symétriques) tombées hors de la grille."""
    du = pas_uv(champ_sec)
    c = n // 2
    C = np.zeros((n, n))
    q = np.floor(U[M] / du + 0.5).astype(int)
    p = np.floor(V[M] / du + 0.5).astype(int)
    dans = (np.abs(q) < c) & (np.abs(p) < c)
    np.add.at(C, (c + p[dans], c + q[dans]), 1.0)
    np.add.at(C, (c - p[dans], c - q[dans]), 1.0)
    return C, 2 * int((~dans).sum())


def poids(C, mode: str, robuste: float = 0.0):
    """Pondération des cases : naturelle (nombre de mesures), uniforme (1 par case occupée), robuste de Briggs
    (n / (1 + n f²), f² = (5 × 10^(−R))² / (Σn² / Σn)) : R = −2 ≈ uniforme, R = +2 ≈ naturelle."""
    if mode == 'uniforme':
        return (C > 0).astype(float)
    if mode == 'robuste':
        s1 = float(C.sum())
        if s1 <= 0.0:
            return C.copy()
        f2 = (5.0 * 10.0 ** (-robuste)) ** 2 / (float((C * C).sum()) / s1)
        return C / (1.0 + C * f2)
    return C.copy()


def fraction_couverte(C, rayon_cases: float) -> float:
    """Part des cases à moins de rayon_cases du centre qui ont au moins une mesure (0 à 1)."""
    n = C.shape[0]
    c = n // 2
    r = min(rayon_cases, c - 1)
    k = np.arange(n) - c
    d2 = k[:, None] ** 2 + k[None, :] ** 2
    dedans = d2 <= r * r
    tot = int(dedans.sum())
    return float(((C > 0) & dedans).sum()) / tot if tot else 0.0


# ------------------------------------------------------------------ transformées de Fourier (centre en n/2)
def tf(img):
    """Transformée directe, fréquence nulle en (n/2, n/2) : V = Σ I e^(−2iπ(px + qy)/n)."""
    return np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(img)))


def tf_inverse(V):
    """Somme inverse (partie réelle) Σ V e^(+2iπ(px + qy)/n), sans division par n²."""
    n = V.shape[0]
    return np.real(np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(V)))) * (n * n)


def faisceau(W):
    """« Dirty beam » : réponse à une source ponctuelle d'un jansky au centre (1 au centre)."""
    s = float(W.sum())
    return tf_inverse(W) / s if s > 0 else np.zeros_like(W)


def image_sale(W, Vm):
    """« Dirty image » (Jy par faisceau) : poids × visibilités du modèle, retransformés."""
    s = float(W.sum())
    return tf_inverse(W * Vm) / s if s > 0 else np.zeros(W.shape)


def _region(depart, admis, pas_ok=None):
    """Pixels de `admis` reliés à `depart` (4-voisinage) ; `pas_ok(direction)` restreint les pas (masques des pas
    permis vers le bas, le haut, la droite, la gauche).  Dilatations successives jusqu'à stabilité."""
    m0 = depart.copy()
    while True:
        m = m0.copy()
        if pas_ok is None:
            m[1:, :] |= m0[:-1, :]
            m[:-1, :] |= m0[1:, :]
            m[:, 1:] |= m0[:, :-1]
            m[:, :-1] |= m0[:, 1:]
        else:
            bas, haut, droite, gauche = pas_ok
            m[1:, :] |= m0[:-1, :] & bas
            m[:-1, :] |= m0[1:, :] & haut
            m[:, 1:] |= m0[:, :-1] & droite
            m[:, :-1] |= m0[:, 1:] & gauche
        m &= admis
        if (m == m0).all():
            return m0
        m0 = m


def lobe_principal(B):
    """Lobe principal du faisceau.  Rend (masque, borné, lobe secondaire le plus fort (fraction du pic), largeur à
    mi-hauteur équivalente en pixels) :
    - la moitié haute du lobe est la région au-dessus de la moitié du pic reliée au centre ; si elle touche le bord,
      le lobe n'est pas borné (des franges) ; sa largeur est le diamètre du disque de même aire ;
    - le lobe principal entier est la colline du pic jusqu'à ses premiers minima (pixels positifs atteints depuis le
      centre en descendant ou à niveau) ; le lobe secondaire le plus fort est le maximum du faisceau hors de lui."""
    n = B.shape[0]
    c = n // 2
    masque = np.zeros((n, n), dtype=bool)
    if B[c, c] <= 0.0:
        return masque, True, 0.0, 0.0
    masque[c, c] = True
    pic = float(B[c, c])
    moitie = _region(masque, B >= 0.5 * pic)
    borne = not (moitie[0, :].any() or moitie[-1, :].any() or moitie[:, 0].any() or moitie[:, -1].any())
    eps = 1e-9 * pic
    pas_ok = (B[1:, :] <= B[:-1, :] + eps, B[:-1, :] <= B[1:, :] + eps,
              B[:, 1:] <= B[:, :-1] + eps, B[:, :-1] <= B[:, 1:] + eps)
    colline = _region(masque, B > 0.0, pas_ok)
    dehors = B[~colline]
    second = float(dehors.max()) / pic if dehors.size else 0.0
    return colline, borne, max(0.0, second), 2.0 * math.sqrt(int(moitie.sum()) / math.pi)


def clean(D, B, gain: float = 0.1, niter: int = 100, seuil: float = 0.0):
    """CLEAN de Högbom : retire niter fois gain × le pic du résidu, multiplié par le faisceau centré sur le pic (le
    faisceau est périodique sur la grille : décalage circulaire exact).  Rend (composantes, résidu, itérations)."""
    n = D.shape[0]
    c = n // 2
    R = np.array(D, dtype=float)
    comp = np.zeros_like(R)
    pic0 = float(np.abs(R).max()) if R.size else 0.0
    k = 0
    for k in range(niter):
        idx = int(np.argmax(np.abs(R)))
        i, j = divmod(idx, n)
        val = float(R[i, j])
        if abs(val) <= seuil * pic0 or val == 0.0:
            return comp, R, k
        comp[i, j] += gain * val
        R -= gain * val * np.roll(B, (i - c, j - c), axis=(0, 1))
    return comp, R, niter if niter > 0 else 0


def gaussienne_centree(n: int, fwhm_px: float):
    """Gaussienne circulaire de pic 1 au centre (n/2, n/2), largeur à mi-hauteur en pixels."""
    c = n // 2
    s = max(fwhm_px, 1e-6) / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    k = np.arange(n) - c
    d2 = k[:, None] ** 2 + k[None, :] ** 2
    return np.exp(-d2 / (2.0 * s * s))


def convoluer(img, noyau):
    """Convolution circulaire par un noyau centré en (n/2, n/2)."""
    n = img.shape[0]
    return tf_inverse(tf(img) * tf(noyau)) / (n * n)


# ------------------------------------------------------------------ modèles de ciel (synthétiques, 1 Jy au total)
def _gauss(n, x0, y0, sx, sy, angle_deg, flux):
    """Gaussienne elliptique (position et largeurs en fractions du champ, angle depuis l'axe x), normalisée à flux."""
    c = n // 2
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    k = (np.arange(n) - c) / n
    x = k[None, :] - x0
    y = k[:, None] - y0
    xr = x * ca + y * sa
    yr = -x * sa + y * ca
    g = np.exp(-(xr * xr / (2.0 * sx * sx) + yr * yr / (2.0 * sy * sy)))
    s = float(g.sum())
    return g * (flux / s) if s > 0 else g


def modele(cle: str, n: int = N_GRILLE):
    """Image modèle (Jy par pixel, somme 1) ; colonne = x (vers l'est sur le ciel), ligne = y (vers le nord)."""
    c = n // 2
    img = np.zeros((n, n))
    if cle == 'point':
        img[c + 12, c - 12] = 1.0
    elif cle == 'couple':
        img[c + 6, c - 16] = 0.6
        img[c - 10, c + 14] = 0.4
    elif cle == 'disque':
        k = np.arange(n) - c
        d2 = k[:, None] ** 2 + k[None, :] ** 2
        r = 0.15 * n
        img = (d2 <= r * r).astype(float)
        img /= img.sum()
    elif cle == 'gaussienne':
        img = _gauss(n, 0.0, 0.0, 0.07, 0.07, 0.0, 1.0)
    elif cle == 'radiogalaxie':
        # noyau, deux jets (le jet plus brillant que le contre-jet), deux lobes et leurs points chauds (façon Cygnus A)
        a = 20.0
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        img[c, c] += 0.08
        for s, fj in ((1.0, 0.1), (-1.0, 0.06)):
            for m in range(1, 17):
                d = s * (0.03 + 0.015 * m)
                img += _gauss(n, d * ca, d * sa, 0.006, 0.006, 0.0, fj / 16.0)
            img += _gauss(n, s * 0.29 * ca, s * 0.29 * sa, 0.045, 0.028, a, 0.32 if s > 0 else 0.28)
            img += _gauss(n, s * 0.35 * ca, s * 0.35 * sa, 0.009, 0.009, 0.0, 0.10 if s > 0 else 0.06)
        img /= float(img.sum())
    elif cle == 'nebuleuse':
        img += _gauss(n, 0.03, -0.02, 0.17, 0.12, 30.0, 0.35)
        k = np.arange(n) - c
        x = k[None, :] / n - 0.0
        y = k[:, None] / n - 0.02
        r = np.sqrt(x * x + y * y)
        th = np.arctan2(y, x)
        arc = np.exp(-((r - 0.24) ** 2) / (2.0 * 0.014 ** 2)) * (1.0 + np.cos(th - 2.2)) / 2.0
        img += arc * (0.25 / float(arc.sum()))
        g = Aleatoire(1977)
        for _ in range(14):
            rr = 0.3 * math.sqrt(g())
            t = 2.0 * math.pi * g()
            s = 0.008 + 0.025 * g()
            img += _gauss(n, rr * math.cos(t), rr * math.sin(t), s, s, 0.0, 0.4 / 14.0 * (0.4 + 1.2 * g()))
        img /= float(img.sum())
    else:
        raise KeyError(cle)
    return img


def lobe_primaire(n: int, champ_sec: float, d_m: float, lam_mm: float):
    """Réponse d'une antenne (tache d'Airy d'une ouverture de diamètre D) sur la grille, 1 au centre."""
    c = n // 2
    pix = champ_sec / n / SEC_PAR_RAD
    k = np.arange(n) - c
    d2 = (k[:, None] ** 2 + k[None, :] ** 2).astype(int)
    lam = lam_mm * 1e-3
    valeurs = np.zeros(int(d2.max()) + 1)
    for q in np.unique(d2):
        valeurs[q] = airy(math.pi * d_m * math.sqrt(int(q)) * pix / lam)
    return valeurs[d2]


# ------------------------------------------------------------------ grandeurs affichées
def resolution_sec(bmax_km: float, lam_mm: float) -> float:
    """λ / Bₘₐₓ en secondes d'arc."""
    return lam_mm * 1e-3 / (bmax_km * 1e3) * SEC_PAR_RAD if bmax_km > 0 else math.inf


def champ_primaire_sec(d_m: float, lam_mm: float) -> float:
    """Largeur à mi-hauteur du lobe primaire d'une antenne, 1,03 λ / D, en secondes d'arc."""
    return FWHM_AIRY * lam_mm * 1e-3 / d_m * SEC_PAR_RAD


def heures_levee(lat: float, dec: float, h0: float, h1: float) -> float:
    """Part (0 à 1) des instants de mesure où la source est levée."""
    ts = instants(h0, h1)
    return sum(1 for t in ts if sin_hauteur(lat, dec, t) > 0.0) / len(ts)


# ------------------------------------------------------------------ optique de Fourier
def masque_fourier(n: int, mode: str, rayon: float):
    """Masque du plan de Fourier : tout, centre (|f| ≤ rayon) ou extérieur (|f| > rayon), rayon en cases."""
    c = n // 2
    k = np.arange(n) - c
    d2 = k[:, None] ** 2 + k[None, :] ** 2
    if mode == 'centre':
        return (d2 <= rayon * rayon).astype(float)
    if mode == 'exterieur':
        return (d2 > rayon * rayon).astype(float)
    return np.ones((n, n))


def reconstruire(V, masque):
    """Image refaite à partir des seules composantes gardées."""
    n = V.shape[0]
    return tf_inverse(V * masque) / (n * n)


def energie_gardee(V, masque) -> float:
    """Part de l'énergie de l'image (Σ|V|², théorème de Parseval) dans les composantes gardées."""
    tot = float((np.abs(V) ** 2).sum())
    return float((np.abs(V * masque) ** 2).sum()) / tot if tot > 0 else 0.0


def franges(n: int, fu: int, fv: int):
    """Réseau de franges cos 2π(fu x + fv y)/n de la composante (fu, fv)."""
    c = n // 2
    k = np.arange(n) - c
    return np.cos(2.0 * math.pi * (fu * k[None, :] + fv * k[:, None]) / n)


def periode_franges(champ_sec: float, fu: float, fv: float) -> float:
    """Période des franges de la composante (fu, fv) (cycles par champ), en secondes d'arc."""
    f = math.hypot(fu, fv)
    return champ_sec / f if f > 0 else math.inf


def orientation_franges(fu: float, fv: float) -> float:
    """Direction des traits des franges (degrés depuis l'axe x, 0 à 180) : perpendiculaire à (fu, fv)."""
    if fu == 0 and fv == 0:
        return 0.0
    return (math.degrees(math.atan2(fv, fu)) + 90.0) % 180.0

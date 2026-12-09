"""Optique de Fourier d'une pupille quelconque (sans Qt, jumeau de ``src/calc/pupille.ts`` de Coupole Web) : pupilles du
JWST (18 segments hexagonaux, secondaire et ses trois bras), de Hubble et d'un disque plein ; tache image (PSF) par
transformée de Fourier rapide, rapport de Strehl ; écran de phase de Kolmogorov pour la turbulence.

Principe (diffraction de Fraunhofer) : l'amplitude au foyer est la transformée de Fourier du champ dans la pupille,
E = t · exp(iφ), où t est la transmission (0 à 1) et φ = 2π · ddm / λ la phase (ddm : différence de marche du front
d'onde).  La pupille est échantillonnée sur une grille de M × M cases de PAS mètres, plongée dans une grille de N × N
(zéros autour) : une case de l'image vaut alors λ / (N · PAS) radians.  Seules les cases utiles sont calculées
(FFT « élaguée » : M lignes, puis 2 DEMI colonnes), ce qui ne change aucun nombre.

Bords : chaque case reçoit la fraction de sa surface couverte, estimée par la distance signée au bord
(t = 0,5 + s / PAS, borné à [0, 1]) : les interstices de 7 mm entre segments, bien plus fins qu'une case de 5 cm,
transmettent ainsi la bonne quantité de lumière en moyenne.

Valeurs du JWST (sources dans le fichier NOTICE de Coupole) :
  * McElwain, Feinberg, Perrin et al. 2023, PASP 135, 058001, « The James Webb Space Telescope Mission: Optical
    Telescope Element Design, Development, and Performance » : segments de 1,32 m entre plats séparés de 7 mm,
    diamètre circonscrit 6,64 m, surface équivalente à un disque de 5,7 m, f/20 et focale 131,4 m, tableau 2
    (rayons de courbure, coniques, positions, tailles des miroirs : secondaire de 738 mm) ;
  * JWST User Documentation (JDox, STScI), page « JWST Telescope » : 25,4 m² de surface collectrice non obstruée,
    26,3 m² polis (« the secondary mirror support struts obscure a small portion »), réflectivité de 0,6 à 28 µm ;
  * NASA, « Webb's Diffraction Spikes » (infographie, texte descriptif) : trois bras, deux à 150° du bras vertical ;
  * Rigby et al. 2023, PASP 135, 048001 : six aigrettes fortes à 60° (bords des segments et de la pupille) et deux
    aigrettes horizontales plus faibles (bras vertical) ; limite de diffraction à 2 µm = 150 nm de front d'onde
    (Strehl 0,8, critère de Maréchal).
  La largeur des bras n'est publiée dans aucune de ces sources : LARGEUR_BRAS est DÉDUITE des 26,3 − 25,4 m² que
  cachent les bras (``aire_cachee_par_bras``) ; c'est un ordre de grandeur, réglable dans l'animation.
Hubble : obstruction 0,33 (comme ``diffraction.py``), bras de 0,022 R et trois patins de 0,071 R (table de pupille de
Tiny Tim, Krist, Hook et Stoehr 2011)."""
from __future__ import annotations

import math

import numpy as np

SEC_PAR_RAD = 648_000.0 / math.pi
N = 512                      # côté de la grille de FFT
M = 136                      # côté de la sous-grille de la pupille (6,8 m pour PAS = 5 cm)
PAS = 0.05                   # m par case de pupille
DEMI = 64                    # l'image calculée fait 2 DEMI × 2 DEMI cases, centre en (DEMI, DEMI)

# ------------------------------------------------------------------ JWST (sources ci-dessus)
SEGMENT_PLATS = 1.32         # m, entre plats
INTERSTICE = 0.007           # m
PAS_SEGMENTS = SEGMENT_PLATS + INTERSTICE
D_CIRCONSCRIT_PUBLIE = 6.64  # m
D_EQUIVALENT_PUBLIE = 5.7    # m
AIRE_NON_OBSTRUEE = 25.4     # m² (JDox)
AIRE_POLIE = 26.3            # m² (JDox)
D_SECONDAIRE = 0.738         # m (tableau 2)
ANGLES_BRAS = (90.0, 240.0, -60.0)     # degrés : bras vertical (vers le haut), deux autres à ± 150°
LAMBDA_MIN, LAMBDA_MAX = 0.6, 28.0     # µm (JDox : 0,6 à « un peu plus de 28 µm »)
LAMBDA_STREHL = 2.0          # µm : exigence de Strehl > 0,8 (Rigby et al. 2023)
DDM_LIMITE = 150.0           # nm de front d'onde à 2 µm (λ/14, Maréchal)
R_BRAS = 3.5                 # m : les bras sont tracés au-delà du bord des segments

# ------------------------------------------------------------------ Hubble (diffraction.py ; Tiny Tim)
D_HUBBLE = 2.4
EPS_HUBBLE = 0.33
BRAS_HUBBLE = 0.022          # largeur des bras / rayon
PATINS_HUBBLE = ((0.887, 0.000), (-0.464, 0.757), (-0.461, -0.763))   # (V3, V2) / rayon
R_PATIN_HUBBLE = 0.071


def _normales():
    """Normales aux bords d'un hexagone « à plat en haut » (bords horizontaux en haut et en bas)."""
    return [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (90.0, 30.0, 150.0)]


NORMALES = _normales()


def centres_segments() -> list:
    """Centres (x, y) en m des 18 segments : anneau intérieur (6, dans les directions 30°, 90°… des normales), puis
    anneau extérieur (12 : 6 dans les mêmes directions à 2 pas, 6 entre eux à √3 pas).  Numérotés de 1 à 18 dans
    cet ordre, en partant du haut et en tournant dans le sens horaire."""
    p = PAS_SEGMENTS
    out = []
    for k in range(6):                                   # intérieur, en partant du haut (90°), sens horaire
        a = math.radians(90.0 - 60.0 * k)
        out.append((p * math.cos(a), p * math.sin(a)))
    for k in range(12):                                  # extérieur : 90°, 60°, 30°…
        a = math.radians(90.0 - 30.0 * k)
        r = 2.0 * p if k % 2 == 0 else math.sqrt(3.0) * p
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


CENTRES = centres_segments()
N_SEGMENTS = len(CENTRES)


def couverture(s):
    """Fraction couverte d'une case dont le centre est à la distance signée s (m, positive dedans) du bord."""
    return np.clip(0.5 + np.asarray(s, dtype=float) / PAS, 0.0, 1.0)


def grille(m: int = M):
    """Coordonnées (X, Y) en m des centres des cases ; ligne i = y vers le haut, colonne j = x."""
    v = (np.arange(m) - m / 2) * PAS
    return np.meshgrid(v, v)


def dist_hexagone(X, Y, cx: float, cy: float, plats: float = SEGMENT_PLATS):
    """Distance signée (m, positive dedans) au bord d'un hexagone à plat en haut, centré en (cx, cy)."""
    u, v = X - cx, Y - cy
    m = np.zeros_like(u)
    for nx, ny in NORMALES:
        m = np.maximum(m, np.abs(nx * u + ny * v))
    return plats / 2.0 - m


def dist_bras(X, Y, x0: float, y0: float, angle_deg: float, longueur: float):
    """Distance (m) au segment de droite qui part de (x0, y0) dans la direction angle_deg sur `longueur`."""
    ux, uy = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    t = np.clip((X - x0) * ux + (Y - y0) * uy, 0.0, longueur)
    return np.hypot(X - x0 - t * ux, Y - y0 - t * uy)


class Pupille:
    """Pupille échantillonnée : champ complexe par morceaux.  `parts` : liste de (i0, j0, c, ddm) où c est la
    couverture (0 à 1) d'un morceau (un segment, ou toute la pupille) sur le bloc qui commence en (i0, j0), et ddm
    sa différence de marche (nm, front d'onde) ; `g` : transmission des obstructions (secondaire, bras), multipliée à
    tout.  Les morceaux ne se recouvrent pas : dans un interstice, une case reçoit la lumière des deux bords."""

    def __init__(self, parts, g=None, nom: str = '', m: int = M):
        self.parts = parts
        self.m = m
        self.g = np.ones((m, m)) if g is None else np.asarray(g, dtype=float)
        self.nom = nom
        t = np.zeros((m, m))
        for i0, j0, c, _ in parts:
            t[i0:i0 + c.shape[0], j0:j0 + c.shape[1]] += c
        self.t = t * self.g

    @property
    def aire(self) -> float:
        return float(self.t.sum()) * PAS * PAS

    def champ(self, lam_um: float):
        """Champ complexe E = g · Σ c e^(iφ), φ = 2π ddm / λ."""
        E = np.zeros((self.m, self.m), dtype=complex)
        k = 2.0 * math.pi / (lam_um * 1000.0)
        for i0, j0, c, ddm in self.parts:
            h, w = c.shape
            E[i0:i0 + h, j0:j0 + w] += c * np.exp(1j * k * ddm) if np.ndim(ddm) else c * complex(math.cos(k * ddm), math.sin(k * ddm))
        return E * self.g

    def ddm_carte(self):
        """Différence de marche (nm) case par case (morceau le plus couvrant), pour l'affichage."""
        out = np.zeros((self.m, self.m))
        best = np.zeros((self.m, self.m))
        for i0, j0, c, ddm in self.parts:
            h, w = c.shape
            b = best[i0:i0 + h, j0:j0 + w]
            ici = c > b
            o = out[i0:i0 + h, j0:j0 + w]
            o[ici] = (ddm[ici] if np.ndim(ddm) else ddm)
            b[ici] = c[ici]
        return out

    def sigma_ddm(self) -> float:
        """Écart type de la différence de marche (nm), pondéré par la transmission de chaque morceau."""
        s0 = s1 = s2 = 0.0
        for i0, j0, c, ddm in self.parts:
            h, w = c.shape
            wgt = c * self.g[i0:i0 + h, j0:j0 + w]
            d = ddm if np.ndim(ddm) else np.full_like(c, ddm)
            s0 += float(wgt.sum())
            s1 += float((wgt * d).sum())
            s2 += float((wgt * d * d).sum())
        if s0 <= 0:
            return 0.0
        mo = s1 / s0
        return math.sqrt(max(0.0, s2 / s0 - mo * mo))


def _bloc(cx: float, cy: float, rayon: float, m: int = M):
    """Bloc de cases (i0, i1, j0, j1) qui contient le disque de centre (cx, cy) et de rayon donné (m)."""
    j0 = max(0, int(math.floor((cx - rayon) / PAS + m / 2)) - 1)
    j1 = min(m, int(math.ceil((cx + rayon) / PAS + m / 2)) + 2)
    i0 = max(0, int(math.floor((cy - rayon) / PAS + m / 2)) - 1)
    i1 = min(m, int(math.ceil((cy + rayon) / PAS + m / 2)) + 2)
    return i0, i1, j0, j1


def jwst(presents=None, piston=None, tip=None, tilt=None, secondaire: bool = True, decal=(0.0, 0.0),
         rotation: float = 0.0, largeur: float | None = None) -> Pupille:
    """Pupille du JWST.  presents : 18 booléens ; piston, tip, tilt : 18 valeurs en nm de SURFACE (la différence de
    marche du front d'onde réfléchi vaut le double) ; tip et tilt : écart de hauteur entre les deux plats opposés du
    segment, selon x et selon y.  secondaire : obstruction du secondaire et de ses trois bras, décalés de `decal` (m)
    et tournés de `rotation` (degrés), bras de `largeur` m (LARGEUR_BRAS par défaut)."""
    presents = [True] * N_SEGMENTS if presents is None else list(presents)
    z = [0.0] * N_SEGMENTS
    piston = z if piston is None else list(piston)
    tip = z if tip is None else list(tip)
    tilt = z if tilt is None else list(tilt)
    largeur = LARGEUR_BRAS if largeur is None else largeur
    X, Y = grille()
    parts = []
    for k, (cx, cy) in enumerate(CENTRES):
        if not presents[k]:
            continue
        i0, i1, j0, j1 = _bloc(cx, cy, SEGMENT_PLATS / math.sqrt(3.0))
        x, y = X[i0:i1, j0:j1], Y[i0:i1, j0:j1]
        c = couverture(dist_hexagone(x, y, cx, cy))
        surf = piston[k] + tip[k] * (x - cx) / SEGMENT_PLATS + tilt[k] * (y - cy) / SEGMENT_PLATS
        parts.append((i0, j0, c, 2.0 * surf))
    g = obstruction_secondaire(X, Y, decal, rotation, largeur) if secondaire else None
    return Pupille(parts, g, 'jwst')


def obstruction_secondaire(X, Y, decal=(0.0, 0.0), rotation: float = 0.0, largeur: float | None = None):
    """Transmission (0 à 1) laissée par le secondaire du JWST et ses trois bras."""
    largeur = LARGEUR_BRAS if largeur is None else largeur
    x0, y0 = decal
    g = 1.0 - couverture(D_SECONDAIRE / 2.0 - np.hypot(X - x0, Y - y0))
    if largeur > 0:
        for a in ANGLES_BRAS:
            g = g * (1.0 - couverture(largeur / 2.0 - dist_bras(X, Y, x0, y0, a + rotation, R_BRAS)))
    return g


def disque(diametre: float, eps: float = 0.0) -> Pupille:
    """Disque plein de diamètre donné (obstruction centrale eps, en fraction du diamètre)."""
    X, Y = grille()
    r = np.hypot(X, Y)
    t = couverture(diametre / 2.0 - r)
    if eps > 0:
        t = t * (1.0 - couverture(eps * diametre / 2.0 - r))
    return Pupille([(0, 0, t, 0.0)], None, 'disque')


def hubble(bras: bool = True) -> Pupille:
    """Pupille de Hubble : 2,4 m, obstruction 0,33, deux bras croisés de 0,022 R, trois patins de 0,071 R."""
    X, Y = grille()
    R = D_HUBBLE / 2.0
    r = np.hypot(X, Y)
    t = couverture(R - r) * (1.0 - couverture(EPS_HUBBLE * R - r))
    if bras:
        w = BRAS_HUBBLE * R
        t = t * (1.0 - couverture(w / 2.0 - np.abs(X))) * (1.0 - couverture(w / 2.0 - np.abs(Y)))
        for v3, v2 in PATINS_HUBBLE:
            t = t * (1.0 - couverture(R_PATIN_HUBBLE * R - np.hypot(X - v2 * R, Y - v3 * R)))
    return Pupille([(0, 0, t, 0.0)], None, 'hubble')


def disque_meme_aire(p: Pupille) -> Pupille:
    """Disque plein de même surface que la pupille p."""
    return disque(2.0 * math.sqrt(p.aire / math.pi))


# ------------------------------------------------------------------ tache image
def indices(demi: int = DEMI, n: int = N):
    return np.arange(-demi, demi) % n


def champ_focal(E, demi: int = DEMI, n: int = N):
    """Transformée de Fourier (élaguée) du champ complexe E (m × m), plongé dans n × n : les 2 demi × 2 demi
    fréquences centrales, centre en (demi, demi).  Module identique à celui de la FFT complète (np.fft.fft2)."""
    idx = indices(demi, n)
    a = np.fft.fft(E, n=n, axis=1)[:, idx]
    return np.fft.fft(a, n=n, axis=0)[idx, :]


def psf(p: Pupille, lam_um: float, demi: int = DEMI) -> np.ndarray:
    """Tache image (2 demi × 2 demi), normalisée par le pic de la même pupille sans erreur : son maximum est le rapport
    de Strehl.  Ligne = y vers le haut, colonne = x."""
    F = champ_focal(p.champ(lam_um), demi)
    s = float(p.t.sum())
    return (F.real ** 2 + F.imag ** 2) / (s * s) if s > 0 else np.zeros((2 * demi, 2 * demi))


def strehl(image) -> float:
    return float(np.max(image))


def strehl_axe(p: Pupille, lam_um: float) -> float:
    """Intensité au centre exact de l'image (sur l'axe) rapportée au pic sans erreur : |Σ t e^{iφ}|² / (Σ t)²."""
    E = p.champ(lam_um)
    s = float(p.t.sum())
    v = complex(E.sum())
    return abs(v) ** 2 / (s * s) if s > 0 else 0.0


def marechal(p: Pupille, lam_um: float) -> float:
    """Approximation de Maréchal exp(−σ²), σ = 2π σ_ddm / λ."""
    s = 2.0 * math.pi * p.sigma_ddm() / (lam_um * 1000.0)
    return math.exp(-s * s)


def pixel_mas(lam_um: float, n: int = N) -> float:
    """Taille angulaire (mas) d'une case de l'image : λ / (n · PAS)."""
    return lam_um * 1e-6 / (n * PAS) * SEC_PAR_RAD * 1000.0


def lambda_sur_d_mas(lam_um: float, d_m: float) -> float:
    return lam_um * 1e-6 / d_m * SEC_PAR_RAD * 1000.0


def coupe(image, angle_deg: float = 0.0, n: int | None = None) -> list:
    """Coupe de l'image du centre vers le bord dans la direction angle_deg (0 : vers +x), interpolée
    bilinéairement, au pas d'une case : [(rayon en cases, intensité)]."""
    a = np.asarray(image)
    demi = a.shape[0] // 2
    n = demi - 1 if n is None else n
    ux, uy = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    out = []
    for k in range(n + 1):
        x, y = demi + k * ux, demi + k * uy
        j0, i0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - j0, y - i0
        if not (0 <= j0 < 2 * demi - 1 and 0 <= i0 < 2 * demi - 1):
            break
        v = (a[i0, j0] * (1 - fx) * (1 - fy) + a[i0, j0 + 1] * fx * (1 - fy) + a[i0 + 1, j0] * (1 - fx) * fy
             + a[i0 + 1, j0 + 1] * fx * fy)
        out.append((float(k), float(v)))
    return out


def moyenne_azimutale(image, n: int | None = None) -> list:
    """Profil moyen sur des anneaux d'une case de large : [(rayon en cases, intensité moyenne)]."""
    a = np.asarray(image)
    demi = a.shape[0] // 2
    n = demi - 1 if n is None else n
    v = np.arange(2 * demi) - demi
    R = np.hypot(*np.meshgrid(v, v))
    k = np.floor(R + 0.5).astype(int)
    somme = np.bincount(k.ravel(), weights=a.ravel())
    nb = np.bincount(k.ravel())
    return [(float(r), float(somme[r] / nb[r])) for r in range(min(n + 1, len(nb))) if nb[r] > 0]


# ------------------------------------------------------------------ largeur des bras du JWST (déduite)
def aire_cachee_par_bras(largeur: float) -> float:
    """Surface de segments (m²) que cachent les trois bras (centrés, sans rotation) de la largeur donnée."""
    return jwst(secondaire=False).aire - jwst(largeur=largeur).aire


# 26,3 − 25,4 = 0,9 m² que les bras cachent (JDox) : aire_cachee_par_bras(w) = 0,9 m² pour w ≈ 0,126 m (calcul exact
# par SageMath : outils/verif_anim/jwst_verif.sage) ; 0,125 m retenu (la différence 0,9 m² n'a qu'un ou deux chiffres
# significatifs).  Ordre de grandeur seulement : la largeur réelle n'est pas publiée dans les sources consultées.
LARGEUR_BRAS = 0.125


# ------------------------------------------------------------------ erreurs de phasage au hasard
class Aleatoire:
    """Générateur de Park et Miller (16807 x mod 2³¹ − 1) : mêmes tirages en Python et en JavaScript."""
    M = 2_147_483_647

    def __init__(self, graine: int):
        self.x = graine % self.M or 1

    def __call__(self) -> float:
        self.x = (16807 * self.x) % self.M
        return self.x / self.M

    def gauss(self) -> float:
        """Loi normale centrée réduite (Box-Muller, un tirage sur deux)."""
        u1 = self()
        u2 = self()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def erreurs_hasard(graine: int, sigma_nm: float) -> tuple:
    """Pistons, tips et tilts (nm de surface) au hasard : piston d'écart type sigma_nm, tip et tilt d'écart type
    sigma_nm / 2."""
    g = Aleatoire(graine)
    piston = [sigma_nm * g.gauss() for _ in range(N_SEGMENTS)]
    tip = [0.5 * sigma_nm * g.gauss() for _ in range(N_SEGMENTS)]
    tilt = [0.5 * sigma_nm * g.gauss() for _ in range(N_SEGMENTS)]
    return piston, tip, tilt


def segment_sous(x: float, y: float):
    """Indice (0 à 17) du segment qui contient le point (x, y) en m, ou None."""
    for k, (cx, cy) in enumerate(CENTRES):
        u, v = x - cx, y - cy
        if max(abs(nx * u + ny * v) for nx, ny in NORMALES) <= SEGMENT_PLATS / 2:
            return k
    return None

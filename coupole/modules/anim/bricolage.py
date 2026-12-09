"""Optique de Fourier « à bricoler » : on dessine dans une image ou dans le module de sa transformée de Fourier, et
l'autre se refait aussitôt (sans Qt, jumeau de ``src/calc/bricolage.ts`` de Coupole Web).  Troisième montage de
l'animation « Synthèse d'ouverture » (``animations/synthese.py``).

Idée reprise d'un site cité en cours pour « jouer avec » la transformée de Fourier 2D (monman53, « 2D FFT »,
https://monman53.github.io/2dfft/) : seule l'idée est reprise, ni code ni image.

Conventions (celles de ``synthese.py``) : grille de n × n pixels (n = N_BRICOLE), ligne i = y vers le haut, colonne
j = x, centre en (n/2, n/2) ; V = TF(I) = Σ I e^(−2iπ(fu x + fv y)/n), fréquence nulle au centre, en cycles par
champ ; I = Σ V e^(+2iπ(fu x + fv y)/n) / n².  Parseval : Σ I² = Σ |V|² / n².  Une image réelle a un spectre à
symétrie hermitienne, V(−f) = V(f)* : le point (n − i) mod n, (n − j) mod n est le symétrique du point (i, j).

Pinceau (hypothèses, affichées dans l'aide) :
  * dans l'image, il pose la plus forte valeur de l'image au début du trait (1 si l'image est vide ou négative), la
    gomme pose 0 ;
  * dans le spectre, il pose le plus fort module du spectre au début du trait (n²/4 si le spectre est vide) en gardant
    la phase de chaque case (phase nulle là où le module est nul), et met à jour le point symétrique : V(−f) = V(f)*,
    les cases qui sont leur propre symétrique (centre, bords de Nyquist) restant réelles ; la gomme pose 0 aux deux.
    L'image refaite reste donc réelle (sa partie imaginaire, affichée, reste de l'ordre des erreurs d'arrondi).
Les traits sont posés tout de suite (rapide) ; la FFT n'est refaite qu'au moment d'afficher (une par image
affichée au plus) : ``image()`` et ``spectre()`` la font si besoin."""
from __future__ import annotations

import itertools
import math

import numpy as np

from . import pupille as P
from . import synthese as S

N_BRICOLE = 256
FORMES = ('point', 'fente', 'double_fente', 'reseau', 'disque', 'anneau', 'jwst', 'sinusoide', 'radiogalaxie',
          'nebuleuse')
TAILLE = (1.0, 100.0, 10.0)          # a (pixels) : mini, maxi, défaut
PERIODE = (2.0, 128.0, 40.0)         # p ou d (pixels)
PINCEAU = (0.0, 30.0, 3.0)           # rayon du pinceau (pixels ou cases)
LONGUEUR_FENTE = 0.25                # longueur des fentes, en fraction du champ
EPAISSEUR_ANNEAU = 2.0               # pixels
SEUIL_PHASE = 1e-9                   # × n² : sous ce module, la phase n'est pas définie (prise nulle)
EPS = 1e-9                           # marge des comparaisons (mêmes pixels en Python et en JavaScript)
J0_ZERO = 2.404_825_557_695_773      # premier zéro de J₀ (anneau fin)
V1 = 3.831_705_970_207_512           # premier zéro de J₁ (disque, Airy)
_VERSIONS = itertools.count(1)       # numéros de version jamais réutilisés (clés de cache des interfaces)


# ------------------------------------------------------------------ formes toutes faites
def _coords(n: int, angle: float):
    """Coordonnées (x, y) des pixels (centre en n/2) tournées de `angle` degrés : (xr, yr)."""
    c = n // 2
    k = np.arange(n, dtype=float) - c
    x = np.broadcast_to(k[None, :], (n, n))
    y = np.broadcast_to(k[:, None], (n, n))
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    return x * ca + y * sa, -x * sa + y * ca, x, y


def _bande(u, largeur: float):
    """Pixels de la bande −largeur/2 ≤ u < largeur/2 (largeur entière : exactement `largeur` pixels)."""
    return (u >= -largeur / 2.0 - EPS) & (u < largeur / 2.0 - EPS)


def forme(cle: str, n: int = N_BRICOLE, taille: float = TAILLE[2], periode: float = PERIODE[2],
          angle: float = 0.0):
    """Image (n × n, valeurs de 0 à 1) d'une forme toute faite :
    point : un pixel au centre ; fente : largeur a, longueur n/4 ; double_fente : deux fentes de largeur a dont les
    centres sont à d = p l'un de l'autre ; reseau : traits de largeur a tous les p pixels sur toute l'image ; disque :
    rayon a ; anneau : rayon extérieur a, épaisseur 2 pixels ; jwst : les 18 hexagones, le secondaire et ses trois
    bras (``pupille.py``), diamètre circonscrit 2a ; sinusoide : ½ + ½ cos(2π x/p) ; radiogalaxie, nebuleuse : racine
    carrée des modèles de ``synthese.py`` ramenés à 1 (les régions faibles ressortent).  L'angle tourne la fente, les fentes, le réseau, le JWST et la sinusoïde."""
    c = n // 2
    xr, yr, x, y = _coords(n, angle)
    if cle == 'point':
        img = np.zeros((n, n))
        img[c, c] = 1.0
        return img
    if cle == 'fente':
        return (_bande(xr, taille) & _bande(yr, LONGUEUR_FENTE * n)).astype(float)
    if cle == 'double_fente':
        h = _bande(yr, LONGUEUR_FENTE * n)
        return ((_bande(xr - periode / 2.0, taille) | _bande(xr + periode / 2.0, taille)) & h).astype(float)
    if cle == 'reseau':
        return (np.mod(xr + EPS, periode) < taille - EPS).astype(float)
    if cle == 'disque':
        return (x * x + y * y <= taille * taille + EPS).astype(float)
    if cle == 'anneau':
        r2 = x * x + y * y
        ri = max(0.0, taille - EPAISSEUR_ANNEAU)
        return ((r2 <= taille * taille + EPS) & (r2 > ri * ri + EPS)).astype(float)
    if cle == 'jwst':
        return jwst(n, taille, angle)
    if cle == 'sinusoide':
        return 0.5 + 0.5 * np.cos(2.0 * math.pi * xr / periode)
    if cle in ('radiogalaxie', 'nebuleuse'):
        img = S.modele(cle, n)
        return np.sqrt(img / float(img.max()))
    raise KeyError(cle)


def jwst(n: int, rayon: float, angle: float = 0.0):
    """Pupille du JWST (géométrie de ``pupille.py`` : 18 segments de 1,32 m entre plats, interstices de 7 mm,
    secondaire de 0,738 m et ses trois bras) à l'échelle : diamètre circonscrit publié (6,64 m) = 2 × rayon pixels.
    Chaque pixel reçoit la fraction couverte, estimée par la distance signée au bord (0,5 + s / pas, bornée)."""
    pas = P.D_CIRCONSCRIT_PUBLIE / (2.0 * max(rayon, 0.5))
    xr, yr, _, _ = _coords(n, angle)
    X, Y = xr * pas, yr * pas
    t = np.zeros((n, n))
    for cx, cy in P.CENTRES:
        t += np.clip(0.5 + P.dist_hexagone(X, Y, cx, cy) / pas, 0.0, 1.0)
    t = np.minimum(t, 1.0)
    t *= 1.0 - np.clip(0.5 + (P.D_SECONDAIRE / 2.0 - np.hypot(X, Y)) / pas, 0.0, 1.0)
    for a in P.ANGLES_BRAS:
        t *= 1.0 - np.clip(0.5 + (P.LARGEUR_BRAS / 2.0 - P.dist_bras(X, Y, 0.0, 0.0, a, P.R_BRAS)) / pas, 0.0, 1.0)
    return t


# ------------------------------------------------------------------ ce que la théorie annonce pour chaque forme
def attendu(cle: str, n: int, taille: float, periode: float) -> tuple | None:
    """(clé du texte, valeur en cycles par champ) : premier zéro de la fente (n/a), interfrange de la double fente
    (n/d), pas des pics du réseau et de la sinusoïde (n/p), premier anneau noir du disque (3,8317 n / (2π a), Airy) et
    de l'anneau fin (2,4048 n / (2π r), J₀, r = a − 1 rayon moyen) ; None sinon."""
    if cle == 'fente':
        return 'fente', n / taille
    if cle == 'double_fente':
        return 'double_fente', n / periode
    if cle in ('reseau', 'sinusoide'):
        return cle, n / periode
    if cle == 'disque':
        return 'disque', V1 * n / (2.0 * math.pi * taille)
    if cle == 'anneau':
        return 'anneau', J0_ZERO * n / (2.0 * math.pi * max(taille - EPAISSEUR_ANNEAU / 2.0, 0.5))
    return None


# ------------------------------------------------------------------ transformées
def tf(img):
    return S.tf(img)


def tf_inverse_complexe(V):
    """Image complexe I = Σ V e^(+2iπ(...)/n) / n² (sa partie imaginaire mesure l'écart à la symétrie hermitienne)."""
    return np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(V)))


def symetrique(i, j, n: int):
    """Indices du point symétrique (−f) : ((n − i) mod n, (n − j) mod n)."""
    return (n - np.asarray(i)) % n, (n - np.asarray(j)) % n


def ecart_hermitien(V) -> float:
    """max |V(−f) − V(f)*|, relatif au plus fort module (0 : symétrie exacte)."""
    n = V.shape[0]
    i, j = np.indices((n, n))
    mi, mj = symetrique(i, j, n)
    m = float(np.abs(V).max())
    return float(np.abs(V[mi, mj] - np.conj(V)).max()) / m if m > 0 else 0.0


def phase(V):
    """Phase de chaque composante (−π à π)."""
    return np.angle(V)


def parseval(img, V) -> tuple[float, float]:
    """(Σ I², Σ |V|² / n²) : égaux (théorème de Parseval)."""
    n = img.shape[0]
    return float((img * img).sum()), float((np.abs(V) ** 2).sum()) / (n * n)


def phaseur(V, seuil: float):
    """V / |V| (1 là où |V| ≤ seuil : phase nulle) — garde la symétrie hermitienne."""
    a = np.abs(V)
    out = np.ones(V.shape, dtype=complex)
    ok = a > seuil
    out[ok] = V[ok] / a[ok]
    return out


def echange(Va, Vb):
    """Les deux images hybrides : module de A et phase de B, module de B et phase de A."""
    n = Va.shape[0]
    s = SEUIL_PHASE * n * n
    ab = S.tf_inverse(np.abs(Va) * phaseur(Vb, s)) / (n * n)
    ba = S.tf_inverse(np.abs(Vb) * phaseur(Va, s)) / (n * n)
    return ab, ba


def correlation(a, b) -> float:
    """Coefficient de corrélation de Pearson entre deux images (0 si l'une est uniforme)."""
    a = np.asarray(a, dtype=float).ravel()
    b = np.asarray(b, dtype=float).ravel()
    da, db = a - a.mean(), b - b.mean()
    s = math.sqrt(float((da * da).sum()) * float((db * db).sum()))
    return float((da * db).sum()) / s if s > 0 else 0.0


# ------------------------------------------------------------------ pinceau
def tampons(points, rayon: float) -> list:
    """Centres des empreintes du pinceau le long d'un trait (points en cases : (colonne, ligne) continues) : une
    empreinte au moins tous les max(0,5 ; rayon/2) cases."""
    pts = [tuple(map(float, p)) for p in points]
    if not pts:
        return []
    pas = max(0.5, rayon / 2.0)
    out = [pts[0]]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        d = math.hypot(u1 - u0, v1 - v0)
        k = max(1, math.ceil(d / pas - EPS))
        for t in range(1, k + 1):
            out.append((u0 + (u1 - u0) * t / k, v0 + (v1 - v0) * t / k))
    return out


def cases_pinceau(n: int, points, rayon: float):
    """Masque des cases touchées par le trait : à moins de `rayon` d'une empreinte, plus la case la plus proche."""
    m = np.zeros((n, n), dtype=bool)
    r2 = rayon * rayon + EPS
    for u, v in tampons(points, rayon):
        j0, j1 = max(0, math.floor(u - rayon)), min(n - 1, math.ceil(u + rayon))
        i0, i1 = max(0, math.floor(v - rayon)), min(n - 1, math.ceil(v + rayon))
        if j0 <= j1 and i0 <= i1:
            jj = np.arange(j0, j1 + 1, dtype=float)
            ii = np.arange(i0, i1 + 1, dtype=float)
            m[i0:i1 + 1, j0:j1 + 1] |= ((jj[None, :] - u) ** 2 + (ii[:, None] - v) ** 2) <= r2
        jn, i_n = math.floor(u + 0.5), math.floor(v + 0.5)
        if 0 <= jn < n and 0 <= i_n < n:
            m[i_n, jn] = True
    return m


def peindre_spectre(V, masque, module: float):
    """Pose `module` (0 : gomme) aux cases du masque en gardant leur phase, et leur symétrique V(−f) = V(f)* ; les
    cases qui sont leur propre symétrique restent réelles.  Modifie V en place."""
    n = V.shape[0]
    ii, jj = np.nonzero(masque)
    mi, mj = symetrique(ii, jj, n)
    if module <= 0.0:
        V[ii, jj] = 0.0
        V[mi, mj] = 0.0
        return V
    z = V[ii, jj]
    a = np.abs(z)
    nouv = np.full(z.shape, complex(module, 0.0))
    ok = a > SEUIL_PHASE * n * n
    nouv[ok] = z[ok] * (module / a[ok])
    auto = (ii == mi) & (jj == mj)
    nouv[auto] = np.where(z[auto].real < 0.0, -module, module)
    V[ii, jj] = nouv
    V[mi, mj] = np.conj(nouv)
    return V


class Bricolage:
    """Une image et son spectre, l'une ou l'autre à jour : les traits sont posés tout de suite, la FFT est refaite
    au moment de lire l'autre (``image()`` ou ``spectre()``), une seule fois quel que soit le nombre de traits."""

    def __init__(self, n: int = N_BRICOLE):
        self.n = n
        self._I = np.zeros((n, n))
        self._V = np.zeros((n, n), dtype=complex)
        self._image_ok = True
        self._spectre_ok = True
        self.imag_max = 0.0          # max |Im| de la dernière image refaite depuis le spectre, relatif au max |Re|
        self.n_fft = 0               # nombre de FFT faites (essais : regroupement des traits)
        self.version = next(_VERSIONS)   # change à chaque modification (jamais deux fois le même)

    def poser(self, img):
        self._I = np.array(img, dtype=float, copy=True)
        self._image_ok, self._spectre_ok = True, False
        self.imag_max = 0.0
        self.version = next(_VERSIONS)

    def zero(self):
        self._I = np.zeros((self.n, self.n))
        self._V = np.zeros((self.n, self.n), dtype=complex)
        self._image_ok = self._spectre_ok = True
        self.imag_max = 0.0
        self.version = next(_VERSIONS)

    def image(self):
        if not self._image_ok:
            z = tf_inverse_complexe(self._V)
            self._I = np.real(z).copy()
            m = float(np.abs(self._I).max())
            self.imag_max = float(np.abs(np.imag(z)).max()) / m if m > 0 else 0.0
            self._image_ok = True
            self.n_fft += 1
        return self._I

    def spectre(self):
        if not self._spectre_ok:
            self._V = tf(self._I)
            self._spectre_ok = True
            self.n_fft += 1
        return self._V

    def valeur_pinceau(self, cible: str) -> float:
        """Ce que pose le pinceau (au début du trait) : plus forte valeur de l'image (1 si ≤ 0) ou plus fort module du
        spectre (n²/4 s'il est vide)."""
        if cible == 'image':
            m = float(self.image().max())
            return m if m > 0 else 1.0
        m = float(np.abs(self.spectre()).max())
        return m if m > 0 else self.n * self.n / 4.0

    def trait(self, cible: str, points, rayon: float, valeur: float):
        """Un trait du pinceau dans l'image ou le spectre (valeur 0 : gomme)."""
        m = cases_pinceau(self.n, points, rayon)
        if not m.any():
            return
        if cible == 'image':
            self.image()
            self._I[m] = valeur
            self._spectre_ok = False
            self.imag_max = 0.0
        else:
            self.spectre()
            peindre_spectre(self._V, m, valeur)
            self._image_ok = False
        self.version = next(_VERSIONS)


# ------------------------------------------------------------------ image chargée
def niveaux_de_gris(rgba, n: int = N_BRICOLE):
    """Image n × n (0 à 1, ligne 0 en bas) tirée de pixels RGBA 8 bits (n × n × 4 octets, ligne 0 en haut, déjà
    redimensionnés par l'interface, l'image entière centrée sur fond noir : ``place_image``) : luminance Rec. 601
    (0,299 R + 0,587 G + 0,114 B), pondérée par l'opacité."""
    a = np.asarray(rgba, dtype=float).reshape(n, n, 4)
    g = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) * (a[..., 3] / 255.0) / 255.0
    return g[::-1, :].copy()


def place_image(largeur: int, hauteur: int, n: int = N_BRICOLE) -> tuple[int, int, int, int]:
    """Rectangle (x, y, l, h) en pixels où poser une image largeur × hauteur dans le carré n × n, proportions
    gardées, centrée (le reste en noir)."""
    k = n / max(largeur, hauteur, 1)
    lw, lh = max(1, math.floor(largeur * k + 0.5)), max(1, math.floor(hauteur * k + 0.5))
    return (n - lw) // 2, (n - lh) // 2, lw, lh

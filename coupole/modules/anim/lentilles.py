"""Lentilles, chromatisme et rapport f/D (sans Qt, jumeau de ``src/calc/lentilles.ts`` de Coupole Web).

(1) Chromatisme : indice n(λ) de deux verres du catalogue SCHOTT par la formule de Sellmeier, focale d'une lentille
mince simple f(λ) = 1/((n(λ) − 1) K) pour chacun, et doublet achromatique accolé crown + flint qui ramène les raies F
et C au même foyer ; le spectre secondaire qui reste.
(2) Rapport f/D : échelle 206 265″/f, échantillonnage 206 265 p/f par pixel comparé à la largeur de l'étoile (seeing
et diffraction λ/D) ; signal par pixel d'un objet étendu ∝ (p D/f)², d'une étoile ∝ D² × part de son flux dans le
pixel central.

Valeurs publiées (vérifiées par SageMath : outils/verif_anim/lentilles_verif.sage) :
  - coefficients de Sellmeier, n_d et ν_d de N-BK7 et de F2 : catalogue SCHOTT pour Zemax, version du 20 janvier 2017
    (schott_2017-01-20b.agf, recopié par la base refractiveindex.info) ;
  - longueurs d'onde des raies g, F, e, d, C : celles des fiches de verres SCHOTT (435,8343 ; 486,1327 ; 546,0740 ;
    587,5618 ; 656,2725 nm) ;
  - échelle p = 206 265/f et critère « au moins deux pixels sur la largeur de l'étoile » : cours « Ondes et
    instruments », transparents II.37 et II.51.
Calculé (Sage) : largeur à mi-hauteur de la tache d'Airy, 1,028 99 λ/D.
Hypothèses (affichées) : lentilles minces accolées ; étoile gaussienne dont la largeur combine seeing et diffraction en
quadrature ; étoile centrée sur un pixel ; « bien échantillonné » pour 2 à 3 pixels par largeur à mi-hauteur."""
from __future__ import annotations

import math

SEC_PAR_RAD = 648000.0 / math.pi

# ------------------------------------------------------------ verres (catalogue SCHOTT 2017-01-20b, formule 2)
# n² − 1 = B1 λ²/(λ² − C1) + B2 λ²/(λ² − C2) + B3 λ²/(λ² − C3), λ en µm, C en µm²
SELLMEIER = {
    'nbk7': (1.03961212, 0.00600069867, 0.231792344, 0.0200179144, 1.01046945, 103.560653),
    'f2': (1.34533359, 0.00997743871, 0.209073176, 0.0470450767, 0.937357162, 111.886764),
}
CATALOGUE = {'nbk7': (1.5168, 64.17), 'f2': (1.62004, 36.37)}      # n_d, ν_d publiés
VERRES = ('nbk7', 'f2')
RAIES = {'g': 435.8343, 'F': 486.1327, 'e': 546.0740, 'd': 587.5618, 'C': 656.2725}   # nm (fiches SCHOTT)
LENTILLES = ('nbk7', 'f2', 'doublet')
LAMBDA_MIN, LAMBDA_MAX = 400.0, 750.0

# ------------------------------------------------------------ étoile sur le capteur
AIRY_FWHM = 1.02899397      # largeur à mi-hauteur de la tache d'Airy en λ/D (Sage : 1,028 993 97)
REFERENCE_FD = (250.0, 8.0, 3.76)   # mm, f/D, µm : le réglage de départ (exemple du cours, transparent II.37)


def indice(verre: str, lam_nm: float) -> float:
    b1, c1, b2, c2, b3, c3 = SELLMEIER[verre]
    l2 = (lam_nm / 1000.0) ** 2
    return math.sqrt(1.0 + b1 * l2 / (l2 - c1) + b2 * l2 / (l2 - c2) + b3 * l2 / (l2 - c3))


def abbe(verre: str) -> float:
    """Constringence ν_d = (n_d − 1)/(n_F − n_C)."""
    return (indice(verre, RAIES['d']) - 1.0) / (indice(verre, RAIES['F']) - indice(verre, RAIES['C']))


def partielle(verre: str) -> float:
    """Dispersion partielle relative P_g,F = (n_g − n_F)/(n_F − n_C)."""
    nf, nc = indice(verre, RAIES['F']), indice(verre, RAIES['C'])
    return (indice(verre, RAIES['g']) - nf) / (nf - nc)


def courbures(lentille: str, f_d: float) -> tuple:
    """Courbures totales K = 1/R₁ − 1/R₂ (1/mm) : une seule pour une lentille simple de focale f_d (raie d) ; pour le
    doublet crown N-BK7 + flint F2 accolé, (K₁, K₂) tels que la focale soit f_d à la raie d et identique en F et en C :
    (n₁F − n₁C) K₁ + (n₂F − n₂C) K₂ = 0 et (n₁d − 1) K₁ + (n₂d − 1) K₂ = 1/f_d."""
    if lentille != 'doublet':
        return ((1.0 / ((indice(lentille, RAIES['d']) - 1.0) * f_d)),)
    a1 = indice('nbk7', RAIES['F']) - indice('nbk7', RAIES['C'])
    a2 = indice('f2', RAIES['F']) - indice('f2', RAIES['C'])
    n1, n2 = indice('nbk7', RAIES['d']) - 1.0, indice('f2', RAIES['d']) - 1.0
    k1 = (1.0 / f_d) * a2 / (a2 * n1 - a1 * n2)
    k2 = -a1 * k1 / a2
    return (k1, k2)


def focale(lentille: str, f_d: float, lam_nm: float) -> float:
    """Focale (mm) à la longueur d'onde λ d'une lentille de focale f_d à la raie d."""
    k = courbures(lentille, f_d)
    if lentille != 'doublet':
        return 1.0 / ((indice(lentille, lam_nm) - 1.0) * k[0])
    return 1.0 / ((indice('nbk7', lam_nm) - 1.0) * k[0] + (indice('f2', lam_nm) - 1.0) * k[1])


def courbe_decalage(lentille: str, f_d: float, n: int = 140) -> list:
    """(λ en nm, f(λ) − f_d en mm) de 400 à 750 nm."""
    return [(LAMBDA_MIN + (LAMBDA_MAX - LAMBDA_MIN) * i / n,
             focale(lentille, f_d, LAMBDA_MIN + (LAMBDA_MAX - LAMBDA_MIN) * i / n) - f_d) for i in range(n + 1)]


def lambda_focale_min(lentille: str, f_d: float) -> float:
    """Longueur d'onde (nm) de focale la plus courte entre 400 et 750 nm (section dorée ; le doublet a un minimum au
    milieu du visible, une lentille simple raccourcit toujours vers le bleu : 400 nm)."""
    if lentille != 'doublet':
        return LAMBDA_MIN
    a, b = 450.0, 650.0
    g = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = focale(lentille, f_d, c), focale(lentille, f_d, d)
    for _ in range(80):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = focale(lentille, f_d, c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = focale(lentille, f_d, d)
    return (a + b) / 2.0


def chromatisme(lentille: str, f_d: float, d_mm: float) -> dict:
    """Foyers F, d, C ; écart F–C ; spectre secondaire (f_F − f_d : utile pour le doublet) ;
    tache du bleu (F) et du rouge (C) dans le plan du foyer jaune (d) : diamètre D |f_λ − f_d| / f_λ (µm) et angle vu
    du centre de la lentille (″) ; tache d'Airy 2,44 λ_d/D (diamètre au premier anneau noir, ″)."""
    f = {k: focale(lentille, f_d, RAIES[k]) for k in ('g', 'F', 'e', 'd', 'C')}
    taches = {k: d_mm * abs(f[k] - f_d) / f[k] * 1000.0 for k in ('F', 'C')}
    tache = max(taches.values())
    lmin = lambda_focale_min(lentille, f_d)
    return {'f': f, 'ecart_fc': f['C'] - f['F'], 'secondaire': f['F'] - f_d,
            'lambda_min': lmin, 'f_min': focale(lentille, f_d, lmin), 'taches_um': taches, 'tache_um': tache,
            'tache_sec': tache / 1000.0 / f_d * SEC_PAR_RAD,
            'airy_sec': 2.44 * RAIES['d'] * 1e-6 / d_mm * SEC_PAR_RAD, 'f_sur_d': f_d / d_mm}


# ------------------------------------------------------------ rapport f/D et échantillonnage
def echelle_sec_mm(f_mm: float) -> float:
    return SEC_PAR_RAD / f_mm


def echantillonnage(p_um: float, f_mm: float) -> float:
    """Angle couvert par un pixel de p µm (″)."""
    return SEC_PAR_RAD * p_um * 1e-3 / f_mm


def diffraction_sec(lam_nm: float, d_mm: float) -> float:
    """λ/D en secondes d'arc."""
    return SEC_PAR_RAD * lam_nm * 1e-6 / d_mm


def largeur_etoile(seeing: float, lam_nm: float, d_mm: float) -> float:
    """Largeur à mi-hauteur (″) de l'étoile (hypothèse : seeing et Airy ajoutés en quadrature)."""
    return math.hypot(seeing, AIRY_FWHM * diffraction_sec(lam_nm, d_mm))


def part_pixel_central(p_sec: float, fwhm_sec: float) -> float:
    """Part du flux d'une étoile gaussienne centrée sur un pixel carré de côté p : erf(p / (2√2 σ))²."""
    sigma = fwhm_sec / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    return math.erf(p_sec / (2.0 * math.sqrt(2.0) * sigma)) ** 2


def etat_echantillonnage(pixels_par_fwhm: float) -> str:
    if pixels_par_fwhm < 2.0:
        return 'sous'
    if pixels_par_fwhm > 3.0:
        return 'sur'
    return 'bien'


def rapport_fd(d_mm: float, n: float, p_um: float, seeing: float, lam_nm: float) -> dict:
    """Tout ce qu'affiche le montage « rapport f/D » ; signaux relatifs au réglage de départ (250 mm, f/8, 3,76 µm,
    même seeing et même λ)."""
    f = n * d_mm
    ps = echantillonnage(p_um, f)
    fw = largeur_etoile(seeing, lam_nm, d_mm)
    d0, n0, p0 = REFERENCE_FD
    fw0 = largeur_etoile(seeing, lam_nm, d0)
    ps0 = echantillonnage(p0, n0 * d0)
    part = part_pixel_central(ps, fw)
    part0 = part_pixel_central(ps0, fw0)
    return {'f': f, 'echelle': echelle_sec_mm(f), 'pixel': ps, 'fwhm': fw, 'diffraction': diffraction_sec(lam_nm, d_mm),
            'airy_fwhm': AIRY_FWHM * diffraction_sec(lam_nm, d_mm), 'nyquist_diffraction': diffraction_sec(lam_nm, d_mm) / 2.0,
            'pixels_par_fwhm': fw / ps, 'etat': etat_echantillonnage(fw / ps), 'eclairement': 1.0 / (n * n),
            'etendu_relatif': (p_um / n) ** 2 / (p0 / n0) ** 2, 'flux_etoile_relatif': (d_mm / d0) ** 2,
            'part_centrale': part, 'part_reference': part0, 'pic_etoile_relatif': (d_mm / d0) ** 2 * part / part0,
            'pose_relative': (n / n0) ** 2 * (p0 / p_um) ** 2}


def pixels_etoile(p_sec: float, fwhm_sec: float, demi: int) -> list:
    """Part du flux dans chaque pixel d'une fenêtre (2·demi + 1)², étoile gaussienne centrée sur le pixel central."""
    sigma = fwhm_sec / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    s = math.sqrt(2.0) * sigma
    un = [0.5 * (math.erf((i + 0.5) * p_sec / s) - math.erf((i - 0.5) * p_sec / s)) for i in range(-demi, demi + 1)]
    return [[a * b for a in un] for b in un]

"""Spectrographe et résolution spectrale (sans Qt, jumeau de ``src/calc/spectrographe.ts`` de Coupole Web).

Un spectrographe à réseau : fente de largeur s, collimateur de focale f_coll, réseau de ρ traits par millimètre éclairé
sur une longueur L sous l'incidence α, caméra de focale f_cam.  Équation des réseaux m λ ρ = sin α + sin β ; N = ρ L
traits éclairés, pouvoir de résolution théorique R = m N (critère de Rayleigh : un maximum sur le premier zéro du
voisin) ; image de la fente dans le spectre Δλ_fente = s cos α / (m ρ f_coll), soit R_fente = λ/Δλ_fente.
Profil instrumental : la fente (rectangle de largeur Δλ_fente) convoluée par la figure de diffraction du réseau,
sinc²(π (λ − λ₀)/δ) avec δ = λ/(m N) — limite d'un grand nombre de traits — calculé exactement avec le sinus intégral
Si (∫ sinc² = [Si(2πu) − sin²(πu)/(πu)]/π), Si par sa série puis par la fraction continue de Numerical Recipes
(section « Fresnel Integrals, Cosine and Sine Integrals »).

Valeurs publiées (vérifiées par SageMath : outils/verif_anim/spectrographe_verif.sage) :
  - longueurs d'onde dans l'air et intensités relatives : NIST Atomic Spectra Database (version 5.12), Na I, Hg I,
    H I, [N II], [O II] ;
  - les deux raies à 0,32 nm autour de 500 nm et R = 1 000 / 4 000 : cours « Ondes et instruments », transparent II.54 ;
  - R des spectrographes cités par le cours : SOPHIE 75 000 (II.56), NARVAL 65 000 (II.57), FLAMES-GIRAFFE ≈ 13 000
    (II.69) ; R = k N et l'exemple 1 200 traits/mm sur 5 cm : cours, séance 5 ;
  - masses atomiques : IUPAC (valeurs standard abrégées) ; constante de Boltzmann et u : CODATA 2018.
Hypothèses (affichées) : optiques parfaites ; raies infiniment fines (la largeur thermique d'une nébuleuse est
seulement indiquée) ; rapports d'intensité [N II]/Hα et [O II] choisis (voir NOTICE)."""
from __future__ import annotations

import math

C_KMS = 299792.458
K_B = 1.380649e-23            # J/K (exacte, SI 2019)
U_KG = 1.66053906660e-27      # kg (CODATA 2018)
SEC_PAR_RAD = 648000.0 / math.pi
RAYLEIGH_CREUX = 8.0 / math.pi ** 2      # creux de deux sinc² égales au critère de Rayleigh : 0,8106

# ------------------------------------------------------------ sources : (λ dans l'air en nm, intensité relative)
SOURCES = {
    # cours, transparent II.54 : deux raies d'émission égales séparées de 0,32 nm autour de 500 nm
    'cours': ((499.84, 1.0), (500.16, 1.0)),
    # lampe à sodium : D2 et D1 (NIST, intensités 80 000 et 40 000)
    'sodium': ((588.995095, 1.0), (589.592424, 0.5)),
    # lampe à mercure : le doublet jaune (NIST, intensités 1 000 et 900)
    'mercure': ((576.9610, 1.0), (579.0670, 0.9)),
    # nébuleuse : [N II] 654,805, Hα 656,279 (raie observée, multiplet), [N II] 658,345 ; 6583/6548 = rapport des
    # probabilités de transition NIST (même niveau haut) ; [N II] 6583 / Hα = 1/3 : choix, varie d'un objet à l'autre
    'halpha': ((654.805, 1.0 / 3.0 / 2.963), (656.279, 1.0), (658.345, 1.0 / 3.0)),
    # galaxie : le doublet [O II] 372,6032 / 372,8815 (Ritz, NIST) ; 3729/3726 ≈ 1,5 (gaz peu dense, choix)
    'oii': ((372.6032, 1.0), (372.8815, 1.5)),
}
PAIRES = {'cours': (0, 1), 'sodium': (0, 1), 'mercure': (0, 1), 'halpha': (1, 2), 'oii': (0, 1)}
# élément émetteur des raies de la paire (masse en u, IUPAC) et température supposée pour la largeur thermique
ELEMENTS = {'cours': None, 'sodium': None, 'mercure': None, 'halpha': ('H', 1.008), 'oii': ('O', 15.999)}
T_NEBULEUSE = 1.0e4           # K, ordre de grandeur d'une région H II (hypothèse)
SOURCES_ORDRE = ('cours', 'sodium', 'mercure', 'halpha', 'oii')
INSTRUMENTS = (('spectro_ohp', 75000.0), ('narval', 65000.0), ('giraffe', 13000.0))
RESEAUX = (300, 600, 1200, 1800)        # traits par millimètre (valeurs courantes, réglables)
TELESCOPES = (('t193', 1.93), ('vlt', 8.2))   # m : télescope de 1,93 m de l'OHP (II.56) et VLT (II.43)


# ------------------------------------------------------------ sinus intégral
def si(x: float) -> float:
    """Si(x) = ∫₀ˣ sin t / t dt (impaire).  Série pour |x| ≤ 2, sinon fraction continue de E₁(ix) (Lentz modifié,
    Numerical Recipes) ; précision ≈ 1e-15."""
    t = abs(x)
    if t == 0.0:
        return 0.0
    if t <= 2.0:
        s, terme, k = 0.0, t, 0
        while True:
            contrib = terme / (2 * k + 1)
            s += contrib
            if abs(contrib) < 1e-17 * abs(s):
                break
            k += 1
            terme *= -t * t / ((2 * k) * (2 * k + 1))
        res = s
    else:
        # h = fraction continue de E₁(it) (Lentz), puis Ci + i(Si − π/2) = −e^{−it} h
        br, bi = 1.0, t
        cr, ci_ = 1.0 / 1e-300, 0.0
        den = br * br + bi * bi
        dr, di = br / den, -bi / den
        hr, hi = dr, di
        for i in range(2, 200):
            a = -float((i - 1) * (i - 1))
            br += 2.0
            # d = 1 / (a d + b)
            xr, xi = a * dr + br, a * di + bi
            den = xr * xr + xi * xi
            dr, di = xr / den, -xi / den
            # c = b + a / c
            den = cr * cr + ci_ * ci_
            cr, ci_ = br + a * cr / den, bi - a * ci_ / den
            delr, deli = cr * dr - ci_ * di, cr * di + ci_ * dr
            hr, hi = hr * delr - hi * deli, hr * deli + hi * delr
            if abs(delr - 1.0) + abs(deli) < 1e-16:
                break
        co, sn = math.cos(t), math.sin(t)
        # (cos t − i sin t) h
        h_im = co * hi - sn * hr
        res = math.pi / 2.0 + h_im
    return res if x > 0 else -res


def _g(u: float) -> float:
    """∫₀ᵘ sinc²(πv) dv = [Si(2πu) − sin²(πu)/(πu)]/π (impaire)."""
    if u == 0.0:
        return 0.0
    pu = math.pi * u
    if abs(pu) < 1e-4:
        return u - pu * pu * u / 9.0
    return (si(2.0 * pu) - math.sin(pu) ** 2 / pu) / math.pi


def sinc2(u: float) -> float:
    if u == 0.0:
        return 1.0
    x = math.pi * u
    return (math.sin(x) / x) ** 2


def profil(x: float, a: float, delta: float) -> float:
    """Profil instrumental en x = λ − λ₀ (nm) : rectangle de largeur a convolué par sinc²(πx/δ), normalisé à
    (1/a)∫ ; vaut 1 au centre si a → 0, et son aire vaut δ."""
    if a < 1e-6 * delta:
        return sinc2(x / delta)
    return delta / a * (_g((x + a / 2.0) / delta) - _g((x - a / 2.0) / delta))


def largeur_profil(a: float, delta: float) -> float:
    """Largeur à mi-hauteur (nm) du profil instrumental (dichotomie)."""
    p0 = profil(0.0, a, delta)
    lo, hi = 0.0, a / 2.0 + delta
    for _ in range(50):
        mi = 0.5 * (lo + hi)
        if profil(mi, a, delta) > 0.5 * p0:
            lo = mi
        else:
            hi = mi
    return lo + hi


# ------------------------------------------------------------ le spectrographe
def instrument(lam_nm: float, rho: float, m: int, alpha_deg: float, l_mm: float, s_um: float, f_coll: float,
               f_cam: float, d_tel: float) -> dict:
    """Grandeurs du spectrographe à la longueur d'onde λ (ρ en traits/mm, longueurs en mm, fente en µm, D du
    télescope en m)."""
    al = math.radians(alpha_deg)
    sb = m * rho * lam_nm * 1e-6 - math.sin(al)
    possible = abs(sb) <= 1.0
    beta = math.asin(sb) if possible else float('nan')
    n = rho * l_mm
    r_diff = m * n
    delta = lam_nm / r_diff
    a = s_um * 1e-3 * math.cos(al) / (m * rho * f_coll) * 1e6
    fw = largeur_profil(a, delta)
    w = l_mm * math.cos(al)                  # diamètre du faisceau collimaté (mm)
    n_tel = f_coll / w                       # f/D du télescope adapté au collimateur
    phi = s_um * 1e-3 / (n_tel * d_tel * 1000.0) * SEC_PAR_RAD
    out = {'possible': possible, 'beta': math.degrees(beta) if possible else float('nan'), 'n': n, 'r_diff': r_diff,
           'delta': delta, 'fente_nm': a, 'r_fente': lam_nm / a, 'fwhm': fw, 'r_instr': lam_nm / fw,
           'faisceau': w, 'f_tel': n_tel, 'fente_ciel': phi, 'dv': C_KMS / (lam_nm / fw)}
    if possible:
        cb = math.cos(beta)
        out['dispersion'] = cb / (m * rho * f_cam) * 1e6          # nm par mm sur le détecteur
        out['image_fente'] = s_um * f_cam / f_coll * math.cos(al) / cb   # µm
    else:
        out['dispersion'] = out['image_fente'] = float('nan')
    return out


def angle_sortie(lam_nm: float, rho: float, m: int, alpha_deg: float) -> float | None:
    sb = m * rho * lam_nm * 1e-6 - math.sin(math.radians(alpha_deg))
    return math.degrees(math.asin(sb)) if abs(sb) <= 1.0 else None


def raies(source: str) -> tuple:
    return SOURCES[source]


def paire(source: str) -> tuple:
    i, j = PAIRES[source]
    s = SOURCES[source]
    return s[i][0], s[j][0]


def r_necessaire(source: str) -> float:
    l1, l2 = paire(source)
    return 0.5 * (l1 + l2) / abs(l2 - l1)


def largeur_thermique(source: str) -> float | None:
    """Largeur à mi-hauteur Doppler (nm) de la première raie de la paire à T = 10⁴ K : λ √(8 ln2 kT/m)/c."""
    e = ELEMENTS[source]
    if e is None:
        return None
    lam = paire(source)[0]
    v = math.sqrt(8.0 * math.log(2.0) * K_B * T_NEBULEUSE / (e[1] * U_KG))
    return lam * v / (C_KMS * 1000.0)


def spectre(source: str, xs, a: float, delta: float) -> list:
    """Spectre observé (non normalisé) aux longueurs d'onde xs : Σ I · profil(λ − λᵢ)/δ (chaque raie d'aire I)."""
    return [sum(i * profil(x - l, a, delta) / delta for l, i in SOURCES[source]) for x in xs]


def fenetre(source: str, fwhm: float) -> tuple:
    ls = [l for l, _ in SOURCES[source]]
    c = 0.5 * (min(ls) + max(ls))
    demi = 0.7 * (max(ls) - min(ls)) + 3.0 * fwhm
    return c - demi, c + demi


def separation(source: str, a: float, delta: float) -> dict:
    """Les deux raies de la paire sont-elles séparées ?  Creux = minimum du spectre entre les deux raies rapporté au
    plus faible des deux maxima (spectre aux longueurs d'onde des raies) ; « résolues » si creux ≤ 8/π² (critère de
    Rayleigh pour deux sinc² égales), « à peine » s'il y a un creux plus faible, « confondues » sinon."""
    l1, l2 = paire(source)
    n = 64
    xs = [l1 + (l2 - l1) * k / n for k in range(n + 1)]
    ys = spectre(source, xs, a, delta)
    k = min(range(1, n), key=lambda q: ys[q])
    # raffinage du minimum (section dorée sur l'intervalle voisin)
    lo, hi = xs[k - 1], xs[k + 1]
    g = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(40):
        c, d = hi - g * (hi - lo), lo + g * (hi - lo)
        if spectre(source, [c], a, delta)[0] < spectre(source, [d], a, delta)[0]:
            hi = d
        else:
            lo = c
    xm = 0.5 * (lo + hi)
    ym = spectre(source, [xm], a, delta)[0]
    pic = min(ys[0], ys[-1])
    creux = ym / pic
    etat = 'resolues' if creux <= RAYLEIGH_CREUX else ('a_peine' if creux < 0.999 else 'confondues')
    return {'creux': creux, 'x_min': xm, 'etat': etat}


def courbe_resolution(lam_nm: float, rho: float, m: int, alpha_deg: float, l_mm: float, f_coll: float,
                      s_min: float = 5.0, s_max: float = 500.0, n: int = 40) -> list:
    """(s en µm, R_fente, R = λ/FWHM) pour des fentes de s_min à s_max (échelle logarithmique)."""
    al = math.radians(alpha_deg)
    delta = lam_nm / (m * rho * l_mm)
    out = []
    for k in range(n + 1):
        s = s_min * (s_max / s_min) ** (k / n)
        a = s * 1e-3 * math.cos(al) / (m * rho * f_coll) * 1e6
        out.append((s, lam_nm / a, lam_nm / largeur_profil(a, delta)))
    return out

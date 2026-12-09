"""Microlentille gravitationnelle (sans Qt, jumeau de ``src/calc/microlentille.ts`` de Coupole Web).

Une étoile « lentille » de masse M, à la distance D_L, passe presque devant une étoile « source » plus lointaine (D_S).
Rayon d'Einstein θ_E = √(4 G M / c² · (D_S − D_L) / (D_L D_S)) ; les angles sont comptés en unités de θ_E.  Lentille
ponctuelle (Paczyński 1986, ApJ 304, 1) : une source à la distance u de la lentille a deux images, en
θ± = (u ± √(u² + 4))/2, d'éclats A± = (A ± 1)/2, et l'amplification totale vaut A(u) = (u² + 2)/(u √(u² + 4)) ; la
source passe au plus près à u₀ à l'instant t₀ et parcourt θ_E en t_E : u(t)² = u₀² + ((t − t₀)/t_E)².

Lentille double (étoile + planète, rapport de masse q, écart s en θ_E) : équation des lentilles ζ = z − Σ mᵢ/(z̄ − zᵢ)
(notation complexe), mise sous forme d'un polynôme de degré 5 en z (Witt et Mao 1995, ApJ 447, L105), dont 3 ou 5
racines sont des images ; éclat de chaque image 1/|1 − |Σ mᵢ/(z̄ − zᵢ)²|²|.  Courbes critiques Σ mᵢ/(z − zᵢ)² = e^{iφ}
(polynôme de degré 4, Witt 1990, A&A 236, 311), caustiques = leurs images par l'équation des lentilles.  Source de rayon
ρ (en θ_E), de brillance uniforme : près d'une caustique, l'amplification est l'aire des images rapportée à celle de la
source (Gould et Gaucherel 1997, ApJ 477, 580) : contours des images du bord de la source (40 points ; chaque racine
reliée à la plus proche de sa position prolongée ; intervalles où une image naît ou meurt redécoupés 8 × 8 fois), aires
par le théorème de Green, comptées avec le signe de det J, rapportées à l'aire du polygone du bord ; ailleurs, source
ponctuelle.

Valeurs publiées (vérifiées par SageMath : outils/verif_anim/microlentille_verif.sage) :
  - GM☉ = 1,327 124 4 × 10²⁰ m³ s⁻² et GM⊕ = 3,986 004 × 10¹⁴ m³ s⁻² (UAI 2015, résolution B3), pc et ua (UAI 2015 B2,
    2012 B2), c (SI) ;
  - A(0,15) = 6,7, A(0,3) = 3,4, A(0,6) = 1,9 : cours « Ondes et instruments », transparent III.13 ;
  - OGLE-2005-BLG-390 (Beaulieu et al. 2006, Nature 439, 437, tableau 1) : u₀ = 0,359, t_E = 11,03 j, q = 7,6 × 10⁻⁵,
    d = 1,610, θ = 2,756 rad, t* = 0,282 j (ρ = t*/t_E) ; étoile de 0,22 M☉ à D_L = 6,6 kpc, source à 8,5 kpc ;
    planète de 5,5 M⊕ ; A_max = 3,0 ;
  - Roman : environ 1 400 planètes liées attendues (Penny et al. 2019, ApJS 241, 3).
Hypothèses (affichées) : source uniforme (sans assombrissement centre-bord), mouvement rectiligne, ni parallaxe ni
mouvement orbital de la planète ; sens de l'axe planète → étoile choisi pour que l'écart d'OGLE-2005-BLG-390 tombe après
le pic, comme observé."""
from __future__ import annotations

import math

import numpy as np

GM_SOLEIL = 1.3271244e20          # m³ s⁻² (UAI 2015 B3)
GM_TERRE = 3.986004e14            # m³ s⁻² (UAI 2015 B3)
C = 299792458.0
PC = 3.0856775814913673e16        # m (UAI 2015 B2)
UA = 149597870700.0               # m (UAI 2012 B2)
JOUR = 86400.0
AN = 365.25                       # jours (année julienne)
MAS_PAR_RAD = 648000000.0 / math.pi
TERRES_PAR_SOLEIL = GM_SOLEIL / GM_TERRE
COURS = (0.15, 0.3, 0.6)          # paramètres d'impact du schéma du cours (III.13)
N_BORD = 40                       # points du bord de la source (contours des images)
N_SOUS, PROF_SOUS = 8, 2          # intervalle où une image naît ou meurt : 8 × 8 morceaux
CORDE = 4.0                       # … ou dont un morceau d’image dépasse 4 ρ
ALLONGE = 3.0                     # … et 3 fois la longueur moyenne des morceaux
DEMI_FENETRE = 2.5                # la courbe de lumière couvre t₀ ± 2,5 t_E
N_COURBE = 200
N_PHI = 128                       # points par courbe critique
TOL_IMAGE = 1e-6

EVENEMENTS = {
    # Beaulieu et al. 2006 (Nature 439, 437) : tableau 1 et texte ; ρ = t*/t_E
    'ogle390': {'u0': 0.359, 'te': 11.03, 'masse': 0.22, 'dl': 6.6, 'ds': 8.5, 'planete': True,
                'logq': math.log10(7.6e-5), 's': 1.610, 'alpha': math.degrees(2.756), 'rho': 0.282 / 11.03},
}


# ------------------------------------------------------------ lentille ponctuelle
def amplification(u: float) -> float:
    """A(u) = (u² + 2)/(u √(u² + 4)) (Paczyński 1986)."""
    u = max(abs(u), 1e-12)
    return (u * u + 2.0) / (u * math.sqrt(u * u + 4.0))


def u_de_t(tau: float, u0: float) -> float:
    """Distance source–lentille en θ_E à l'instant τ = (t − t₀)/t_E."""
    return math.hypot(u0, tau)


def images_ponctuelle(u: float) -> tuple:
    """(θ₊, θ₋, A₊, A₋) : positions (en θ_E, comptées depuis la lentille vers la source) et éclats des deux images."""
    r = math.sqrt(u * u + 4.0)
    a = amplification(u)
    return (u + r) / 2.0, (u - r) / 2.0, (a + 1.0) / 2.0, (a - 1.0) / 2.0


def theta_e_mas(masse: float, dl_kpc: float, ds_kpc: float) -> float:
    """Rayon d'Einstein en millisecondes d'arc (0 si la lentille n'est pas devant la source)."""
    if dl_kpc <= 0.0 or ds_kpc <= dl_kpc:
        return 0.0
    dl, ds = dl_kpc * 1000.0 * PC, ds_kpc * 1000.0 * PC
    return math.sqrt(4.0 * GM_SOLEIL * masse / (C * C) * (ds - dl) / (dl * ds)) * MAS_PAR_RAD


def rayon_einstein_ua(theta_mas: float, dl_kpc: float) -> float:
    return theta_mas / MAS_PAR_RAD * dl_kpc * 1000.0 * PC / UA


def mouvement_mas_an(theta_mas: float, te_jours: float) -> float:
    return theta_mas / (te_jours / AN)


# ------------------------------------------------------------ lentille double
def lentilles(q: float, s: float) -> tuple:
    """(m₁, m₂, z₁, z₂) : fractions de masse et positions (réelles, origine au centre de masse) de l'étoile (1) et de la
    planète (2), l'axe allant de la planète vers l'étoile."""
    m1, m2 = 1.0 / (1.0 + q), q / (1.0 + q)
    return m1, m2, s * m2, -s * m1


def _mul(a, b):
    """Produit de polynômes (coefficients du plus haut degré au plus bas, en colonnes : forme (n, k))."""
    n, ka = a.shape
    kb = b.shape[1]
    out = np.zeros((n, ka + kb - 1), dtype=complex)
    for i in range(ka):
        for j in range(kb):
            out[:, i + j] += a[:, i] * b[:, j]
    return out


def polynome(zeta, q: float, s: float):
    """Coefficients (n, 6) du polynôme de degré 5 dont les images de ζ sont des racines (Witt et Mao 1995)."""
    m1, m2, z1, z2 = lentilles(q, s)
    zeta = np.atleast_1d(np.asarray(zeta, dtype=complex))
    n = zeta.size
    zb = np.conj(zeta)
    un = np.ones(n, dtype=complex)
    D = np.stack([un, -(z1 + z2) * un, z1 * z2 * un], axis=1)
    N = np.stack([zb, 1.0 - zb * (z1 + z2), zb * z1 * z2 - m1 * z2 - m2 * z1], axis=1)
    P1, P2 = N - z1 * D, N - z2 * D
    gauche = _mul(np.stack([un, -zeta], axis=1), _mul(P1, P2))
    droite = _mul(D, m1 * P2 + m2 * P1)
    gauche[:, 1:] -= droite
    return gauche


def racines(coefs):
    """Racines de chaque ligne (n, k) de coefficients (valeurs propres des matrices compagnes)."""
    coefs = np.asarray(coefs, dtype=complex)
    n, k = coefs.shape
    d = k - 1
    M = np.zeros((n, d, d), dtype=complex)
    M[:, 0, :] = -coefs[:, 1:] / coefs[:, :1]
    if d > 1:
        M[:, np.arange(1, d), np.arange(0, d - 1)] = 1.0
    return np.linalg.eigvals(M)


def racines_depuis(coefs, depart, iterations: int = 12):
    """Racines de chaque ligne de coefficients par la méthode d'Aberth-Ehrlich partie de `depart` (n, k − 1) (racines
    voisines connues) ; les lignes qui n'ont pas convergé passent par les valeurs propres (`racines`)."""
    coefs = np.asarray(coefs, dtype=complex)
    k = coefs.shape[1]
    d = k - 1
    hors = ~np.eye(d, dtype=bool)[None]
    z = np.array(depart, dtype=complex)
    # départs confondus (racine double aux deux bouts) : légèrement écartés
    z = z + 1e-9 * np.exp(2j * np.pi * (np.arange(d) + 0.25) / d) * (1.0 + np.abs(z))
    ok = np.zeros(len(z), dtype=bool)
    actifs = np.arange(len(z))
    with np.errstate(all='ignore'):
        for _ in range(iterations):
            za, ca = z[actifs], coefs[actifs]
            p = np.zeros(za.shape, dtype=complex)
            dp = np.zeros(za.shape, dtype=complex)
            for i in range(k):
                dp = dp * za + p
                p = p * za + ca[:, i:i + 1]
            r = p / dp
            ecarts = za[:, :, None] - za[:, None, :]
            somme = (1.0 / np.where(hors, ecarts, np.inf)).sum(axis=2)
            w = r / (1.0 - r * somme)
            w = np.where(np.isfinite(w), w, 0.0)
            za = za - w
            z[actifs] = za
            fini = (np.abs(w) <= 1e-12 * (1.0 + np.abs(za))).all(axis=1)
            ok[actifs[fini]] = True
            actifs = actifs[~fini]
            if not len(actifs):
                break
        # racines distinctes et finies, sinon valeurs propres
        ecarts = np.abs(z[:, :, None] - z[:, None, :])
        ok &= np.isfinite(z).all(axis=1) & (np.where(hors, ecarts, np.inf).min(axis=(1, 2)) > 1e-10)
    if not ok.all():
        z[~ok] = racines(coefs[~ok])
    return z


def polir(coefs, z, n: int = 2):
    """Deux pas de Newton sur chaque racine (précision de la machine)."""
    k = coefs.shape[1]
    for _ in range(n):
        p = np.zeros(z.shape, dtype=complex)
        dp = np.zeros(z.shape, dtype=complex)
        for i in range(k):
            dp = dp * z + p
            p = p * z + coefs[:, i:i + 1]
        ok = np.abs(dp) > 1e-300
        z = np.where(ok, z - p / np.where(ok, dp, 1.0), z)
    return z


def images_double(zeta, q: float, s: float):
    """Pour chaque ζ : (positions (n, 5), éclats (n, 5), masque des images retenues (n, 5))."""
    m1, m2, z1, z2 = lentilles(q, s)
    zeta = np.atleast_1d(np.asarray(zeta, dtype=complex))
    coefs = polynome(zeta, q, s)
    z = polir(coefs, racines(coefs))
    zb = np.conj(z)
    res = np.abs(zeta[:, None] - (z - m1 / (zb - z1) - m2 / (zb - z2)))
    der = m1 / (zb - z1) ** 2 + m2 / (zb - z2) ** 2
    garde = res < TOL_IMAGE * (1.0 + np.abs(der))     # les racines parasites ne vérifient pas l'équation des lentilles
    det = 1.0 - np.abs(der) ** 2
    ecl = 1.0 / np.maximum(np.abs(det), 1e-12)
    return z, ecl, garde


def amplification_double(zeta, q: float, s: float):
    """Amplification d'une source ponctuelle (tableau)."""
    _, ecl, garde = images_double(zeta, q, s)
    return np.where(garde, ecl, 0.0).sum(axis=1)


def critiques_caustiques(q: float, s: float, n: int = N_PHI):
    """(courbes critiques, caustiques) : tableaux complexes de 4 n points (4 racines par angle φ)."""
    m1, m2, z1, z2 = lentilles(q, s)
    phi = 2.0 * math.pi * (np.arange(n) + 0.5) / n
    e = np.exp(1j * phi)
    un = np.ones(n, dtype=complex)
    a = np.stack([un, -2.0 * z1 * un, z1 * z1 * un], axis=1)          # (z − z₁)²
    b = np.stack([un, -2.0 * z2 * un, z2 * z2 * un], axis=1)          # (z − z₂)²
    coefs = -e[:, None] * _mul(a, b)
    coefs[:, 2:] += m1 * b + m2 * a
    z = racines(coefs).ravel()
    zb = np.conj(z)
    zeta = z - m1 / (zb - z1) - m2 / (zb - z2)
    return z, zeta


def trajectoire(tau, u0: float, alpha_deg: float):
    """Position de la source (complexe, en θ_E) : mouvement rectiligne d'angle α avec l'axe, passage à u₀."""
    a = math.radians(alpha_deg)
    tau = np.asarray(tau, dtype=float)
    return (tau * math.cos(a) - u0 * math.sin(a)) + 1j * (tau * math.sin(a) + u0 * math.cos(a))


def distance_caustique(zeta, caustique):
    """Distance de chaque ζ au point le plus proche de la caustique."""
    zeta = np.atleast_1d(np.asarray(zeta, dtype=complex))
    if caustique is None or len(caustique) == 0:
        return np.abs(zeta)
    return np.abs(zeta[:, None] - caustique[None, :]).min(axis=1)


def seuil_fini(rho: float) -> float:
    """Distance à la caustique en deçà de laquelle la taille de la source est prise en compte."""
    return 3.0 * rho + 0.005


def apparier(avant, apres):
    """Range les racines `apres` (m, 5) dans l'ordre de leurs plus proches voisines dans `avant` (m, 5) : appariement
    glouton, la paire la plus proche d'abord, sans jamais perdre ni doubler une racine."""
    m, n = avant.shape
    d = np.abs(avant[:, :, None] - apres[:, None, :]).reshape(m, n * n)
    out = np.empty_like(apres)
    lignes = np.arange(m)
    for _ in range(n):
        k = np.argmin(d, axis=1)
        i, j = k // n, k % n
        out[lignes, i] = apres[lignes, j]
        d = d.reshape(m, n, n)
        d[lignes, i, :] = np.inf
        d[lignes, :, j] = np.inf
        d = d.reshape(m, n * n)
    return out


def suivre_bord(centres, rho: float, q: float, s: float, n_bord: int = N_BORD):
    """Racines du polynôme le long du bord de chaque source (m, n_bord + 1, 5), chacune reliée à sa plus proche voisine
    au point précédent, avec les bords eux-mêmes (m, n_bord + 1)."""
    centres = np.atleast_1d(np.asarray(centres, dtype=complex))
    m = centres.size
    bord = centres[:, None] + rho * np.exp(2j * math.pi * np.arange(n_bord + 1) / n_bord)[None, :]
    coefs = polynome(bord.ravel(), q, s)
    # départ : racines au centre de chaque source (une seule valeur propre par source)
    z_c = racines(polynome(centres, q, s))
    depart = np.repeat(z_c, n_bord + 1, axis=0)
    Z = polir(coefs, racines_depuis(coefs, depart, 20)).reshape(m, n_bord + 1, 5)
    Z[:, 1] = apparier(Z[:, 0], Z[:, 1])
    for k in range(2, n_bord + 1):
        # appariement à la position prévue (prolongement linéaire des deux points précédents)
        Z[:, k] = apparier(2.0 * Z[:, k - 1] - Z[:, k - 2], Z[:, k])
    return bord, Z


def _lien(a: complex, b: complex) -> float:
    return 0.5 * (a.real * b.imag - a.imag * b.real)


def _raccords(zk, zk1, rk, rk1, sk, sk1) -> float:
    """Morceaux de contour qui manquent entre deux points du bord : une image qui disparaît (ou naît) sur la courbe
    critique avec sa partenaire de parité opposée (on relie l'image positive à la négative à la fin, la négative à la
    positive à la naissance), ou une image qui change de racine (on relie la fin à la naissance)."""
    fins = [t for t in range(len(zk)) if rk[t] and not rk1[t]]
    debuts = [t for t in range(len(zk)) if rk1[t] and not rk[t]]
    total = 0.0
    for pts, z, sg, naissance in ((fins, zk, sk, False), (debuts, zk1, sk1, True)):
        paires = sorted((abs(z[a] - z[b]), a, b) for i, a in enumerate(pts) for b in pts[i + 1:] if sg[a] != sg[b])
        pris = set()
        for _, a, b in paires:
            if a in pris or b in pris:
                continue
            pris.update((a, b))
            pos, neg = (a, b) if sg[a] > 0 else (b, a)
            total += _lien(z[neg], z[pos]) if naissance else _lien(z[pos], z[neg])
        pts[:] = [t for t in pts if t not in pris]
    paires = sorted((abs(zk[a] - zk1[b]), a, b) for a in fins for b in debuts)
    pris_a, pris_b = set(), set()
    for _, a, b in paires:
        if a in pris_a or b in pris_b:
            continue
        pris_a.add(a)
        pris_b.add(b)
        total += sk[a] * _lien(zk[a], zk1[b])
    return total


def _etat(w, Z, q: float, s: float):
    """(images réelles, signes de det J) des racines Z (…, 5) aux points w (…)."""
    m1, m2, z1, z2 = lentilles(q, s)
    zb = np.conj(Z)
    res = np.abs(w[..., None] - (Z - m1 / (zb - z1) - m2 / (zb - z2)))
    der = m1 / (zb - z1) ** 2 + m2 / (zb - z2) ** 2
    return res < TOL_IMAGE * (1.0 + np.abs(der)), np.sign(1.0 - np.abs(der) ** 2)


def _sous_bord(w0, w1, z0, z1, q: float, s: float):
    """Intervalles [w0, w1] du bord (racines z0, z1 (E, 5) aux bouts) redécoupés en N_SOUS morceaux : points (E,
    N_SOUS + 1) et racines appariées (E, N_SOUS + 1, 5)."""
    E = len(w0)
    ws = w0[:, None] + (w1 - w0)[:, None] * (np.arange(N_SOUS + 1) / N_SOUS)[None, :]
    coefs = polynome(ws[:, 1:-1].ravel(), q, s)
    zs = np.empty((E, N_SOUS + 1, 5), dtype=complex)
    zs[:, 0], zs[:, -1] = z0, z1
    f = (np.arange(1, N_SOUS) / N_SOUS)[None, :, None]
    depart = (z0[:, None, :] + (z1 - z0)[:, None, :] * f).reshape(-1, 5)
    zs[:, 1:-1] = polir(coefs, racines_depuis(coefs, depart)).reshape(E, N_SOUS - 1, 5)
    zs[:, 1] = apparier(zs[:, 0], zs[:, 1])
    for j in range(2, N_SOUS + 1):
        zs[:, j] = apparier(2.0 * zs[:, j - 1] - zs[:, j - 2], zs[:, j])
    return ws, zs


def _pres_caustique(a, b, caustique):
    """(C,) : vrai si un point de la caustique est à moins d'une demi-longueur du segment [a, b] (deux traversées de
    caustique peuvent alors tenir dans un seul intervalle : petite caustique entière dans la source)."""
    ab = b - a
    lg = np.abs(ab)
    centre = 0.5 * (a + b)
    # seuls comptent les points de la caustique proches d'au moins un segment
    utiles = caustique[(np.abs(caustique[None, :] - centre[:, None]) < lg[:, None]).any(axis=0)]
    if len(utiles) == 0:
        return np.zeros(len(a), dtype=bool)
    L2 = np.maximum(lg ** 2, 1e-300)[:, None]
    t = np.clip(np.real((utiles[None, :] - a[:, None]) * np.conj(ab)[:, None]) / L2, 0.0, 1.0)
    d = np.abs(utiles[None, :] - (a[:, None] + t * ab[:, None])).min(axis=1)
    return d < 0.5 * lg


def _somme(ws, zs, q: float, s: float, prof: int, corde: float, caustique=None):
    """Aire (E,) des images de E morceaux de bord (points ws (E, K + 1), racines zs (E, K + 1, 5)) : morceaux de
    contour signés ; les intervalles où une image naît ou meurt, ou dont un morceau d'image dépasse la longueur
    `corde`, sont redécoupés (prof fois au plus) ; au dernier niveau, raccords sur la courbe critique."""
    reel, sg = _etat(ws, zs, q, s)
    seg = reel[:, :-1] & reel[:, 1:]
    morceaux = 0.5 * np.imag(np.conj(zs[:, :-1]) * zs[:, 1:]) * sg[:, :-1]
    change = (reel[:, :-1] != reel[:, 1:]).any(axis=2)
    if prof > 0:
        long_ = (np.where(seg, np.abs(zs[:, 1:] - zs[:, :-1]), 0.0) > corde[:, None, None]).any(axis=2)
        a_redecouper = change | long_
        if caustique is not None:
            ic, jc = np.nonzero(~a_redecouper)
            a_redecouper[ic, jc] = _pres_caustique(ws[ic, jc], ws[ic, jc + 1], caustique)
    else:
        a_redecouper = np.zeros_like(change)
    tot = np.where(seg & ~(change | a_redecouper)[:, :, None], morceaux, 0.0).sum(axis=(1, 2))
    ie, je = np.nonzero(a_redecouper)
    if len(ie):
        w2, z2 = _sous_bord(ws[ie, je], ws[ie, je + 1], zs[ie, je], zs[ie, je + 1], q, s)
        np.add.at(tot, ie, _somme(w2, z2, q, s, prof - 1, corde[ie] / N_SOUS))
    if prof == 0:
        for e, j in zip(*np.nonzero(change)):
            r0, r1 = reel[e, j], reel[e, j + 1]
            tot[e] += sum(sg[e, j, t] * _lien(zs[e, j, t], zs[e, j + 1, t]) for t in range(5) if r0[t] and r1[t])
            tot[e] += _raccords(zs[e, j], zs[e, j + 1], r0, r1, sg[e, j], sg[e, j + 1])
    return tot


def aire_images(bord, Z, q: float, s: float, rho: float | None = None, caustique=None):
    """Aire totale des images (théorème de Green) : Σ sur les morceaux de contour d'images réelles de
    signe(det J) × ½ Im(z̄ₖ zₖ₊₁), plus les raccords sur les courbes critiques ; intervalles où une image naît ou meurt,
    trop étirés (morceau d'image plus long que CORDE ρ) ou proches d'une caustique, redécoupés.  Rend aussi le masque
    des images réelles."""
    if rho is None:
        rho = float(np.abs(bord[0, 1] - bord[0, 0])) * bord.shape[1] / (2.0 * math.pi)
    reel = _etat(bord, Z, q, s)[0]
    if caustique is None:
        caustique = critiques_caustiques(q, s)[1]
    # longueur au-delà de laquelle un morceau d'image est redécoupé : CORDE ρ, ou ALLONGE fois la longueur moyenne des
    # morceaux de cette source (une image très amplifiée mais régulière n'a pas à l'être)
    seg = reel[:, :-1] & reel[:, 1:]
    lg = np.where(seg, np.abs(Z[:, 1:] - Z[:, :-1]), 0.0)
    moyenne = lg.sum(axis=(1, 2)) / np.maximum(seg.sum(axis=(1, 2)), 1)
    corde = np.maximum(CORDE * rho, ALLONGE * moyenne)
    return _somme(bord, Z, q, s, PROF_SOUS, corde, caustique), reel


def aire_polygone(rho: float, n_bord: int = N_BORD) -> float:
    """Aire du polygone à n_bord côtés inscrit dans le bord de la source : on lui rapporte l'aire des images (polygones
    eux aussi), ce qui ôte l'essentiel de l'erreur due au nombre fini de points (0,4 % à 40 points sinon)."""
    return 0.5 * n_bord * rho * rho * math.sin(2.0 * math.pi / n_bord)


def amplification_finie_seule(centres, rho: float, n_bord: int = N_BORD):
    """Lentille seule, source de rayon ρ : aire des deux images (contours exacts) / aire du bord de la source."""
    centres = np.atleast_1d(np.asarray(centres, dtype=complex))
    bord = centres[:, None] + rho * np.exp(2j * math.pi * np.arange(n_bord + 1) / n_bord)[None, :]
    u = np.maximum(np.abs(bord), 1e-12)
    r = np.sqrt(u * u + 4.0)
    zp, zm = bord / u * (u + r) / 2.0, bord / u * (u - r) / 2.0
    aire = 0.5 * (np.imag(np.conj(zp[:, :-1]) * zp[:, 1:]) - np.imag(np.conj(zm[:, :-1]) * zm[:, 1:])).sum(axis=1)
    return aire / aire_polygone(rho, n_bord)


def amplification_source(zeta, rho: float, q: float | None, s: float, caustique=None):
    """Amplification (tableau) d'une source de rayon ρ : aire de ses images près d'une caustique (ou du point de la
    lentille seule quand q est None), source ponctuelle ailleurs."""
    zeta = np.atleast_1d(np.asarray(zeta, dtype=complex))
    if q is None:
        u = np.abs(zeta)
        out = np.array([amplification(x) for x in u])
        proche = np.nonzero(u < seuil_fini(rho))[0]
        if len(proche):
            out[proche] = amplification_finie_seule(zeta[proche], rho)
        return out
    out = amplification_double(zeta, q, s)
    proche = np.nonzero(distance_caustique(zeta, caustique) < seuil_fini(rho))[0]
    if len(proche):
        bord, Z = suivre_bord(zeta[proche], rho, q, s)
        out[proche] = aire_images(bord, Z, q, s, rho, caustique)[0] / aire_polygone(rho)
    return out


def courbe(u0: float, rho: float, q: float | None, s: float, alpha_deg: float, n: int = N_COURBE,
           demi: float = DEMI_FENETRE, max_fini: int = 40) -> dict:
    """Courbe de lumière sur τ ∈ [−demi, demi] : points réguliers, raffinés (au plus max_fini points calculés avec la
    taille de la source) là où la source frôle une caustique.  Rend τ, A, A d'une lentille seule (même source), et la
    caustique utilisée."""
    caus = critiques_caustiques(q, s)[1] if q is not None else None
    taus = np.linspace(-demi, demi, n)
    zeta = trajectoire(taus, u0, alpha_deg)
    if q is None:
        d = np.abs(zeta)
    else:
        d = distance_caustique(zeta, caus)
    proches = np.nonzero(d < seuil_fini(rho))[0]
    if len(proches):
        r = max(1, min(4, max_fini // len(proches)))
        pas = taus[1] - taus[0]
        ajout = []
        for i in proches:
            for k in range(1, r):
                for sgn in (-1.0, 1.0):
                    ajout.append(taus[i] + sgn * pas * k / r)
        taus = np.unique(np.concatenate([taus, np.array(ajout)]))
        taus = taus[(taus >= -demi) & (taus <= demi)]
        zeta = trajectoire(taus, u0, alpha_deg)
    a = amplification_source(zeta, rho, q, s, caus)
    seul = np.array([amplification(abs(z)) for z in zeta])
    return {'tau': taus, 'a': a, 'seul': seul, 'caustique': caus}


def ecart_planete(c: dict) -> tuple:
    """(écart relatif maximal A/A_seule − 1, τ où il est atteint) sur une courbe."""
    rel = c['a'] / c['seul'] - 1.0
    i = int(np.argmax(np.abs(rel)))
    return float(rel[i]), float(c['tau'][i])


def images_source(zeta: complex, rho: float, q: float | None, s: float, n_bord: int = N_BORD) -> list:
    """Contours des images du bord de la source, pour le dessin : liste de polylignes (tableaux complexes)."""
    if q is None:
        bord = zeta + rho * np.exp(2j * math.pi * np.arange(n_bord + 1) / n_bord)
        u = np.maximum(np.abs(bord), 1e-12)
        r = np.sqrt(u * u + 4.0)
        return [bord / u * (u + r) / 2.0, bord / u * (u - r) / 2.0]
    bord, Z = suivre_bord(np.array([zeta]), rho, q, s, n_bord)
    reel = _etat(bord, Z, q, s)[0]
    out = []
    for i in range(5):
        morceau = []
        for k in range(n_bord + 1):
            if reel[0, k, i]:
                morceau.append(Z[0, k, i])
            elif len(morceau) > 1:
                out.append(np.array(morceau))
                morceau = []
            else:
                morceau = []
        if len(morceau) > 1:
            out.append(np.array(morceau))
    return out

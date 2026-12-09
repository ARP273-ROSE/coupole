"""Foyers et trains de miroirs (sans Qt, jumeau de ``src/calc/trains_miroirs.ts`` de Coupole Web) : un télescope du VLT
et ses quatre foyers, le Newton, le Cassegrain et le Ritchey-Chrétien comparés par tracé exact de rayons, la
transmission d'un train de miroirs et la rotation de champ d'une monture alt-azimutale.

Valeurs publiées par l'ESO (vérifiées par SageMath : outils/verif_anim/foyers_verif.sage) :
  - VLT Report 58, « VLT Optics. Design of telescope optics », F. Merkle, B. Delabre et D. Enard (décembre 1989) :
    rayons de courbure, coniques et diamètres de M1 et M2, distance M1-M2, M3 → foyers, conversion au Cassegrain
    (M2 avancé de 28,2 mm), rendement des revêtements (§ 13) ;
  - VLT-SPE-ESO-10000-2723, « Requirements for VLT UT Instruments », issue 1 (2005) : focales, rapports f/D, échelles,
    champs des foyers Cassegrain et Nasmyth, réflectivité des miroirs, obstruction de M2 ;
  - VLT Report 61, « VLT Optics. Design of coudé optics », G. Avila, B. Delabre, D. Enard et F. Merkle (1990) : le train
    coudé M4-M8 (coordonnées, diamètres), F/49,9, 399 m, 1936 µm/″, champ de 2′ ;
  - VLT Report 63, « Field and pupil rotations for the VLT 8 m unit telescopes », G. Avila et K. Wirenstrand (1991) :
    rotation de champ aux foyers Cassegrain, Nasmyth et coudé, dérivées de la hauteur, de l'azimut et de l'angle
    parallactique.
Argent protégé et aluminium à 10 µm : M. Boccas, « Coating Gemini's mirrors with protected silver », Gemini
Newsletter 29 (décembre 2004).  Vitesse de rotation de la Terre : IERS Conventions (2010), tableau 1.1.

Repère des schémas : le télescope vise le zénith ; y vertical (m, origine au sommet de M1, vers le ciel), x horizontal
le long de l'axe d'élévation (vers le Nasmyth B), comme le tableau 4 du Report 61."""
from __future__ import annotations

import math

SEC_PAR_RAD = 648000.0 / math.pi

# ------------------------------------------------------------ le télescope (VLT Report 58, tableaux 1, 2 et 14)
R1 = 28.8                    # m, rayon de courbure de M1 (concave)
K1 = -1.00469                # conique de M1
R2 = 4.55357                 # m, rayon de courbure de M2 (convexe)
K2 = -1.66926                # conique de M2
D_M1 = 8.2                   # m, diamètre de M1
D_EFF = 8.0                  # m, diamètre utile (pupille définie par M2, foyer Nasmyth)
D_M2 = 1.116                 # m, diamètre utile de M2 (obstruction centrale)
DISTANCE_M1_M2 = 12.3964     # m
M3_NASMYTH = 6.8             # m, de M3 au foyer Nasmyth
M3_CASSEGRAIN = 5.0          # m, de M3 (relevé) au foyer Cassegrain
DEPLACEMENT_M2 = 0.0282      # m, M2 éloigné de M1 pour passer au Cassegrain
M3_DIMENSIONS = (0.866, 1.242)   # m, surface utile elliptique de M3 (tableau 11)
# publiées (VLT-SPE-ESO-10000-2723, tableaux 2 et 3)
EFL_NASMYTH_PUBLIEE = 120.0          # m, f/15,000, pupille de 8000 mm
EFL_CASSEGRAIN_PUBLIEE = 108.827     # m, f/13,4106, pupille de 8115 mm
PUPILLE_CASSEGRAIN = 8.115           # m
F_NASMYTH_PUBLIE = 15.0
F_CASSEGRAIN_PUBLIE = 13.4106
ECHELLE_PUBLIEE = {'cassegrain': 528.0, 'nasmyth': 582.0, 'coude': 1936.0}   # µm/″
CHAMP_PUBLIE = {'cassegrain': 15.0, 'nasmyth': 30.0, 'coude': 2.0}           # ′, champ total
# le train coudé (VLT Report 61, tableaux 1, 3 et 4) : (nom, x, y, diamètre utile) en m
COUDE = (('M4', 6.100, 2.500, 0.164), ('M5', 6.100, -6.097, 0.640), ('M6', 5.654, -2.928, 0.450),
         ('M7', -1.446, -10.815, 0.350), ('M8', 0.0, -7.503, 0.118))
FOYER_COUDE = (0.0, -13.060)
EFL_COUDE_PUBLIEE = 399.0            # m
F_COUDE_PUBLIE = 49.9

FOYERS = ('primaire', 'cassegrain', 'nasmyth', 'coude')
N_MIROIRS = {'primaire': 1, 'cassegrain': 2, 'nasmyth': 3, 'coude': 8}

# ------------------------------------------------------------ revêtements : réflectivité d'un miroir
R_ALUMINIUM_VISIBLE = 0.85           # rendement moyen visible du Report 58 (72 % = 0,85², 61 % = 0,85³) ; ≈ 85 % après
#                                      18 mois d'usage (VLT-SPE-ESO-10000-2723)
NASMYTH_ARGENT_REPORT58 = 0.75       # M1 aluminium + M2, M3 argent protégé : « environ 75 % » au Nasmyth (§ 13)
R_ARGENT_VISIBLE = math.sqrt(NASMYTH_ARGENT_REPORT58 / R_ALUMINIUM_VISIBLE)   # déduite : 0,94
REVETEMENTS = (
    ('al_visible', R_ALUMINIUM_VISIBLE),     # aluminium, visible (moyenne, Report 58)
    ('al_neuf', 0.90),                       # aluminium neuf, 670 nm : « au-dessus de 90 % » (borne basse, ESO 2005)
    ('ag_visible', R_ARGENT_VISIBLE),        # argent protégé, visible : déduit du Report 58
    ('al_10um', 0.987),                      # aluminium neuf à 10 µm (Boccas 2004)
    ('ag_10um', 0.991),                      # argent protégé à 10 µm, en production (Boccas 2004)
)
REFLECTIVITE = dict(REVETEMENTS)

# ------------------------------------------------------------ rotation de la Terre et site
OMEGA_TERRE = 7.292115e-5                     # rad/s (IERS Conventions 2010, tableau 1.1)
OMEGA_SEC = OMEGA_TERRE * SEC_PAR_RAD         # ″/s : 15,041
LATITUDE_PARANAL = -(24.0 + 37.0 / 60.0)      # ° (VLT Report 63)


def fleche(y: float, R: float, K: float) -> float:
    """Flèche (m) d'une surface conique de rayon de courbure R et de conique K à la hauteur y (0 si plane)."""
    if R == 0:
        return 0.0
    c = 1.0 / R
    return c * y * y / (1.0 + math.sqrt(max(0.0, 1.0 - (1.0 + K) * c * c * y * y)))


def chaine(deplacement: float = 0.0) -> dict:
    """Optique paraxiale sur l'axe : M1 concave (foyer à f₁ = R₁/2), M2 convexe à d = DISTANCE_M1_M2 + deplacement,
    qui voit un objet virtuel à a₂ = f₁ − d et en donne une image réelle à b₂ = 1 / (1/a₂ − 1/f₂) ; grandissement
    m = b₂/a₂, focale m f₁, foyer (déplié) à y = d − b₂ (sous le sommet de M1)."""
    f1, f2 = R1 / 2.0, R2 / 2.0
    d = DISTANCE_M1_M2 + deplacement
    a2 = f1 - d
    b2 = 1.0 / (1.0 / a2 - 1.0 / f2)
    m = b2 / a2
    return {'f1': f1, 'f2': f2, 'd': d, 'a2': a2, 'b2': b2, 'm': m, 'efl': f1 * m, 'y_foyer': d - b2}


def y_m3() -> float:
    """Hauteur de M3 au-dessus de M1 : le foyer Nasmyth est à 6,8 m de M3 (2,498 m ; 2,500 m au Report 61)."""
    return chaine()['y_foyer'] + M3_NASMYTH


def foyer(k: str) -> dict:
    """Focale (calculée ou publiée), rapport f/D, nombre de réflexions, échelle et champ d'un foyer du VLT."""
    n = N_MIROIRS[k]
    if k == 'primaire':
        efl = R1 / 2.0
        d = {'efl': efl, 'f_d': efl / D_EFF, 'publiee': None}
    elif k == 'cassegrain':
        efl = chaine(DEPLACEMENT_M2)['efl']
        d = {'efl': efl, 'f_d': efl / PUPILLE_CASSEGRAIN, 'publiee': EFL_CASSEGRAIN_PUBLIEE}
    elif k == 'nasmyth':
        efl = chaine()['efl']
        d = {'efl': efl, 'f_d': efl / D_EFF, 'publiee': EFL_NASMYTH_PUBLIEE}
    else:
        efl = EFL_COUDE_PUBLIEE
        d = {'efl': efl, 'f_d': F_COUDE_PUBLIE, 'publiee': EFL_COUDE_PUBLIEE}
    d['n'] = n
    d['echelle_um'] = d['efl'] * 1e6 / SEC_PAR_RAD                # µm par seconde d'arc
    d['echelle_sec_mm'] = SEC_PAR_RAD / (d['efl'] * 1000.0)       # ″ par mm
    d['champ'] = CHAMP_PUBLIE.get(k)
    d['champ_mm'] = (d['champ'] / 60.0 * math.pi / 180.0 * d['efl'] * 1000.0) if d['champ'] else None
    return d


def transmission(R: float, n: int) -> float:
    return R ** n


def obstruction() -> float:
    """Part de la surface du faisceau de 8 m cachée par M2 (1116 mm) : 1,95 %."""
    return (D_M2 / D_EFF) ** 2


def rayons_vlt(k: str, h: float) -> list:
    """Trajet paraxial (suite de points (x, y)) d'un rayon parallèle à l'axe frappant M1 à l'abscisse h, jusqu'au foyer
    k ; pour le coudé, le rayon s'arrête au foyer Nasmyth (sous M4) : le reste du train est tracé par son centre."""
    y_haut = DISTANCE_M1_M2 + 1.6
    y1 = fleche(h, R1, K1)
    pts = [(h, y_haut), (h, y1)]
    f1 = R1 / 2.0
    if k == 'primaire':
        return pts + [(0.0, f1)]
    c = chaine(DEPLACEMENT_M2 if k == 'cassegrain' else 0.0)
    xs = h * (f1 - c['d']) / (f1 - y1)            # vers le foyer du primaire, jusqu'au plan de M2
    ys = c['d'] + fleche(xs, R2, K2)
    pts.append((xs, ys))
    yf = c['y_foyer']
    if k == 'cassegrain':
        return pts + [(0.0, yf)]
    # M3 plan à 45° (x + y = y_M3) ; le foyer se replie en (y_M3 − y_F, y_M3)
    ym3 = y_m3()
    t = (ym3 - xs - ys) / (-xs + (yf - ys))        # point de M3 sur le segment (xs, ys) → (0, yf)
    xm, ym = xs + t * (0.0 - xs), ys + t * (yf - ys)
    pts.append((xm, ym))
    xn, yn = ym3 - yf, ym3                         # foyer Nasmyth
    if k == 'nasmyth':
        return pts + [(xn, yn)]
    # coudé : M4 plan (x = 6,1 m) renvoie le faisceau vers le bas ; foyer Nasmyth replié 0,7 m sous M4
    x4 = COUDE[0][1]
    s = (x4 - xm) / (xn - xm)
    y4 = ym + s * (yn - ym)
    return pts + [(x4, y4), (x4, yn - (xn - x4))]


def centres_coude() -> list:
    """Le centre du faisceau, du foyer Nasmyth replié (0,7 m sous M4) au foyer coudé, par M5, M6, M7 et M8."""
    x4, y4 = COUDE[0][1], COUDE[0][2]
    return [(x4, y4 - 0.7)] + [(m[1], m[2]) for m in COUDE[1:]] + [FOYER_COUDE]


# ------------------------------------------------------------ Newton, Cassegrain, Ritchey-Chrétien : tracé exact
COMBINAISONS = ('newton', 'cassegrain', 'rc')
PUPILLE_MIN, PUPILLE_MAX = 0.6, 4.0          # m : rayons de 0,6 m (au-delà de l'ombre de M2) au bord du faisceau de 8 m
N_EVENTAIL = 21                               # rayons par demi-pupille
NEWTON_DIAGONAL = 5.0                         # m : le plan diagonal renvoie le foyer à 5 m de l'axe (choix du schéma)


def rc_troisieme_ordre() -> tuple:
    """Coniques d'un Ritchey-Chrétien (ni aberration sphérique ni coma au 3ᵉ ordre ; D. J. Schroeder, Astronomical
    Optics, 2ᵉ éd., 2000, chap. 6) pour le grandissement m de M2 et β = b/f₁ (b : foyer sous le sommet de M1)."""
    c = chaine()
    m = c['m']
    beta = -c['y_foyer'] / c['f1']
    k1 = -1.0 - 2.0 * (1.0 + beta) / (m * m * (m - beta))
    k2 = -((m + 1.0) / (m - 1.0)) ** 2 - 2.0 * m * (m + 1.0) / ((m - beta) * (m - 1.0) ** 3)
    return k1, k2


def k2_cassegrain_classique() -> float:
    """Hyperboloïde dont les foyers sont ceux du paraboloïde et du télescope : −((m + 1)/(m − 1))², sans aberration
    sphérique sur l'axe (exactement)."""
    m = chaine()['m']
    return -((m + 1.0) / (m - 1.0)) ** 2


def coniques(comb: str) -> tuple:
    """(K₁, K₂) ; K₂ = None pour le Newton (secondaire plan)."""
    if comb == 'newton':
        return -1.0, None
    if comb == 'cassegrain':
        return -1.0, k2_cassegrain_classique()
    return K1, K2


def focale(comb: str, ecart: float = 0.0) -> float:
    """Focale (m) ; M2 écarté de M1 de `ecart` (m) : focale de la chaîne paraxiale ainsi déréglée."""
    return R1 / 2.0 if comb == 'newton' else chaine(ecart)['efl']


def intersecte(px, py, ux, uy, sommet, R, K, decal=0.0):
    """Point d'une conique x² − 2 R w + (1 + K) w² = 0 (x compté depuis l'axe du miroir, à l'abscisse `decal` ;
    w = y − sommet) touché par le rayon (p, u), et direction réfléchie.  Racines de a t² + 2 b t + c = 0 sous les
    formes stables q/a et c/q (q = −b − signe(b) √(b² − a c), sans perte de chiffres) ; on garde, parmi les t > 0, le
    point le plus proche du sommet (la bonne nappe)."""
    px = px - decal
    w0 = py - sommet
    a = ux * ux + (1.0 + K) * uy * uy
    b = px * ux - R * uy + (1.0 + K) * w0 * uy
    c = px * px - 2.0 * R * w0 + (1.0 + K) * w0 * w0
    disc = max(0.0, b * b - a * c)
    q = -b - math.copysign(math.sqrt(disc), b)
    racines = [c / q] if q != 0 else []
    if abs(a) > 1e-300:
        racines.append(q / a)
    t = min((r for r in racines if r > 1e-12), key=lambda r: abs(w0 + r * uy))
    x, w = px + t * ux, w0 + t * uy
    nx, ny = 2.0 * x, -2.0 * R + 2.0 * (1.0 + K) * w
    nn = math.hypot(nx, ny)
    nx, ny = nx / nn, ny / nn
    s = ux * nx + uy * ny
    return x + decal, sommet + w, ux - 2.0 * s * nx, uy - 2.0 * s * ny


ECART_MAX = 0.030             # m : M2 écarté de M1 de ± 30 mm (le VLT avance M2 de 28,2 mm pour son Cassegrain)
DECENTRE_MAX = 0.010          # m : M2 décentré de ± 10 mm dans le plan méridien


def tracer(comb: str, p: float, theta: float, ecart: float = 0.0, decentre: float = 0.0) -> tuple:
    """Rayon méridien de hauteur p (m) sur la pupille, champ θ (rad) : (points du trajet, abscisse au plan focal
    paraxial nominal, celui du détecteur, qui ne bouge pas avec M2).  M2 écarté de M1 de `ecart` (m, le long de
    l'axe) et décentré de `decentre` (m, dans le plan méridien) ; Newton : déplié pour le calcul (le plan diagonal ne
    change pas les aberrations) et M2 ignoré (un miroir plan déplacé ne fait que déplacer le foyer)."""
    y0 = DISTANCE_M1_M2 + 1.0
    ux, uy = math.sin(theta), -math.cos(theta)
    px = p - y0 * math.tan(theta)
    k1, k2 = coniques(comb)
    x1, y1, vx, vy = intersecte(px, y0, ux, uy, 0.0, R1, k1)
    pts = [(px, y0), (x1, y1)]
    if comb == 'newton':
        plan = R1 / 2.0
    else:
        x2, y2, vx, vy = intersecte(x1, y1, vx, vy, DISTANCE_M1_M2 + ecart, R2, k2, decentre)
        pts.append((x2, y2))
        x1, y1 = x2, y2
        plan = chaine()['y_foyer']
    xi = x1 + (plan - y1) * vx / vy
    pts.append((xi, plan))
    return pts, xi


def grille_pupille() -> list:
    return [s * (PUPILLE_MIN + (PUPILLE_MAX - PUPILLE_MIN) * k / (N_EVENTAIL - 1)) for s in (-1.0, 1.0)
            for k in range(N_EVENTAIL)]


def image_paraxiale(comb: str, champ_arcmin: float, ecart: float = 0.0, decentre: float = 0.0) -> float:
    """Abscisse (m) de l'image paraxiale au plan focal nominal : moyenne des rayons à ± 1 mm sur la pupille."""
    th = champ_arcmin / 60.0 * math.pi / 180.0
    return 0.5 * (tracer(comb, 1e-3, th, ecart, decentre)[1] + tracer(comb, -1e-3, th, ecart, decentre)[1])


def eventail(comb: str, champ_arcmin: float, ecart: float = 0.0, decentre: float = 0.0) -> dict:
    """Aberration transverse méridienne ε(p) (m) au plan focal paraxial nominal, rapportée à l'image paraxiale
    (moyenne des rayons à ± 1 mm) ; puis au meilleur plan pour ce champ (droite des moindres carrés ôtée : le champ est
    courbe, et M2 déplacé défocalise).  Renvoie les hauteurs, ε, les résidus, l'étalement de chacun (m), la mise au
    point δ (m, comptée vers la lumière qui arrive : le meilleur plan est avant le plan nominal si δ > 0) et l'image
    paraxiale."""
    th = champ_arcmin / 60.0 * math.pi / 180.0
    ref = image_paraxiale(comb, champ_arcmin, ecart, decentre)
    ps = grille_pupille()
    eps = [tracer(comb, p, th, ecart, decentre)[1] - ref for p in ps]
    n = float(len(ps))
    sp, se = sum(ps), sum(eps)
    spp = sum(p * p for p in ps)
    spe = sum(p * e for p, e in zip(ps, eps))
    pente = (n * spe - sp * se) / (n * spp - sp * sp)
    origine = (se - pente * sp) / n
    res = [e - (origine + pente * p) for p, e in zip(ps, eps)]
    f = focale(comb, ecart)
    return {'p': ps, 'eps': eps, 'residus': res, 'etalement': max(eps) - min(eps),
            'etalement_net': max(res) - min(res), 'mise_au_point': -pente * f, 'image': ref}


def image_etoile(comb: str, champ_arcmin: float, ecart: float = 0.0, decentre: float = 0.0, e: dict | None = None):
    """Image de l'étoile au champ θ (repère déplié) : au meilleur plan de l'éventail (plan nominal décalé de la mise au
    point, vers la lumière qui arrive), abscisse moyenne des rayons de l'éventail sur ce plan.  Renvoie (x, y) en m ;
    c'est là que les rayons convergent (le foyer sur l'axe, x = 0, n'est l'image que pour θ = 0)."""
    if e is None:
        e = eventail(comb, champ_arcmin, ecart, decentre)
    th = champ_arcmin / 60.0 * math.pi / 180.0
    xs, ts, sens = [], [], 0.0
    for p in e['p']:
        pts, _ = tracer(comb, p, th, ecart, decentre)
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        xs.append(xb)
        ts.append((xb - xa) / (yb - ya))
        sens = 1.0 if yb > ya else -1.0
    dy = -sens * e['mise_au_point']
    plan = pts[-1][1]
    return sum(x + dy * t for x, t in zip(xs, ts)) / len(xs), plan + dy


def foyer_deplace(comb: str, ecart: float = 0.0) -> float:
    """Déplacement (m, le long de y) du foyer paraxial sur l'axe quand M2 est écarté de M1 de `ecart` : chaîne
    paraxiale (dy/d(écart) = 1 + m² au premier ordre) ; 0 pour le Newton."""
    if comb == 'newton':
        return 0.0
    return chaine(ecart)['y_foyer'] - chaine()['y_foyer']


def coma_parabole_sec(champ_arcmin: float, f_d: float) -> float:
    """Longueur tangentielle de la coma d'un paraboloïde (3ᵉ ordre) : 3θ/(16 N²), en ″ (Schroeder, chap. 5)."""
    return 3.0 * champ_arcmin * 60.0 / (16.0 * f_d * f_d)


# ------------------------------------------------------------ rotation de champ (monture alt-azimutale, Report 63)
def positions(lat: float, dec: float, h_heures: float) -> tuple:
    """Hauteur a, azimut A (compté depuis le sud vers l'ouest, comme le Report 63) et angle parallactique p, en
    radians, d'un astre de déclinaison dec (°) à l'angle horaire h (heures), vu de la latitude lat (°)."""
    ph, de, H = math.radians(lat), math.radians(dec), h_heures * math.pi / 12.0
    sa = math.sin(de) * math.sin(ph) + math.cos(de) * math.cos(H) * math.cos(ph)
    a = math.asin(max(-1.0, min(1.0, sa)))
    A = math.atan2(math.cos(de) * math.sin(H), math.cos(de) * math.cos(H) * math.sin(ph) - math.sin(de) * math.cos(ph))
    p = math.atan2(math.cos(ph) * math.sin(H), math.sin(ph) * math.cos(de) - math.cos(ph) * math.sin(de) * math.cos(H))
    return a, A, p


def derivees(lat: float, dec: float, h_heures: float) -> tuple:
    """da/dH, dA/dH, dp/dH (sans dimension ; × ω pour un taux) : −sin A cos φ, sin φ + tan a cos A cos φ,
    cos φ cos A / cos a (Report 63, vérifiées par dérivation symbolique dans Sage).  cos a borné à 10⁻⁹ au zénith."""
    a, A, p = positions(lat, dec, h_heures)
    ph = math.radians(lat)
    ca = max(math.cos(a), 1e-9)
    return (-math.sin(A) * math.cos(ph), math.sin(ph) + math.sin(a) / ca * math.cos(A) * math.cos(ph),
            math.cos(ph) * math.cos(A) / ca)


def angle_champ(k: str, a: float, A: float, p: float) -> float:
    """Orientation du champ (rad, zéro arbitraire) : Cassegrain et primaire −p ; Nasmyth B p + a ; coudé B
    −p − a + A + 90° (Report 63, tableau 2)."""
    if k in ('primaire', 'cassegrain'):
        return -p
    if k == 'nasmyth':
        return p + a
    return -p - a + A + math.pi / 2.0


def taux_rotation(k: str, lat: float, dec: float, h_heures: float) -> float:
    """Vitesse de rotation du champ (″/s) au foyer k : dérivée de angle_champ × ω."""
    da, dA, dp = derivees(lat, dec, h_heures)
    if k in ('primaire', 'cassegrain'):
        v = -dp
    elif k == 'nasmyth':
        v = dp + da
    else:
        v = -dp - da + dA
    return v * OMEGA_SEC


def _difference(b: float, a: float) -> float:
    d = math.fmod(b - a + math.pi, 2.0 * math.pi)
    if d < 0:
        d += 2.0 * math.pi
    return d - math.pi


def courbe_angle(k: str, lat: float, dec: float, h0: float, h1: float, n: int) -> list:
    """Orientation du champ déroulée (°) de h0 à h1 heures en n + 1 points, partant de sa valeur en h0 ramenée dans
    ]−180°, 180°]."""
    a, A, p = positions(lat, dec, h0)
    prec = angle_champ(k, a, A, p)
    cumul = math.degrees(_difference(prec, 0.0))
    out = [(h0, cumul)]
    for i in range(1, n + 1):
        h = h0 + (h1 - h0) * i / n
        a, A, p = positions(lat, dec, h)
        v = angle_champ(k, a, A, p)
        cumul += math.degrees(_difference(v, prec))
        prec = v
        out.append((h, cumul))
    return out


def rotation_pendant(k: str, lat: float, dec: float, h_heures: float, pose_min: float, n: int = 240) -> float:
    """Rotation du champ (°) pendant une pose de pose_min minutes (temps de l'horloge) centrée sur h : l'angle horaire
    avance de ω T (orientations déroulées, n pas)."""
    demi = OMEGA_TERRE * pose_min * 30.0 * 12.0 / math.pi          # heures d'angle horaire
    c = courbe_angle(k, lat, dec, h_heures - demi, h_heures + demi, n)
    return c[-1][1] - c[0][1]

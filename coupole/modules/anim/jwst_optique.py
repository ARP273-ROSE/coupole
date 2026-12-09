"""Le train de miroirs du JWST (sans Qt, jumeau de ``src/calc/jwst_optique.ts`` de Coupole Web) : positions, rayons de
courbure et tailles des miroirs (McElwain, Feinberg, Perrin et al. 2023, PASP 135, 058001, tableau 2), focales
paraxiales calculées sur l'axe et trajet de quelques rayons pour le schéma.

Repère : axe V1 du télescope (m, origine au sommet du primaire, vers le ciel), hauteur V3 (m).  Modèle paraxial sur
l'axe : le vrai télescope (anastigmat à trois miroirs) utilise un champ décalé de l'axe, ce qui sépare les faisceaux
et explique la grande taille du tertiaire ; les focales tirées d'ici ne s'écartent pourtant des valeurs publiées
(59,4 m pour primaire + secondaire, 131,4 m pour le télescope) que de 0,3 % et 1,1 %."""
from __future__ import annotations

import math

# (clé, rayon de courbure en m (0 : plan), conique, position V1 en m, demi-taille en m) — tableau 2
MIROIRS = (
    ('primaire', 15.8797, -0.9967, 0.0, 6.6052 / 2),
    ('secondaire', 1.7789, -1.6598, 7.1690, 0.738 / 2),
    ('tertiaire', 3.0162, -0.6595, -0.7963, 0.728 / 2),
    ('fsm', 0.0, 0.0, 1.0478, 0.1725 / 2),
)
CLES = ('primaire', 'secondaire', 'tertiaire', 'fsm', 'instruments')
EFL_PRIMAIRE_SECONDAIRE_PUBLIEE = 59.4     # m (tableau 2, note)
EFL_PUBLIEE = 131.4                        # m
F_NOMBRE_PUBLIE = 20.0
D_PUPILLE_ENTREE = 6.6                     # m (diamètre de la pupille d'entrée)
TROU_CENTRAL = 1.327 - 1.32 / 2            # m : bord intérieur des segments (pas des segments − demi-segment)


def miroir(cle: str) -> tuple:
    for m in MIROIRS:
        if m[0] == cle:
            return m
    raise KeyError(cle)


def fleche(y: float, R: float, K: float) -> float:
    """Flèche (m) d'une surface conique de rayon de courbure R et de conique K à la hauteur y."""
    if R == 0:
        return 0.0
    c = 1.0 / R
    return c * y * y / (1.0 + math.sqrt(max(0.0, 1.0 - (1.0 + K) * c * c * y * y)))


def chaine() -> dict:
    """Optique paraxiale sur l'axe.  Primaire concave : foyer à f₁ = R₁/2 ; le secondaire convexe, placé avant ce
    foyer, voit un objet virtuel à a₂ = f₁ − d et en donne une image réelle à b₂ = 1 / (1/a₂ − 1/f₂) devant lui
    (foyer intermédiaire, dans le trou du primaire), grandissement b₂/a₂.  Le tertiaire concave reprend ce foyer
    (objet réel à a₃) et en donne une image à b₃ = 1 / (1/f₃ − 1/a₃) ; le miroir de pointage fin, plan, replie ce
    faisceau vers l'arrière du primaire, où sont les instruments."""
    _, R1, _, z1, _ = miroir('primaire')
    _, R2, _, z2, _ = miroir('secondaire')
    _, R3, _, z3, _ = miroir('tertiaire')
    _, _, _, z4, _ = miroir('fsm')
    f1, f2, f3 = R1 / 2.0, R2 / 2.0, R3 / 2.0
    a2 = f1 - (z2 - z1)
    b2 = 1.0 / (1.0 / a2 - 1.0 / f2)
    m2 = b2 / a2
    z_inter = z2 - b2
    a3 = z_inter - z3
    b3 = 1.0 / (1.0 / f3 - 1.0 / a3)
    m3 = b3 / a3
    reste = b3 - (z4 - z3)                   # après le miroir de pointage fin, vers l'arrière
    z_foyer = z4 - reste
    efl12 = f1 * m2
    efl = efl12 * m3
    return {'f1': f1, 'f2': f2, 'f3': f3, 'a2': a2, 'b2': b2, 'm2': m2, 'z_inter': z_inter, 'a3': a3, 'b3': b3,
            'm3': m3, 'z_foyer': z_foyer, 'efl12': efl12, 'efl': efl, 'f_nombre': efl / D_PUPILLE_ENTREE}


def rayon(h: float) -> list:
    """Trajet paraxial d'un rayon arrivant parallèlement à l'axe à la hauteur h (m) : liste de points (V1, V3) du
    ciel au foyer final (primaire, secondaire, foyer intermédiaire, tertiaire, miroir de pointage fin, foyer)."""
    c = chaine()
    _, R1, K1, z1, _ = miroir('primaire')
    _, R2, K2, z2, _ = miroir('secondaire')
    _, R3, K3, z3, _ = miroir('tertiaire')
    _, _, _, z4, _ = miroir('fsm')
    zp = z1 + fleche(h, R1, K1)
    ys = h * (c['f1'] - z2) / (c['f1'] - zp)                    # vers le foyer du primaire
    zs = z2 + fleche(ys, R2, K2)
    zi = c['z_inter']
    yt = ys * (z3 - zi) / (zs - zi)                              # par le foyer intermédiaire
    zt = z3 + fleche(yt, R3, K3)
    z_image3 = z3 + c['b3']                                      # image (virtuelle) que viserait le tertiaire
    yf = yt * (z_image3 - z4) / (z_image3 - zt)
    return [(9.5, h), (zp, h), (zs, ys), (zi, 0.0), (zt, yt), (z4, yf), (c['z_foyer'], 0.0)]


def profil(cle: str, n: int = 41) -> list:
    """Points (V1, V3) de la surface d'un miroir (coupe méridienne) ; le primaire en deux morceaux autour du trou."""
    _, R, K, z0, demi = miroir(cle)
    if cle == 'primaire':
        hs = [TROU_CENTRAL + (demi - TROU_CENTRAL) * k / (n - 1) for k in range(n)]
        haut = [(z0 + fleche(y, R, K), y) for y in hs]
        return [haut, [(z, -y) for z, y in haut]]
    # toutes les surfaces s'écartent du primaire vers les bords (concaves vers le ciel, secondaire convexe vers le bas)
    ys = [-demi + 2 * demi * k / (n - 1) for k in range(n)]
    return [[(z0 + fleche(y, R, K), y) for y in ys]]

"""Télescopes X : l'incidence rasante (sans Qt, jumeau de ``src/calc/rayons_x.ts`` de Coupole Web).

Indice d'un métal pour les rayons X : n = 1 − δ − iβ avec δ = rₑ λ² nₐ f₁ / (2π) et β = rₑ λ² nₐ f₂ / (2π), nₐ le
nombre d'atomes par unité de volume (ρ N_A / A), f₁ et f₂ les facteurs de diffusion atomique tabulés par Henke,
Gullikson et Davis (1993, At. Data Nucl. Data Tables 54, 181), mis à jour et diffusés par le CXRO (LBNL) — fichier
``donnees/henke_au_ir.json``, interpolés linéairement en ln E (écarts aux sorties du calculateur en ligne du CXRO :
6 × 10⁻⁷ en relatif sur δ, 4 × 10⁻⁴ sur β, 7 × 10⁻⁵ en absolu sur la réflectivité).  Réflectivité d'une surface
lisse et épaisse : formule de Fresnel exacte (polarisation s, comme le calculateur du CXRO par défaut),
r = (sin θ − √(n² − cos² θ)) / (sin θ + √(n² − cos² θ)) sous l'angle rasant θ ; angle critique θc ≈ √(2δ).

Constantes : rₑ = 2,817 940 326 2 × 10⁻¹⁵ m (CODATA 2018) ; N_A, h, c, e exacts (SI 2019) ; masses atomiques
standard (CIAAW) : Au 196,966 570, Ir 192,217 ; masses volumiques tabulées par le CXRO : Au 19,32, Ir 22,42 g/cm³.

Optique de Wolter de type I : un paraboloïde puis un hyperboloïde, de foyers communs, coaxiaux ; conception « à angles
égaux » : à la jonction (rayon r₀, à la distance F du foyer), le rayon sur l'axe est dévié de 2α par chaque miroir, avec
tan 4α = r₀/F.  Rayons tracés exactement (intersection avec les deux quadriques).  Surface efficace sur l'axe : somme,
sur les anneaux d'entrée non masqués, de l'aire × R(α₁) × R(α₂), α₁ et α₂ les angles rasants réels sur les deux miroirs.
  - XMM-Newton (ESA, « The Telescopes of XMM-Newton ») : 58 miroirs dorés emboîtés, focale 7 500 mm, rayons 153 à
    350 mm, longueur axiale 600 mm, épaisseur 0,47 mm (diamètre 306 mm) à 1,07 mm (700 mm) ; objectifs de surface
    collectrice 1 900 cm² jusqu'à 150 eV, 1 500 à 2 keV, 900 à 7 keV, 350 à 10 keV.
    Hypothèses (affichées) : paraboloïde et hyperboloïde de 300 mm chacun ; rayons publiés = bords d'entrée ;
    épaisseur linéaire en rayon entre les deux valeurs publiées ; coquilles serrées sans s'ombrer sur l'axe, avec un
    jeu constant ajusté pour que la 58ᵉ ait 350 mm ; araignée, rugosité et sous-couches ignorées.
  - Chandra (CXC, Proposers' Observatory Guide, tableau 4.1) : 4 paires de miroirs en iridium (330 Å), diamètres
    extérieurs 1,23 / 0,99 / 0,87 / 0,65 m, longueur 84 cm, focale 10,070 m ; surface libre 1 145 cm² ; surface
    efficace 800 cm² à 0,25 keV, 400 à 5 keV, 100 à 8 keV ; angles des cônes de sortie 3,42 / 2,75 / 2,42 / 1,80° et
    3,50 / 2,82 / 2,49 / 1,90°.  Hypothèse : iridium épais (la couche de 33 nm et le Zerodur dessous ignorés).

Masque codé : l'ombre D = S ⋆ M + B d'un masque M sur le détecteur ; reconstruction S′ = D ⋆ G avec G = 2M − 1
(Goldwurm et al. 2003, A&A 411, L223).  Ici à une dimension : motif MURA d'ordre 53 (ordre du motif de base d'IBIS
sur INTEGRAL), M₀ = 0, Mᵢ = 1 si i est un résidu quadratique modulo 53, G₀ = +1 ; masque = motif répliqué (2 × 53 − 1
éléments), détecteur de 53 pixels.  IBIS : éléments de tungstène de 11,2 mm, à ≈ 3 200 mm du détecteur, résolution
arctan(H/L) = 12′ (Goldwurm et al. 2003 ; ESA, « IBIS »).  Hypothèses : une dimension, pixels de la taille d'un
élément, sources centrées sur la grille du ciel, bruit gaussien de variance égale aux coups (loi de Poisson approchée)."""
from __future__ import annotations

import cmath
import json
import math
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path

import numpy as np

from .pupille import Aleatoire

RE = 2.8179403262e-15                       # m (CODATA 2018)
NA = 6.02214076e23                          # mol⁻¹ (exact)
HC_EV_M = 6.62607015e-34 * 299792458.0 / 1.602176634e-19   # h c / e, eV·m (exact)
ARCMIN = math.pi / 10800.0

REVETEMENTS = {'au': {'rho': 19.32, 'A': 196.966570, 'Z': 79},
               'ir': {'rho': 22.42, 'A': 192.217, 'Z': 77}}
ORDRE_REVETEMENTS = ('au', 'ir')
E_MIN, E_MAX = 100.0, 12000.0               # eV, domaine affiché


@lru_cache(maxsize=1)
def table() -> dict:
    return json.loads((Path(__file__).with_name('donnees') / 'henke_au_ir.json').read_text(encoding='utf-8'))


def facteurs(rev: str, e_ev: float) -> tuple:
    """(f₁, f₂) interpolés linéairement en ln E."""
    t = table()[rev]
    E = t['E']
    i = min(max(bisect_right(E, e_ev) - 1, 0), len(E) - 2)
    u = (math.log(e_ev) - math.log(E[i])) / (math.log(E[i + 1]) - math.log(E[i]))
    return t['f1'][i] + u * (t['f1'][i + 1] - t['f1'][i]), t['f2'][i] + u * (t['f2'][i + 1] - t['f2'][i])


def atomes_m3(rev: str) -> float:
    m = REVETEMENTS[rev]
    return m['rho'] * 1000.0 / (m['A'] * 1e-3) * NA


def longueur_onde_m(e_ev: float) -> float:
    return HC_EV_M / e_ev


def indice(rev: str, e_ev: float) -> tuple:
    """(δ, β) : n = 1 − δ − iβ."""
    f1, f2 = facteurs(rev, e_ev)
    k = RE * longueur_onde_m(e_ev) ** 2 * atomes_m3(rev) / (2.0 * math.pi)
    return k * f1, k * f2


def angle_critique(rev: str, e_ev: float) -> float:
    """θc ≈ √(2δ), en radians."""
    return math.sqrt(2.0 * max(indice(rev, e_ev)[0], 0.0))


def reflectivite_n(delta: float, beta: float, theta: float) -> float:
    """Fresnel, polarisation s, interface vide → milieu épais d'indice 1 − δ − iβ, angle rasant θ (radians)."""
    n = complex(1.0 - delta, -beta)
    s = math.sin(theta)
    w = cmath.sqrt(n * n - math.cos(theta) ** 2)
    return abs((s - w) / (s + w)) ** 2


def reflectivites_n(delta: float, beta: float, theta: np.ndarray) -> np.ndarray:
    """Même formule, pour un tableau d'angles."""
    n = complex(1.0 - delta, -beta)
    s = np.sin(theta)
    w = np.sqrt(n * n - np.cos(theta) ** 2 + 0j)
    return np.abs((s - w) / (s + w)) ** 2


def reflectivite(rev: str, e_ev: float, theta: float) -> float:
    d, b = indice(rev, e_ev)
    return reflectivite_n(d, b, theta)


def energies(n: int, e0: float = E_MIN, e1: float = E_MAX) -> list:
    return [e0 * (e1 / e0) ** (k / (n - 1)) for k in range(n)]


# ------------------------------------------------------------------ optique de Wolter I
TELESCOPES = {
    'xmm': {'F': 7500.0, 'L': 300.0, 'n': 58, 'r_min': 153.0, 'r_max': 350.0, 't_min': 0.47, 't_max': 1.07,
            'rev': 'au', 'publie': ((150.0, 1900.0), (2000.0, 1500.0), (7000.0, 900.0), (10000.0, 350.0))},
    'chandra': {'F': 10070.0, 'L': 840.0, 'diametres': (1230.0, 990.0, 870.0, 650.0), 'rev': 'ir',
                'surface_libre': 1145.0, 'publie': ((250.0, 800.0), (5000.0, 400.0), (8000.0, 100.0)),
                'cones_c': (3.42, 2.75, 2.42, 1.80), 'cones_d': (3.50, 2.82, 2.49, 1.90)},
}
ORDRE_TELESCOPES = ('xmm', 'chandra')
SOUS_ANNEAUX = 4


def coquille(r0: float, F: float, L: float) -> dict:
    """Paire paraboloïde-hyperboloïde de jonction (r₀, z = F), foyer final en z = 0 (mm)."""
    al = math.atan(r0 / F) / 4.0
    q = r0 * math.tan(al) / 2.0                     # paraboloïde r² = 4q (z − z_v)
    zv = F - r0 * r0 / (4.0 * q)
    zp = zv + q                                     # foyer du paraboloïde (z < 0), second foyer de l'hyperboloïde
    c = -zp / 2.0
    zc = zp / 2.0
    d1 = math.hypot(r0, F - zp)
    d2 = math.hypot(r0, F)
    a = (d1 - d2) / 2.0
    b2 = c * c - a * a
    return {'r0': r0, 'F': F, 'L': L, 'alpha': al, 'q': q, 'zv': zv, 'zp': zp, 'zc': zc, 'a': a, 'b2': b2,
            'r_entree': math.sqrt(r0 * r0 + 4.0 * q * L)}


def coquille_entree(r_entree: float, F: float, L: float) -> dict:
    """Coquille dont le bord d'entrée du paraboloïde (z = F + L) a le rayon donné."""
    r0 = r_entree
    for _ in range(100):
        al = math.atan(r0 / F) / 4.0
        nouveau = math.sqrt(r_entree * r_entree - 2.0 * r0 * math.tan(al) * L)
        if abs(nouveau - r0) < 1e-13 * r_entree:
            r0 = nouveau
            break
        r0 = nouveau
    return coquille(r0, F, L)


def r_paraboloide(c: dict, z: float) -> float:
    return math.sqrt(max(4.0 * c['q'] * (z - c['zv']), 0.0))


def r_hyperboloide(c: dict, z: float) -> float:
    u = (z - c['zc']) / c['a']
    return math.sqrt(max(c['b2'] * (u * u - 1.0), 0.0))


def tracer(c: dict, r: float) -> dict | None:
    """Rayon venu de l'infini sur l'axe à la distance r : points sur les deux miroirs, angles rasants (radians)."""
    q, zv = c['q'], c['zv']
    z1 = zv + r * r / (4.0 * q)
    a1 = math.atan(2.0 * q / r)
    dz, dr = c['zp'] - z1, -r
    nd = math.hypot(dz, dr)
    dz, dr = dz / nd, dr / nd
    a2_, b2, zc = c['a'] * c['a'], c['b2'], c['zc']
    A = dz * dz / a2_ - dr * dr / b2
    B = 2.0 * (z1 - zc) * dz / a2_ - 2.0 * r * dr / b2
    C = (z1 - zc) ** 2 / a2_ - r * r / b2 - 1.0
    disc = B * B - 4.0 * A * C
    if disc < 0.0:
        return None
    sq = math.sqrt(disc)
    # racines stables (pas de soustraction de nombres voisins)
    qq = -0.5 * (B + math.copysign(sq, B))
    racines = sorted(s for s in ((qq / A) if A else math.inf, (C / qq) if qq else math.inf) if s > 1e-9)
    for s in racines:
        z2, r2 = z1 + s * dz, r + s * dr
        if z2 > zc and r2 > 0.0:
            gz, gr = 2.0 * (z2 - zc) / a2_, -2.0 * r2 / b2
            a2 = math.asin(abs(dz * gz + dr * gr) / math.hypot(gz, gr))
            return {'z1': z1, 'r1': r, 'z2': z2, 'r2': r2, 'a1': a1, 'a2': a2,
                    'sortie': math.atan2(r2, z2), 'dans_miroir': c['F'] - c['L'] <= z2 <= c['F'] + 1e-9}
    return None


def epaisseur_xmm(r: float) -> float:
    t = TELESCOPES['xmm']
    return t['t_min'] + (t['t_max'] - t['t_min']) * (r - t['r_min']) / (t['r_max'] - t['r_min'])


def _xmm_empile(jeu: float) -> list:
    t = TELESCOPES['xmm']
    cs = [coquille_entree(t['r_min'], t['F'], t['L'])]
    for _ in range(t['n'] - 1):
        p = cs[-1]
        cs.append(coquille(p['r_entree'] + epaisseur_xmm(p['r_entree']) + jeu, t['F'], t['L']))
    return cs


@lru_cache(maxsize=4)
def coquilles(tel: str) -> tuple:
    """Coquilles de l'intérieur vers l'extérieur."""
    t = TELESCOPES[tel]
    if tel == 'chandra':
        return tuple(coquille_entree(d / 2.0, t['F'], t['L']) for d in sorted(t['diametres']))
    # jeu (mm) tel que la dernière coquille ait r_max : méthode de la sécante (le rayon final croît avec le jeu)
    g0, g1 = 0.0, 1.0
    f0 = _xmm_empile(g0)[-1]['r_entree'] - t['r_max']
    f1 = _xmm_empile(g1)[-1]['r_entree'] - t['r_max']
    for _ in range(30):
        if f1 == f0:
            break
        g0, g1, f0 = g1, g1 - f1 * (g1 - g0) / (f1 - f0), f1
        f1 = _xmm_empile(g1)[-1]['r_entree'] - t['r_max']
        if abs(f1) < 1e-11:
            break
    return tuple(_xmm_empile(g1))


def jeu_xmm() -> float:
    cs = coquilles('xmm')
    return cs[1]['r0'] - cs[0]['r_entree'] - epaisseur_xmm(cs[0]['r_entree'])


@lru_cache(maxsize=4)
def anneaux(tel: str) -> tuple:
    """(aire en mm², α₁, α₂) des sous-anneaux d'entrée non masqués par la coquille intérieure (sur l'axe)."""
    cs = coquilles(tel)
    out = []
    bord = 0.0
    for c in cs:
        r_in = max(c['r0'], bord)
        r_out = c['r_entree']
        for k in range(SOUS_ANNEAUX):
            ra = r_in + (r_out - r_in) * k / SOUS_ANNEAUX
            rb = r_in + (r_out - r_in) * (k + 1) / SOUS_ANNEAUX
            t = tracer(c, 0.5 * (ra + rb))
            out.append((math.pi * (rb * rb - ra * ra), t['a1'], t['a2']))
        bord = r_out + (epaisseur_xmm(r_out) if tel == 'xmm' else 0.0)
    return tuple(out)


@lru_cache(maxsize=4)
def _anneaux_np(tel: str) -> tuple:
    an = anneaux(tel)
    return (np.array([a for a, _, _ in an]), np.array([x for _, x, _ in an]), np.array([x for _, _, x in an]))


def surface_geometrique(tel: str) -> float:
    """cm²."""
    return sum(a for a, _, _ in anneaux(tel)) / 100.0


def surface_efficace(tel: str, rev: str, e_ev: float) -> float:
    """Surface efficace sur l'axe (cm²) : Σ aire × R(α₁) R(α₂), sommée dans l'ordre des anneaux."""
    d, b = indice(rev, e_ev)
    a, a1, a2 = _anneaux_np(tel)
    v = a * reflectivites_n(d, b, a1) * reflectivites_n(d, b, a2)
    return math.fsum(v.tolist()) / 100.0


@lru_cache(maxsize=8)
def courbe_surface(tel: str, rev: str, n: int = 120) -> tuple:
    return tuple((e, surface_efficace(tel, rev, e)) for e in energies(n))


def angles_coquilles(tel: str) -> list:
    """α (minutes d'arc) à la jonction, de l'intérieur vers l'extérieur."""
    return [c['alpha'] / ARCMIN for c in coquilles(tel)]


def cones_sortie(tel: str) -> list:
    """(angle de sortie au bord d'entrée, à la jonction) en degrés, pour chaque coquille, de l'extérieur vers
    l'intérieur (ordre du tableau 4.1 du guide de Chandra)."""
    out = []
    for c in reversed(coquilles(tel)):
        t_haut = tracer(c, c['r_entree'] * (1 - 1e-12))
        t_bas = tracer(c, c['r0'] * (1 + 1e-12))
        out.append((math.degrees(t_haut['sortie']), math.degrees(t_bas['sortie'])))
    return out


# ------------------------------------------------------------------ masque codé (une dimension)
P_MURA = 53
H_IBIS = 11.2           # mm
L_IBIS = 3200.0         # mm


def motif_mura(p: int = P_MURA) -> list:
    rq = {(i * i) % p for i in range(1, p)}
    return [0] + [1 if i in rq else 0 for i in range(1, p)]


def decodage(m: list) -> list:
    return [1] + [2 * x - 1 for x in m[1:]]


def resolution_arcmin(h: float = H_IBIS, l: float = L_IBIS) -> float:
    return math.atan(h / l) / ARCMIN


def ombre(sources: list, fond: float, p: int = P_MURA) -> list:
    """Coups attendus par pixel : sources = [(k, coups par élément ouvert)], la source k éclaire le pixel j à
    travers l'élément j + k du masque répliqué."""
    m = motif_mura(p)
    return [fond + sum(f * m[(j + k) % p] for k, f in sources) for j in range(p)]


def bruiter(d: list, graine: int) -> list:
    g = Aleatoire(graine)
    return [max(0.0, x + math.sqrt(x) * g.gauss()) for x in d]


def correler(d: list, p: int = P_MURA) -> list:
    m = motif_mura(p)
    g = decodage(m)
    return [sum(d[j] * g[(j + k) % p] for j in range(p)) for k in range(p)]


def distance_cyclique(a: int, b: int, p: int = P_MURA) -> int:
    d = (a - b) % p
    return min(d, p - d)


def reconstruire(d: list, p: int = P_MURA) -> list:
    """S′ₖ = (D ⋆ G)ₖ / Σ M, fond retiré (médiane de la corrélation, les sources étant rares)."""
    c = correler(d, p)
    s = sorted(c)
    med = 0.5 * (s[(p - 1) // 2] + s[p // 2])
    n_ouverts = sum(motif_mura(p))
    return [(x - med) / n_ouverts for x in c]


SCENES = {'une': ((0, 1.0),), 'deux': ((0, 1.0), (7, 0.5)), 'trois': ((0, 1.0), (-9, 0.6), (15, 0.3))}
ORDRE_SCENES = ('une', 'deux', 'trois')


def scene(cle: str, decalage: int, coups: float) -> list:
    """Sources (k, coups par élément) : la première déplacée de « decalage » éléments, k ramené dans [−26, 26]."""
    out = []
    for i, (k, f) in enumerate(SCENES[cle]):
        kk = k + (decalage if i == 0 else 0)
        kk = (kk + P_MURA // 2) % P_MURA - P_MURA // 2
        out.append((kk, f * coups))
    return out

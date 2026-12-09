"""Ondes gravitationnelles : le chirp d'une coalescence (sans Qt, jumeau de ``src/calc/chirp.ts`` de Coupole Web).

Deux corps compacts de masses m₁ et m₂ en orbite circulaire perdent de l'énergie en ondes gravitationnelles : l'orbite
se resserre, la fréquence f de l'onde (deux fois celle de l'orbite) et son amplitude montent jusqu'à la fusion — le
« chirp ».  À l'ordre le plus bas (formule quadrupolaire, sans terme post-newtonien), tout ne dépend que de la masse
de chirp ℳ = (m₁ m₂)^(3/5) / (m₁ + m₂)^(1/5) :
  - ḟ = (96/5) π^(8/3) (Gℳ/c³)^(5/3) f^(11/3) (PRL 116, 061102, éq. 1) ;
  - durée restante jusqu'à la fusion τ = (5/256) (Gℳ/c³)^(−5/3) (π f)^(−8/3), soit f = (1/π) (5/(256 τ))^(3/8)
    (Gℳ/c³)^(−5/8) ;
  - phase Φ = −2 (τ / (5 Gℳ/c³))^(5/8), nombre de cycles entre f₁ et f₂ : (Gℳ/c³)^(−5/3) (f₁^(−5/3) − f₂^(−5/3)) /
    (32 π^(8/3)) ;
  - amplitude (source vue de face, à la verticale d'un détecteur) h = 4 (Gℳ/c²)^(5/3) (π f / c)^(2/3) / D ;
  - séparation (Kepler, orbite de fréquence f/2) a = (G M / (π f)²)^(1/3) ;
  - arrêt du modèle à la dernière orbite stable d'une masse ponctuelle M : f_ISCO = c³ / (6^(3/2) π G M).
Pour une source lointaine, les masses « vues par le détecteur » valent (1 + z) fois les masses à la source ; la
distance est la distance de luminosité.

Valeurs publiées (vérifiées par SageMath : outils/verif_anim/chirp_verif.sage) :
  - GW150914 : PRL 116, 061102 (2016) — 35 → 250 Hz, déformation maximale 1,0 × 10⁻²¹, « en 0,2 s, environ 8 cycles de
    35 à 150 Hz », 410 Mpc, z = 0,09, 36 et 29 M☉, ≃ 350 km à 75 Hz d'orbite, bande la plus sensible 100-300 Hz, bras
    de 4 km ; PRL 116, 241102 (2016), tableau I (« Overall ») — ℳ = 30,4 M☉ (détecteur), 28,0 M☉ (source), masse totale
    70,6 M☉ (détecteur), 35,8 et 29,1 M☉ (source) ;
  - GW170817 : PRL 119, 161101 (2017) — ℳ = 1,1977 M☉ (détecteur), 1,188 M☉ (source), masse totale 2,74 M☉, 40 Mpc,
    z = 0,008, ≈ 100 s dans la bande à partir de 24 Hz, ≈ 3 000 cycles, bande sensible 30 Hz-2 kHz ;
  - GM☉ = 1,327 124 4 × 10²⁰ m³ s⁻² (UAI 2015 B3), pc (UAI 2015 B2), c (SI).
Hypothèses (affichées) : orbite circulaire, ni spins ni termes post-newtoniens, arrêt à l'ISCO de la masse totale ;
pour « libre », source proche (z = 0)."""
from __future__ import annotations

import math

GM_SOLEIL = 1.3271244e20          # m³ s⁻² (UAI 2015 B3)
C = 299792458.0
PC = 3.0856775814913673e16        # m (UAI 2015 B2)
T_SOLEIL = GM_SOLEIL / C ** 3     # s
L_SOLEIL = GM_SOLEIL / C ** 2     # m
BRAS_LIGO = 4000.0                # m (PRL 116, 061102)
BANDE = (30.0, 2048.0)            # Hz : bande sensible (PRL 119, 161101 : analyse 30-2 048 Hz, « 30 Hz et 2 kHz »)
BANDE_SENSIBLE = (100.0, 300.0)   # Hz : bande la plus sensible des LIGO en 2015 (PRL 116, 061102)

# masses en M☉, distance en Mpc ; mc : masse de chirp vue par le détecteur (celle qui règle f(t))
EVENEMENTS = {
    'gw150914': {'mc': 30.4, 'mc_source': 28.0, 'm_tot': 70.6, 'm1': 35.8, 'm2': 29.1, 'd': 410.0, 'z': 0.09,
                 'f_pub': (35.0, 250.0), 'h_pub': 1.0e-21},
    'gw170817': {'mc': 1.1977, 'mc_source': 1.188, 'm_tot': 2.74 * 1.008, 'm1': None, 'm2': None, 'd': 40.0,
                 'z': 0.008, 'f_pub': (24.0, None), 'h_pub': None},
}
ORDRE = ('gw150914', 'gw170817', 'libre')


def masse_chirp(m1: float, m2: float) -> float:
    return (m1 * m2) ** 0.6 / (m1 + m2) ** 0.2


def tau_de_f(f: float, mc: float) -> float:
    """Durée restante (s) jusqu'à la fusion quand l'onde est à f (Hz)."""
    return 5.0 / 256.0 * (T_SOLEIL * mc) ** (-5.0 / 3.0) * (math.pi * f) ** (-8.0 / 3.0)


def f_de_tau(tau: float, mc: float) -> float:
    """Fréquence (Hz) de l'onde à τ secondes de la fusion."""
    return (5.0 / (256.0 * tau)) ** 0.375 * (T_SOLEIL * mc) ** (-0.625) / math.pi


def fdot(f: float, mc: float) -> float:
    """ḟ (Hz/s) : PRL 116, 061102, éq. (1)."""
    return 96.0 / 5.0 * math.pi ** (8.0 / 3.0) * (T_SOLEIL * mc) ** (5.0 / 3.0) * f ** (11.0 / 3.0)


def phase(tau: float, mc: float) -> float:
    """Phase de l'onde (rad) à τ de la fusion, nulle à la fusion."""
    return -2.0 * (tau / (5.0 * T_SOLEIL * mc)) ** 0.625


def cycles(f1: float, f2: float, mc: float) -> float:
    """Nombre de cycles de l'onde entre f₁ et f₂ (f₂ > f₁)."""
    return (T_SOLEIL * mc) ** (-5.0 / 3.0) * (f1 ** (-5.0 / 3.0) - f2 ** (-5.0 / 3.0)) / (32.0 * math.pi ** (8.0 / 3.0))


def amplitude(f: float, mc: float, d_mpc: float) -> float:
    """Amplitude h d'une source vue de face, à la verticale d'un détecteur."""
    return 4.0 * (L_SOLEIL * mc) ** (5.0 / 3.0) * (math.pi * f / C) ** (2.0 / 3.0) / (d_mpc * 1e6 * PC)


def separation_km(f: float, m_tot: float) -> float:
    return (GM_SOLEIL * m_tot / (math.pi * f) ** 2) ** (1.0 / 3.0) / 1000.0


def f_isco(m_tot: float) -> float:
    return 1.0 / (6.0 ** 1.5 * math.pi * T_SOLEIL * m_tot)


def rayon_schwarzschild_km(m: float) -> float:
    return 2.0 * L_SOLEIL * m / 1000.0


def systeme(cle: str, m1: float, m2: float, d_mpc: float) -> dict:
    """Paramètres utilisés : masse de chirp et masse totale vues par le détecteur, distance."""
    if cle in EVENEMENTS:
        e = EVENEMENTS[cle]
        return {'mc': e['mc'], 'm_tot': e['m_tot'], 'd': e['d'], 'z': e['z']}
    return {'mc': masse_chirp(m1, m2), 'm_tot': m1 + m2, 'd': d_mpc, 'z': 0.0}


def etat(mc: float, m_tot: float, d_mpc: float, f0: float, x: float) -> dict:
    """État au temps réduit x ∈ [0, 1] de la coalescence vue depuis f₀ jusqu'à l'ISCO (x uniforme en temps)."""
    fi = f_isco(m_tot)
    if f0 >= fi:
        return {'possible': False, 'f_isco': fi}
    t0, t1 = tau_de_f(f0, mc), tau_de_f(fi, mc)
    tau = t0 - x * (t0 - t1)
    f = f_de_tau(tau, mc)
    return {'possible': True, 'f_isco': fi, 'tau0': t0, 'tau_isco': t1, 'tau': tau, 'f': f,
            'h': amplitude(f, mc, d_mpc), 'a': separation_km(f, m_tot), 'a_isco': separation_km(fi, m_tot),
            'cycles': cycles(f, fi, mc), 'cycles_total': cycles(f0, fi, mc), 'fdot': fdot(f, mc)}


def dans_la_bande(mc: float, m_tot: float) -> tuple:
    """(durée en s, cycles) entre l'entrée dans la bande sensible et l'ISCO (ou la sortie de la bande)."""
    fi = min(f_isco(m_tot), BANDE[1])
    if fi <= BANDE[0]:
        return 0.0, 0.0
    return tau_de_f(BANDE[0], mc) - tau_de_f(fi, mc), cycles(BANDE[0], fi, mc)


def forme_onde(mc: float, m_tot: float, d_mpc: float, f0: float, n: int) -> list:
    """n + 1 points (t − t_ISCO en s, h(t)) de f₀ jusqu'à l'ISCO, réguliers en temps."""
    fi = f_isco(m_tot)
    if f0 >= fi:
        return []
    t0, t1 = tau_de_f(f0, mc), tau_de_f(fi, mc)
    out = []
    for k in range(n + 1):
        tau = t0 - (t0 - t1) * k / n
        f = f_de_tau(tau, mc)
        out.append((t1 - tau, amplitude(f, mc, d_mpc) * math.cos(phase(tau, mc))))
    return out


def piste(mc: float, m_tot: float, f_min: float, n: int) -> list:
    """Piste (τ en s, f en Hz) de f_min à l'ISCO, régulière en log f."""
    fi = f_isco(m_tot)
    if f_min >= fi:
        return []
    out = []
    for k in range(n + 1):
        f = f_min * (fi / f_min) ** (k / n)
        out.append((tau_de_f(f, mc), f))
    return out

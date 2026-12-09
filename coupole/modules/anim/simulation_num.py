"""Simulation numérique : pas de temps et stabilité (sans Qt, jumeau de ``src/calc/simulation_num.ts`` de Coupole Web).

Deux expériences numériques classiques, en unités réduites :

1. Une orbite de Kepler (GM = 1, a = 1, période 2π, départ au péricentre) ou un oscillateur harmonique (ω = 1),
   intégrés à pas fixe h = 2π/N par quatre schémas :
     - Euler explicite :       x ← x + h v,  v ← v + h a(x)                   (ordre 1)
     - Euler symplectique :    v ← v + h a(x), x ← x + h v (vitesse nouvelle) (ordre 1, symplectique)
     - saute-mouton (leapfrog, Störmer-Verlet « kick-drift-kick ») :
                               v ← v + h/2 a(x), x ← x + h v, v ← v + h/2 a(x) (ordre 2, symplectique)
     - Runge-Kutta classique d'ordre 4 (RK4)                                   (ordre 4, non symplectique)
   Solution exacte : équation de Kepler (``astro.resoudre_kepler``) ou x = cos t.  Pour l'oscillateur, un pas est une
   application linéaire de matrice M(h) : |λ| = √(1 + h²) pour Euler explicite (l'énergie est multipliée par 1 + h² à
   chaque pas) ; det M = 1 et stabilité pour h ≤ 2 pour les deux schémas symplectiques ; h ≤ 2√2 pour RK4 (Hairer,
   Lubich et Wanner 2003, Acta Numerica 12, 399 ; Hairer, Nørsett et Wanner, « Solving ODE I », §II.1).

2. L'advection u_t + c u_x = 0 (c = 1) sur une grille périodique de N cases (Δx = 1/N), nombre de Courant
   C = c Δt/Δx : schémas décentré amont, Lax-Friedrichs, Lax-Wendroff et centré explicite (FTCS).  Facteurs
   d'amplification de von Neumann g(θ), θ = k Δx ; stabilité pour C ≤ 1 (condition de Courant, Friedrichs et Lewy
   1928, Math. Ann. 100, 32), sauf FTCS, toujours instable (|g|² = 1 + C² sin² θ).

Coût d'une simulation explicite en dimension d : N^d cases × N_t pas, N_t ∝ N (même condition) : coût ∝ N^(d+1),
soit N⁴ en trois dimensions ; un calcul 1 000 fois plus puissant ne rend la grille que 1 000^(1/4) ≈ 5,6 fois plus
fine (cours).  Calculs vérifiés par SageMath : outils/verif_anim/simulation_num_verif.sage."""
from __future__ import annotations

import math

import numpy as np

from .astro import resoudre_kepler

SCHEMAS = ('euler', 'symplectique', 'leapfrog', 'rk4')
ORDRES = {'euler': 1, 'symplectique': 1, 'leapfrog': 2, 'rk4': 4}
SYSTEMES = ('kepler', 'oscillateur')
DEUX_PI = 2.0 * math.pi
N_GRILLE = (4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048)


def _acc(systeme: str):
    if systeme == 'kepler':
        def a(x, y):
            r2 = x * x + y * y
            k = -1.0 / (r2 * math.sqrt(r2))
            return k * x, k * y
    else:
        def a(x, y):
            return -x, -y
    return a


def depart(systeme: str, e: float) -> tuple:
    if systeme == 'kepler':
        return (1.0 - e, 0.0, 0.0, math.sqrt((1.0 + e) / (1.0 - e)))
    return (1.0, 0.0, 0.0, 0.0)


def exact(systeme: str, e: float, t: float) -> tuple:
    if systeme == 'kepler':
        E = resoudre_kepler(t, e)
        c, s = math.cos(E), math.sin(E)
        f = math.sqrt(1.0 - e * e)
        ed = 1.0 / (1.0 - e * c)
        return (c - e, f * s, -s * ed, f * c * ed)
    return (math.cos(t), 0.0, -math.sin(t), 0.0)


def energie(systeme: str, s: tuple) -> float:
    x, y, vx, vy = s
    if systeme == 'kepler':
        return 0.5 * (vx * vx + vy * vy) - 1.0 / math.sqrt(x * x + y * y)
    return 0.5 * (vx * vx + vy * vy + x * x + y * y)


def pas(schema: str, s: tuple, h: float, acc) -> tuple:
    x, y, vx, vy = s
    if schema == 'euler':
        ax, ay = acc(x, y)
        return (x + h * vx, y + h * vy, vx + h * ax, vy + h * ay)
    if schema == 'symplectique':
        ax, ay = acc(x, y)
        vx += h * ax
        vy += h * ay
        return (x + h * vx, y + h * vy, vx, vy)
    if schema == 'leapfrog':
        ax, ay = acc(x, y)
        vx += 0.5 * h * ax
        vy += 0.5 * h * ay
        x += h * vx
        y += h * vy
        ax, ay = acc(x, y)
        return (x, y, vx + 0.5 * h * ax, vy + 0.5 * h * ay)
    a1x, a1y = acc(x, y)
    x2, y2, v2x, v2y = x + 0.5 * h * vx, y + 0.5 * h * vy, vx + 0.5 * h * a1x, vy + 0.5 * h * a1y
    a2x, a2y = acc(x2, y2)
    x3, y3, v3x, v3y = x + 0.5 * h * v2x, y + 0.5 * h * v2y, vx + 0.5 * h * a2x, vy + 0.5 * h * a2y
    a3x, a3y = acc(x3, y3)
    x4, y4, v4x, v4y = x + h * v3x, y + h * v3y, vx + h * a3x, vy + h * a3y
    a4x, a4y = acc(x4, y4)
    return (x + h / 6.0 * (vx + 2.0 * v2x + 2.0 * v3x + v4x), y + h / 6.0 * (vy + 2.0 * v2y + 2.0 * v3y + v4y),
            vx + h / 6.0 * (a1x + 2.0 * a2x + 2.0 * a3x + a4x), vy + h / 6.0 * (a1y + 2.0 * a2y + 2.0 * a3y + a4y))


LIMITE = 1e6          # au-delà : orbite « partie » (éjectée ou effondrée), on arrête


def integrer(systeme: str, schema: str, e: float, n_periode: int, periodes: float) -> list:
    """États après 0, 1, …, n pas (h = 2π/N, n = ⌈N × périodes⌉) ; s'arrête si la solution diverge."""
    h = DEUX_PI / n_periode
    n = int(math.ceil(n_periode * periodes - 1e-9))
    acc = _acc(systeme)
    s = depart(systeme, e)
    out = [s]
    for _ in range(n):
        s = pas(schema, s, h, acc)
        if not all(math.isfinite(v) and abs(v) < LIMITE for v in s) or (
                systeme == 'kepler' and s[0] * s[0] + s[1] * s[1] < 1e-12):
            break
        out.append(s)
    return out


def ecart_position(systeme: str, e: float, s: tuple, t: float) -> float:
    x, y, vx, vy = exact(systeme, e, t)
    if systeme == 'kepler':
        return math.hypot(s[0] - x, s[1] - y)
    return math.hypot(s[0] - x, s[2] - vx)


def erreur_une_periode(systeme: str, schema: str, e: float, n_periode: int) -> float:
    """Écart à la solution exacte après une période (∞ si la solution a divergé)."""
    tr = integrer(systeme, schema, e, n_periode, 1.0)
    if len(tr) < n_periode + 1:
        return math.inf
    return ecart_position(systeme, e, tr[-1], DEUX_PI)


def derive_energie(systeme: str, tr: list) -> list:
    """|ΔE/E₀| à chaque pas."""
    e0 = energie(systeme, tr[0])
    return [abs(energie(systeme, s) - e0) / abs(e0) for s in tr]


def matrice_oscillateur(schema: str, h: float) -> tuple:
    """Matrice d'un pas pour l'oscillateur ω = 1, agissant sur (x, v)."""
    if schema == 'euler':
        return ((1.0, h), (-h, 1.0))
    if schema == 'symplectique':
        return ((1.0 - h * h, h), (-h, 1.0))
    if schema == 'leapfrog':
        return ((1.0 - h * h / 2.0, h), (-h * (1.0 - h * h / 4.0), 1.0 - h * h / 2.0))
    a = 1.0 - h * h / 2.0 + h ** 4 / 24.0
    b = h - h ** 3 / 6.0
    return ((a, b), (-b, a))


def rayon_spectral(schema: str, h: float) -> float:
    """max |λ| de la matrice d'un pas : > 1 → instable (croissance géométrique)."""
    (a, b), (c, d) = matrice_oscillateur(schema, h)
    tr, det = a + d, a * d - b * c
    disc = tr * tr / 4.0 - det
    if disc >= 0.0:
        r = math.sqrt(disc)
        return max(abs(tr / 2.0 + r), abs(tr / 2.0 - r))
    return math.sqrt(det)


H_LIMITE = {'euler': 0.0, 'symplectique': 2.0, 'leapfrog': 2.0, 'rk4': 2.0 * math.sqrt(2.0)}


# ------------------------------------------------------------------ advection
SCHEMAS_ADV = ('amont', 'lax_friedrichs', 'lax_wendroff', 'ftcs')
PROFILS = ('gauss', 'creneau')
EXPLOSION = 1e8


def profil(cle: str, x: np.ndarray) -> np.ndarray:
    x = np.mod(x, 1.0)
    if cle == 'gauss':
        d = np.mod(x - 0.3 + 0.5, 1.0) - 0.5
        return np.exp(-(d / 0.06) ** 2)
    return ((x > 0.2) & (x < 0.4)).astype(float)


def centres(n: int) -> np.ndarray:
    return (np.arange(n) + 0.5) / n


def pas_advection(schema: str, u: np.ndarray, c: float) -> np.ndarray:
    up = np.roll(u, -1)                 # u_{i+1}
    um = np.roll(u, 1)                  # u_{i-1}
    if schema == 'amont':
        return u - c * (u - um)
    if schema == 'lax_friedrichs':
        return 0.5 * (up + um) - 0.5 * c * (up - um)
    if schema == 'lax_wendroff':
        return u - 0.5 * c * (up - um) + 0.5 * c * c * (up - 2.0 * u + um)
    return u - 0.5 * c * (up - um)


def amplification(schema: str, c: float, theta: float) -> float:
    """|g(θ)| (von Neumann)."""
    if schema == 'amont':
        g = 1.0 - c * (1.0 - complex(math.cos(theta), -math.sin(theta)))
    elif schema == 'lax_friedrichs':
        g = complex(math.cos(theta), -c * math.sin(theta))
    elif schema == 'lax_wendroff':
        g = complex(1.0 - c * c * (1.0 - math.cos(theta)), -c * math.sin(theta))
    else:
        g = complex(1.0, -c * math.sin(theta))
    return abs(g)


def amplification_max(schema: str, c: float, n: int = 721) -> float:
    return max(amplification(schema, c, math.pi * k / (n - 1)) for k in range(n))


def pas_pour(n: int, c: float, traversees: float) -> int:
    """Nombre de pas pour que l'onde parcoure « traversees » fois la boîte : ⌈traversées × N / C⌉."""
    return int(math.ceil(traversees * n / c - 1e-9))


class Advection:
    """État d'une simulation d'advection qu'on fait avancer pas à pas (le dessin suit l'animation)."""

    def __init__(self, schema: str, prof: str, n: int, c: float):
        self.schema, self.profil, self.n, self.c = schema, prof, n, c
        self.x = centres(n)
        self.u = profil(prof, self.x)
        self.masse0 = float(self.u.sum())
        self.k = 0
        self.explose = None

    @property
    def t(self) -> float:
        return self.k * self.c / self.n

    def avancer_jusqua(self, k: int) -> None:
        while self.k < k and self.explose is None:
            self.u = pas_advection(self.schema, self.u, self.c)
            self.k += 1
            if not np.isfinite(self.u).all() or float(np.abs(self.u).max()) > EXPLOSION:
                self.explose = self.k

    def exacte(self) -> np.ndarray:
        return profil(self.profil, self.x - self.t)

    def erreur(self) -> float:
        """Écart quadratique moyen à la solution exacte."""
        return float(np.sqrt(np.mean((self.u - self.exacte()) ** 2)))

    def maximum(self) -> float:
        return float(np.abs(self.u).max())

    def masse(self) -> float:
        return float(self.u.sum())


def cout_relatif(n: float, d: int) -> float:
    """Coût d'une simulation explicite à N cases par côté en dimension d : N^d × N_t, N_t ∝ N."""
    return n ** (d + 1)


def gain_resolution(facteur: float, d: int) -> float:
    """Combien de fois plus fine devient la grille quand le calcul coûte « facteur » fois plus."""
    return facteur ** (1.0 / (d + 1))

"""Référence commune bureau / web du relief par tuiles de terrain (td/relief.py ↔ src/calc/td_relief.ts) : une tuile
synthétique définie en entiers (identique en Python et en TypeScript, sans PNG), les altitudes interpolées aux 1 + 72 × 21
points du profil de Chamonix et l'horizon qui en sort.

Usage : python3 outils/verif_meteores/relief_tuiles_parite.py   → tests/relief_tuiles_parite.json
(copié dans Coupole Web par outils/exporter_coupole.py : tests/references/relief_tuiles_parite.json).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / 'tests' / 'relief_tuiles_parite.json'
LIEU = (45.9237, 6.8694)                  # Chamonix (centre), comme tests/relief_chamonix.json
DECALAGE_SOMMET = (60, -25)               # sommet synthétique : pixels monde à l'est et au nord du lieu (≈ 7 km)


def sommet(lat: float, lon: float, z: int = 10) -> tuple[int, int]:
    """Pixel monde (entier) du sommet synthétique, à partir du pixel du lieu."""
    from coupole.modules.td import relief as R
    X, Y = R.pixel_monde(lat, lon, z)
    return math.floor(X) + DECALAGE_SOMMET[0], math.floor(Y) + DECALAGE_SOMMET[1]


def tuile_synthetique(x: int, y: int, cx: int, cy: int, taille: int = 256) -> np.ndarray:
    """Tuile (x, y) en octets R, V, B (taille × taille × 3), encodée en Terrarium ; en 1/256 m :
    a = 256·1000 + 256·18·max(0, 160 − |gx − cx| − |gy − cy|) + (7 gx + 13 gy) mod 256 + 64 · ((gx · gy) mod 41),
    gx, gy pixels monde ; v = a + 256·32 768, R = v >> 16, V = (v >> 8) & 255, B = v & 255.  Entiers seulement."""
    gx = x * taille + np.arange(taille, dtype=np.int64)[None, :]
    gy = y * taille + np.arange(taille, dtype=np.int64)[:, None]
    a = (256 * 1000 + 256 * 18 * np.maximum(0, 160 - np.abs(gx - cx) - np.abs(gy - cy)) + (7 * gx + 13 * gy) % 256
         + 64 * ((gx * gy) % 41))
    v = a + 256 * 32768
    return np.stack([v >> 16, (v >> 8) & 255, v & 255], axis=-1).astype(np.uint8)


def calculer() -> dict:
    from coupole.modules.td import relief as R
    lat, lon = LIEU
    cx, cy = sommet(lat, lon)
    pts = [(lat, lon)] + [(p[2], p[3]) for p in R.points(lat, lon)]
    T = R.tuiles_necessaires(pts)
    tuiles = {t: tuile_synthetique(*t, cx, cy) for t in T}
    z = R.altitudes_tuiles(pts, tuiles)
    h, d = R.depuis_altitudes(z[0], z[1:])
    return {'lieu': [lat, lon], 'sommet': [cx, cy], 'zoom': R.ZOOM_TUILES,
            'formule': 'a = 256*1000 + 256*18*max(0, 160-|gx-cx|-|gy-cy|) + (7gx+13gy)%256 + 64*((gx*gy)%41) ; '
                       'v = a + 256*32768 ; R = v>>16, V = (v>>8)&255, B = v&255',
            'tuiles': [list(t) for t in T], 'z0': z[0], 'z': z[1:], 'h': [float(x) for x in h],
            'd': [float(x) for x in d]}


if __name__ == '__main__':
    sys.path.insert(0, str(RACINE))
    SORTIE.write_text(json.dumps(calculer()) + '\n', encoding='utf-8')
    print(SORTIE)

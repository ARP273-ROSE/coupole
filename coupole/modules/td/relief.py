"""Horizon de relief d'un lieu (planificateur « Pluies de météores ») : hauteur angulaire du terrain selon l'azimut,
tirée d'un modèle numérique de terrain, ou saisie à la main.

Profil : 72 azimuts (tous les 5°) × 21 distances de 0,2 à 25 km, points sur la sphère de rayon 6 371 km (formule du
cap et de la distance) ; altitudes du terrain par l'API « elevation » d'Open-Meteo (MNT Copernicus GLO-90), 100 points
par requête au plus, le lieu lui-même en premier (altitude du sol sous l'œil).  Pour chaque azimut :

    horizon(az) = max_d atan((z(d) − z0 − 1,5 m − 0,87 · d² / 2R) / d)

z0 : sol du lieu (MNT), œil à 1,5 m ; d² / 2R : courbure de la Terre ; 0,87 = 1 − k, réfraction terrestre k = 0,13
(méthode et résultats : fiche « Géminides 2026 », calculs.sage, section 3).  Entre deux azimuts, interpolation
linéaire.  Repli : hauteurs saisies par azimut (« 0:5 60:20 90:25 180:3 »), interpolées de même.

Réseau : l'API refuse (HTTP 429) au-delà d'environ 600 points par minute (mesuré) ; les cinq premières requêtes
partent l'une après l'autre sans attendre, les suivantes toutes les 10 s (≈ 2 min en tout), avec une attente plus longue
après un refus.  Le nombre de valeurs reçues est vérifié.  Le profil est gardé
dans le cache de Coupole (un fichier par lieu, à 10 m près) : la seconde fois, et hors ligne, il est relu sans réseau.
Jumeau : ``src/calc/td_relief.ts`` de Coupole Web.
"""
from __future__ import annotations

import datetime as D
import json
import math
import os
import re
import time
from dataclasses import dataclass, field

import numpy as np

AZIMUTS = tuple(range(0, 360, 5))
DISTANCES_KM = (0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0,
                20.0, 25.0)
R_TERRE_KM = 6371.0
K_REFRACTION = 0.13               # réfraction terrestre (rayon lumineux de courbure 1/k fois celui de la Terre)
OEIL_M = 1.5                      # œil au-dessus du sol
PAR_REQUETE = 100                 # points par requête (limite de l'API)
RAFALE = 5                        # les 5 premières requêtes (500 points) partent sans attendre…
ESPACEMENT_S = 10.0               # … les suivantes toutes les 10 s : 600 points par minute au plus
ATTENTES_429_S = (30.0, 60.0)     # après un refus : on attend, puis on réessaie (deux fois au plus)
VERSION_CACHE = 1


class ReliefIndisponible(Exception):
    """Profil impossible à obtenir (réseau, service, réponse incomplète) ; ``cle`` : texte à afficher."""

    def __init__(self, cle: str, **valeurs):
        super().__init__(cle)
        self.cle, self.valeurs = cle, valeurs


@dataclass
class Horizon:
    az: np.ndarray                       # azimuts (°) croissants dans [0, 360[
    h: np.ndarray                        # hauteur du relief (°)
    source: str = 'mnt'                  # 'mnt' (modèle de terrain) ou 'manuel'
    d_sommet: np.ndarray | None = None   # distance (km) du point le plus haut, par azimut (MNT)
    z0: float | None = None              # altitude du sol au lieu (MNT, m)
    obtenu: str = ''                     # date d'obtention (ISO), MNT
    meta: dict = field(default_factory=dict)

    def __call__(self, az):
        """Hauteur du relief (°) à l'azimut az (nombre ou tableau), interpolée linéairement, sur le cercle."""
        a = np.asarray(az, float) % 360.0
        xp = np.concatenate([self.az - 360.0, self.az, self.az + 360.0])
        fp = np.concatenate([self.h, self.h, self.h])
        v = np.interp(a, xp, fp)
        return float(v) if np.ndim(v) == 0 else v

    def maximum(self) -> tuple[float, float]:
        k = int(np.argmax(self.h))
        return float(self.h[k]), float(self.az[k])

    def vers_dict(self) -> dict:
        return {'version': VERSION_CACHE, 'source': self.source, 'az': [float(x) for x in self.az],
                'h': [round(float(x), 4) for x in self.h],
                'd_sommet': None if self.d_sommet is None else [float(x) for x in self.d_sommet],
                'z0': self.z0, 'obtenu': self.obtenu, 'meta': self.meta}

    @classmethod
    def depuis_dict(cls, d: dict) -> 'Horizon':
        return cls(np.asarray(d['az'], float), np.asarray(d['h'], float), d.get('source', 'mnt'),
                   None if d.get('d_sommet') is None else np.asarray(d['d_sommet'], float), d.get('z0'),
                   d.get('obtenu', ''), dict(d.get('meta') or {}))


# ================================================================================================= géométrie
def points(lat: float, lon: float) -> list[tuple[int, float, float, float]]:
    """(azimut, distance km, latitude, longitude) des 72 × 21 points du profil (sphère, cap constant au départ)."""
    p1, l1 = math.radians(lat), math.radians(lon)
    out = []
    for az in AZIMUTS:
        th = math.radians(az)
        for d in DISTANCES_KM:
            dd = d / R_TERRE_KM
            p2 = math.asin(math.sin(p1) * math.cos(dd) + math.cos(p1) * math.sin(dd) * math.cos(th))
            l2 = l1 + math.atan2(math.sin(th) * math.sin(dd) * math.cos(p1), math.cos(dd) - math.sin(p1) * math.sin(p2))
            out.append((az, d, round(math.degrees(p2), 6), round((math.degrees(l2) + 540.0) % 360.0 - 180.0, 6)))
    return out


def depuis_altitudes(z0: float, z: list | np.ndarray, oeil_m: float = OEIL_M) -> tuple[np.ndarray, np.ndarray]:
    """Hauteur du relief et distance du sommet pour chaque azimut, depuis les altitudes des 72 × 21 points (m), dans
    l'ordre de ``points`` ; z0 : altitude du sol au lieu."""
    z = np.asarray(z, float).reshape(len(AZIMUTS), len(DISTANCES_KM))
    d = np.asarray(DISTANCES_KM) * 1000.0
    chute = (1.0 - K_REFRACTION) * d ** 2 / (2.0 * R_TERRE_KM * 1000.0)
    ang = np.degrees(np.arctan((z - z0 - oeil_m - chute) / d))
    k = np.argmax(ang, axis=1)
    return ang[np.arange(len(AZIMUTS)), k], np.asarray(DISTANCES_KM)[k]


def depuis_mnt(z0: float, z, obtenu: str = '', meta: dict | None = None) -> Horizon:
    h, ds = depuis_altitudes(z0, z)
    return Horizon(np.asarray(AZIMUTS, float), h, 'mnt', ds, float(z0), obtenu, dict(meta or {}))


_MORCEAU = re.compile(r'^\s*([+−-]?\d+(?:[.,]\d+)?)\s*[:=/]\s*([+−-]?\d+(?:[.,]\d+)?)\s*$')


def lire_manuel(texte: str) -> Horizon:
    """Hauteurs saisies à la main : « az:h » séparés par des espaces ou des points-virgules (ex. « 0:5 90:20 ;
    180:3 »), azimut en degrés depuis le nord vers l'est.  Une seule valeur : relief uniforme.  ValueError sinon."""
    t = texte.strip().replace(',', '.').replace('−', '-')
    if re.fullmatch(r'[+-]?\d+(?:\.\d+)?', t) and -5.0 <= float(t) <= 60.0:
        return Horizon(np.array([0.0]), np.array([float(t)]), 'manuel')
    pts = {}
    for m in re.split(r'[;\s]+(?=[+−-]?\d)', texte.strip()):
        if not m.strip():
            continue
        x = _MORCEAU.match(m)
        if not x:
            raise ValueError('rl_err_manuel')
        az, h = (float(v.replace(',', '.').replace('−', '-')) for v in x.groups())
        if not (-5.0 <= h <= 60.0):
            raise ValueError('rl_err_manuel')
        pts[az % 360.0] = h
    if not pts:
        raise ValueError('rl_err_manuel')
    az = np.array(sorted(pts))
    return Horizon(az, np.array([pts[a] for a in az]), 'manuel')


def texte_manuel(H: Horizon, pas: int = 30) -> str:
    """Le profil en texte « az:h » (tous les ``pas`` degrés), pour le reprendre à la main."""
    return ' '.join('%d:%.0f' % (a, H(a)) for a in range(0, 360, pas))


# ================================================================================================= réseau et cache
def cle_lieu(lat: float, lon: float) -> str:
    return '%.4f_%.4f' % (lat, lon)


def _dossier_cache():
    from ...core import config
    p = config.dossier_cache() / 'relief'
    p.mkdir(parents=True, exist_ok=True)
    return p


def lire_cache(lat: float, lon: float) -> Horizon | None:
    try:
        d = json.loads((_dossier_cache() / (cle_lieu(lat, lon) + '.json')).read_text(encoding='utf-8'))
        return Horizon.depuis_dict(d) if d.get('version') == VERSION_CACHE else None
    except Exception:                                   # pas de cache, ou illisible
        return None


def garder(lat: float, lon: float, H: Horizon) -> None:
    try:
        p = _dossier_cache() / (cle_lieu(lat, lon) + '.json')
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps(H.vers_dict()), encoding='utf-8')
        tmp.replace(p)
    except OSError:
        pass


def urls(lat: float, lon: float) -> list[str]:
    """Adresses des requêtes (source ``lieux.altitude`` de Coupole) : le lieu puis les 1 512 points, 100 par 100."""
    from ...core import sources
    modele = sources.valeur('lieux.altitude')
    pts = [(lat, lon)] + [(p[2], p[3]) for p in points(lat, lon)]
    out = []
    for i in range(0, len(pts), PAR_REQUETE):
        bloc = pts[i:i + PAR_REQUETE]
        out.append(modele.format(lat=','.join('%.6f' % p[0] for p in bloc), lon=','.join('%.6f' % p[1] for p in bloc)))
    return out


def _lire(url: str) -> list:
    from ...core import reseau
    return json.loads(reseau.lire_texte(url, delai=20)).get('elevation') or []


def telecharger(lat: float, lon: float, lire=None, attendre=time.sleep, progression=None,
                espacement_s: float = ESPACEMENT_S) -> Horizon:
    """Profil par le réseau, requêtes l'une après l'autre ; ``lire(url) → liste d'altitudes`` (tests),
    ``progression(k, n)`` après chaque requête.  ReliefIndisponible si une réponse manque ou est incomplète."""
    from ...core import reseau
    lire = lire or _lire
    U = urls(lat, lon)
    valeurs = []
    for k, u in enumerate(U):
        if k >= RAFALE:
            attendre(espacement_s)
        n_attendu = u.split('latitude=')[1].split('&')[0].count(',') + 1
        for essai in range(len(ATTENTES_429_S) + 1):
            try:
                z = lire(u)
                break
            except reseau.ServiceInjoignable as e:
                if '429' in str(e) and essai < len(ATTENTES_429_S):
                    attendre(ATTENTES_429_S[essai])
                    continue
                raise ReliefIndisponible('rl_err_reseau', detail=str(e)[:120]) from e
        if len(z) != n_attendu or any(v is None for v in z):
            raise ReliefIndisponible('rl_err_incomplet')
        valeurs += [float(v) for v in z]
        if progression:
            progression(k + 1, len(U))
    obtenu = D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
    return depuis_mnt(valeurs[0], valeurs[1:], obtenu, {'lat': lat, 'lon': lon, 'mnt': 'Copernicus GLO-90 (Open-Meteo)'})


def obtenir(lat: float, lon: float, reseau_permis: bool = True, lire=None, attendre=time.sleep,
            progression=None) -> tuple[Horizon, bool]:
    """(profil, lu dans le cache ?) : le cache d'abord, sinon le réseau (si permis), gardé ensuite."""
    H = lire_cache(lat, lon) if lire is None else None
    if H is not None:
        return H, True
    if lire is None and (not reseau_permis or os.environ.get('COUPOLE_SANS_RESEAU')):
        raise ReliefIndisponible('rl_err_hors_ligne')
    H = telecharger(lat, lon, lire, attendre, progression)
    if lire is None:
        garder(lat, lon, H)
    return H, False

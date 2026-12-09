"""Horizon de relief d'un lieu (planificateur « Pluies de météores ») : hauteur angulaire du terrain selon l'azimut,
tirée d'un modèle numérique de terrain, ou saisie à la main.

Profil : 72 azimuts (tous les 5°) × 21 distances de 0,2 à 25 km, points sur la sphère de rayon 6 371 km (formule du
cap et de la distance) ; altitudes du terrain par l'API « elevation » d'Open-Meteo (MNT Copernicus GLO-90), 100 points
par requête au plus, le lieu lui-même en premier (altitude du sol sous l'œil).  Pour chaque azimut :

    horizon(az) = max_d atan((z(d) − z0 − 1,5 m − 0,87 · d² / 2R) / d)

z0 : sol du lieu (MNT), œil à 1,5 m ; d² / 2R : courbure de la Terre ; 0,87 = 1 − k, réfraction terrestre k = 0,13
(méthode et résultats : fiche « Géminides 2026 », calculs.sage, section 3).  Entre deux azimuts, interpolation
linéaire.  Repli : hauteurs saisies par azimut (« 0:5 60:20 90:25 180:3 »), interpolées de même.

Altitudes : d'abord les « Terrain Tiles » publiques d'AWS (Open Data, Mapzen/Tilezen, format Terrarium, niveau 10,
pixel ≈ 150 m · cos φ), une dizaine de tuiles PNG lues quatre à la fois et interpolées bilinéairement aux mêmes
points : quelques secondes.  Repli si une tuile manque : l'API d'Open-Meteo, qui refuse (HTTP 429) au-delà d'environ
600 points par minute (mesuré) ; les cinq premières requêtes partent l'une après l'autre sans attendre, les suivantes
toutes les 10 s (≈ 2 min en tout), avec une attente plus longue après un refus.  Le nombre de valeurs reçues est
vérifié.  Comparées au MNT d'Open-Meteo à Chamonix, les tuiles donnent un horizon à 0,5° près en moyenne, 2,6° au plus
(pentes toutes proches, sous la résolution des deux MNT).  Le profil est gardé dans le cache de Coupole (un fichier
par lieu, à 10 m près) : la seconde fois, et hors ligne, il est relu sans réseau.
Jumeau : ``src/calc/td_relief.ts`` de Coupole Web.
"""
from __future__ import annotations

import datetime as D
import json
import math
import os
import re
import threading
import time
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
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
ZOOM_TUILES = 10                  # tuiles de terrain : niveau 10, pixel ≈ 150 m · cos φ
TAILLE_TUILE = 256
TUILES_SIMULTANEES = 4            # téléchargements de tuiles en parallèle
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


def telecharger(lat: float, lon: float, lire=None, attendre=None, progression=None,
                espacement_s: float = ESPACEMENT_S, arret: threading.Event | None = None) -> Horizon:
    """Profil par l'API d'Open-Meteo, requêtes l'une après l'autre ; ``lire(url) → liste d'altitudes`` (tests),
    ``progression(k, n)`` après chaque requête, ``arret`` : annulation (attentes comprises).  ReliefIndisponible si
    une réponse manque ou est incomplète."""
    from ...core import reseau
    lire = lire or _lire
    if attendre is None:
        attendre = arret.wait if arret is not None else time.sleep
    U = urls(lat, lon)
    valeurs = []
    for k, u in enumerate(U):
        if arret is not None and arret.is_set():
            raise ReliefIndisponible('rl_err_annule')
        if k >= RAFALE:
            attendre(espacement_s)
            if arret is not None and arret.is_set():
                raise ReliefIndisponible('rl_err_annule')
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
    return depuis_mnt(valeurs[0], valeurs[1:], obtenu, {'lat': lat, 'lon': lon, 'mnt': 'Copernicus GLO-90 (Open-Meteo)',
                                                         'fournisseur': 'open-meteo'})


# ================================================================================================= tuiles de terrain
# Format Terrarium : altitude = R·256 + V + B/256 − 32 768 m ; niveau 10, pixel ≈ 150 m · cos φ (≈ 106 m à 46° N) ;
# interpolation bilinéaire aux 1 + 72 × 21 points ; le calcul de l'horizon (depuis_altitudes) est inchangé.
def pixel_monde(lat: float, lon: float, z: int = ZOOM_TUILES) -> tuple[float, float]:
    """Pixel monde (x, y) en Web Mercator au niveau z (le centre du pixel 0 est à 0,5) ; mêmes opérations que le web."""
    n = 2 ** z * TAILLE_TUILE
    s = math.sin(lat * (math.pi / 180))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def altitude_terrarium(r, g, b):
    return r * 256 + g + b / 256 - 32768


def _tuile_de(px: int, py: int, z: int) -> tuple[int, int]:
    n = 2 ** z
    return (px // TAILLE_TUILE) % n, min(n - 1, max(0, py // TAILLE_TUILE))


def tuiles_necessaires(pts, z: int = ZOOM_TUILES) -> list[tuple[int, int]]:
    """Tuiles (x, y) nécessaires aux points (lat, lon), interpolation bilinéaire comprise, dans l'ordre du web."""
    vu, out = set(), []
    for la, lo in pts:
        X, Y = pixel_monde(la, lo, z)
        x0, y0 = math.floor(X - 0.5), math.floor(Y - 0.5)
        for px, py in ((x0, y0), (x0 + 1, y0), (x0, y0 + 1), (x0 + 1, y0 + 1)):
            t = _tuile_de(px, py, z)
            if t not in vu:
                vu.add(t)
                out.append(t)
    return out


def altitudes_tuiles(pts, tuiles: dict, z: int = ZOOM_TUILES) -> list[float]:
    """Altitudes (m) interpolées aux points, depuis des tuiles décodées (tableaux 256 × 256 × 3 ou × 4, octets R, V, B
    en tête ; clé (x, y)).  Mêmes opérations, dans le même ordre, que ``altitudesTuiles`` du web."""
    def px(x: int, y: int) -> float:
        d = tuiles.get(_tuile_de(x, y, z))
        if d is None:
            raise ReliefIndisponible('rl_err_incomplet')
        p = d[y % TAILLE_TUILE, x % TAILLE_TUILE]
        return altitude_terrarium(int(p[0]), int(p[1]), int(p[2]))
    out = []
    for la, lo in pts:
        X, Y = pixel_monde(la, lo, z)
        x, y = X - 0.5, Y - 0.5
        x0, y0 = math.floor(x), math.floor(y)
        fx, fy = x - x0, y - y0
        out.append(px(x0, y0) * (1 - fx) * (1 - fy) + px(x0 + 1, y0) * fx * (1 - fy) + px(x0, y0 + 1) * (1 - fx) * fy
                   + px(x0 + 1, y0 + 1) * fx * fy)
    return out


def decoder_png(octets: bytes) -> np.ndarray:
    """Tuile PNG → tableau 256 × 256 × 3 (R, V, B), décodé par Qt (QImage), sans conversion de couleur ni d'alpha :
    les octets RVB SONT l'altitude.  ReliefIndisponible si l'image est illisible ou n'a pas la bonne taille."""
    from PyQt6.QtGui import QImage
    img = QImage.fromData(octets, 'PNG')
    if img.isNull() or img.width() != TAILLE_TUILE or img.height() != TAILLE_TUILE:
        raise ReliefIndisponible('rl_err_incomplet')
    img = img.convertToFormat(QImage.Format.Format_RGB888)        # réarrangement des octets, sans gestion de couleur
    bpl = img.bytesPerLine()
    brut = np.frombuffer(img.constBits().asstring(bpl * TAILLE_TUILE), np.uint8).reshape(TAILLE_TUILE, bpl)
    return brut[:, :3 * TAILLE_TUILE].reshape(TAILLE_TUILE, TAILLE_TUILE, 3).copy()


def url_tuile(x: int, y: int, z: int = ZOOM_TUILES) -> str:
    from ...core import sources
    return sources.valeur('relief.tuiles').format(z=z, x=x, y=y)


def _lire_tuile(url: str) -> bytes:
    from ...core import reseau
    try:
        with reseau.requete(url, delai=20) as r:
            return r.read(2_000_000)
    except Exception as e:                       # réseau absent, DNS, HTTP 403/404, délai dépassé…
        raise reseau.ServiceInjoignable('%s: %s' % (type(e).__name__, e)) from e


def telecharger_tuiles(lat: float, lon: float, lire_tuile=None, progression=None,
                       arret: threading.Event | None = None) -> Horizon:
    """Profil depuis les tuiles de terrain, quatre téléchargements à la fois (fils de fond) ; ``lire_tuile(url) →
    octets PNG`` (tests), ``progression(k, n)`` après chaque tuile, ``arret`` : annulation.  ReliefIndisponible en cas
    d'échec (réseau, tuile illisible, annulation : ``rl_err_annule``)."""
    lire_tuile = lire_tuile or _lire_tuile
    arret = arret or threading.Event()
    pts = [(lat, lon)] + [(p[2], p[3]) for p in points(lat, lon)]
    T = tuiles_necessaires(pts)
    tuiles, fait, verrou, stop = {}, [0], threading.Lock(), threading.Event()

    def une(t):
        if arret.is_set() or stop.is_set():
            return
        try:
            octets = lire_tuile(url_tuile(*t))
        except ReliefIndisponible:
            raise
        except Exception as e:
            raise ReliefIndisponible('rl_err_reseau', detail=str(e)[:120]) from e
        d = decoder_png(octets)
        with verrou:
            tuiles[t] = d
            fait[0] += 1
            k = fait[0]
        if progression:
            progression(k, len(T))

    ex = ThreadPoolExecutor(max_workers=min(TUILES_SIMULTANEES, len(T)), thread_name_prefix='relief')
    futurs = [ex.submit(une, t) for t in T]
    en_cours = set(futurs)
    while en_cours:
        fini, en_cours = wait(en_cours, timeout=0.1, return_when=FIRST_EXCEPTION)
        if arret.is_set() or any(f.exception() for f in fini):
            stop.set()
            break
    # sans attendre les lectures en vol (délai de 20 s au plus) : leur résultat sera ignoré
    ex.shutdown(wait=False, cancel_futures=True)
    if arret.is_set():
        raise ReliefIndisponible('rl_err_annule')
    for f in futurs:
        if not f.cancelled() and f.done() and f.exception() is not None:
            raise f.exception()
    z = altitudes_tuiles(pts, tuiles)
    if not all(math.isfinite(v) for v in z):
        raise ReliefIndisponible('rl_err_incomplet')
    obtenu = D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
    return depuis_mnt(z[0], z[1:], obtenu, {'lat': lat, 'lon': lon, 'fournisseur': 'tuiles',
                                            'mnt': 'Terrain Tiles (AWS Open Data, Terrarium, z%d)' % ZOOM_TUILES})


def fournisseur(H: Horizon) -> str:
    """'tuiles' ou 'open-meteo' (profils gardés avant les tuiles : Open-Meteo)."""
    return (H.meta or {}).get('fournisseur', 'open-meteo')


def obtenir(lat: float, lon: float, reseau_permis: bool = True, lire=None, attendre=None,
            progression=None, lire_tuile=None, arret: threading.Event | None = None, bascule=None) -> tuple[Horizon, bool]:
    """(profil, lu dans le cache ?) : le cache d'abord, sinon les tuiles de terrain (secondes), sinon Open-Meteo
    (minutes ; ``bascule()`` est appelé au passage), gardé ensuite.  Annulation par ``arret`` : jamais de repli."""
    tests = lire is not None or lire_tuile is not None
    H = None if tests else lire_cache(lat, lon)
    if H is not None:
        return H, True
    if not tests and (not reseau_permis or os.environ.get('COUPOLE_SANS_RESEAU')):
        raise ReliefIndisponible('rl_err_hors_ligne')
    try:
        if lire is not None and lire_tuile is None:
            raise ReliefIndisponible('rl_err_reseau', detail='tuiles non demandées')
        H = telecharger_tuiles(lat, lon, lire_tuile, progression, arret)
    except ReliefIndisponible as e:
        if e.cle == 'rl_err_annule':
            raise
        if bascule:
            bascule()
        H = telecharger(lat, lon, lire, attendre, progression, arret=arret)
    if not tests:
        garder(lat, lon, H)
    return H, False

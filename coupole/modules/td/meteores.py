"""Pluies de météores (TP « Observation des météores » du cours 3.2 d'astrodynamique) : calendrier des pluies pour
une année quelconque, une nuit à un lieu donné (hauteur du radiant, Soleil, Lune, taux attendu, champ à viser),
campagne d'observation (les meilleures nuits sur une période) et réduction d'une observation (ZHR, indice r).

Données : liste de travail des pluies visuelles et positions du radiant au fil de l'année du calendrier 2027 de
l'IMO (tableaux 5 et 6) ; pentes d'activité de Jenniskens (1994).  Fichier ``donnees/meteores_imo.json``.

Formules (cours de J. Vaubaillon, fiche IMO « Observation visuelle des météores ») :
  ZHR = N · r^(6,5 − LM) / (F · t_eff · sin h)      et réciproquement   n = ZHR · F · sin h / r^(6,5 − LM)
  profil d'activité ZHR(λ) = ZHR_max · 10^(−B |λ − λ_max|) (Jenniskens 1994 ; somme pondérée de deux termes pour
  les pluies à pic principal et fond) ; sans pente publiée, B est pris tel que la ZHR tombe à 1 % du maximum aux
  limites d'activité (B = 2 / |Δλ| de chaque côté) : profil indicatif.
Conditions (fiche IMO) : Soleil à plus de 12° sous l'horizon ; radiant à 20° au moins ; Lune négligeable à moins de
≈ 5 jours de la nouvelle lune (fraction éclairée ≤ 0,25), sinon sous l'horizon ; centre du champ à 50-70° de hauteur
et 20-40° du radiant.

Astronomie : Soleil ERFA epv00, Lune JPL DE440 si présent sinon ERFA moon98, repère terrestre comme le planificateur
de parallaxe (``planif._Temps``) ; longitude solaire J2000 = longitude apparente de Meeus (anim.astro.soleil) moins
la précession générale en longitude, comme Coupole Web.  Jumeau : ``src/calc/td_meteores.ts`` de Coupole Web.
"""
from __future__ import annotations

import datetime as D
import json
import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

from ..anim import astro as A
from . import planif as P

UTC = D.timezone.utc
FICHIER = Path(__file__).with_name('donnees') / 'meteores_imo.json'
SOLEIL_MAX = -12.0                # hauteur maximale du Soleil (°) : fin du crépuscule nautique
H_RADIANT_MIN = 20.0              # en dessous, la fiche IMO déconseille l'observation
LUNE_NEGLIGEABLE = 0.25           # fraction éclairée ≈ 5 jours autour de la nouvelle lune
CHAMP_H = 60.0                    # centre du champ conseillé : 50-70° de hauteur …
CHAMP_SEP = 30.0                  # … et 20-40° du radiant
PRECESSION_DEG_SIECLE = 1.396_971_37   # précession générale en longitude (°/siècle julien)


# ================================================================================================= données
@dataclass
class Pluie:
    code: str
    nom: dict
    iau: int
    debut: str
    fin: str
    max: str | None
    lambda_max: float | None
    alpha: float
    delta: float
    v: float
    r: float
    zhr: float
    note_zhr: str = ''
    radiants: list = field(default_factory=list)
    profil: list = field(default_factory=list)

    @property
    def variable(self) -> bool:
        return self.note_zhr == 'var'


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(FICHIER.read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def pluies() -> tuple:
    return tuple(Pluie(**e) for e in _doc()['pluies'])


def pluie(code: str) -> Pluie:
    for p in pluies():
        if p.code == code:
            return p
    raise KeyError(code)


def sources() -> dict:
    return dict(_doc()['source'])


# ================================================================================================= temps
def jj_de(t: D.datetime) -> float:
    return t.astimezone(UTC).timestamp() / 86400.0 + 2_440_587.5


def date_de_jj(jj: float) -> D.datetime:
    return D.datetime.fromtimestamp((jj - 2_440_587.5) * 86400.0, UTC)


def longitude_solaire(jj: float) -> float:
    """λ⊙ (°, équinoxe J2000) à la date julienne UTC jj (TT ≈ UTC + 69,184 s)."""
    jt = jj + 69.184 / 86400.0
    t = (jt - 2_451_545.0) / 36_525.0
    return (A.soleil(jt)['lambda'] - PRECESSION_DEG_SIECLE * t) % 360.0


def jj_longitude(lam: float, annee: int) -> float:
    """Instant (jj UTC) de l'année civile où λ⊙ = lam (J2000)."""
    j0 = A.jour_julien(annee, 1, 1.0)
    jj = j0 + ((lam - longitude_solaire(j0)) % 360.0) / 0.985_647
    for _ in range(6):
        d = (lam - longitude_solaire(jj) + 180.0) % 360.0 - 180.0
        jj += d / 0.985_647
        if abs(d) < 1e-7:
            break
    return jj


def _lam_date(mmjj: str, annee: int, fin_de_journee: bool = False) -> float:
    m, j = (int(x) for x in mmjj.split('-'))
    jj = A.jour_julien(annee, m, float(j)) + (1.0 if fin_de_journee else 0.0)   # « 01-00 » = 31 décembre précédent
    return longitude_solaire(jj)


@lru_cache(maxsize=None)
def _geometrie(code: str) -> dict:
    """λ du début, de la fin et du maximum ; positions tabulées du radiant en λ (tout en J2000)."""
    p = pluie(code)
    an = _doc()['annee_tableaux']
    l0, l1 = _lam_date(p.debut, an), _lam_date(p.fin, an, True)      # fin incluse
    lm = p.lambda_max if p.lambda_max is not None else None
    u = lambda lam: (lam - l0 + 30.0) % 360.0 - 30.0             # coordonnée le long de la période d'activité
    pts = sorted((u(_lam_date(d, an)), a, de) for d, a, de in p.radiants)
    if pts:                                                     # α sans saut à 0/360°
        a0 = pts[0][1]
        pts = [(x, a0 + (a - a0 + 180.0) % 360.0 - 180.0, de) for x, a, de in pts]
    return {'l0': l0, 'l1': l1, 'lm': lm, 'largeur': (l1 - l0) % 360.0,
            'um': u(lm) if lm is not None else None, 'pts': pts}


def actif(code: str, lam: float) -> bool:
    g = _geometrie(code)
    return (lam - g['l0']) % 360.0 <= g['largeur']


def radiant(code: str, lam: float) -> tuple[float, float]:
    """(α, δ) J2000 du radiant à la longitude solaire lam : interpolation (ou prolongement linéaire) du tableau 6,
    sinon la position du maximum (tableau 5)."""
    p, g = pluie(code), _geometrie(code)
    pts = g['pts']
    if not pts:
        return p.alpha, p.delta
    if len(pts) == 1:
        return pts[0][1] % 360.0, pts[0][2]
    x = (lam - g['l0'] + 30.0) % 360.0 - 30.0
    i = 0
    while i < len(pts) - 2 and x > pts[i + 1][0]:
        i += 1
    (x0, a0, d0), (x1, a1, d1) = pts[i], pts[i + 1]
    f = (x - x0) / (x1 - x0)
    return (a0 + f * (a1 - a0)) % 360.0, d0 + f * (d1 - d0)


def zhr(code: str, lam: float, zhr_max: float | None = None) -> float:
    """ZHR attendue à la longitude solaire lam (0 hors de la période d'activité)."""
    p, g = pluie(code), _geometrie(code)
    if not actif(code, lam):
        return 0.0
    zm = p.zhr if zhr_max is None else zhr_max
    if g['um'] is None:                                         # source antihélion : activité plate
        return zm
    x = (lam - g['l0'] + 30.0) % 360.0 - 30.0
    dl = x - g['um']
    if p.profil:
        tot = sum(c[0] for c in p.profil)
        return zm * sum(c[0] * 10.0 ** (-(c[1] if dl < 0 else c[2]) * abs(dl)) for c in p.profil) / tot
    cote = g['um'] if dl < 0 else g['largeur'] - g['um']        # distance du maximum à la limite de ce côté
    return zm * 10.0 ** (-2.0 * abs(dl) / max(cote, 0.5))


def pente_publiee(code: str) -> bool:
    return bool(pluie(code).profil) or _geometrie(code)['um'] is None


def taux_attendu(zhr_: float, h_radiant: float, lm: float = 6.5, f: float = 1.0, r: float = 2.5) -> float:
    """n = ZHR · F · sin h / r^(6,5 − LM) météores par heure (0 radiant couché)."""
    if h_radiant <= 0:
        return 0.0
    return zhr_ * f * math.sin(math.radians(h_radiant)) / r ** (6.5 - lm)


# ================================================================================================= calendrier
def calendrier(annee: int, site: P.Site | None = None) -> list[dict]:
    """Une ligne par pluie : début, fin, maximum de l'année (instants UTC), ZHR, r, V∞, radiant au maximum, fraction
    éclairée de la Lune au maximum, et pour un lieu la hauteur de culmination du radiant."""
    out = [dict(e) for e in _calendrier_annee(annee)]
    if site is not None:
        for e in out:
            e['culmination'] = 90.0 - abs(site.lat - e['delta'])
    return out


@lru_cache(maxsize=8)
def _calendrier_annee(annee: int) -> tuple:
    out = []
    for p in pluies():
        g = _geometrie(p.code)
        jm = jj_longitude(g['lm'], annee) if g['lm'] is not None else None
        # le maximum (à défaut, le début) tombe dans l'année demandée ; début avant, fin après.  Les limites
        # d'activité sont des dates : on donne le jour le plus proche (midi), le décalage d'une année à l'autre
        # (≈ 6 h, années bissextiles) ne fait pas changer de jour
        j0 = jj_longitude(g['l0'], annee)
        ref = jm if jm is not None else j0
        if j0 > ref:
            j0 = jj_longitude(g['l0'], annee - 1)
        j1 = jj_longitude(g['l1'], annee)
        if j1 < ref:
            j1 = jj_longitude(g['l1'], annee + 1)
        a, d = radiant(p.code, g['lm'] if g['lm'] is not None else g['l0'])
        e = {'code': p.code, 'nom': p.nom, 'iau': p.iau, 'debut': date_de_jj(j0 + 0.5), 'fin': date_de_jj(j1 - 0.5),
             'max': date_de_jj(jm) if jm is not None else None, 'lambda_max': g['lm'], 'zhr': p.zhr,
             'note_zhr': p.note_zhr, 'r': p.r, 'v': p.v, 'alpha': a, 'delta': d, 'pente': pente_publiee(p.code)}
        if jm is not None:
            e['lune'] = fraction_lune(date_de_jj(jm))
        out.append(e)
    out.sort(key=lambda e: e['max'] or e['debut'])
    return tuple(out)


# ================================================================================================= une nuit
def fraction_lune(t: D.datetime) -> float:
    T = P._Temps(t, np.array([0.0]))
    s, (l, _) = P.soleil_gcrs(T)[0], P.lune_gcrs(T)
    l = l[0]
    c = float(np.dot(s, l) / np.linalg.norm(s) / np.linalg.norm(l))
    return (1.0 - c) / 2.0


def _midi_local(site: P.Site, jour: D.date) -> D.datetime:
    """Midi solaire moyen du lieu, le jour donné : début de la « nuit du jour J au jour J+1 »."""
    return D.datetime(jour.year, jour.month, jour.day, 12, tzinfo=UTC) - D.timedelta(hours=site.lon / 15.0)


def _champ(az_r: float, h_r: float, az_l: float | None) -> tuple[float, float] | None:
    """Centre du champ conseillé (az, h) : hauteur CHAMP_H, à ≈ CHAMP_SEP du radiant, du côté opposé à la Lune."""
    if h_r < H_RADIANT_MIN:
        return None
    hr, hc = math.radians(h_r), math.radians(CHAMP_H)
    c = (math.cos(math.radians(CHAMP_SEP)) - math.sin(hr) * math.sin(hc)) / (math.cos(hr) * math.cos(hc))
    daz = math.degrees(math.acos(max(-1.0, min(1.0, c))))
    cands = [(az_r + daz) % 360.0, (az_r - daz) % 360.0]
    if az_l is not None:
        cands.sort(key=lambda a: -abs((a - az_l + 180.0) % 360.0 - 180.0))
    return cands[0], CHAMP_H


SEUILS_SOLEIL = {'soleil': -0.8333, 'civil': -6.0, 'nautique': -12.0, 'astro': -18.0}


def _passage(t0: D.datetime, s: np.ndarray, f: np.ndarray, j: int) -> D.datetime:
    """Instant où f passe par zéro entre les pas j − 1 et j (interpolation linéaire)."""
    a, b = float(f[j - 1]), float(f[j])
    return t0 + D.timedelta(seconds=float(s[j - 1] + (s[j] - s[j - 1]) * a / (a - b)))


def _soir_matin(t0: D.datetime, s: np.ndarray, f: np.ndarray) -> tuple:
    """(premier passage descendant, dernier passage montant) de f par zéro, None si absent."""
    sg = f > 0
    desc = np.flatnonzero(sg[:-1] & ~sg[1:]) + 1
    mont = np.flatnonzero(~sg[:-1] & sg[1:]) + 1
    return (_passage(t0, s, f, int(desc[0])) if desc.size else None,
            _passage(t0, s, f, int(mont[-1])) if mont.size else None)


def _refraction_deg(h_app: np.ndarray) -> np.ndarray:
    """Réfraction (°) pour une hauteur apparente (Bennett 1982, 1010 hPa, 10 °C) : 34,5′ à l'horizon."""
    h = np.maximum(np.asarray(h_app, float), -1.0)
    return np.maximum(1.0 / np.tan(np.radians(h + 7.31 / (h + 4.4))), 0.0) / 60.0


def _seuil_lune(hl: np.ndarray, azl: np.ndarray, dist_km: np.ndarray, horizon=None) -> np.ndarray:
    """Hauteur géométrique (topocentrique) du centre de la Lune quand son bord supérieur affleure l'horizon apparent
    (plat, ou relief) : relief − réfraction(relief) − demi-diamètre."""
    rel = horizon(azl) if horizon is not None else np.zeros_like(hl)
    return rel - _refraction_deg(np.maximum(rel, 0.0)) - np.degrees(np.arcsin(P.R_LUNE / dist_km))


def _evenements_lune(t0: D.datetime, s: np.ndarray, f: np.ndarray, azl: np.ndarray) -> list:
    sg = f > 0
    out = []
    for j in np.flatnonzero(sg[:-1] != sg[1:]) + 1:
        j = int(j)
        a, b = float(f[j - 1]), float(f[j])
        x = a / (a - b)
        az = float(azl[j - 1] + ((azl[j] - azl[j - 1] + 180.0) % 360.0 - 180.0) * x) % 360.0
        out.append({'type': 'lever' if sg[j] else 'coucher', 't': _passage(t0, s, f, j), 'az': az})
    return out


@dataclass
class Nuit:
    debut: D.datetime                    # midi local (UTC)
    pas_s: float
    soleil: np.ndarray                   # hauteurs (°)
    lune: np.ndarray
    lune_az: np.ndarray
    lune_frac: float                     # fraction éclairée au milieu de la nuit
    nuit: tuple | None                   # (i0, i1) Soleil < −12° (première plage), None si jamais
    pluies: list                         # dicts par pluie active
    crepuscules: dict = field(default_factory=dict)   # {'soleil'|'civil'|'nautique'|'astro': (soir, matin)}
    lune_evenements: list = field(default_factory=list)  # [{'type': 'lever'|'coucher', 't', 'az'}]
    lune_visible: np.ndarray | None = None  # bord supérieur au-dessus de l'horizon (ou du relief)
    horizon: object = None               # relief.Horizon employé, ou None
    lm: float = 6.0
    f: float = 1.0
    site: object = field(default=None, repr=False)
    temps: object = field(default=None, repr=False)   # planif._Temps de la grille

    def instant(self, i: int) -> D.datetime:
        return self.debut + D.timedelta(seconds=i * self.pas_s)


def nuit(site: P.Site, jour: D.date, lm: float = 6.0, f: float = 1.0, codes=None, pas_min: float = 5.0,
         zhr_force: dict | None = None, horizon=None) -> Nuit:
    """Nuit du jour J au jour J+1 (de midi à midi, heure solaire du lieu).  Pour chaque pluie active (ou chaque code
    demandé) : hauteur et azimut du radiant, ZHR et taux attendu à chaque pas, nombre attendu pendant le temps
    utile (Soleil < −12°, radiant ≥ 20° et au-dessus du relief, Lune négligeable ou couchée), meilleur instant et
    champ conseillé.  ``horizon`` : relief.Horizon (relief du lieu) ou None (horizon plat).  Crépuscules (−0,833°,
    −6°, −12°, −18°), lever et coucher de la Lune (bord supérieur, réfraction, relief) et son azimut."""
    zhr_force = zhr_force or {}
    t0 = _midi_local(site, jour)
    n = int(round(24 * 60 / pas_min)) + 1
    s = np.arange(n) * pas_min * 60.0
    T = P._Temps(t0, s)
    O = P._ecef(site)
    hs, _, _ = P._hauteur_az(site, T.vers_terre(P.soleil_gcrs(T)) - O)
    lg, _ = P.lune_gcrs(T)
    hl, azl, _ = P._hauteur_az(site, T.vers_terre(lg) - O)
    sm, lm_ = P.soleil_gcrs(T)[n // 2], lg[n // 2]
    frac = float((1.0 - np.dot(sm, lm_) / np.linalg.norm(sm) / np.linalg.norm(lm_)) / 2.0)
    noir = hs < SOLEIL_MAX
    plages = P._plages(noir)
    cre = {k: _soir_matin(t0, s, hs - x) for k, x in SEUILS_SOLEIL.items()}
    dl = np.linalg.norm(lg, axis=1)
    seuil_l = _seuil_lune(hl, azl, dl, horizon)
    vis_l = hl > seuil_l
    lune_ev = _evenements_lune(t0, s, hl - seuil_l, azl)
    lune_ok = (~vis_l) | (frac <= LUNE_NEGLIGEABLE)
    jj0 = jj_de(t0)
    lam = np.array([longitude_solaire(jj0 + x / 86400.0) for x in (0.0, s[-1])])
    lam_t = lam[0] + ((lam[1] - lam[0]) % 360.0) * s / s[-1]
    out = []
    for p in pluies():
        if codes is not None and p.code not in codes:
            continue
        lmid = float(lam_t[n // 2] % 360.0)
        if codes is None and not actif(p.code, lmid):
            continue
        zm = zhr_force.get(p.code)
        a, d = radiant(p.code, lmid)
        u = np.array([math.cos(math.radians(d)) * math.cos(math.radians(a)),
                      math.cos(math.radians(d)) * math.sin(math.radians(a)), math.sin(math.radians(d))])
        hr, azr, _ = P._hauteur_az(site, T.vers_terre(np.tile(u, (n, 1))))
        z = np.array([zhr(p.code, float(x) % 360.0, zm) for x in lam_t])
        taux = z * f * np.sin(np.radians(np.clip(hr, 0, None))) / p.r ** (6.5 - lm)
        hrel = horizon(azr) if horizon is not None else np.zeros(n)
        utile = noir & (hr >= np.maximum(H_RADIANT_MIN, hrel)) & lune_ok
        heures = float(utile.sum()) * pas_min / 60.0
        attendu = float((taux * utile).sum()) * pas_min / 60.0
        e = {'code': p.code, 'nom': p.nom, 'alpha': a, 'delta': d, 'h': hr, 'az': azr, 'zhr': z, 'taux': taux,
             'utile': utile, 'heures': heures, 'attendu': attendu, 'r': p.r, 'variable': p.variable and zm is None,
             'meilleur': None, 'champ': None, 'relief': hrel, 'cache': (hr > 0) & (hr < hrel),
             'sortie_relief': None}
        if utile.any():
            i = int(np.argmax(np.where(utile, taux, -1.0)))
            e['meilleur'] = i
            e['champ'] = _champ(float(azr[i]), float(hr[i]), float(azl[i]) if vis_l[i] else None)
        if horizon is not None:                        # premier instant de la nuit noire où le radiant passe le relief
            m = noir & (hr >= hrel) & (np.roll(hr, 1) < np.roll(hrel, 1))
            m[0] = False
            k = np.flatnonzero(m)
            if k.size:
                j = int(k[0])
                a, b = float(hr[j - 1] - hrel[j - 1]), float(hr[j] - hrel[j])
                e['sortie_relief'] = (t0 + D.timedelta(seconds=float(s[j - 1] + (s[j] - s[j - 1]) * a / (a - b))),
                                      float(azr[j]), float(hrel[j]))
        out.append(e)
    out.sort(key=lambda e: -e['attendu'])
    return Nuit(t0, pas_min * 60.0, hs, hl, azl, frac, plages[0] if plages else None, out, cre, lune_ev, vis_l,
                horizon, lm, f, site, T)


# ================================================================================================= où regarder
FICHIER_LM = Path(__file__).with_name('donnees') / 'lm_imo.json'
CHAMP_HMIN, CHAMP_HMAX, CHAMP_HPAS = 50.0, 70.0, 2.5    # grille des centres candidats : hauteur 50-70° …
CHAMP_AZPAS = 5.0                                        # … tous les 5° d'azimut
CHAMP_SEP_MIN, CHAMP_SEP_MAX = 30.0, 40.0                # écart au radiant : 20-40° (IMO) ∩ ≈ 45° (cours, 2.101)
CHAMP_H_VISE, CHAMP_SEP_VISE = 60.0, 35.0
CHAMP_TENU = (48.0, 72.0)                                # champ tenu fixe sur le ciel tant que son centre y reste
CHAMP_TENU_MAX_H = 12.0
ALIGNE_DEG, ALIGNE_PRES_DEG = 15.0, 60.0                 # radiants « alignés » vus du champ (consigne IMO 2026)
AUTRE_RADIANT_DEG = 20.0                                 # champ posé sur un autre radiant
LUEUR_PENALITE = 12.0
RELIEF_SANS_PENALITE = 10.0
LUNE_ECART_DEG = 90.0
PAS_CHAMPS_MIN = 10.0


@lru_cache(maxsize=1)
def donnees_lm() -> dict:
    return json.loads(FICHIER_LM.read_text(encoding='utf-8'))


def _vec(a: float, d: float) -> np.ndarray:
    a, d = math.radians(a), math.radians(d)
    return np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)])


def _radec(v: np.ndarray) -> tuple[float, float]:
    v = v / np.linalg.norm(v)
    return math.degrees(math.atan2(v[1], v[0])) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, v[2]))))


def _sep(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Écart angulaire (°) entre directions unitaires (dernier axe : x, y, z)."""
    return np.degrees(np.arccos(np.clip(np.sum(u * v, axis=-1), -1.0, 1.0)))


def _cap(c: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Direction (°, modulo 180 : une droite) du grand cercle de c vers p, comptée de l'est céleste vers le nord."""
    n = np.cross(c, p)
    e = np.cross(np.array([0.0, 0.0, 1.0]), c)
    e = e / np.linalg.norm(e, axis=-1, keepdims=True)
    nn = np.cross(c, e)
    t = np.cross(n, c)
    return np.degrees(np.arctan2(np.sum(t * nn, axis=-1), np.sum(t * e, axis=-1))) % 180.0


def _dans_secteurs(az: np.ndarray, secteurs) -> np.ndarray:
    m = np.zeros(np.shape(az), bool)
    for a1, a2 in secteurs or ():
        m |= ((np.asarray(az) - a1) % 360.0) <= ((a2 - a1) % 360.0)
    return m


def _altaz_vers_gcrs(site: P.Site, T, k: int, alt: np.ndarray, az: np.ndarray) -> np.ndarray:
    """Directions (n, 3) GCRS (≈ J2000) des points (hauteur, azimut) du ciel du lieu au pas k de la grille T."""
    E, N_, Z = P._enu(site)
    a, z = np.radians(alt)[:, None], np.radians(az)[:, None]
    v = np.cos(a) * np.sin(z) * E + np.cos(a) * np.cos(z) * N_ + np.sin(a) * Z
    c, s_ = math.cos(T.era[k]), math.sin(T.era[k])
    w = np.stack([c * v[:, 0] - s_ * v[:, 1], s_ * v[:, 0] + c * v[:, 1], v[:, 2]], axis=1)
    return w @ T.c2i


def _hauteur_dir(N, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    O = N.temps.vers_terre(np.tile(u, (len(N.soleil), 1)))
    h, az, _ = P._hauteur_az(N.site, O)
    return h, az


def _repere(u: np.ndarray) -> tuple[dict, float]:
    R = donnees_lm()['reperes']
    V = np.array([_vec(r['alpha'], r['delta']) for r in R])
    d = _sep(V, u[None, :])
    k = int(np.argmin(d))
    return R[k]['nom'], float(d[k])


def champs_nuit(N: Nuit, code: str | None = None, eviter=None, autres=None) -> list[dict]:
    """Où regarder, bloc par bloc, pendant la nuit noire (méthode de la fiche « Géminides 2026 », section 5) :

    à chaque début de bloc, on cherche sur une grille (hauteur 50-70° tous les 2,5°, azimut tous les 5°) les centres à
    30-40° du radiant ; note = −|h − 60| − 1,5 |écart − 35| ; pénalités : radiant d'une autre pluie active presque
    aligné vu du champ (grands cercles à moins de 15°, radiants à moins de 60°) ou à moins de 20° du champ, secteur
    de lueur à éviter (−12), relief au-dessus de 10° sous le champ (−0,5 par degré), Lune levée à moins de 90°
    (−0,3 par degré).  Le meilleur centre est ensuite tenu FIXE sur le ciel (α, δ) tant qu'il reste entre 48 et 72°
    de hauteur et que le radiant est utile (12 h au plus) ; puis un nouveau bloc commence.

    ``eviter`` : secteurs d'azimut [(début, fin)] (lueur d'une ville) ; ``autres`` : codes des autres radiants
    (défaut : les autres pluies actives de la nuit).  Pas de 10 min."""
    if N.nuit is None or not N.pluies:
        return []
    e = next((x for x in N.pluies if x['code'] == code), None) if code else N.pluies[0]
    if e is None:
        return []
    T, site = N.temps, N.site
    vG = _vec(e['alpha'], e['delta'])
    codes_autres = autres if autres is not None else [x['code'] for x in N.pluies if x['code'] != e['code']]
    lam = longitude_solaire(jj_de(N.instant(len(N.soleil) // 2)))
    W = np.array([_vec(*radiant(c, lam)) for c in codes_autres]) if codes_autres else np.zeros((0, 3))
    hR = e['h']
    hmin = np.maximum(H_RADIANT_MIN, e['relief'])
    ok = hR >= hmin
    pas = max(1, int(round(PAS_CHAMPS_MIN * 60.0 / N.pas_s)))
    idx = list(range(N.nuit[0], N.nuit[1] + 1, pas))
    alts = np.arange(CHAMP_HMIN, CHAMP_HMAX + 1e-9, CHAMP_HPAS)
    azs = np.arange(0.0, 360.0, CHAMP_AZPAS)
    A, Z = np.meshgrid(alts, azs, indexing='ij')
    A, Z = A.ravel(), Z.ravel()
    hor = N.horizon(Z) if N.horizon is not None else np.zeros_like(Z)
    pen_fixe = -LUEUR_PENALITE * _dans_secteurs(Z, eviter) - 0.5 * np.maximum(0.0, hor - RELIEF_SANS_PENALITE)
    lune_u = None
    blocs = []
    q = 0
    while q < len(idx):
        i = idx[q]
        if not ok[i]:
            q += 1
            continue
        U = _altaz_vers_gcrs(site, T, i, A, Z)
        d = _sep(U, vG[None, :])
        sc = -np.abs(A - CHAMP_H_VISE) - 1.5 * np.abs(d - CHAMP_SEP_VISE) + pen_fixe
        if len(W):
            cg = _cap(U, np.tile(vG, (len(U), 1)))
            for w in W:
                sw = _sep(U, w[None, :])
                dc = np.abs(cg - _cap(U, np.tile(w, (len(U), 1))))
                dc = np.minimum(dc, 180.0 - dc)
                sc -= np.where((sw < ALIGNE_PRES_DEG) & (dc < ALIGNE_DEG), ALIGNE_DEG - dc, 0.0)
                sc -= np.where(sw < AUTRE_RADIANT_DEG, 2.0 * (AUTRE_RADIANT_DEG - sw), 0.0)
        if N.lune_visible is not None and N.lune_visible[i]:
            if lune_u is None:
                lune_u = {}
            hl, azl = float(N.lune[i]), float(N.lune_az[i])
            ul = _altaz_vers_gcrs(site, T, i, np.array([hl]), np.array([azl]))[0]
            sl = _sep(U, ul[None, :])
            sc -= 0.3 * np.maximum(0.0, LUNE_ECART_DEG - sl)
        sc = np.where((d >= CHAMP_SEP_MIN) & (d <= CHAMP_SEP_MAX), sc, -np.inf)
        k = int(np.argmax(sc))
        if not np.isfinite(sc[k]):
            q += 1
            continue
        u = U[k] / np.linalg.norm(U[k])
        hC, azC = _hauteur_dir(N, u)
        r = q
        while (r + 1 < len(idx) and CHAMP_TENU[0] <= hC[idx[r + 1]] <= CHAMP_TENU[1] and ok[idx[r + 1]]
               and (r + 1 - q) * pas * N.pas_s < CHAMP_TENU_MAX_H * 3600.0):
            r += 1
        if r == q:
            r = min(q + 1, len(idx) - 1)
        j = idx[r]
        a, dd = _radec(u)
        nom, sr = _repere(u)
        blocs.append({'i': i, 'j': j, 'debut': N.instant(i), 'fin': N.instant(j), 'az0': float(azC[i]),
                      'h0': float(hC[i]), 'az1': float(azC[j]), 'h1': float(hC[j]), 'alpha': a, 'delta': dd,
                      'alpha10': int(10 * round(a / 10.0)) % 360, 'delta10': int(10 * round(dd / 10.0)),
                      'repere': nom, 'sep_repere': sr, 'sep_radiant': float(_sep(u, vG)), 'note': float(sc[k]),
                      'code': e['code']})
        q = r + 1
    return blocs


# ================================================================================================= magnitude limite
def _champs_lm():
    D_ = donnees_lm()
    return [c['n'] for c in D_['champs']], np.array([_vec(*c['centre']) for c in D_['champs']])


def champs_lm_visibles(N: Nuit, i: int, lm: float | None = None) -> list[tuple[int, float]]:
    """Champs de magnitude limite de l'IMO dont le centre est à plus de 40° au pas i : [(n°, hauteur)], sans le
    champ 14 (Voie lactée) au-delà de LM 6 (consigne de l'IMO)."""
    return _champs_lm_grille(N, [i], N.lm if lm is None else lm)[0]


def _champs_lm_grille(N: Nuit, ii, lm: float) -> list[list]:
    return _champs_lm_instants(N.site, N.instant(0), np.array([N.pas_s * i for i in ii], float), lm)


def _champs_lm_instants(site: P.Site, t0: D.datetime, secondes: np.ndarray, lm: float) -> list[list]:
    D_ = donnees_lm()
    ns, V = _champs_lm()
    T = P._Temps(t0, secondes)
    out = [[] for _ in secondes]
    for n, v in zip(ns, V):
        if n == D_['champ_voie_lactee'] and lm > 6.0:
            continue
        h, _, _ = P._hauteur_az(site, T.vers_terre(np.tile(v, (len(secondes), 1))))
        for k, x in enumerate(h):
            if x > D_['h_min']:
                out[k].append((n, float(x)))
    return out


def champs_lm_a(site: P.Site, t: D.datetime, lm: float = 6.0) -> list[tuple[int, float]]:
    """Champs LM de l'IMO à plus de 40° à l'instant t ([(n°, hauteur)]), sans le 14 au-delà de LM 6."""
    return _champs_lm_instants(site, t, np.zeros(1), lm)[0]


def lm_comptage(champ: int, n: int) -> dict:
    """LM d'un comptage (tableau 2 de l'IMO) : {'lm', 'saut' (la ligne suivante est à plus de 0,3 mag : valeur à
    n'employer que faute d'autre), 'au_dela' (plus d'étoiles que le tableau : LM au moins égale), 'n_lu'}."""
    t = donnees_lm()['tables'].get(str(champ))
    if not t or n < 1:
        raise ValueError('mt_lm_err_champ')
    lignes = [x for x in t if x[0] <= n]
    if not lignes:
        raise ValueError('mt_lm_err_champ')
    k = len(lignes) - 1
    lm = float(lignes[-1][1])
    saut = k + 1 < len(t) and t[k + 1][1] - lm > donnees_lm()['saut_max'] + 1e-9
    return {'lm': lm, 'saut': bool(saut), 'au_dela': n > t[-1][0], 'n_lu': int(lignes[-1][0])}


ECART_ABERRANT = 0.5          # mag : écart d'un champ à la moyenne des autres au-delà duquel on l'écarte (hypothèse)


def lm_determination(mesures) -> dict:
    """Une détermination de la LM (guide IMO : deux ou trois champs) : mesures = [(champ, N)].
    Valeurs « saut » écartées s'il en reste d'autres ; avec trois valeurs ou plus, celle qui s'écarte de plus de
    0,5 mag de la moyenne des autres est écartée (une seule) ; LM = moyenne des valeurs gardées.
    Rend {'lm', 'valeurs': [{champ, n, lm, saut, au_dela, garde}], 'alertes': [...]}."""
    vals = []
    for c, n in mesures:
        x = lm_comptage(int(c), int(n))
        vals.append({'champ': int(c), 'n': int(n), **x, 'garde': True})
    if not vals:
        return {'lm': None, 'valeurs': [], 'alertes': []}
    alertes = []
    sans_saut = [v for v in vals if not v['saut']]
    if sans_saut and len(sans_saut) < len(vals):
        for v in vals:
            if v['saut']:
                v['garde'] = False
        alertes.append('mt_lm_alerte_saut')
    elif not sans_saut:
        alertes.append('mt_lm_alerte_saut_seul')
    g = [v for v in vals if v['garde']]
    if len(g) >= 3:
        ec = [abs(v['lm'] - sum(w['lm'] for w in g if w is not v) / (len(g) - 1)) for v in g]
        k = int(np.argmax(ec))
        if ec[k] > ECART_ABERRANT:
            g[k]['garde'] = False
            alertes.append('mt_lm_alerte_aberrant')
    elif len(g) == 2 and abs(g[0]['lm'] - g[1]['lm']) > ECART_ABERRANT:
        alertes.append('mt_lm_alerte_ecart')
    if any(v['au_dela'] for v in vals):
        alertes.append('mt_lm_alerte_au_dela')
    if len(vals) == 1:
        alertes.append('mt_lm_alerte_un_champ')
    g = [v for v in vals if v['garde']]
    return {'lm': sum(v['lm'] for v in g) / len(g), 'valeurs': vals, 'alertes': alertes}


def lm_ponderee(lms, t0: D.datetime, t1: D.datetime) -> float | None:
    """LM moyenne d'un intervalle [t0, t1], pondérée par la durée : lms = [(instant, LM)] ; chaque valeur vaut
    jusqu'à la suivante (la première dès t0, avant même son instant)."""
    x = sorted((t, v) for t, v in lms if v is not None)
    if not x or t1 <= t0:
        return None
    tot, s = 0.0, 0.0
    for k, (t, v) in enumerate(x):
        a = t0 if k == 0 else max(t0, t)
        b = t1 if k + 1 == len(x) else min(t1, x[k + 1][0])
        if b > a:
            w = (b - a).total_seconds()
            tot, s = tot + w, s + w * v
    return s / tot if tot else x[-1][1]


# ================================================================================================= heure par heure
def tableau_horaire(N: Nuit, code: str | None = None, blocs=None) -> list[dict]:
    """Une ligne par heure pleine (TU) de la nuit noire : hauteur et azimut du radiant, relief dans sa direction,
    ZHR(t), taux attendu (None si le radiant est caché par le relief), Lune (hauteur, azimut, visible), champs LM de
    l'IMO à plus de 40°, numéro du champ conseillé (blocs de ``champs_nuit``)."""
    if N.nuit is None or not N.pluies:
        return []
    e = next((x for x in N.pluies if x['code'] == code), None) if code else N.pluies[0]
    if e is None:
        return []
    t_a, t_b = N.instant(N.nuit[0]), N.instant(N.nuit[1])
    h0 = t_a.replace(minute=0, second=0, microsecond=0) + D.timedelta(hours=1)
    ii, heures = [], []
    t = h0
    while t <= t_b:
        i = (t - N.debut).total_seconds() / N.pas_s
        ii.append(i)
        heures.append(t)
        t += D.timedelta(hours=1)
    if not ii:
        return []
    x = np.arange(len(N.soleil))
    interp = lambda v: np.interp(ii, x, np.asarray(v, float))
    def interp_az(v):
        u = np.unwrap(np.radians(np.asarray(v, float)))
        return np.degrees(np.interp(ii, x, u)) % 360.0
    hR, azR, Z = interp(e['h']), interp_az(e['az']), interp(e['zhr'])
    hL, azL = interp(N.lune), interp_az(N.lune_az)
    rel = N.horizon(azR) if N.horizon is not None else np.zeros(len(ii))
    p = pluie(e['code'])
    lm_vis = _champs_lm_grille(N, ii, N.lm)
    sl = _seuil_lune(hL, azL, np.full(len(ii), 384_400.0), N.horizon)
    out = []
    for k, t in enumerate(heures):
        taux = float(Z[k] * N.f * math.sin(math.radians(max(hR[k], 0.0))) / p.r ** (6.5 - N.lm)) if hR[k] > 0 else 0.0
        bloc = None
        for b_, B in enumerate(blocs or ()):
            if B['debut'] <= t <= B['fin'] + D.timedelta(seconds=N.pas_s):
                bloc = b_
                break
        out.append({'t': t, 'h': float(hR[k]), 'az': float(azR[k]), 'relief': float(rel[k]), 'zhr': float(Z[k]),
                    'taux': None if (N.horizon is not None and hR[k] < rel[k]) else taux, 'bas': bool(hR[k] < H_RADIANT_MIN),
                    'lune_h': float(hL[k]), 'lune_az': float(azL[k]), 'lune_visible': bool(hL[k] > sl[k]),
                    'champs_lm': lm_vis[k], 'bloc': bloc})
    return out


def csv_horaire(lignes: list, blocs=None, heure_locale: bool = False) -> str:
    """Le tableau heure par heure en CSV (séparateur « ; ») : colonnes des tableaux horaires de la fiche de campagne,
    plus le relief et le champ conseillé (numéro, centre α, δ arrondi à 10°)."""
    def t(x):
        x = x.astimezone() if heure_locale else x.astimezone(UTC)
        return x.strftime('%Y-%m-%d %H:%M') + ('' if heure_locale else ' UTC')
    L = ['heure;h_radiant_deg;az_radiant_deg;relief_deg;zhr;taux_par_h;lune_h_deg;lune_az_deg;champs_lm_imo;'
         'champ_conseille;alpha_champ_deg;delta_champ_deg']
    for x in lignes:
        b = (blocs or [None] * (x['bloc'] + 1))[x['bloc']] if x['bloc'] is not None else None
        L.append(';'.join((t(x['t']), '%.1f' % x['h'], '%.1f' % x['az'], '%.1f' % x['relief'], '%.1f' % x['zhr'],
                           'cache' if x['taux'] is None else '%.1f' % x['taux'], '%.1f' % x['lune_h'],
                           '%.1f' % x['lune_az'], ' '.join('%d' % n for n, _ in x['champs_lm']),
                           '' if x['bloc'] is None else '%d' % (x['bloc'] + 1),
                           '%d' % b['alpha10'] if b else '', '%+d' % b['delta10'] if b else '')))
    return '\n'.join(L) + '\n'


# ================================================================================================= session IMO
SEANCE_PRES_MAX_MIN = 15.0      # près d'un maximum : intervalles de 15 min au plus (calendrier IMO 2026)
SEANCE_DEFAUT_MIN = 60.0        # sinon 1 h (le guide IMO admet 1 à 2,5 h) : hypothèse
SEANCE_PRES_MAX_FRAC = 0.5      # « près du maximum » : ZHR modèle ≥ la moitié du maximum (hypothèse)
SEANCE_SAUT_LM = 0.5            # coupure si la LM change de plus de 0,5
SEANCE_K_MAX = 0.20             # au-delà de 20 % du champ masqué, le guide IMO déconseille l'intervalle


@dataclass
class Repere:
    """Un repère dicté pendant la séance : à l'instant t, ce qui s'est passé DEPUIS le repère précédent (pauses en
    minutes, nuages en % du champ, comptes par pluie, magnitudes par pluie {code: {mag: nombre}} en demi-magnitudes)
    et la LM mesurée à cet instant (None : inchangée).  Le premier repère marque le début (ses comptes sont ignorés)."""
    t: D.datetime
    pause_min: float = 0.0
    nuages_pct: float = 0.0
    lm: float | None = None
    comptes: dict = field(default_factory=dict)
    mags: dict = field(default_factory=dict)


def _pres_du_max(code: str, t: D.datetime) -> bool:
    p = pluie(code)
    if p.lambda_max is None:
        return False
    return zhr(code, longitude_solaire(jj_de(t))) >= SEANCE_PRES_MAX_FRAC * p.zhr


def seance_imo(site: P.Site, reperes: list, codes: list, principale: str | None = None, blocs=None,
               duree_min: float | None = None, f_obstacles: float = 1.0) -> list[dict]:
    """Découpe une séance en intervalles (formulaire IMO) et réduit chacun.

    Intervalles : 15 min au plus près du maximum de la pluie principale (ZHR modèle ≥ moitié du maximum), 1 h
    sinon (``duree_min`` force la durée) ; coupure aussi quand la LM change de plus de 0,5.  Un intervalle est fait de
    périodes entières entre deux repères.  Par intervalle : T_eff = durée − pauses, k = part du champ masquée (moyenne
    pondérée par le temps effectif), F = f_obstacles / (1 − k), LM pondérée par la durée, centre du champ (bloc de
    ``champs_nuit`` au milieu), puis pour chaque pluie N, hauteur du radiant au milieu, ZHR ± ZHR/√N et la somme des
    magnitudes (doit être entière et égale à N)."""
    R_ = sorted(reperes, key=lambda x: x.t)
    if len(R_) < 2:
        return []
    principale = principale or next((c for c in codes if c != 'SPO'), None)
    periodes = []
    lm_cour = R_[0].lm
    lms = [(R_[0].t, R_[0].lm)] if R_[0].lm is not None else []
    for a, b in zip(R_, R_[1:]):
        if b.lm is not None:
            lms.append((b.t, b.lm))
        periodes.append({'t0': a.t, 't1': b.t, 'pause': b.pause_min, 'k': b.nuages_pct / 100.0,
                         'lm': lm_cour if lm_cour is not None else b.lm, 'comptes': b.comptes, 'mags': b.mags})
        if b.lm is not None:
            lm_cour = b.lm
    out, cour = [], []
    def fermer():
        if cour:
            out.append(_intervalle(site, cour, codes, lms, blocs, f_obstacles))
    for x in periodes:
        if cour:
            lim = duree_min or (SEANCE_PRES_MAX_MIN if principale and _pres_du_max(principale, cour[0]['t0'])
                                else SEANCE_DEFAUT_MIN)
            duree = (x['t1'] - cour[0]['t0']).total_seconds() / 60.0
            lm0 = cour[0]['lm']
            if duree > lim + 1e-6 or (lm0 is not None and x['lm'] is not None and abs(x['lm'] - lm0) > SEANCE_SAUT_LM):
                fermer()
                cour = []
        cour.append(x)
    fermer()
    return out


def _intervalle(site, per, codes, lms, blocs, f_obstacles) -> dict:
    t0, t1 = per[0]['t0'], per[-1]['t1']
    duree = (t1 - t0).total_seconds() / 3600.0
    eff = [max(0.0, (x['t1'] - x['t0']).total_seconds() / 3600.0 - x['pause'] / 60.0) for x in per]
    t_eff = sum(eff)
    k = sum(e * x['k'] for e, x in zip(eff, per)) / t_eff if t_eff > 0 else 0.0
    f = f_obstacles / (1.0 - k) if k < 1 else None
    lm = lm_ponderee(lms, t0, t1)
    tm = t0 + (t1 - t0) / 2
    champ = None
    for B in blocs or ():
        if B['debut'] <= tm <= B['fin'] + D.timedelta(minutes=10):
            champ = (B['alpha'], B['delta'])
    alertes = []
    if k > SEANCE_K_MAX:
        alertes.append('mt_s_alerte_k')
    if lm is None:
        alertes.append('mt_s_alerte_lm')
    pluies_ = {}
    for c in codes:
        n = sum(int(x['comptes'].get(c, 0)) for x in per)
        mags = {}
        for x in per:
            for m, v in (x['mags'].get(c) or {}).items():
                mags[float(m)] = mags.get(float(m), 0.0) + float(v)
        tot = sum(mags.values())
        e = {'n': n, 'mags': dict(sorted(mags.items())), 'mags_total': tot,
             'mags_ok': (not mags) or (abs(tot - round(tot)) < 1e-9 and round(tot) == n
                                        and all(abs(2 * v - round(2 * v)) < 1e-9 for v in mags.values())),
             'zhr': None, 'err': None, 'h': None, 'r': None, 'alertes': []}
        if c != 'SPO':
            p = pluie(c)
            e['h'] = hauteur_radiant(site, c, tm)
            e['r'] = p.r
            if lm is not None and f is not None and t_eff > 0:
                r = reduction(n, t_eff, lm, f, p.r, e['h'])
                e.update(zhr=r['zhr'], err=r['err'], alertes=r['alertes'])
        pluies_[c] = e
    return {'debut': t0, 'fin': t1, 'duree_h': duree, 't_eff': t_eff, 'k': k, 'f': f, 'lm': lm, 'champ': champ,
            'alertes': alertes, 'pluies': pluies_}


def texte_imo(site: P.Site, intervalles: list, codes: list, observateur: str = '', methode: str = 'C') -> str:
    """Résumé dans l'ordre du formulaire en ligne de l'IMO (CSV « ; ») : lieu, pluies et radiants à la date, puis une
    ligne par intervalle (période TU, centre du champ, T_eff, F, LM, méthode, N par pluie), puis les magnitudes."""
    if not intervalles:
        return ''
    t0 = intervalles[0]['debut']
    lam = longitude_solaire(jj_de(t0))
    L = ['# Coupole — aide au formulaire IMO (https://www.imo.net/members/imo_vmdb/)',
         'observateur;%s' % observateur,
         'lieu;%s;lat %.4f;lon %.4f;alt %.0f m' % (site.nom, site.lat, site.lon, site.alt_m),
         'date_tu;%s' % t0.astimezone(UTC).strftime('%Y-%m-%d'), 'longitude_solaire;%.3f' % lam,
         'pluies;' + ';'.join('%s (%s)' % (c, '%.0f, %+.0f' % radiant(c, lam) if c != 'SPO' else '—') for c in codes),
         'debut_tu;fin_tu;alpha_champ;delta_champ;t_eff_h;F;LM;methode;' + ';'.join('N_' + c for c in codes)]
    for x in intervalles:
        ch = x['champ']
        L.append(';'.join([x['debut'].astimezone(UTC).strftime('%H%M'), x['fin'].astimezone(UTC).strftime('%H%M'),
                           '%d' % (round(ch[0] / 10) * 10 % 360) if ch else '', '%+d' % (round(ch[1] / 10) * 10) if ch else '',
                           '%.3f' % x['t_eff'], '%.2f' % x['f'] if x['f'] else '', '%.2f' % x['lm'] if x['lm'] is not None else '',
                           methode] + ['%d' % x['pluies'][c]['n'] for c in codes]))
    L.append('magnitudes;debut_tu;fin_tu;pluie;' + ';'.join('%g' % m for m in range(-6, 8)))
    for x in intervalles:
        for c in codes:
            m = x['pluies'][c]['mags']
            if m:
                L.append(';'.join(['magnitudes', x['debut'].astimezone(UTC).strftime('%H%M'),
                                   x['fin'].astimezone(UTC).strftime('%H%M'), c] +
                                  ['%g' % m.get(float(k), 0) for k in range(-6, 8)]))
    return '\n'.join(L) + '\n'


# ================================================================================================= campagne
def campagne(site: P.Site, debut: D.date, fin: D.date, lm: float = 6.0, f: float = 1.0, min_attendu: float = 5.0,
             codes=None, zhr_force: dict | None = None) -> list[dict]:
    """Les nuits de la période où une pluie donne au moins ``min_attendu`` météores attendus pendant le temps utile :
    une ligne par (nuit, pluie), triée par date ; la note (0-100) classe les nuits entre elles."""
    out = []
    j = debut
    while j <= fin:
        N = nuit(site, j, lm, f, codes=codes, pas_min=10.0, zhr_force=zhr_force)
        for e in N.pluies:
            if e['attendu'] >= min_attendu and e['meilleur'] is not None:
                i = e['meilleur']
                out.append({'nuit': j, 'code': e['code'], 'nom': e['nom'], 'attendu': e['attendu'],
                            'heures': e['heures'], 'meilleur': N.instant(i), 'taux_max': float(e['taux'][i]),
                            'h_radiant': float(e['h'][i]), 'zhr': float(e['zhr'][i]), 'lune': N.lune_frac,
                            'lune_levee': bool(N.lune[i] > 0), 'champ': e['champ']})
        j += D.timedelta(days=1)
    if out:
        m = max(x['attendu'] for x in out)
        for x in out:
            x['note'] = round(100.0 * math.log1p(x['attendu']) / math.log1p(m))
    return out


def csv(lignes: list[dict], heure_locale: bool = False) -> str:
    def t(x):
        x = x.astimezone() if heure_locale else x.astimezone(UTC)
        return x.strftime('%Y-%m-%d %H:%M') + ('' if heure_locale else ' UTC')
    L = ['nuit;code;pluie;attendus;heures_utiles;meilleur;taux_max_par_h;h_radiant_deg;zhr;lune_pct;note']
    for x in lignes:
        L.append(';'.join((x['nuit'].isoformat(), x['code'], x['nom']['fr'], '%.0f' % x['attendu'],
                           '%.1f' % x['heures'], t(x['meilleur']), '%.0f' % x['taux_max'], '%.0f' % x['h_radiant'],
                           '%.0f' % x['zhr'], '%.0f' % (100 * x['lune']), '%d' % x['note'])))
    return '\n'.join(L) + '\n'


def ics(lignes: list[dict], site_nom: str = '') -> str:
    def f(t):
        return t.astimezone(UTC).strftime('%Y%m%dT%H%M%SZ')
    L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Coupole//Meteores//FR', 'CALSCALE:GREGORIAN']
    for x in lignes:
        t = x['meilleur']
        L += ['BEGIN:VEVENT', 'UID:%s-%s@coupole' % (x['code'], f(t)), 'DTSTAMP:' + f(D.datetime.now(UTC)),
              'DTSTART:' + f(t - D.timedelta(hours=1)), 'DTEND:' + f(t + D.timedelta(hours=1)),
              'SUMMARY:%s (%d attendus)' % (x['nom']['fr'], round(x['attendu'])),
              'DESCRIPTION:%s ZHR %.0f, radiant %.0f°, %.0f h utiles, Lune %.0f %%' % (
                  site_nom, x['zhr'], x['h_radiant'], x['heures'], 100 * x['lune']), 'END:VEVENT']
    L.append('END:VCALENDAR')
    return '\r\n'.join(L) + '\r\n'


# ================================================================================================= réduction
def hauteur_az(site: P.Site, alpha: float, delta: float, t: D.datetime) -> tuple[float, float]:
    """(hauteur, azimut) en degrés d'une direction (α, δ) J2000 vue du lieu à l'instant t."""
    T = P._Temps(t, np.array([0.0]))
    a, d = math.radians(alpha), math.radians(delta)
    u = np.array([[math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)]])
    h, az, _ = P._hauteur_az(site, T.vers_terre(u))
    return float(h[0]), float(az[0])


def hauteur_radiant(site: P.Site, code: str, t: D.datetime) -> float:
    a, d = radiant(code, longitude_solaire(jj_de(t)))
    return hauteur_az(site, a, d, t)[0]


def reduction(n: int, t_eff: float, lm: float, f: float, r: float, h: float) -> dict:
    """ZHR = N · r^(6,5 − LM) / (F · t_eff · sin h) et son incertitude statistique ZHR/√N ; avertissements."""
    if t_eff <= 0 or f <= 0:
        raise ValueError('mt_err_entrees')
    alertes = []
    if h < H_RADIANT_MIN:
        alertes.append('mt_alerte_h')
    if f < 0.8:
        alertes.append('mt_alerte_f')
    if h <= 0:
        return {'zhr': None, 'err': None, 'facteurs': None, 'alertes': alertes}
    fac = {'temps': 1.0 / t_eff, 'champ': 1.0 / f, 'lm': r ** (6.5 - lm), 'hauteur': 1.0 / math.sin(math.radians(h))}
    z = n * fac['temps'] * fac['champ'] * fac['lm'] * fac['hauteur']
    return {'zhr': z, 'err': z / math.sqrt(n) if n > 0 else None, 'facteurs': fac, 'alertes': alertes}


def indice_population(comptes: dict, lm: float) -> dict:
    """r à partir des magnitudes notées : rapports des nombres cumulés Φ(m+1)/Φ(m) (Φ(m) : météores de magnitude
    ≤ m), comme r = N(m+1)/N(m) du cours mais moins sensible au hasard, jusqu'à m+1 ≤ LM − 1 (au-delà, les
    météores faibles manquent) et pour Φ(m) ≥ 3."""
    ms = sorted(comptes)
    if not ms:
        return {'r': None, 'rapports': []}
    cum, s = {}, 0
    for m in range(int(min(ms)), int(math.floor(lm)) + 1):
        s += comptes.get(m, 0)
        cum[m] = s
    rap = [(m, cum[m + 1] / cum[m]) for m in cum if m + 1 in cum and m + 1 <= lm - 1 and cum[m] >= 3]
    return {'r': sum(x for _, x in rap) / len(rap) if rap else None, 'rapports': rap}

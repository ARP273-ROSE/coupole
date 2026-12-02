"""Météo des créneaux d'observation (Open-Meteo) : le ciel sera-t-il dégagé aux DEUX lieux à l'heure du créneau ?

Le TP de parallaxe se fait à deux observateurs : un créneau ne vaut que si les deux lieux sont dégagés.  Pour chaque
créneau et chaque lieu, à l'heure du créneau (« meilleur instant »), selon l'échéance :

  * J0 à J2 (moins de 72 h) — **prévision** déterministe (API forecast d'Open-Meteo, modèle « best_match ») :
    nuages total, bas, moyens et hauts, probabilité de précipitation, humidité, point de rosée, température, vent et
    rafales à 10 m ;
  * J3 à J7 — la même prévision, marquée **tendance** ;
  * au-delà, tant que l'ensemble ECMWF IFS 0,25° (51 membres, environ 15 jours) a des valeurs — **ensemble** :
    probabilité de ciel dégagé = part des membres dont la couverture nuageuse totale est sous le seuil ;
  * plus loin — **statistique** (pas une prévision) : part des heures dégagées à la même heure (± 1 h) et à la même
    date (± 7 jours) sur les dix dernières années complètes (réanalyse ERA5, API archive d'Open-Meteo).

Les seuils (SEUILS) sont des CHOIX de Coupole, pas des normes : ils sont expliqués dans le manuel.  Pastille par lieu
('vert', 'orange', 'rouge') ; pour le créneau, la pire des deux.  La statistique n'a pas de pastille.

Réseau : seulement si permis ; une requête par lieu et par type (prévision, ensemble, archive), jamais une par
créneau ; cache disque (1 h pour les prévisions, 30 jours pour la statistique) ; en cas d'échec, le planificateur
rend ses créneaux comme avant, marqués « météo indisponible ».  Données : Open-Meteo.com (CC BY 4.0), modèles des
services météorologiques nationaux et de l'ECMWF ; ERA5 : Copernicus Climate Change Service.

Le calcul (`evaluer_site`, `evaluer_creneau`) est pur et sans Qt ; son jumeau est src/calc/td_meteo.ts de Coupole Web.
"""
from __future__ import annotations

import datetime as D
import hashlib
import json
import math
import os

UTC = D.timezone.utc

# Seuils : choix de Coupole (voir le manuel, § « Météo des créneaux »).
SEUILS = {
    'nuages_orange': 30.0,      # % — nuages bas ou moyens (le plus grand des deux) : gênants au-delà
    'nuages_rouge': 70.0,       # % — au-delà, l'objet a peu de chances d'être vu des deux lieux à la fois
    'voile_orange': 70.0,       # % — nuages hauts (voile) : l'ISS et la Lune passent, les étoiles de repère moins
    'pluie_orange': 20.0,       # % — probabilité de précipitation dans l'heure
    'pluie_rouge': 50.0,
    'buee_ecart': 2.0,          # °C — température − point de rosée : buée sur l'optique (≈ humidité ≥ 87 % à 10 °C)
    'vent_orange': 30.0,        # km/h — vent moyen à 10 m : pied photo qui tremble
    'rafales_orange': 50.0,     # km/h — rafales à 10 m
    'degage': 30.0,             # % — couverture totale sous laquelle un membre d'ensemble (ou une heure passée) compte
                                #     comme « dégagé »
    'proba_vert': 0.6,          # ensemble : probabilité de ciel dégagé
    'proba_orange': 0.3,
}
JOURS_PREVISION = 3             # J0 à J2 : prévision
JOURS_TENDANCE = 8              # J3 à J7 : tendance
JOURS_ENSEMBLE = 16             # au plus (l'ensemble ECMWF va à ≈ 15 jours ; au-delà ses valeurs sont nulles)
ANNEES_CLIMATO = 10
FENETRE_CLIMATO_J = 7           # ± jours
FENETRE_CLIMATO_H = 1           # ± heures
MEMBRES_MIN = 10                # en dessous : ensemble jugé incomplet
ECHANTILLONS_MIN = 30           # statistique : au moins tant d'heures
DUREE_CACHE = {'prevision': 3600.0, 'ensemble': 3600.0, 'archive': 30 * 86400.0}
VARIABLES = ('cloud_cover', 'cloud_cover_low', 'cloud_cover_mid', 'cloud_cover_high', 'precipitation_probability',
             'relative_humidity_2m', 'dew_point_2m', 'temperature_2m', 'wind_speed_10m', 'wind_gusts_10m')
NOMS = ('nuages', 'bas', 'moyen', 'haut', 'pluie', 'hr', 'rosee', 'temp', 'vent', 'rafales')
ORDRE = {'vert': 0, 'orange': 1, 'rouge': 2}
FIABILITE = ('prevision', 'tendance', 'ensemble', 'climatologie')     # du plus sûr au moins sûr


class MeteoIllisible(ValueError):
    """Réponse d'Open-Meteo de forme inattendue."""


# ============================================================================================== échéances
def niveau(t: D.datetime, maintenant: D.datetime) -> str:
    """'passe' | 'prevision' (J0-J2) | 'tendance' (J3-J7) | 'loin' (ensemble, sinon statistique)."""
    d = (t - maintenant).total_seconds() / 86400.0
    if d < -1.0 / 24:
        return 'passe'
    j = math.floor(max(d, 0.0))
    if j < JOURS_PREVISION:
        return 'prevision'
    if j < JOURS_TENDANCE:
        return 'tendance'
    return 'loin'


# ============================================================================================== réponses
def _ts(t: D.datetime) -> float:
    return t.astimezone(UTC).timestamp()


def lire_horaire(doc: dict, variables=None) -> dict:
    """Réponse JSON d'Open-Meteo (timeformat=unixtime) → {'t0', 'n', 'v': {variable: liste}} sur une grille horaire
    régulière ; MeteoIllisible sinon."""
    try:
        h = doc['hourly']
        t = h['time']
        if not t or any(t[k + 1] - t[k] != 3600 for k in range(len(t) - 1)):
            raise MeteoIllisible('time grid')
        cles = variables or [k for k in h if k != 'time']
        v = {}
        for k in cles:
            x = h.get(k)
            if x is None:
                continue
            if len(x) != len(t):
                raise MeteoIllisible('length of ' + k)
            v[k] = [None if y is None else float(y) for y in x]
        return {'t0': float(t[0]), 'n': len(t), 'v': v}
    except (KeyError, TypeError) as e:
        raise MeteoIllisible(str(e)) from None


def lire_archive(doc: dict) -> dict:
    """Réponse de l'API archive → {instant unix: couverture} (la grille peut être lacunaire : copie partielle)."""
    try:
        h = doc['hourly']
        return {int(a): float(b) for a, b in zip(h['time'], h['cloud_cover']) if b is not None}
    except (KeyError, TypeError, ValueError) as e:
        raise MeteoIllisible(str(e)) from None


def interpoler(serie: dict, cle: str, t: D.datetime) -> float | None:
    """Valeur à l'instant t, linéaire entre deux heures (None hors de la grille ou si une borne manque)."""
    x = serie['v'].get(cle)
    if x is None:
        return None
    k = (_ts(t) - serie['t0']) / 3600.0
    if k < 0 or k > serie['n'] - 1:
        return None
    i = int(math.floor(k))
    f = k - i
    a = x[i]
    if f < 1e-9:
        return a
    b = x[i + 1]
    if a is None or b is None:
        return None
    return a + (b - a) * f


def precipitation(serie: dict, t: D.datetime) -> float | None:
    """Probabilité de précipitation : Open-Meteo la donne pour l'heure PRÉCÉDENTE ; on prend donc l'heure pleine qui
    suit t (celle dont l'intervalle contient t)."""
    x = serie['v'].get('precipitation_probability')
    if x is None:
        return None
    k = (_ts(t) - serie['t0']) / 3600.0
    i = int(math.ceil(k - 1e-9))
    return x[i] if 0 <= i < serie['n'] else None


# ============================================================================================== évaluation
def _pastille_prevision(m: dict) -> tuple[str | None, list]:
    S = SEUILS
    if m['nuages'] is None and m['bas'] is None:
        return None, []
    gene = max(m['bas'], m['moyen']) if m['bas'] is not None and m['moyen'] is not None else m['nuages']
    rouge, orange = [], []
    if gene >= S['nuages_rouge']:
        rouge.append('wx_r_nuages')
    elif gene >= S['nuages_orange']:
        orange.append('wx_r_nuages')
    if m['pluie'] is not None:
        if m['pluie'] >= S['pluie_rouge']:
            rouge.append('wx_r_pluie')
        elif m['pluie'] >= S['pluie_orange']:
            orange.append('wx_r_pluie')
    if m['haut'] is not None and m['haut'] >= S['voile_orange']:
        orange.append('wx_r_voile')
    if m['temp'] is not None and m['rosee'] is not None and m['temp'] - m['rosee'] <= S['buee_ecart']:
        orange.append('wx_r_buee')
    if (m['vent'] is not None and m['vent'] >= S['vent_orange']) or \
            (m['rafales'] is not None and m['rafales'] >= S['rafales_orange']):
        orange.append('wx_r_vent')
    return ('rouge' if rouge else 'orange' if orange else 'vert'), rouge + orange


def _pastille_proba(p: float) -> str:
    return 'vert' if p >= SEUILS['proba_vert'] else 'orange' if p >= SEUILS['proba_orange'] else 'rouge'


def membres(serie: dict, t: D.datetime) -> dict:
    """{nom du membre: couverture totale à t} (membre de contrôle compris), membres sans valeur exclus."""
    out = {}
    for k in serie['v']:
        if k == 'cloud_cover' or k.startswith('cloud_cover_member'):
            v = interpoler(serie, k, t)
            if v is not None:
                out[k] = v
    return out


def echantillons_climato(archive: dict, t: D.datetime) -> dict:
    """{instant unix : couverture} des heures « comparables » : même heure (± 1 h), même date (± 7 jours), chaque année
    de l'archive (le 29 février devient le 28)."""
    t = t.astimezone(UTC).replace(minute=0, second=0, microsecond=0) + \
        (D.timedelta(hours=1) if t.astimezone(UTC).minute >= 30 else D.timedelta())
    annees = sorted({D.datetime.fromtimestamp(k, UTC).year for k in archive}) if archive else []
    out = {}
    for a in annees:
        try:
            c = t.replace(year=a)
        except ValueError:                                  # 29 février
            c = t.replace(year=a, day=28)
        for dj in range(-FENETRE_CLIMATO_J, FENETRE_CLIMATO_J + 1):
            for dh in range(-FENETRE_CLIMATO_H, FENETRE_CLIMATO_H + 1):
                k = int(_ts(c + D.timedelta(days=dj, hours=dh)))
                if k in archive:
                    out[k] = archive[k]
    return out


def _vide(niv: str) -> dict:
    return {'niveau': niv, 'pastille': None, 'raisons': [], 'proba': None, 'n': 0,
            **{k: None for k in NOMS}}


def evaluer_site(donnees: dict, t: D.datetime, maintenant: D.datetime) -> dict:
    """Météo d'un lieu à l'instant t.  `donnees` : {'prevision': lire_horaire(...), 'ensemble': lire_horaire(...),
    'archive': lire_archive(...)}, chacune facultative.  Rend {'niveau', 'pastille', 'raisons', 'proba', 'n',
    'nuages', 'bas', … 'rafales'} ; niveau 'indisponible' si la donnée voulue manque."""
    niv = niveau(t, maintenant)
    if niv == 'passe':
        return _vide('passe')
    if niv in ('prevision', 'tendance'):
        s = donnees.get('prevision')
        if not s:
            return _vide('indisponible')
        m = _vide(niv)
        for cle, nom in zip(VARIABLES, NOMS):
            m[nom] = precipitation(s, t) if nom == 'pluie' else interpoler(s, cle, t)
        m['pastille'], m['raisons'] = _pastille_prevision(m)
        if m['pastille'] is None:
            m['niveau'] = 'indisponible'
        return m
    s = donnees.get('ensemble')
    if s:
        mb = membres(s, t)
        if len(mb) >= MEMBRES_MIN:
            m = _vide('ensemble')
            m['n'] = len(mb)
            m['proba'] = sum(1 for v in mb.values() if v <= SEUILS['degage']) / len(mb)
            m['nuages'] = sorted(mb.values())[len(mb) // 2]          # médiane (nombre impair de membres : exacte)
            m['pastille'] = _pastille_proba(m['proba'])
            return m
    a = donnees.get('archive')
    if a:
        e = echantillons_climato(a, t)
        if len(e) >= ECHANTILLONS_MIN:
            m = _vide('climatologie')
            m['n'] = len(e)
            m['proba'] = sum(1 for v in e.values() if v <= SEUILS['degage']) / len(e)
            return m
    return _vide('indisponible')


def evaluer_creneau(d1: dict, d2: dict, t: D.datetime, maintenant: D.datetime) -> dict:
    """Météo d'un créneau : les deux lieux, la pire pastille, et la probabilité que les DEUX soient dégagés (mêmes
    membres d'ensemble, ou mêmes heures passées, aux deux lieux)."""
    s = [evaluer_site(d1, t, maintenant), evaluer_site(d2, t, maintenant)]
    niv = [x['niveau'] for x in s]
    if 'passe' in niv:
        n = 'passe'
    elif 'indisponible' in niv:
        n = 'indisponible'
    else:
        n = max(niv, key=FIABILITE.index)
    past = None
    if n in ('prevision', 'tendance', 'ensemble') and all(x['pastille'] for x in s):
        past = max((x['pastille'] for x in s), key=ORDRE.get)
    deux = None
    if n == 'ensemble' and niv[0] == niv[1] == 'ensemble':
        m1, m2 = membres(d1['ensemble'], t), membres(d2['ensemble'], t)
        com = sorted(set(m1) & set(m2))
        if len(com) >= MEMBRES_MIN:
            deux = sum(1 for k in com if m1[k] <= SEUILS['degage'] and m2[k] <= SEUILS['degage']) / len(com)
    elif n == 'climatologie' and niv[0] == niv[1]:
        e1, e2 = echantillons_climato(d1['archive'], t), echantillons_climato(d2['archive'], t)
        com = sorted(set(e1) & set(e2))
        if len(com) >= ECHANTILLONS_MIN:
            deux = sum(1 for k in com if e1[k] <= SEUILS['degage'] and e2[k] <= SEUILS['degage']) / len(com)
    return {'niveau': n, 'pastille': past, 'sites': s, 'proba_deux': deux}


# ============================================================================================== réseau
def urls(lat: float, lon: float, maintenant: D.datetime) -> dict:
    """Adresses des trois requêtes d'un lieu (sources de Coupole : meteo.prevision, meteo.ensemble, meteo.archive)."""
    from ...core import sources
    a = maintenant.astimezone(UTC).year
    v = {'lat': '%.2f' % lat, 'lon': '%.2f' % lon, 'debut': '%d-01-01' % (a - ANNEES_CLIMATO),
         'fin': '%d-12-31' % (a - 1)}
    return {k: sources.valeur('meteo.' + k).format(**v) for k in ('prevision', 'ensemble', 'archive')}


def _dossier_cache():
    from ...core import config
    p = config.dossier_cache() / 'meteo'
    p.mkdir(parents=True, exist_ok=True)
    return p


def _cache(url: str, type_: str, maintenant: D.datetime):
    p = _dossier_cache() / (hashlib.sha1(url.encode()).hexdigest()[:20] + '.json')
    try:
        e = json.loads(p.read_text(encoding='utf-8'))
        obtenue = D.datetime.fromisoformat(e['obtenue'])
        if e.get('url') == url and 0 <= (maintenant - obtenue).total_seconds() < DUREE_CACHE[type_]:
            return e['doc'], obtenue
    except Exception:                                       # pas de cache, ou illisible : on redemande
        pass
    return None, None


def _garder(url: str, doc: dict, obtenue: D.datetime):
    p = _dossier_cache() / (hashlib.sha1(url.encode()).hexdigest()[:20] + '.json')
    try:
        tmp = p.with_suffix('.tmp')
        tmp.write_text(json.dumps({'url': url, 'obtenue': obtenue.isoformat(), 'doc': doc}), encoding='utf-8')
        tmp.replace(p)
    except OSError:
        pass


def _lire_reseau(url: str) -> dict:
    from ...core import reseau
    return json.loads(reseau.lire_texte(url, delai=20, max_octets=6_000_000))


def obtenir(url: str, type_: str, maintenant: D.datetime, reseau_permis: bool, lire=None):
    """(document JSON, date d'obtention) depuis le cache frais, sinon le réseau (si permis) ; (None, None) sinon.
    `lire` : fonction url → document (tests, réponses enregistrées)."""
    doc, obtenue = _cache(url, type_, maintenant) if lire is None else (None, None)
    if doc is not None:
        return doc, obtenue
    if lire is None and (not reseau_permis or os.environ.get('COUPOLE_SANS_RESEAU')):
        return None, None
    doc = (lire or _lire_reseau)(url)
    if lire is None:
        _garder(url, doc, maintenant)
    return doc, maintenant


def donnees_sites(sites, instants, maintenant=None, reseau_permis=True, lire=None):
    """Télécharge (regroupé : une requête par lieu et par type, seulement les types utiles) les données des lieux pour
    les instants donnés.  Rend (liste de {'prevision', 'ensemble', 'archive'} par lieu, info) avec info =
    {'etat': 'ok'|'partielle'|'indisponible'|'aucune', 'obtenue': date la plus ancienne, 'erreurs': [...]}."""
    maintenant = (maintenant or D.datetime.now(UTC)).astimezone(UTC)
    nivs = [niveau(t, maintenant) for t in instants]
    types = []
    if any(n in ('prevision', 'tendance') for n in nivs):
        types.append('prevision')
    loin = [t for t, n in zip(instants, nivs) if n == 'loin']
    if any((t - maintenant).total_seconds() < JOURS_ENSEMBLE * 86400 for t in loin):
        types.append('ensemble')
    out = [{} for _ in sites]
    info = {'etat': 'aucune', 'obtenue': None, 'erreurs': [], 'types': []}
    if not types and not loin:
        return out, info
    essais = reussis = 0

    def charger(i, s, type_):
        nonlocal essais, reussis
        essais += 1
        url = urls(s.lat, s.lon, maintenant)[type_]
        try:
            doc, quand = obtenir(url, type_, maintenant, reseau_permis, lire)
            if doc is None:
                info['erreurs'].append('%s: %s' % (type_, 'offline'))
                return
            out[i][type_] = lire_archive(doc) if type_ == 'archive' else lire_horaire(doc)
            reussis += 1
            if type_ not in info['types']:
                info['types'].append(type_)
            if type_ != 'archive' and (info['obtenue'] is None or quand < info['obtenue']):
                info['obtenue'] = quand
        except Exception as e:                              # hors ligne, service indisponible, réponse illisible
            info['erreurs'].append('%s: %s: %s' % (type_, type(e).__name__, str(e)[:120]))

    for i, s in enumerate(sites):
        for type_ in types:
            charger(i, s, type_)
    # statistique : seulement pour les instants que l'ensemble ne couvre pas, aux deux lieux
    besoin = [t for t in loin if not all(len(membres(o['ensemble'], t)) >= MEMBRES_MIN if o.get('ensemble') else False
                                         for o in out)]
    if besoin:
        for i, s in enumerate(sites):
            charger(i, s, 'archive')
    info['etat'] = 'ok' if reussis == essais else 'partielle' if reussis else 'indisponible'
    return out, info


def heures_nuit(debut: D.datetime, fin: D.datetime) -> list:
    """Les heures pleines (UTC) de debut à fin."""
    t = debut.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    if t < debut:
        t += D.timedelta(hours=1)
    out = []
    while t <= fin and len(out) < 24:
        out.append(t)
        t += D.timedelta(hours=1)
    return out


def nuit(site, instants, reseau_permis: bool = True, maintenant=None, lire=None) -> tuple[list, dict]:
    """Météo d'UN lieu à chaque instant (Pluies de météores : les heures de la nuit noire) → ([evaluer_site], info)."""
    maintenant = (maintenant or D.datetime.now(UTC)).astimezone(UTC)
    try:
        d, info = donnees_sites([site], list(instants), maintenant, reseau_permis, lire)
    except Exception as e:                                  # garde-fou : la nuit s'affiche sans météo
        d, info = [{}], {'etat': 'indisponible', 'obtenue': None, 'erreurs': [str(e)[:200]], 'types': []}
    info['maintenant'] = maintenant
    return [evaluer_site(d[0], t, maintenant) for t in instants], info


def completer(r: dict, reseau_permis: bool = True, maintenant=None, lire=None) -> dict:
    """Ajoute la météo aux créneaux d'un résultat du planificateur : c.meteo pour chaque créneau, r['meteo'] = info.
    Ne lève jamais : un échec donne r['meteo']['etat'] == 'indisponible'."""
    maintenant = (maintenant or D.datetime.now(UTC)).astimezone(UTC)
    try:
        d, info = donnees_sites(r['sites'], [c.meilleur for c in r['creneaux']], maintenant, reseau_permis, lire)
    except Exception as e:                                  # garde-fou : la météo ne doit jamais casser la recherche
        d, info = [{}, {}], {'etat': 'indisponible', 'obtenue': None, 'erreurs': [str(e)[:200]], 'types': []}
    for c in r['creneaux']:
        c.meteo = evaluer_creneau(d[0], d[1], c.meilleur, maintenant)
    info['maintenant'] = maintenant
    r['meteo'] = info
    return r


# ============================================================================================== présentation
def pct(x) -> str:
    return '' if x is None else '%d' % round(x)


def colonnes_csv() -> list[str]:
    cols = ['meteo_niveau', 'meteo', 'meteo1', 'meteo2']
    for nom in NOMS:
        cols += [nom + '1', nom + '2']
    return cols + ['proba1', 'proba2', 'proba_deux', 'meteo_obtenue']


def valeurs_csv(m: dict | None, obtenue: D.datetime | None) -> list[str]:
    if not m:
        return [''] * len(colonnes_csv())
    s = m['sites']
    out = [m['niveau'], m['pastille'] or '', s[0]['pastille'] or '', s[1]['pastille'] or '']
    for nom in NOMS:
        for k in (0, 1):
            v = s[k][nom]
            out.append('' if v is None else ('%.1f' % v if nom in ('rosee', 'temp', 'vent', 'rafales') else pct(v)))
    for k in (0, 1):
        out.append('' if s[k]['proba'] is None else '%.2f' % s[k]['proba'])
    out.append('' if m['proba_deux'] is None else '%.2f' % m['proba_deux'])
    out.append(obtenue.astimezone(UTC).strftime('%Y-%m-%dT%H:%MZ') if obtenue and m['niveau'] in
               ('prevision', 'tendance', 'ensemble') else '')
    return out


def resume_ics(m: dict | None, obtenue: D.datetime | None, noms) -> str:
    """Ligne de description d'agenda (français, comme le reste de l'agenda)."""
    if not m:
        return ''
    n = m['niveau']
    mots = {'vert': 'favorable', 'orange': 'incertaine', 'rouge': 'défavorable'}
    quand = obtenue.astimezone(UTC).strftime('%Y-%m-%d %H:%M UTC') if obtenue else ''
    if n == 'passe':
        return ''
    if n == 'indisponible':
        return 'météo indisponible'
    if n == 'climatologie':
        p = m['proba_deux']
        ps = ' / '.join('%s %s %%' % (noms[k], pct(100 * m['sites'][k]['proba'])) for k in (0, 1))
        return ('statistique ERA5 (pas une prévision) : ciel dégagé %s' % ps +
                ('' if p is None else ', les deux %s %%' % pct(100 * p)))
    if n == 'ensemble':
        p = m['proba_deux']
        return ('ensemble ECMWF du %s : ciel dégagé %s' % (quand, ' / '.join(
            '%s %s %%' % (noms[k], pct(100 * m['sites'][k]['proba'])) for k in (0, 1))) +
                ('' if p is None else ', les deux %s %%' % pct(100 * p)) + ' — %s' % mots[m['pastille']])
    d = ' / '.join('%s nuages %s %% (bas %s, moyens %s, hauts %s), pluie %s %%, HR %s %%, vent %s km/h' % (
        noms[k], pct(x['nuages']), pct(x['bas']), pct(x['moyen']), pct(x['haut']), pct(x['pluie']), pct(x['hr']),
        pct(x['vent'])) for k, x in enumerate(m['sites'])).replace('km/h', 'km·h⁻¹')
    return '%s Open-Meteo du %s : %s — %s' % ('prévision' if n == 'prevision' else 'tendance', quand,
                                                mots[m['pastille']], d)


def _proba_affichee(m: dict) -> float | None:
    """Probabilité « les deux lieux dégagés » ; à défaut, la plus faible des deux."""
    if m['proba_deux'] is not None:
        return m['proba_deux']
    ps = [x['proba'] for x in m['sites'] if x['proba'] is not None]
    return min(ps) if ps else None


def texte_court(m: dict | None) -> str:
    """Texte de la colonne « Météo » (la pastille est dessinée à part)."""
    from ...core.i18n import tr
    if not m:
        return ''
    n = m['niveau']
    p = _proba_affichee(m)
    if n in ('ensemble', 'climatologie') and p is None:
        n = 'indisponible'
    return tr('wx_court_' + n, mot=tr('wx_' + m['pastille']) if m['pastille'] else '',
              p=pct(None if p is None else 100 * p))


def _n(x, d=0):
    from .presentation import _n as fmt
    return '—' if x is None else fmt(x, d)


def lignes_detail(m: dict | None, noms, quand: str) -> list[str]:
    """Paragraphes (HTML simple) du détail d'un créneau : niveau de fiabilité, chaque lieu, raisons, seuils."""
    import html
    from ...core.i18n import tr
    if not m:
        return []
    n = m['niveau']
    if n == 'passe':
        return [tr('wx_d_passe')]
    p = _proba_affichee(m)
    pp = _n(None if p is None else 100 * p)
    if n in ('prevision', 'tendance'):
        out = [tr('wx_d_' + n, quand=quand)]
    elif n == 'ensemble':
        out = [tr('wx_d_ensemble', quand=quand, s=_n(SEUILS['degage']), p=pp)]
    elif n == 'climatologie':
        out = [tr('wx_d_climatologie', a=ANNEES_CLIMATO, s=_n(SEUILS['degage']), p=pp)]
    else:
        out = [tr('wx_d_indisponible')]
    couleurs = {'vert': '#2e9d4a', 'orange': '#e08a1e', 'rouge': '#d23c3c'}
    for k, x in enumerate(m['sites']):
        nom = html.escape(noms[k])
        if x['niveau'] in ('prevision', 'tendance'):
            li = tr('wx_d_site', nom=nom, n=_n(x['nuages']), b=_n(x['bas']), m=_n(x['moyen']), h=_n(x['haut']),
                    pl=_n(x['pluie']), hr=_n(x['hr']), td=_n(x['rosee'], 1), t=_n(x['temp'], 1), v=_n(x['vent']),
                    r=_n(x['rafales']))
            if x['raisons']:
                li += ' — ' + tr('wx_d_raisons', liste=', '.join(tr(r) for r in x['raisons']))
        elif x['niveau'] == 'ensemble':
            li = tr('wx_d_site_ensemble', nom=nom, p=_n(100 * x['proba']), n=x['n'], c=_n(x['nuages']))
        elif x['niveau'] == 'climatologie':
            li = tr('wx_d_site_climatologie', nom=nom, p=_n(100 * x['proba']), n=x['n'])
        else:
            li = tr('wx_d_site_indisponible', nom=nom)
        if x['pastille']:
            li = '<span style="color:%s">●</span> %s' % (couleurs[x['pastille']], li)
        out.append(li)
    if n in ('prevision', 'tendance', 'ensemble'):
        out.append('<i>%s</i>' % tr('wx_d_seuils'))
    out.append('<small>%s</small>' % tr('wx_attribution'))
    return out


def etat(info: dict | None, quand: str) -> str:
    """Phrase de la barre d'état après une recherche."""
    from ...core.i18n import tr
    if not info or info['etat'] == 'aucune':
        return ''
    if info['etat'] == 'indisponible':
        return tr('wx_etat_indisponible')
    s = tr('wx_etat_ok', quand=quand) if info.get('obtenue') else tr('wx_etat_statistique')
    if info['etat'] == 'partielle':
        s += ' ' + tr('wx_etat_partielle')
    return s


def lignes_nuit(ms: list, instants: list, f_heure, quand: str) -> list[str]:
    """Paragraphes (HTML simple) de la météo d'une nuit, heure par heure."""
    from ...core.i18n import tr
    couleurs = {'vert': '#2e9d4a', 'orange': '#e08a1e', 'rouge': '#d23c3c'}
    out = []
    nivs = [m['niveau'] for m in ms]
    for n in ('prevision', 'tendance', 'ensemble', 'climatologie'):
        if n in nivs:
            out.append(tr('wx_d_' + n + '_nuit', quand=quand, s=_n(SEUILS['degage']), a=ANNEES_CLIMATO))
    for t, m in zip(instants, ms):
        n, h = m['niveau'], f_heure(t)
        mot = tr('wx_' + m['pastille']) if m['pastille'] else ''
        if n in ('prevision', 'tendance'):
            li = tr('wx_h_prevision', heure=h, mot=mot, n=_n(m['nuages']), b=_n(m['bas']), m=_n(m['moyen']),
                    h=_n(m['haut']), pl=_n(m['pluie']), hr=_n(m['hr']), v=_n(m['vent']))
            if m['raisons']:
                li += ' (%s)' % ', '.join(tr(r) for r in m['raisons'])
        elif n == 'ensemble':
            li = tr('wx_h_ensemble', heure=h, mot=mot, p=_n(100 * m['proba']))
        elif n == 'climatologie':
            li = tr('wx_h_climatologie', heure=h, p=_n(100 * m['proba']))
        elif n == 'passe':
            continue
        else:
            li = tr('wx_h_indisponible', heure=h)
        if m['pastille']:
            li = '<span style="color:%s">●</span> %s' % (couleurs[m['pastille']], li)
        out.append(li)
    if any(n in ('prevision', 'tendance', 'ensemble') for n in nivs):
        out.append('<i>%s</i>' % tr('wx_d_seuils_lieu'))
    out.append('<small>%s</small>' % tr('wx_attribution'))
    return out

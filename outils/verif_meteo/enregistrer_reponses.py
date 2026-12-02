"""Enregistre des réponses réelles d'Open-Meteo (prévision, ensemble ECMWF, archive ERA5) pour deux lieux d'exemple,
afin que les tests de la météo des créneaux tournent sans réseau (tests/donnees/meteo/*.json.gz).

Usage (réseau requis, 6 requêtes) : python3 outils/verif_meteo/enregistrer_reponses.py
L'archive est réduite aux fenêtres utiles aux tests (± 8 jours autour du 15 janvier et du 20 mars de chaque année) :
le reste de la réponse n'est pas gardé.
"""
import datetime as D
import gzip
import json
import sys
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
from coupole.modules.td import meteo as M  # noqa: E402

LIEUX = {'paris': (48.85, 2.35), 'lyon': (45.76, 4.84)}
SORTIE = RACINE / 'tests' / 'donnees' / 'meteo'
FENETRES = ((1, 15), (3, 20))


def lire(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coupole-tests'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def reduire(doc):
    h = doc['hourly']
    garder = []
    for k, t in enumerate(h['time']):
        d = D.datetime.fromtimestamp(t, D.timezone.utc)
        if any(abs((d - D.datetime(d.year, m, j, tzinfo=D.timezone.utc)).total_seconds()) <= 8 * 86400
               for m, j in FENETRES):
            garder.append(k)
    doc['hourly'] = {c: [v[k] for k in garder] for c, v in h.items()}
    return doc


def main():
    maintenant = D.datetime.now(D.timezone.utc).replace(minute=0, second=0, microsecond=0)
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, (lat, lon) in LIEUX.items():
        u = M.urls(lat, lon, maintenant)
        for type_, url in u.items():
            doc = lire(url)
            if type_ == 'archive':
                doc = reduire(doc)
            doc['_enregistre'] = {'url': url, 'le': maintenant.isoformat()}
            with gzip.open(SORTIE / ('%s_%s.json.gz' % (nom, type_)), 'wt', encoding='utf-8') as fh:
                json.dump(doc, fh, separators=(',', ':'))
            print(nom, type_, len(doc['hourly']['time']))


if __name__ == '__main__':
    main()

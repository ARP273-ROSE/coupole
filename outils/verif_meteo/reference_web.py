"""Références communes bureau / web de la météo des créneaux : réponses Open-Meteo enregistrées
(tests/donnees/meteo) et sorties de td/meteo.py (Coupole) pour les tests de Coupole Web (src/calc/td_meteo.ts).

Usage : python3 outils/verif_meteo/reference_web.py ../coupole-web/tests/references
  écrit td_meteo_reponses.json (les réponses, décompressées) et td_meteo_reference.json (cas et résultats attendus).
"""
import datetime as D
import gzip
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
from coupole.modules.td import meteo as M  # noqa: E402

UTC = D.timezone.utc
DOSSIER = RACINE / 'tests' / 'donnees' / 'meteo'
MAINTENANT = D.datetime(2026, 12, 2, 14, tzinfo=UTC)
HEURES = (-2, 0.5, 5.5, 30.25, 71, 73, 100.5, 167, 193, 250.75, 330, 350, 400)
DATES = ('2027-01-15T20:00:00Z', '2027-01-15T20:40:00Z', '2027-03-20T21:30:00Z', '2027-03-13T03:00:00Z')


def reponses() -> dict:
    out = {}
    for f in sorted(DOSSIER.glob('*.json.gz')):
        with gzip.open(f, 'rt', encoding='utf-8') as fh:
            out[f.name[:-len('.json.gz')]] = json.load(fh)
    return out


def donnees(rep: dict, lieu: str) -> dict:
    return {'prevision': M.lire_horaire(rep[lieu + '_prevision']), 'ensemble': M.lire_horaire(rep[lieu + '_ensemble']),
            'archive': M.lire_archive(rep[lieu + '_archive'])}


def instants() -> list:
    return [MAINTENANT + D.timedelta(hours=h) for h in HEURES] + \
        [D.datetime.fromisoformat(x.replace('Z', '+00:00')) for x in DATES]


def cas() -> list:
    rep = reponses()
    d1, d2 = donnees(rep, 'paris'), donnees(rep, 'lyon')
    out = []
    for t in instants():
        m = M.evaluer_creneau(d1, d2, t, MAINTENANT)
        out.append({'instant': t.strftime('%Y-%m-%dT%H:%M:%SZ'), **m, 'csv': M.valeurs_csv(m, MAINTENANT),
                    'ics': M.resume_ics(m, MAINTENANT, ['Paris', 'Lyon'])})
    return out


def main(dossier: str):
    d = Path(dossier)
    (d / 'td_meteo_reponses.json').write_text(json.dumps(reponses(), separators=(',', ':')), encoding='utf-8')
    (d / 'td_meteo_reference.json').write_text(json.dumps(
        {'maintenant': MAINTENANT.strftime('%Y-%m-%dT%H:%M:%SZ'), 'seuils': M.SEUILS, 'cas': cas()},
        ensure_ascii=False, indent=0), encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1])

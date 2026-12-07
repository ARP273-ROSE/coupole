"""Requêtes Gaia DR4 (archive ESA, TAP) pour les étoiles réelles de Coupole et Coupole Web (Orion en 3D, fiches au
survol, étoiles des animations).  Réponses brutes gardées dans outils/gaia_dr4/brut/, avec en tête le service, la date
et la requête ADQL, comme les réponses Gaia DR3 du 14/10/2026.  Une requête déjà gardée n'est pas refaite.

Entrées : outils/gaia_dr4/entrees.json (positions SIMBAD des cônes Gaia DR3 d'Orion, identifiants Gaia DR3 utilisés).

  1. schema_tables.csv        : colonnes des quatre tables DR4 utilisées (service VOSI /tables de l'archive) ;
  2. cones_orion.csv          : gaiadr4.gaia_source à moins de 12″ de chaque étoile d'Orion, G < 10,5 (mêmes cônes
                                que pour DR3 ; l'étiquette du cône est retrouvée ensuite par la séparation) ;
  3. croisement_dr3_N.csv     : gaiadr4.dr3_neighbourhood (correspondance officielle DR3 → DR4) joint à
                                gaiadr4.gaia_source, pour tous les identifiants DR3 utilisés ;
  4. sources_brillantes.csv   : gaiadr4.bright_source_astrometry (astrométrie spéciale des étoiles les plus brillantes) ;
  5. flame_N.csv              : gaiadr4.ap_xp (FLAME, GSP-Phot) des sources DR4 retenues ;
  6. dr3_memes_sources_N.csv  : les mêmes sources dans gaiadr3.gaia_source (référence de comparaison) ;
  7. proxima_parallaxe.csv    : Proxima du Centaure (Gaia DR3 5853498713190525696), parallaxe DR4 et DR3 côte à côte,
                                requête dédiée qui revérifie la valeur de l'animation « parallaxe » (parallaxdiag).

La parallaxe corrigée recommandée pour DR4 est parallax − tentative_parallax_bias (Lindegren et al. 2026 ;
https://www.cosmos.esa.int/web/gaia/dr4-parallax-bias-correction) : la colonne est demandée ici, la soustraction est
faite par le pipeline de données.

Archive saturée (HTTP 429, file des utilisateurs anonymes pleine) : on attend et on réessaie, une requête à la fois.
Usage : python3 outils/gaia_dr4/requete_gaia_dr4.py   (bibliothèque standard seulement)"""
from __future__ import annotations

import csv
import datetime
import io
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ICI = pathlib.Path(__file__).resolve().parent
BRUT = ICI / 'brut'
# service TAP de l'archive ESA : valeur « gaia.tap » des sources de Coupole (coupole/donnees/sources.json)
GAIA = (json.loads((ICI.parents[1] / 'coupole' / 'donnees' / 'sources.json').read_text(encoding='utf-8'))['valeurs']
        .get('gaia.tap') or 'https://gea.esac.esa.int/tap-server/tap').rstrip('/') + '/sync'
ATTENTE_S = int(os.environ.get("GAIA_ATTENTE_S", "120"))
ESSAIS = int(os.environ.get("GAIA_ESSAIS", "60"))
TABLES = ('gaiadr4.gaia_source', 'gaiadr4.dr3_neighbourhood', 'gaiadr4.bright_source_astrometry', 'gaiadr4.ap_xp')

COLONNES = """source_id, designation, ra, dec, ref_epoch, parallax, parallax_error, tentative_parallax_bias,
pmra, pmra_error, pmdec, pmdec_error, ruwe, astrometric_params, astrometry_origin, unreliable_astrometry,
nu_eff_used_in_astrometry, pseudocolour, ecl_lat, visibility_periods_used, ipd_gof_harmonic_amplitude,
ipd_frac_multi_peak, astrometric_excess_noise, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp,
radial_velocity, radial_velocity_error, teff, distance_gspphot"""


def tap(requete: str, fichier: str) -> list[dict]:
    chemin = BRUT / fichier
    if chemin.exists():
        return lire(chemin)
    donnees = urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
                                      'QUERY': requete}).encode()
    for essai in range(1, ESSAIS + 1):
        try:
            rep = urllib.request.urlopen(urllib.request.Request(GAIA, data=donnees), timeout=600).read().decode()
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and essai < ESSAIS:
                print(f'  HTTP {e.code}, nouvel essai dans {ATTENTE_S} s ({essai}/{ESSAIS})', flush=True)
                time.sleep(ATTENTE_S)
                continue
            raise SystemExit(f'HTTP {e.code} : {e.read().decode()[:2000]}')
        except (urllib.error.URLError, TimeoutError) as e:
            if essai < ESSAIS:
                print(f'  {e}, nouvel essai dans {ATTENTE_S} s', flush=True)
                time.sleep(ATTENTE_S)
                continue
            raise
    if rep.lstrip().startswith('<'):
        raise SystemExit('réponse inattendue (pas du CSV) :\n' + rep[:2000])
    date = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    BRUT.mkdir(parents=True, exist_ok=True)
    chemin.write_text(f'# service: {GAIA}\n# date (UTC): {date}\n# requete ADQL:\n'
                      + ''.join('#   ' + l + '\n' for l in requete.strip().splitlines()) + rep, encoding='utf-8')
    lignes = lire(chemin)
    print(f'{fichier} : {len(lignes)} lignes', flush=True)
    return lignes


def lire(chemin: pathlib.Path) -> list[dict]:
    t = chemin.read_text(encoding='utf-8').splitlines()
    return list(csv.DictReader(io.StringIO('\n'.join(l for l in t if not l.startswith('# ')))))


def par_lots(ids: list[str], n: int = 400):
    for i in range(0, len(ids), n):
        yield ids[i:i + n]


def schema() -> None:
    chemin = BRUT / 'schema_tables.csv'
    if chemin.exists():
        return
    url = GAIA.rsplit('/', 1)[0] + '/tables'
    xml = urllib.request.urlopen(url, timeout=600).read().decode('utf-8', 'replace')
    sortie = io.StringIO()
    w = csv.writer(sortie, lineterminator='\n')
    w.writerow(['table_name', 'column_name', 'datatype', 'unit', 'description'])
    for bloc in re.findall(r'<table[ >].*?</table>', xml, re.S):
        nom = re.search(r'<name>([^<]+)</name>', bloc).group(1)
        if nom not in TABLES:
            continue
        for col in re.findall(r'<column[^>]*>.*?</column>', bloc, re.S):
            champ = {k: (re.search(rf'<{k}[^>]*>(.*?)</{k}>', col, re.S) or [None, ''])[1] for k in
                     ('name', 'dataType', 'unit', 'description')}
            champ = {k: ' '.join(re.sub(r'^<!\[CDATA\[|\]\]>$', '', v.strip()).split()) for k, v in champ.items()}
            w.writerow([nom, champ['name'], champ['dataType'], champ['unit'], champ['description'][:200]])
    date = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    BRUT.mkdir(parents=True, exist_ok=True)
    chemin.write_text(f'# service: {url} (VOSI tables)\n# date (UTC): {date}\n# tables : {", ".join(TABLES)}\n'
                      + sortie.getvalue(), encoding='utf-8')
    print('schema_tables.csv :', sortie.getvalue().count('\n') - 1, 'colonnes', flush=True)


def main() -> None:
    e = json.loads((ICI / 'entrees.json').read_text(encoding='utf-8'))
    # 1. schéma : noms réels des tables et colonnes (rien n'est supposé), lu par VOSI /tables (pas un travail TAP)
    schema()
    # 2. cônes de 12″ autour des étoiles d'Orion (mêmes centres et mêmes coupes que pour DR3)
    cercles = '\n   OR '.join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {c['ra']:.7f}, {c['dec']:.7f}, 12.0/3600))"
                              for c in e['cones'])
    tap(f"""SELECT {COLONNES}
FROM gaiadr4.gaia_source WHERE phot_g_mean_mag < 10.5 AND (
   {cercles})""", 'cones_orion.csv')
    # 3. correspondance officielle DR3 → DR4, jointe aux paramètres DR4
    ids = e['dr3_orion'] + e['dr3_animations']
    cols = ', '.join('g.' + c.strip() for c in COLONNES.replace('\n', ' ').split(','))
    for k, lot in enumerate(par_lots(ids)):
        tap(f"""SELECT n.dr3_source_id, n.angular_distance, n.magnitude_difference, n.proper_motion_propagation,
n.probable_match, {cols}
FROM gaiadr4.dr3_neighbourhood AS n JOIN gaiadr4.gaia_source AS g ON g.source_id = n.source_id
WHERE n.dr3_source_id IN ({', '.join(lot)})""", f'croisement_dr3_{k}.csv')
    # 4. étoiles les plus brillantes (mode d'observation spécial)
    tap("""SELECT source_id, designation, matched_source_id, ref_epoch, ra, dec, parallax, parallax_error, pmra, pmra_error,
pmdec, pmdec_error, ruwe, astrometric_params, astrometric_excess_noise, visibility_periods_used
FROM gaiadr4.bright_source_astrometry""", 'sources_brillantes.csv')
    # 5. FLAME / GSP-Phot pour toutes les sources DR4 trouvées
    dr4 = set()
    for p in sorted(BRUT.glob('croisement_dr3_*.csv')) + [BRUT / 'cones_orion.csv']:
        dr4 |= {r['source_id'] for r in lire(p) if r.get('source_id')}
    for k, lot in enumerate(par_lots(sorted(dr4, key=int))):
        tap(f"""SELECT source_id, teff_gspphot, distance_gspphot, radius_flame, radius_flame_lower, radius_flame_upper,
lum_flame, lum_flame_lower, lum_flame_upper, mass_flame, age_flame
FROM gaiadr4.ap_xp WHERE source_id IN ({', '.join(lot)})""", f'flame_{k}.csv')
    # 6. mêmes sources dans Gaia DR3 (référence de la comparaison DR3 → DR4, comparer_dr3_dr4.sage)
    for k, lot in enumerate(par_lots(ids)):
        tap(f"""SELECT source_id, ra, dec, ref_epoch, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, ruwe,
astrometric_params_solved, phot_g_mean_mag, bp_rp, teff_gspphot
FROM gaiadr3.gaia_source WHERE source_id IN ({', '.join(lot)})""", f'dr3_memes_sources_{k}.csv')
    # 7. Proxima du Centaure : requête dédiée (animation « parallaxe »), DR4 et DR3 sur la même ligne
    tap("""SELECT g.source_id, g.designation, g.ref_epoch, g.parallax, g.parallax_error, g.tentative_parallax_bias,
g.parallax - g.tentative_parallax_bias AS parallaxe_corrigee, g.ruwe, g.astrometric_params, g.astrometry_origin,
g.unreliable_astrometry, g.visibility_periods_used, g.phot_g_mean_mag, n.dr3_source_id, n.angular_distance,
n.probable_match, d.parallax AS dr3_parallax, d.parallax_error AS dr3_parallax_error
FROM gaiadr4.gaia_source AS g
JOIN gaiadr4.dr3_neighbourhood AS n ON n.source_id = g.source_id
JOIN gaiadr3.gaia_source AS d ON d.source_id = n.dr3_source_id
WHERE n.dr3_source_id = 5853498713190525696 AND n.probable_match = 'true'""", 'proxima_parallaxe.csv')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    main()

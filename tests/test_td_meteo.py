"""Météo des créneaux (td/meteo.py) : réponses réelles d'Open-Meteo enregistrées (tests/donnees/meteo, par
outils/verif_meteo/enregistrer_reponses.py), jamais de réseau.  Pastilles et seuils, interpolation à l'heure du
créneau, niveau de fiabilité selon l'échéance, probabilités d'ensemble et statistique, regroupement des requêtes,
cache, repli sans réseau, exports, ligne de commande, panneau."""
import datetime as D
import gzip
import json
import math
from pathlib import Path

import pytest

from coupole.modules.td import meteo as M
from coupole.modules.td import planif as P

ICI = Path(__file__).parent
UTC = D.timezone.utc
MAINTENANT = D.datetime(2026, 12, 2, 14, tzinfo=UTC)
PARIS, LYON = P.Site(48.85, 2.35, 35, 'Paris'), P.Site(45.76, 4.84, 170, 'Lyon')


def _rep(nom):
    with gzip.open(ICI / 'donnees' / 'meteo' / ('%s.json.gz' % nom), 'rt', encoding='utf-8') as fh:
        return json.load(fh)


REP = {f.name[:-8]: _rep(f.name[:-8]) for f in (ICI / 'donnees' / 'meteo').glob('*.json.gz')}


def _donnees(lieu):
    return {'prevision': M.lire_horaire(REP[lieu + '_prevision']), 'ensemble': M.lire_horaire(REP[lieu + '_ensemble']),
            'archive': M.lire_archive(REP[lieu + '_archive'])}


D1, D2 = _donnees('paris'), _donnees('lyon')


class Faux:
    """Remplace le réseau : rend la réponse enregistrée qui correspond à l'adresse, et compte les appels."""

    def __init__(self, panne=False):
        self.appels, self.panne = [], panne

    def __call__(self, url):
        self.appels.append(url)
        if self.panne:
            raise OSError('hors ligne')
        lieu = 'paris' if 'latitude=48.85' in url else 'lyon'
        t = 'ensemble' if 'ensemble-api' in url else 'archive' if 'archive-api' in url else 'prevision'
        return REP['%s_%s' % (lieu, t)]


def test_reponses_enregistrees():
    """Forme réelle des réponses : grille horaire, 51 membres (contrôle + 50), 10 variables de la prévision."""
    p = D1['prevision']
    assert p['n'] == 9 * 24 and set(p['v']) == set(M.VARIABLES)
    e = D1['ensemble']
    assert len([k for k in e['v'] if k.startswith('cloud_cover')]) == 51
    assert REP['paris_prevision']['hourly_units']['wind_speed_10m'] == 'km/h'
    assert all(u in REP['paris_%s' % t]['_enregistre']['url'] for t, u in
               (('prevision', 'models=best_match'), ('ensemble', 'models=ecmwf_ifs025'), ('archive', 'models=era5')))
    # l'archive est une copie partielle (fenêtres utiles) : lue comme un dictionnaire, sans exiger de grille
    assert len(D1['archive']) == len(REP['paris_archive']['hourly']['time'])


def test_niveaux_selon_l_echeance():
    h = lambda x: MAINTENANT + D.timedelta(hours=x)                         # noqa: E731
    assert M.niveau(h(-2), MAINTENANT) == 'passe'
    assert M.niveau(h(-0.5), MAINTENANT) == 'prevision'
    assert M.niveau(h(71.9), MAINTENANT) == 'prevision'                       # J2
    assert M.niveau(h(72), MAINTENANT) == 'tendance'                          # J3
    assert M.niveau(h(191.9), MAINTENANT) == 'tendance'                       # J7
    assert M.niveau(h(192), MAINTENANT) == 'loin'                             # J8 : ensemble, sinon statistique
    assert M.evaluer_site(D1, h(200), MAINTENANT)['niveau'] == 'ensemble'
    assert M.evaluer_site(D1, D.datetime(2027, 1, 15, 20, tzinfo=UTC), MAINTENANT)['niveau'] == 'climatologie'
    # au-delà de la dernière valeur de l'ensemble (≈ 15 jours) : statistique (ici absente de la copie : indisponible)
    assert M.evaluer_site(D1, h(400), MAINTENANT)['niveau'] == 'indisponible'
    assert M.evaluer_site({}, h(5), MAINTENANT)['niveau'] == 'indisponible'


def test_interpolation_a_l_heure_du_creneau():
    s = D1['prevision']
    t0 = D.datetime.fromtimestamp(s['t0'], UTC)
    for k in (3, 20, 100):
        a, b = s['v']['cloud_cover'][k], s['v']['cloud_cover'][k + 1]
        t = t0 + D.timedelta(hours=k)
        assert M.interpoler(s, 'cloud_cover', t) == a
        assert M.interpoler(s, 'cloud_cover', t + D.timedelta(minutes=15)) == pytest.approx(a + (b - a) / 4)
        # probabilité de précipitation : donnée pour l'heure précédente → l'heure pleine qui suit
        assert M.precipitation(s, t + D.timedelta(minutes=1)) == s['v']['precipitation_probability'][k + 1]
        assert M.precipitation(s, t) == s['v']['precipitation_probability'][k]
    assert M.interpoler(s, 'cloud_cover', t0 - D.timedelta(hours=1)) is None
    assert M.interpoler(s, 'cloud_cover', t0 + D.timedelta(hours=s['n'])) is None
    m = M.evaluer_site(D1, t0 + D.timedelta(hours=30, minutes=30), MAINTENANT)
    assert m['temp'] == pytest.approx((s['v']['temperature_2m'][30] + s['v']['temperature_2m'][31]) / 2)


def _m(**kw):
    m = {k: None for k in M.NOMS}
    m.update(kw)
    return M._pastille_prevision(m)


def test_pastilles_et_seuils():
    assert _m(nuages=10, bas=5, moyen=10, haut=0, pluie=0, temp=10, rosee=2, vent=10, rafales=20) == ('vert', [])
    assert _m(nuages=40, bas=29.9, moyen=0, haut=40, pluie=19) == ('vert', [])
    assert _m(bas=30, moyen=0, nuages=30) == ('orange', ['wx_r_nuages'])
    assert _m(bas=0, moyen=70, nuages=70) == ('rouge', ['wx_r_nuages'])
    assert _m(bas=0, moyen=0, nuages=100, haut=100) == ('orange', ['wx_r_voile'])      # voile : l'ISS passe
    assert _m(bas=0, moyen=0, nuages=0, pluie=20) == ('orange', ['wx_r_pluie'])
    assert _m(bas=0, moyen=0, nuages=0, pluie=50) == ('rouge', ['wx_r_pluie'])
    assert _m(bas=0, moyen=0, nuages=0, temp=5, rosee=3) == ('orange', ['wx_r_buee'])
    assert _m(bas=0, moyen=0, nuages=0, temp=5, rosee=2.9) == ('vert', [])
    assert _m(bas=0, moyen=0, nuages=0, vent=30) == ('orange', ['wx_r_vent'])
    assert _m(bas=0, moyen=0, nuages=0, rafales=50) == ('orange', ['wx_r_vent'])
    assert _m(nuages=80) == ('rouge', ['wx_r_nuages'])                                 # sans étages : le total
    assert _m() == (None, [])
    assert [M._pastille_proba(p) for p in (0.6, 0.59, 0.3, 0.29)] == ['vert', 'orange', 'orange', 'rouge']


def test_creneau_pire_des_deux_et_probabilites():
    t = MAINTENANT + D.timedelta(hours=0.5)
    m = M.evaluer_creneau(D1, D2, t, MAINTENANT)
    assert [x['pastille'] for x in m['sites']] == ['rouge', 'orange'] and m['pastille'] == 'rouge'
    # ensemble : probabilité recomptée membre par membre, et « les deux » avec les MÊMES membres aux deux lieux
    t = MAINTENANT + D.timedelta(hours=193)
    m = M.evaluer_creneau(D1, D2, t, MAINTENANT)
    m1, m2 = M.membres(D1['ensemble'], t), M.membres(D2['ensemble'], t)
    assert len(m1) == 51 and m['sites'][0]['proba'] == pytest.approx(sum(v <= 30 for v in m1.values()) / 51)
    assert m['proba_deux'] == pytest.approx(sum(m1[k] <= 30 and m2[k] <= 30 for k in m1) / 51)
    assert m['proba_deux'] <= min(x['proba'] for x in m['sites'])
    assert m['sites'][0]['nuages'] == sorted(m1.values())[25]
    # statistique : 10 années × 15 jours × 3 heures, pas de pastille
    t = D.datetime(2027, 1, 15, 20, tzinfo=UTC)
    m = M.evaluer_creneau(D1, D2, t, MAINTENANT)
    e = M.echantillons_climato(D1['archive'], t)
    assert len(e) == 450 and m['sites'][0]['n'] == 450 and m['pastille'] is None
    assert {D.datetime.fromtimestamp(k, UTC).hour for k in e} == {19, 20, 21}
    assert m['sites'][0]['proba'] == pytest.approx(sum(v <= 30 for v in e.values()) / 450)
    # minute ≥ 30 : l'heure pleine suivante
    assert set(M.echantillons_climato(D1['archive'], t + D.timedelta(minutes=40))) == \
        set(M.echantillons_climato(D1['archive'], t + D.timedelta(hours=1)))
    # 29 février → 28
    assert M.echantillons_climato(D1['archive'], D.datetime(2028, 2, 29, 20, tzinfo=UTC)) is not None


def test_reference_commune_avec_le_web():
    """Les cas de outils/verif_meteo/reference_web.py (copiés dans Coupole Web) : sorties stables."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('ref', ICI.parent / 'outils' / 'verif_meteo' / 'reference_web.py')
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    cas = ref.cas()
    niv = [c['niveau'] for c in cas]
    assert niv[0] == 'passe' and {'prevision', 'tendance', 'ensemble', 'climatologie'} <= set(niv)


def _resultat(heures):
    cr = []
    for h in heures:
        t = MAINTENANT + D.timedelta(hours=h)
        cr.append(P.Creneau('lune', t, t + D.timedelta(hours=1), t, 50.0, [40, 41], [180, 181], [380000, 380000],
                            [-20, -20], 0.04, 5.0, False, 3.0, 0.004, 2.0, phase=0.3,
                            etoile={'nom': 'α Leo', 'V': 1.4, 'sep1': 3.0, 'sep2': 3.05, 'delta_arcmin': 3.0,
                                    'ideal_arcmin': 3.5}))
    return {'creneaux': cr, 'sites': [PARIS, LYON], 'cible': 'lune', 'nombre_total': len(cr), 'base_km': 400.0,
            'debut': MAINTENANT, 'fin': MAINTENANT + D.timedelta(days=60), 'source': 'meeus', 'age_tle_j': None}


def test_requetes_regroupees():
    """Une requête par lieu et par type, seulement les types utiles — jamais une par créneau."""
    f = Faux()
    r = M.completer(_resultat([3, 5, 7, 30, 100]), maintenant=MAINTENANT, lire=f)
    assert len(f.appels) == 2 and all('api.open-meteo.com/v1/forecast' in u for u in f.appels)
    assert r['meteo']['etat'] == 'ok' and r['meteo']['obtenue'] == MAINTENANT
    f = Faux()
    M.completer(_resultat([3, 200, 250, 2000, 2100]), maintenant=MAINTENANT, lire=f)
    assert sorted(u.split('/v1/')[1].split('?')[0] for u in f.appels) == ['archive', 'archive', 'ensemble',
                                                                          'ensemble', 'forecast', 'forecast']
    assert all('start_date=2016-01-01&end_date=2025-12-31' in u for u in f.appels if 'archive' in u)
    f = Faux()
    M.completer(_resultat([200, 250]), maintenant=MAINTENANT, lire=f)       # l'ensemble suffit : pas d'archive
    assert len(f.appels) == 2 and all('ensemble' in u for u in f.appels)
    f = Faux()
    M.completer(_resultat([-48]), maintenant=MAINTENANT, lire=f)           # créneau passé : rien
    assert f.appels == []


def test_repli_sans_reseau():
    r = M.completer(_resultat([3, 100, 250]), maintenant=MAINTENANT, lire=Faux(panne=True))
    assert r['meteo']['etat'] == 'indisponible' and len(r['creneaux']) == 3
    assert all(c.meteo['niveau'] == 'indisponible' and c.meteo['pastille'] is None for c in r['creneaux'])
    assert M.texte_court(r['creneaux'][0].meteo) == 'indisponible'
    assert 'indisponible' in M.etat(r['meteo'], '')
    # réseau non permis (et tests : COUPOLE_SANS_RESEAU) : aucune requête, même repli
    r = M.completer(_resultat([3]), reseau_permis=False, maintenant=MAINTENANT)
    assert r['meteo']['etat'] == 'indisponible'
    # les exports marchent encore
    assert P.csv(r).count('\n') == 2 and 'météo indisponible' in P.ics(r)
    # la recherche elle-même ne casse pas : c.meteo demandé, réseau interdit
    c = P.Criteres('lune', D.datetime(2027, 3, 1, tzinfo=UTC), jours=20, meteo=True)
    r = P.chercher_avec_tle(PARIS, LYON, c, reseau_permis=False)
    assert r['creneaux'] and r['meteo']['etat'] == 'indisponible'


def test_cache_une_heure(monkeypatch, tmp_path):
    monkeypatch.delenv('COUPOLE_SANS_RESEAU', raising=False)
    monkeypatch.setattr(M, '_dossier_cache', lambda: tmp_path)
    appels = []
    monkeypatch.setattr(M, '_lire_reseau', lambda url: appels.append(url) or REP['paris_prevision'])
    u = M.urls(48.85, 2.35, MAINTENANT)['prevision']
    doc, quand = M.obtenir(u, 'prevision', MAINTENANT, True)
    assert len(appels) == 1 and quand == MAINTENANT and doc['hourly']
    doc, quand = M.obtenir(u, 'prevision', MAINTENANT + D.timedelta(minutes=59), True)
    assert len(appels) == 1 and quand == MAINTENANT                          # depuis le cache, avec sa date
    M.obtenir(u, 'prevision', MAINTENANT + D.timedelta(minutes=61), True)
    assert len(appels) == 2
    M.obtenir(u, 'prevision', MAINTENANT + D.timedelta(minutes=200), False)  # réseau interdit, cache périmé : rien
    assert len(appels) == 2
    ua = M.urls(48.85, 2.35, MAINTENANT)['archive']
    M.obtenir(ua, 'archive', MAINTENANT, True)
    M.obtenir(ua, 'archive', MAINTENANT + D.timedelta(days=20), True)       # statistique : 30 jours
    assert len(appels) == 3


def test_exports_csv_ics():
    r = M.completer(_resultat([3, 100, 250, 1060]), maintenant=MAINTENANT, lire=Faux())
    lignes = P.csv(r).splitlines()
    tete = lignes[0].split(';')
    assert tete[-len(M.colonnes_csv()):] == M.colonnes_csv()
    assert all(len(x.split(';')) == len(tete) for x in lignes[1:])
    v = dict(zip(tete, lignes[1].split(';')))
    assert v['meteo_niveau'] == 'prevision' and v['meteo'] == 'rouge' and v['meteo_obtenue'] == '2026-12-02T14:00Z'
    assert float(v['nuages1']) == pytest.approx(r['creneaux'][0].meteo['sites'][0]['nuages'], abs=0.5)
    v = dict(zip(tete, lignes[3].split(';')))
    assert v['meteo_niveau'] == 'ensemble' and 0 <= float(v['proba_deux']) <= 1
    v = dict(zip(tete, lignes[4].split(';')))                              # 2027-01-15 : statistique, sans date
    assert v['meteo_niveau'] == 'climatologie' and v['meteo'] == '' and v['meteo_obtenue'] == ''
    i = P.ics(r)
    assert 'prévision Open-Meteo du 2026-12-02 14:00 UTC' in i and 'tendance Open-Meteo du' in i
    assert 'ensemble ECMWF du' in i and 'statistique ERA5 (pas une prévision)' in i and 'km/h' not in i


def test_textes(langue):
    m = M.evaluer_creneau(D1, D2, D.datetime(2027, 3, 20, 21, 30, tzinfo=UTC), MAINTENANT)
    assert M.texte_court(m) == 'statistique : dégagé %d %%' % round(100 * m['proba_deux'])
    d = M.lignes_detail(m, ['Paris', 'Lyon'], '')
    assert 'pas une prévision' in d[0] and 'open-meteo.com' in d[-1]
    m = M.evaluer_creneau(D1, D2, MAINTENANT + D.timedelta(hours=100), MAINTENANT)
    assert M.texte_court(m) == 'défavorable (tendance)'
    d = M.lignes_detail(m, ['Paris', 'Lyon'], '02/12/2026 14:00')
    assert 'Tendance' in d[0] and '02/12/2026 14:00' in d[0] and any('choix de Coupole' in x for x in d)
    langue('en')
    assert M.texte_court(m) == 'poor (trend)'


def test_ligne_de_commande_sans_reseau(capsys):
    from coupole.modules.td import cli
    import argparse
    p = argparse.ArgumentParser()
    cli.enregistrer(p)
    a = p.parse_args(['planifier', '--p1', '48.85 N, 2.35 E', '--p2', '45.76 N, 4.84 E', '--cible', 'lune',
                      '--debut', '2027-03-01', '--jours', '20'])
    assert a.sans_meteo is False
    assert a.fonction(a) == 0
    sortie = capsys.readouterr().out
    assert 'indisponible' in sortie                                            # COUPOLE_SANS_RESEAU : repli
    a = p.parse_args(['planifier', '--p1', '48.85 N, 2.35 E', '--p2', '45.76 N, 4.84 E', '--cible', 'lune',
                      '--debut', '2027-03-01', '--jours', '20', '--sans-meteo'])
    assert a.fonction(a) == 0
    assert 'météo' not in capsys.readouterr().out


def test_panneau(app_qt, monkeypatch):
    from coupole.modules.td.gui_planif import PanneauPlanif
    w = PanneauPlanif()
    w.c_locale.setChecked(False)
    r = M.completer(_resultat([3, 250, 1060]), maintenant=MAINTENANT, lire=Faux())
    w._resultat(r)
    assert w.tableau.columnCount() == 8
    it = w.tableau.item(0, 6)
    assert it.text() == 'défavorable' and not it.icon().isNull() and 'Paris' in it.toolTip()
    assert w.tableau.item(2, 6).text().startswith('statistique')
    assert 'Météo Open-Meteo du 02/12/2026 14:00' in w.l_etat.text()
    w._choisir(0)
    assert 'Météo' in w.detail.toHtml() and 'Open-Meteo.com' in w.detail.toPlainText()
    assert math.isfinite(r['creneaux'][0].note)
    w.deleteLater()


def test_nuit_de_meteores(app_qt):
    """Pluies de météores : la météo d'UN lieu, heure par heure pendant la nuit noire, avec le même module."""
    from coupole.modules.td import meteores as ME
    from coupole.modules.td.gui_meteores import html_nuit
    N = ME.nuit(PARIS, D.date(2026, 12, 3), 6.0, 1.0)
    heures = M.heures_nuit(N.instant(N.nuit[0]), N.instant(N.nuit[1]))
    assert 10 <= len(heures) <= 16 and all(t.minute == 0 for t in heures)
    f = Faux()
    ms, info = M.nuit(PARIS, heures, maintenant=MAINTENANT, lire=f)
    assert len(f.appels) == 1 and info['etat'] == 'ok'                     # une seule requête pour toute la nuit
    assert {m['niveau'] for m in ms} == {'prevision'} and all(m['pastille'] for m in ms)
    h = html_nuit(N, lambda x, fmt: x.strftime(fmt), lambda x: x.strftime('%H:%M'), (heures, ms, '02/12/2026 14:00'))
    assert 'Météo de la nuit noire' in h and h.count('●') >= len(heures) and 'Open-Meteo.com' in h
    ms, info = M.nuit(PARIS, heures, reseau_permis=False, maintenant=MAINTENANT)
    assert info['etat'] == 'indisponible' and all(m['niveau'] == 'indisponible' for m in ms)

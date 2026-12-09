"""Planificateur de nuit « Pluies de météores » (td/meteores.py, td/relief.py) : horizon de relief, crépuscules et Lune,
où regarder heure par heure, champs de magnitude limite de l'IMO, séance IMO.  Références SageMath (skyfield, JPL DE440s)
calculées sans le code de Coupole : outils/verif_meteores/planificateur_verif_sage.py → meteores_planif_sage.json.
Relief : altitudes réelles du MNT autour de Chamonix (relief_chamonix.json, Open-Meteo, Copernicus GLO-90)."""
import datetime as D
import json
import time
from pathlib import Path

import numpy as np
import pytest

from coupole.modules.td import meteores as M
from coupole.modules.td import planif as P
from coupole.modules.td import relief as R
from coupole.core import reseau

ICI = Path(__file__).parent
SAGE = json.loads((ICI / 'meteores_planif_sage.json').read_text(encoding='utf-8'))
REL = json.loads((ICI / 'relief_chamonix.json').read_text(encoding='utf-8'))
UTC = D.timezone.utc
H_CHAMONIX = R.depuis_mnt(REL['z0'], REL['z'])


def _t(s):
    return D.datetime.fromisoformat(s.replace('Z', '+00:00'))


def _nuit(c):
    site = P.Site(*c['site'], c['nom'])
    return M.nuit(site, D.date.fromisoformat(c['jour']), lm=c['lm'], horizon=H_CHAMONIX if c['relief'] else None,
                  codes=['GEM'] + c['autres'])


# ================================================================================================= relief
def test_relief_chamonix_comme_sage():
    assert len(REL['z']) == 72 * 21 and len(R.points(REL['lat'], REL['lon'])) == 72 * 21
    assert np.max(np.abs(H_CHAMONIX.h - np.array(SAGE['relief']['h']))) < 1e-9
    assert list(H_CHAMONIX.d_sommet) == SAGE['relief']['d']
    for az, v in SAGE['relief']['interp'].items():
        assert H_CHAMONIX(float(az)) == pytest.approx(v, abs=1e-9)
    assert H_CHAMONIX.maximum() == pytest.approx(tuple(SAGE['relief']['max']))


def test_relief_synthetique():
    """Une crête de 1 000 m à 2 km au nord seulement : 26,5° au nord, rien ailleurs (courbure négligeable)."""
    z = np.zeros((72, 21))
    k = R.DISTANCES_KM.index(2.0)
    z[0, k] = 1000.0 + 1.5
    H = R.depuis_mnt(0.0, z.ravel())
    chute = 0.87 * 2000.0 ** 2 / (2 * 6371000.0)
    assert H(0) == pytest.approx(np.degrees(np.arctan((1000.0 - chute) / 2000.0)), abs=1e-12)
    assert H(2.5) == pytest.approx(H(0) / 2 + H(5) / 2) and H(180) < 0
    assert H(357.5) == pytest.approx((H(355) + H(0)) / 2)


def test_relief_manuel():
    H = R.lire_manuel('0:5 90:20 ; 180:3 270,5:8')
    assert H.source == 'manuel' and H(90) == 20 and H(45) == pytest.approx(12.5)
    assert H(315.25) == pytest.approx(8 + (5 - 8) * (315.25 - 270.5) / 89.5)
    assert R.lire_manuel('12')(200) == 12
    for faux in ('', 'nord:5', '0:80', '10-20'):
        with pytest.raises(ValueError):
            R.lire_manuel(faux)
    assert R.lire_manuel(R.texte_manuel(H_CHAMONIX, 10))(130) == pytest.approx(round(H_CHAMONIX(130)))


def test_relief_reseau_file_cache(tmp_path, monkeypatch):
    """Requêtes de 100 points au plus, le lieu d'abord, rafale de 5 puis 10 s ; un refus 429 attendu puis repris ;
    réponse incomplète refusée ; profil gardé puis relu sans réseau."""
    from coupole.core import config
    monkeypatch.setattr(config, 'dossier_cache', lambda: tmp_path)
    U = R.urls(REL['lat'], REL['lon'])
    assert len(U) == 16 and all(u.split('latitude=')[1].split('&')[0].count(',') < 100 for u in U)
    z = [REL['z0']] + REL['z']
    vus, attentes, refus = [], [], [1]

    def lire(u):
        k = len(vus)
        if k == 7 and refus:
            refus.pop()
            raise reseau.ServiceInjoignable('HTTP 429')
        vus.append(u)
        return z[100 * k:100 * (k + 1)]
    H = R.telecharger(REL['lat'], REL['lon'], lire=lire, attendre=attentes.append)
    assert len(vus) == 16 and np.allclose(H.h, H_CHAMONIX.h) and H.z0 == REL['z0']
    assert attentes.count(R.ESPACEMENT_S) == 16 - R.RAFALE and R.ATTENTES_429_S[0] in attentes
    with pytest.raises(R.ReliefIndisponible):
        R.telecharger(REL['lat'], REL['lon'], lire=lambda u: [1.0, 2.0], attendre=lambda s: None)
    R.garder(REL['lat'], REL['lon'], H)
    monkeypatch.setenv('COUPOLE_SANS_RESEAU', '1')
    H2, du_cache = R.obtenir(REL['lat'], REL['lon'])
    assert du_cache and np.allclose(H2.h, H.h) and H2.source == 'mnt'
    with pytest.raises(R.ReliefIndisponible):
        R.obtenir(0.0, 0.0)


# ================================================================================================= nuits
@pytest.mark.parametrize('c', SAGE['nuits'], ids=lambda c: c['cle'])
def test_crepuscules_et_lune_comme_sage(c):
    N = _nuit(c)
    for k, (soir, matin) in c['crepuscules'].items():
        a, b = N.crepuscules[k]
        assert abs((a - _t(soir)).total_seconds()) < 20 and abs((b - _t(matin)).total_seconds()) < 20, k
    assert [e['type'] for e in N.lune_evenements] == [e['type'] for e in c['lune']]
    for e, s in zip(N.lune_evenements, c['lune']):
        assert abs((e['t'] - _t(s['t'])).total_seconds()) < 30 and abs(e['az'] - s['az']) < 0.2
    for e, s in zip(N.lune_evenements, c['lune_almanach']):         # almanach de skyfield (horizon plat)
        assert e['type'] == s['type'] and abs((e['t'] - _t(s['t'])).total_seconds()) < 180
    assert N.lune_frac == pytest.approx(c['lune_frac'], abs=0.01)


@pytest.mark.parametrize('c', SAGE['nuits'], ids=lambda c: c['cle'])
def test_radiant_relief_heures_utiles_comme_sage(c):
    N = _nuit(c)
    g = next(x for x in N.pluies if x['code'] == 'GEM')
    assert abs(g['alpha'] - c['radiant'][0]) < 0.02 and abs(g['delta'] - c['radiant'][1]) < 0.02
    assert g['heures'] == pytest.approx(c['heures_utiles'], abs=5 / 60)
    assert g['attendu'] == pytest.approx(c['attendu'], rel=0.01)
    if c['sortie_relief']:
        assert abs((g['sortie_relief'][0] - _t(c['sortie_relief'])).total_seconds()) < 30
        assert not (g['utile'] & (g['h'] < g['relief'])).any()
    else:
        assert g['sortie_relief'] is None


def test_relief_retarde_le_debut():
    """Le relief ôte des heures utiles et des météores ; la Lune se couche plus tôt derrière la montagne."""
    S = P.Site(REL['lat'], REL['lon'], REL['z0'], 'Chamonix')
    a = M.nuit(S, D.date(2026, 12, 13), codes=['GEM'])
    b = M.nuit(S, D.date(2026, 12, 13), codes=['GEM'], horizon=H_CHAMONIX)
    assert b.pluies[0]['heures'] <= a.pluies[0]['heures'] and b.pluies[0]['attendu'] <= a.pluies[0]['attendu']
    haut = R.lire_manuel('30')                                            # relief de 30° tout autour
    h = M.nuit(S, D.date(2026, 12, 13), codes=['GEM'], horizon=haut)
    assert h.pluies[0]['heures'] < a.pluies[0]['heures'] - 0.5 and h.pluies[0]['attendu'] < a.pluies[0]['attendu']
    assert not (h.pluies[0]['utile'] & (h.pluies[0]['h'] < 30)).any()
    ca = next(e['t'] for e in a.lune_evenements if e['type'] == 'coucher')
    cb = next(e['t'] for e in b.lune_evenements if e['type'] == 'coucher')
    assert cb < ca
    plat = R.Horizon(np.array([0.0]), np.array([0.0]), 'manuel')
    c = M.nuit(S, D.date(2026, 12, 13), codes=['GEM'], horizon=plat)
    assert c.pluies[0]['attendu'] == pytest.approx(a.pluies[0]['attendu'])


@pytest.mark.parametrize('c', SAGE['nuits'], ids=lambda c: c['cle'])
def test_champs_bloc_par_bloc_comme_sage(c):
    N = _nuit(c)
    B = M.champs_nuit(N, 'GEM', eviter=c['eviter'], autres=c['autres'])
    assert len(B) == len(c['blocs'])
    for b, s in zip(B, c['blocs']):
        assert (b['i'], b['j']) == (s['i'], s['j'])
        assert abs((b['alpha'] - s['alpha'] + 180) % 360 - 180) < 0.05 and abs(b['delta'] - s['delta']) < 0.05
        assert abs(b['h0'] - s['h0']) < 0.05 and abs(b['h1'] - s['h1']) < 0.05
        assert b['note'] == pytest.approx(s['note'], abs=0.05)
        assert 30 <= b['sep_radiant'] <= 40 and 48 <= b['h1'] <= 72.5
        assert b['alpha10'] % 10 == 0 and b['delta10'] % 10 == 0 and b['repere']['fr'] and b['sep_repere'] < 30


def test_champs_evitent_la_lueur():
    S = P.Site(48.8366, 2.336, 67.0, 'Paris')
    N = M.nuit(S, D.date(2026, 12, 13), codes=['GEM'])
    for b in M.champs_nuit(N, 'GEM', eviter=[(0.0, 359.9)]):
        assert b['note'] <= -M.LUEUR_PENALITE + 1e-9                    # tout le ciel « à éviter » : pénalité partout
    sud = M.champs_nuit(N, 'GEM', eviter=[(90.0, 270.0)])
    assert all(not (90 < b['az0'] < 270) for b in sud[1:])


@pytest.mark.parametrize('c', SAGE['nuits'], ids=lambda c: c['cle'])
def test_tableau_horaire_comme_sage(c):
    N = _nuit(c)
    B = M.champs_nuit(N, 'GEM', eviter=c['eviter'], autres=c['autres'])
    TH = M.tableau_horaire(N, 'GEM', B)
    assert [x['t'] for x in TH] == [_t(s['t']) for s in c['horaire']]
    for x, s in zip(TH, c['horaire']):
        assert abs(x['h'] - s['h']) < 0.05 and abs((x['az'] - s['az'] + 180) % 360 - 180) < 0.1
        assert x['zhr'] == pytest.approx(s['zhr'], rel=0.01) and x['relief'] == pytest.approx(s['relief'], abs=0.05)
        assert abs(x['lune_h'] - s['lune_h']) < 0.3
        assert [n for n, _ in x['champs_lm']] == s['champs_lm']
        if x['taux'] is not None:
            assert x['taux'] == pytest.approx(s['taux'], rel=0.01, abs=0.1)
        else:
            assert s['h'] < s['relief']
    assert any(x['bloc'] is not None for x in TH)
    txt = M.csv_horaire(TH, B)
    assert txt.count('\n') == len(TH) + 1 and txt.startswith('heure;h_radiant_deg')


def test_performances():
    """Chaque opération du planificateur en moins de 100 ms (nuit avec relief, champs, tableau horaire, LM)."""
    S = P.Site(REL['lat'], REL['lon'], REL['z0'], 'Chamonix')
    M.nuit(S, D.date(2026, 12, 12), horizon=H_CHAMONIX)                # premier appel : données et éphémérides
    for f in (lambda: M.nuit(S, D.date(2026, 12, 13), lm=6.2, horizon=H_CHAMONIX),):
        t = time.perf_counter()
        N = f()
        assert time.perf_counter() - t < 0.1
    for f in (lambda: M.champs_nuit(N, 'GEM'), lambda: M.tableau_horaire(N, 'GEM'),
              lambda: M.lm_determination([(2, 12), (17, 9), (18, 15)]), lambda: R.depuis_mnt(REL['z0'], REL['z'])):
        f()
        t = time.perf_counter()
        f()
        assert time.perf_counter() - t < 0.1


# ================================================================================================= magnitude limite
def test_donnees_lm_imo():
    d = M.donnees_lm()
    assert len(d['champs']) == 30 and set(d['tables']) == {str(n) for n in range(1, 31)}
    assert 'LM_Tables.pdf' in d['source']['tables'] and 'BSC' in d['source']['coordonnees'] or 'Bright Star' in d['source']['coordonnees']
    for n, x in SAGE['centres_lm'].items():
        c = d['champs'][int(n) - 1]
        assert abs(c['centre'][0] - x[0]) < 0.01 and abs(c['centre'][1] - x[1]) < 0.01
    centre4 = d['champs'][3]['centre']
    assert (round(centre4[0], 1), round(centre4[1], 1)) == (110.2, 28.5)          # fiche de campagne [4.1]
    for c, t in d['tables'].items():
        assert t[-1] == SAGE['lm']['derniers'][c]
        ns, lms = [x[0] for x in t], [x[1] for x in t]
        assert ns == sorted(ns) and lms == sorted(lms) and ns[0] == 1
    # longueurs lues dans le PDF (colonnes complètes, au-delà de N = 22)
    assert [d['tables'][c][-1][0] for c in ('4', '19', '23', '26')] == [29, 20, 17, 106]


def test_conversion_comptage_lm_comme_sage():
    L = SAGE['lm']
    vals = [M.lm_comptage(c, n)['lm'] for c, n in L['exemple']]
    assert vals == pytest.approx(L['valeurs'])
    r = M.lm_determination(L['exemple'])
    assert r['lm'] == pytest.approx(L['retenue'], abs=1e-12) and 'mt_lm_alerte_aberrant' in r['alertes']
    assert [v['garde'] for v in r['valeurs']] == [True, False, True]
    assert M.lm_comptage(2, 4)['saut'] and M.lm_comptage(2, 5)['lm'] - M.lm_comptage(2, 4)['lm'] == pytest.approx(L['saut_2_4'])
    for cle, v in L['trous'].items():
        c, n = (int(x) for x in cle.split(':'))
        assert M.lm_comptage(c, n)['lm'] == pytest.approx(v)
    assert M.lm_comptage(19, 25)['au_dela'] and M.lm_comptage(19, 25)['lm'] == 7.49
    with pytest.raises(ValueError):
        M.lm_comptage(31, 5)
    assert M.lm_ponderee([(_t('2026-12-14T00:00Z'), 6.1), (_t('2026-12-14T00:40Z'), 5.8)], _t('2026-12-14T00:00Z'),
                         _t('2026-12-14T01:15Z')) == pytest.approx(L['ponderee'])
    s = M.lm_determination([(2, 4), (18, 15)])                             # valeur « saut » écartée
    assert s['lm'] == M.lm_comptage(18, 15)['lm'] and 'mt_lm_alerte_saut' in s['alertes']
    assert 'mt_lm_alerte_un_champ' in M.lm_determination([(4, 10)])['alertes']


def test_champs_lm_visibles():
    c = SAGE['nuits'][0]
    N = _nuit(c)
    t = _t(c['horaire'][0]['t'])
    i = int(round((t - N.debut).total_seconds() / N.pas_s))
    v = M.champs_lm_visibles(N, i, 6.2)
    assert [n for n, _ in v] == c['horaire'][0]['champs_lm'] and all(h > 40 for _, h in v)
    assert 14 in [n for n, _ in M.champs_lm_visibles(N, i, 5.5)] or 14 not in [n for n, _ in M.champs_lm_visibles(N, i, 7)]


# ================================================================================================= séance IMO
@pytest.mark.parametrize('s', SAGE['seances'], ids=lambda s: s['cle'])
def test_seance_imo_comme_sage(s):
    site = P.Site(REL['lat'], REL['lon'], REL['z0'], 'Chamonix')
    reps = [M.Repere(_t('%sT%s:00Z' % (s['jour'], r[0])), r[1], r[2], r[3], {'GEM': r[4], 'SPO': r[5]},
                     {'GEM': {int(k): v for k, v in r[6].items()}} if r[6] else {}) for r in s['reperes']]
    I = M.seance_imo(site, reps, ['GEM', 'SPO'])
    assert [(x['debut'].strftime('%H:%M'), x['fin'].strftime('%H:%M')) for x in I] == \
        [(x['debut'], x['fin']) for x in s['intervalles']]
    for x, o in zip(I, s['intervalles']):
        g = x['pluies']['GEM']
        assert x['t_eff'] == pytest.approx(o['t_eff'], abs=1e-12) and x['k'] == pytest.approx(o['k'], abs=1e-12)
        assert x['f'] == pytest.approx(o['f'], abs=1e-12) and x['lm'] == pytest.approx(o['lm'], abs=1e-12)
        assert g['n'] == o['n_gem'] and x['pluies']['SPO']['n'] == o['n_spo']
        assert abs(g['h'] - o['h']) < 0.03 and g['zhr'] == pytest.approx(o['zhr'], rel=2e-3)
        assert (g['err'] is None) == (o['err'] is None)
        assert g['mags_ok'] and (o['mags_total'] is None or g['mags_total'] == o['mags_total'])
        assert ('mt_s_alerte_k' in x['alertes']) == (x['k'] > 0.2)
    txt = M.texte_imo(site, I, ['GEM', 'SPO'], 'XXXYY')
    assert txt.count('\n') == 7 + len(I) + 1 + sum(1 for x in I if x['pluies']['GEM']['mags'])
    assert 'GEM (1' in txt and ';C;' in txt


def test_seance_magnitudes_et_cas_limites():
    site = P.Site(48.8366, 2.336, 67.0, 'Paris')
    t = _t('2026-12-14T01:00Z')
    reps = [M.Repere(t, lm=6.0), M.Repere(t + D.timedelta(minutes=15), comptes={'GEM': 3},
                                          mags={'GEM': {2: 1.5, 3: 1}})]
    x = M.seance_imo(site, reps, ['GEM'])[0]
    assert not x['pluies']['GEM']['mags_ok']                              # 2,5 ≠ 3 et total non entier
    assert M.seance_imo(site, reps[:1], ['GEM']) == []
    # [6.4] à [6.8] de la fiche : F = 1,25 pour 20 % de nuages ; T_eff = 68 min ; ZHR 186,2 ± 37,2
    reps = [M.Repere(_t('2026-12-13T22:00Z'), lm=6.0), M.Repere(_t('2026-12-13T23:15Z'), 7, 20.0, None, {'GEM': 25})]
    x = M.seance_imo(site, reps, ['GEM'], duree_min=90)[0]
    assert x['f'] == pytest.approx(1.25) and x['t_eff'] == pytest.approx(68 / 60) and 'mt_s_alerte_k' not in x['alertes']
    r = M.reduction(25, 0.25, 6.0, 1.0, 2.6, 60.0)
    assert r['zhr'] == pytest.approx(186.2, abs=0.05) and r['err'] == pytest.approx(37.24, abs=0.01)


def test_sources_2026():
    s = M.sources()
    assert 'INFO(3-25)' in s['imo_2026'] and 'modèle' in s['modele']
    assert '261,5' in s['notes']['GEM']['fr'] and '15 min' in s['notes']['GEM']['fr']


# ================================================================================================= interface
@pytest.fixture
def qapp_planif(monkeypatch, tmp_path):
    import os
    monkeypatch.setenv('QT_QPA_PLATFORM', os.environ.get('QT_QPA_PLATFORM', 'offscreen'))
    monkeypatch.setenv('COUPOLE_SANS_RESEAU', '1')
    from coupole.core import config
    monkeypatch.setattr(config, 'dossier_cache', lambda: tmp_path)
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication(['coupole'])


def test_panneau_planificateur(qapp_planif, monkeypatch):
    """Relief (saisi, puis profil du terrain par un faux réseau), où regarder, heure par heure, exports, LM par
    comptage, lieux gardés, séance IMO : avec les vrais widgets."""
    from coupole.modules.td.gui_meteores import PanneauMeteores, lire_comptes, lire_mags_seance, lire_secteurs
    p = PanneauMeteores()
    p.e['nom'].setText('Chamonix')
    p.e['p'].setText('%.4f N, %.4f E' % (REL['lat'], REL['lon']))
    p.e['alt'].setText('%d' % REL['z0'])
    p.e_nuit.setText('2026-12-13')
    p.c_pluie.setCurrentIndex(p.c_pluie.findData('GEM'))
    p.c_relief.setChecked(True)
    p.e_relief.setText('')
    p.e_lueurs.setText('200-260')
    p.c_meteo.setChecked(False)
    p.calculer_nuit()
    assert p.relief_absent and 'relief' in p.d_nuit.toPlainText().lower()
    p.e_relief.setText('0:10 90:28 180:5 270:12')
    p.calculer_nuit()
    assert not p.relief_absent and p.N.horizon is not None and p.blocs and p.horaire
    txt = p.d_nuit.toPlainText()
    assert ('Où regarder' in txt or 'Where to look' in txt) and ('α ≈' in txt) and ('Heure par heure' in txt or 'Hour by hour' in txt)
    assert p.b_hcsv.isEnabled() and '<table' in p.page_nuit() and p.page_nuit().startswith('<!DOCTYPE html>')
    p.graphe.resize(600, 300)
    p.graphe.grab()
    # profil du terrain : faux réseau (relief de Chamonix enregistré), fil de fond, puis recalcul
    monkeypatch.setattr(R, 'obtenir', lambda lat, lon, progression=None, **k: (H_CHAMONIX, False))
    from coupole.core import config
    monkeypatch.setattr(config.reglages(), 'get', lambda cle, d=None: True if cle == 'services_en_ligne' else d)
    p.e_relief.setText('')

    def attendre_relief():
        fin = time.time() + 30
        while p._rl_arret is not None and time.time() < fin:
            qapp_planif.processEvents()
            time.sleep(0.01)
        qapp_planif.processEvents()
    p.telecharger_relief()
    assert p.b_relief.text() in ('Annuler', 'Cancel')     # pendant le téléchargement, le bouton annule
    attendre_relief()
    assert p.H_mnt is H_CHAMONIX and 'Copernicus' in p.l_relief.text() and p.N.horizon is H_CHAMONIX
    assert p.b_relief.text() in ('Profil du terrain', 'Terrain profile')
    # tuiles de terrain : fournisseur affiché ; puis un téléchargement annulé au bouton
    import dataclasses
    H_TUILES = dataclasses.replace(H_CHAMONIX, meta={'fournisseur': 'tuiles'})
    monkeypatch.setattr(R, 'obtenir', lambda lat, lon, progression=None, **k: (H_TUILES, False))
    p.telecharger_relief()
    attendre_relief()
    assert p.H_mnt is H_TUILES and 'AWS' in p.l_relief.text()

    def lent(lat, lon, progression=None, arret=None, **k):
        progression(2, 9)
        arret.wait(10)
        raise R.ReliefIndisponible('rl_err_annule')
    monkeypatch.setattr(R, 'obtenir', lent)
    p.telecharger_relief()
    time.sleep(0.05)
    p._relief_progression()
    assert '2' in p.l_relief.text() and '9' in p.l_relief.text()
    p.telecharger_relief()                                  # second clic : annuler
    attendre_relief()
    assert p.l_relief.text() in ('Profil du relief annulé.', 'Terrain profile cancelled.')
    monkeypatch.setattr(R, 'obtenir', lambda lat, lon, progression=None, **k: (H_CHAMONIX, False))
    p.telecharger_relief()
    attendre_relief()
    # magnitude limite par comptage
    p.e_lmc.setText('2:12 17:9 18:15')
    p.lm_par_comptage()
    assert p.s_lm.value() == pytest.approx(round(6.07, p.s_lm.decimals()))
    assert '6,07' in p.l_lmc.text() or '6.07' in p.l_lmc.text()
    # lieux gardés
    p.garder_lieu()
    assert any(x['nom'] == 'Chamonix' and x['lueurs'] == '200-260' for x in p.lieux)
    p.e['nom'].setText('autre')
    p.c_lieux.setCurrentIndex(p.c_lieux.findText('Chamonix'))
    p._lieu_choisi()
    assert p.e['nom'].text() == 'Chamonix'
    p.oublier_lieu()
    assert not any(x['nom'] == 'Chamonix' for x in p.lieux)
    # séance IMO
    p.vider_seance()
    for h, c, mg, lm in (('01:00', '', '', '6.1'), ('01:15', 'GEM:21 SPO:4', 'GEM 1:3 2:5.5 3:7.5 4:5', ''),
                         ('01:30', 'GEM:18 SPO:3', '', '6.0')):
        p.e_s['heure'].setText(h)
        p.e_s['comptes'].setText(c)
        p.e_s['mags'].setText(mg)
        p.e_s['lm'].setText(lm)
        p.ajouter_repere()
    assert len(p.seance) == 3 and p.t_seance.rowCount() == 3
    p.calculer_seance()
    assert len(p.intervalles) == 2 and p.b_s_csv.isEnabled() and 'ZHR' in p.d_seance.toPlainText()
    assert p.intervalles[0]['debut'] == D.datetime(2026, 12, 14, 1, 0, tzinfo=UTC)
    p.e_s['heure'].setText('25:00')
    p.ajouter_repere()
    assert len(p.seance) == 3 and p.l_etat.text()
    # lecteurs
    assert lire_secteurs('120-160 300-330') == [(120.0, 160.0), (300.0, 330.0)]
    assert lire_comptes('GEM:2 gem:3 SPO:1') == {'GEM': 5, 'SPO': 1}
    assert lire_mags_seance('GEM 1:3 2:5.5 ; SPO 3:4') == {'GEM': {1: 3.0, 2: 5.5}, 'SPO': {3: 4.0}}
    p.close()

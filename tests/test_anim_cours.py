"""Animations tirées des cours (propres à Coupole) : calculs comparés aux valeurs recalculées par SageMath
(outils/verif_anim/*_verif.sage → tests/*_sage.json), comportements de l'interface."""
import json
import math
import os
from pathlib import Path

import pytest

from coupole.modules.anim import diffraction as dif

ICI = Path(__file__).resolve().parent


def sage(nom):
    return json.loads((ICI / ('%s_sage.json' % nom)).read_text(encoding='utf-8'))


# ---------------------------------------------------------------- diffraction et pouvoir de résolution
def test_diffraction_constantes():
    s = sage('resolution')
    assert dif.V1 == pytest.approx(s['v1'], abs=1e-12)
    assert dif.RAYLEIGH == pytest.approx(s['rayleigh'], abs=1e-12)
    assert dif.FWHM_AIRY == pytest.approx(s['fwhm_airy'], abs=1e-12)


def test_diffraction_bessel():
    s = sage('resolution')
    for x, v in s['j1'].items():
        assert dif.j1(float(x)) == pytest.approx(v, abs=2e-8), x
        assert dif.j1(-float(x)) == pytest.approx(-v, abs=2e-8), x
    for x, v in s['i0e'].items():
        assert dif.i0e(float(x)) == pytest.approx(v, rel=2e-6), x


def test_diffraction_zeros_et_anneau():
    s = sage('resolution')
    assert dif.premier_zero(0.0) == pytest.approx(s['v1'], abs=1e-6)
    for e, v in s['zeros'].items():
        assert dif.premier_zero(float(e)) == pytest.approx(v, abs=1e-6), e
    # éclat du premier anneau : 1,75 % du centre
    vm = max(dif.airy(dif.V1 + k * 0.001) for k in range(3200))
    assert vm == pytest.approx(s['anneau1'], rel=1e-4)


def test_diffraction_rayleigh_et_instruments():
    s = sage('resolution')
    for k, d, _ in dif.INSTRUMENTS:
        assert dif.rayleigh_arcsec(d, 550.0) == pytest.approx(s['instruments'][k], rel=1e-9), k
    for cle, v in s['turbulence'].items():
        seeing, lam = cle.split('_')
        assert dif.diametre_turbulence(float(seeing), float(lam)) == pytest.approx(v, rel=1e-9)
    pr = dif.Profil(0.2, 550.0)
    theta = dif.rayleigh_arcsec(0.2, 550.0)
    assert pr.t1 == pytest.approx(theta, rel=1e-6)
    assert dif.creux_milieu(pr, theta) / 100.0 == pytest.approx(s['creux_rayleigh'], abs=2e-3)
    fw = dif.largeur_mi_hauteur(pr) / (550e-9 / 0.2 * dif.SEC_PAR_RAD)
    assert fw == pytest.approx(s['fwhm_airy'], abs=2e-3)


def test_diffraction_pose_longue():
    s = sage('resolution')
    pr = dif.Profil(0.2, 550.0, 0.0, 0.3)
    assert pr.mode == 'convolution'
    for r, v in s['pose_longue'].items():
        assert pr.valeur(float(r)) == pytest.approx(v, abs=3e-3), r
    # turbulence forte : gaussienne de largeur quadratique
    g = dif.Profil(8.2, 550.0, 0.14, 0.8)
    assert g.mode == 'gauss'
    attendu = math.hypot(0.8, dif.FWHM_AIRY * 550e-9 / 8.2 * dif.SEC_PAR_RAD)
    assert dif.largeur_mi_hauteur(g) == pytest.approx(attendu, rel=5e-3)


def test_diffraction_coupe_et_verdict():
    pr = dif.Profil(0.2, 550.0)
    th = dif.rayleigh_arcsec(0.2, 550.0)
    assert dif.coupe(pr, 0.5 * th)['creux'] is None                  # un seul sommet
    assert dif.coupe(pr, 3 * th)['creux'] < 1.0                       # bien séparées : creux noir
    assert dif.verdict(2 * th, 0.2, 550.0, 0.0) == 'separees'
    assert dif.verdict(th, 0.2, 550.0, 0.0) == 'limite'
    assert dif.verdict(0.5 * th, 0.2, 550.0, 0.0) == 'confondues'
    assert dif.verdict(2 * th, 0.2, 550.0, 3.0) == 'confondues'      # la turbulence décide


def test_resolution_interface(app_qt):
    from coupole.modules.anim.animations.resolution import Resolution
    a = Resolution()
    a.resize(900, 640)
    a.instrument.setCurrentIndex(a.instrument.findData('hubble'))
    assert a.diametre.value() == pytest.approx(240.0) and a.obstruction.value() == pytest.approx(0.33)
    a.diametre.setValue(30.0)                                           # réglage libre ensuite
    assert a.instrument.currentData() == 'hubble' and a.diametre.value() == pytest.approx(30.0)
    v = dict(a.valeurs())
    assert 'Premier anneau noir' in v and '1,22 λ / D' in v
    for s in (0.0, 0.5, 3.0):
        a.seeing.setValue(s)
        assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- les éléments d'une orbite
def test_orbite_periodes_et_vitesses():
    from coupole.modules.anim import elements_orbitaux as eo
    s = sage('elements_orbite')
    for k, (a, e, i, om, w) in eo.ORBITES.items():
        assert eo.periode_s(a) == pytest.approx(s['periodes'][k], rel=1e-12), k
        vp, va = s['vitesses'][k]
        assert eo.vitesse(a * (1 - e), a) == pytest.approx(vp, rel=1e-12)
        assert eo.vitesse(a * (1 + e), a) == pytest.approx(va, rel=1e-12)
    assert eo.demi_grand_axe_de_periode(eo.JOUR_SIDERAL_S) == pytest.approx(s['a_geo'], rel=1e-12)
    assert eo.demi_grand_axe_de_periode(eo.JOUR_SIDERAL_S / 2) == pytest.approx(s['a_molniya'], rel=1e-12)
    # les orbites types sont bien ce qu'elles disent
    assert eo.genre_orbite(*eo.ORBITES['geo'][:3]) == 'geostationnaire'
    assert abs(eo.ORBITES['geo'][0] - s['a_geo']) < 1.0 and abs(eo.ORBITES['molniya'][0] - s['a_molniya']) < 1.0
    assert eo.genre_orbite(*eo.ORBITES['polaire'][:3]) == 'polaire'
    assert eo.genre_orbite(6000.0, 0.0, 10.0) == 'heurte'


def test_orbite_position_vitesse_trace():
    from coupole.modules.anim import elements_orbitaux as eo
    for c in sage('elements_orbite')['cas']:
        a, e, i, om, w, m = c['el']
        st = eo.etat(a, e, i, om, w, m)
        assert st['E'] == pytest.approx(c['E'], abs=1e-9)
        assert st['nu'] == pytest.approx(c['nu'], abs=1e-9)
        assert st['r'] == pytest.approx(c['r'], rel=1e-12)
        assert st['v'] == pytest.approx(c['v'], rel=1e-12)
        assert st['pos'] == pytest.approx(c['pos'], abs=1e-7)
        assert st['vit'] == pytest.approx(c['vit'], abs=1e-10)
        assert math.sqrt(sum(x * x for x in st['vit'])) == pytest.approx(c['norme_vit'], rel=1e-12)
        lat, lon = eo.sous_satellite(st['pos'], c['t'])
        assert lat == pytest.approx(c['lat'], abs=1e-9) and lon == pytest.approx(c['lon'], abs=1e-9)


def test_orbite_interface(app_qt):
    from coupole.modules.anim.animations.elements_orbite import ElementsOrbite
    a = ElementsOrbite()
    a.resize(900, 640)
    a.orbite.setCurrentIndex(a.orbite.findData('molniya'))
    assert a.e.value() == pytest.approx(0.74) and a.i.value() == pytest.approx(63.4) and a.w.value() == pytest.approx(270.0)
    v = dict(a.valeurs())
    assert v['Période T'] == '11 h 58 min'
    a.orbite.setCurrentIndex(a.orbite.findData('geo'))
    assert 'géostationnaire' in dict(a.valeurs())['Orbite']
    for _ in range(30):
        a.pas(0.2)
    for trace in (True, False):
        a.c_trace.setChecked(trace)
        assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- le transfert de Hohmann
def test_hohmann_bilans():
    from coupole.modules.anim import hohmann_meca as hm
    s = sage('hohmann')
    for k, (mu, r1, r2, *_r) in hm.SCENARIOS.items():
        b = hm.bilan(mu, r1, r2)
        for x in ('v1', 'v2', 'vd', 'va', 'dv1', 'dv2', 'dv', 't', 'phase', 'synodique'):
            assert b[x] == pytest.approx(s[k][x], rel=1e-11, abs=1e-12), (k, x)
        for f, (r, ang) in s[k]['position'].items():
            rr, aa = hm.position_transfert(b, r1, r2, 0.0, b['t'] * float(f))
            assert rr == pytest.approx(r, rel=1e-11), (k, f)
            assert math.remainder(aa - ang, 2 * math.pi) == pytest.approx(0.0, abs=1e-9), (k, f)
        # au bout de la demi-ellipse : r₂, à l'opposé du départ ; partir à l'angle de phase = rendez-vous
        rr, aa = hm.position_transfert(b, r1, r2, 0.3, b['t'])
        assert rr == pytest.approx(r2, rel=1e-9) and math.remainder(aa - 0.3 - math.pi, 2 * math.pi) == pytest.approx(0, abs=1e-7)
        assert hm.ecart_rendez_vous(b, b['phase']) == pytest.approx(0.0, abs=1e-9)
        assert hm.attente_fenetre(b, b['phase']) == pytest.approx(0.0, abs=1e-6 * b['synodique']) or \
            hm.attente_fenetre(b, b['phase']) == pytest.approx(b['synodique'], rel=1e-6)


def test_hohmann_interface(app_qt):
    from coupole.modules.anim.animations.hohmann import Hohmann
    a = Hohmann()
    a.resize(900, 640)
    a.scenario.setCurrentIndex(a.scenario.findData('terre_mars'))
    a.c_auto.setChecked(True)
    for _ in range(120):                              # attente, départ à la fenêtre, transfert, arrivée
        a.pas(0.1)
    assert a.etape() == 'arrive' and abs(a.ecart()) < 0.5
    assert 'rendez-vous réussi' in dict(a.valeurs())['Vaisseau']
    a.recommencer()
    a.c_auto.setChecked(False)
    a.lancer()                                        # départ immédiat : la cible n'y est pas
    for _ in range(70):
        a.pas(0.1)
    assert a.etape() == 'arrive' and abs(a.ecart()) > 2
    for k in ('leo_geo', 'terre_venus', 'terre_lune'):
        a.scenario.setCurrentIndex(a.scenario.findData(k))
        assert a.etape() == 'attente' and not a.image(640, 420).isNull()


# ---------------------------------------------------------------- étoiles filantes et radiant
def test_radiant_hauteur_et_taux():
    from coupole.modules.anim import meteores as me
    s = sage('radiant')
    for c in s['cas']:
        az, h = me.hauteur_radiant(c['essaim'], c['heure'], c['lat'])
        # (temps sidéral en double précision : jour julien ≈ 2,46 × 10⁶, d'où quelques 10⁻⁸ degré)
        assert h == pytest.approx(c['h'], abs=1e-6), c
        assert math.remainder(az - c['az'], 360.0) == pytest.approx(0.0, abs=1e-6), c
        assert me.taux_horaire(c['essaim'], h, c['mlim']) == pytest.approx(c['hr'], rel=1e-7, abs=1e-9), c
    for k, hc in s['culmination'].items():
        assert me.culmination(k, 45.0)[0] == pytest.approx(hc, abs=1e-8)
        # à l'heure de culmination, le radiant est au méridien, à 90° − |φ − δ|
        az, h = me.hauteur_radiant(k, hc if hc >= 12 else hc + 24, 45.0)
        assert h == pytest.approx(90.0 - abs(45.0 - me.ESSAIMS[k][3]), abs=1e-6)


def test_radiant_traînees_vers_le_radiant():
    """Toute traînée est sur un grand cercle qui passe par le radiant et s'en éloigne ; plus courte près de lui."""
    from coupole.modules.anim import meteores as me
    g = me.Aleatoire(7)
    az_r, h_r = 40.0, 55.0
    rad = me.vers_horizon(az_r, h_r)
    n = 0
    for _ in range(400):
        t = me.trainee(g, az_r, h_r)
        if t is None or t[4] < 1.5:
            continue
        n += 1
        p, q = me.vers_horizon(t[0], t[1]), me.vers_horizon(t[2], t[3])
        nrm = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
        assert abs(sum(a * b for a, b in zip(nrm, rad))) < 1e-9          # radiant dans le plan du grand cercle
        dist = lambda v: math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(v, rad))))))
        assert dist(q) > dist(p)                                          # s'éloigne du radiant
        lg = math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(p, q))))))
        assert lg <= 25.0 * 1.2 * math.sin(math.radians(t[4])) + 1e-9
    assert n > 150
    # générateur identique au web (Park et Miller) : premiers tirages connus
    g = me.Aleatoire(1)
    assert [round(g() * 2147483647) for _ in range(3)] == [16807, 282475249, 1622650073]


def test_radiant_interface(app_qt):
    from coupole.modules.anim.animations.radiant import Radiant
    a = Radiant()
    a.resize(900, 640)
    a.essaim.setCurrentIndex(a.essaim.findData('perseides'))
    a.lat.setValue(45.0)
    a.heure.setValue(23.0)
    v = dict(a.valeurs())
    assert v['Le radiant culmine'].startswith('5 h 4')
    for _ in range(200):
        a.pas(0.1)
    assert 18.0 <= a.heure.value() <= 30.0 and a.filantes
    a.lat.setValue(-55.0)                              # Perséides invisibles de l'hémisphère sud profond
    assert dict(a.valeurs())['Hauteur du radiant'].startswith('sous')
    assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- interférences et interférométrie
def test_interferometrie_instruments():
    from coupole.modules.anim import interferometrie as itf
    s = sage('interferometrie')
    for k, b, d in itf.INSTRUMENTS:
        for lam, v in s['instruments'][k].items():
            assert itf.interfrange_mas(b, float(lam)) == pytest.approx(v['frange'], rel=1e-12), k
            assert itf.resolution_mas(d, float(lam)) == pytest.approx(v['seul'], rel=1e-12), k


def test_interferometrie_visibilites():
    from coupole.modules.anim import interferometrie as itf
    s = sage('interferometrie')
    for c in s['disque']:
        v = itf.visibilite_complexe('disque', c['theta'], c['b'], c['lam'])
        assert v.real == pytest.approx(c['v'], abs=2e-8), c
        assert v.imag == 0.0
    assert itf.base_premier_zero('disque', 47.0, 575.0) == pytest.approx(s['zero_betelgeuse_575'], rel=1e-12)
    assert itf.base_premier_zero('disque', 6.0, 2200.0) == pytest.approx(s['zero_sirius_2200'], rel=1e-12)
    assert abs(itf.visibilite_complexe('disque', 47.0, s['zero_betelgeuse_575'], 575.0)) < 1e-7
    for c in s['couple']:
        r = 10 ** (-0.4 * c['dm'])
        v = itf.visibilite_complexe('couple', c['rho'], c['b'], c['lam'], r)
        assert v.real == pytest.approx(c['re'], abs=1e-12) and v.imag == pytest.approx(c['im'], abs=1e-12), c
        assert itf.base_premier_zero('couple', c['rho'], c['lam'], r) == pytest.approx(c['b_min'], rel=1e-12)
        assert itf.visibilite('couple', c['rho'], c['b_min'], c['lam'], r) == pytest.approx(c['v_min'], abs=1e-12)
    assert itf.visibilite('point', 0.0, 300.0, 550.0) == 1.0
    assert itf.base_premier_zero('point', 0.0, 550.0) is None


def test_interferometrie_intensite():
    from coupole.modules.anim import interferometrie as itf
    s = sage('interferometrie')
    for c in s['intensite']:
        v = itf.visibilite_complexe(c['genre'], c['taille'], c['b'], c['lam'])
        assert itf.intensite(c['alpha'], c['b'], c['d'], c['lam'], v) == pytest.approx(c['i'], abs=3e-8), c
    # franges d'un point : au centre 1, au premier minimum (α = λ / 2B) presque 0
    b, lam = 130.0, 2200.0
    assert itf.intensite(0.0, b, 8.2, lam, 1 + 0j) == pytest.approx(1.0)
    assert itf.intensite(itf.interfrange_mas(b, lam) / 2, b, 8.2, lam, 1 + 0j) < 1e-2
    # au-delà du premier zéro, les franges d'un disque sont retournées : minimum au centre
    v = itf.visibilite_complexe('disque', 5.0, 150.0, 2200.0)
    assert v.real < 0
    assert itf.intensite(0.0, 150.0, 8.2, 2200.0, v) < itf.intensite(itf.interfrange_mas(150.0, 2200.0) / 2, 150.0,
                                                                     8.2, 2200.0, v)
    xs, ys, demi = itf.coupe(130.0, 8.2, 2200.0, 1 + 0j)
    assert demi == pytest.approx(6 * itf.interfrange_mas(130.0, 2200.0)) and len(xs) == len(ys) == 401


def test_interferometrie_verdict():
    from coupole.modules.anim import interferometrie as itf
    assert itf.verdict('point', 0.0, 8.2, 2200.0, 1.0) == 'v_ponctuelle'
    assert itf.verdict('disque', 100.0, 8.2, 2200.0, 0.0) == 'v_seul'           # 100 mas > 67 mas
    assert itf.verdict('disque', 5.0, 8.2, 2200.0, 0.1) == 'v_interferometre'
    assert itf.verdict('disque', 0.2, 8.2, 2200.0, 0.99) == 'v_non_resolue'


def test_interferometrie_interface(app_qt):
    from coupole.modules.anim.animations.interferometrie import Interferometrie
    a = Interferometrie()
    a.resize(1000, 700)
    a.instrument.setCurrentIndex(a.instrument.findData('michelson'))
    assert a.base.value() == pytest.approx(6.1) and a.diametre.value() == pytest.approx(0.15)
    a.objet.setCurrentIndex(a.objet.findData('betelgeuse'))
    a.lam.setValue(575.0)
    v = dict(a.valeurs())
    assert v['Base du premier zéro 1,22 λ / θ'] == '3,08 m'
    assert v['Interfrange λ / B'] == '19 mas'
    a.base.setValue(3.08)
    assert dict(a.valeurs())['Visibilité V'].startswith('0,00')
    a.c_balayer.setChecked(True)
    b0, b1 = a.axe_bases()
    for _ in range(300):
        a.pas(0.1)
        assert b0 * 0.999 <= a.base.value() <= b1 * 1.2
    a.instrument.setCurrentIndex(a.instrument.findData('young'))
    assert 'Interfrange sur un écran à 1 m' in dict(a.valeurs())
    for o in ('point', 'couple', 'capella', 'sirius'):
        a.objet.setCurrentIndex(a.objet.findData(o))
        assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- occultation d'une étoile par un astéroïde
def test_occultation_vitesses_echelles():
    from coupole.modules.anim import occultation as oc
    s = sage('occultation')
    assert oc.V_TERRE == pytest.approx(s['v_terre'], rel=1e-14)
    for r, v in s['vitesse'].items():
        assert oc.vitesse_ombre(float(r)) == pytest.approx(v, rel=1e-13), r
    for k, v in s['fresnel'].items():
        lam, d = k.split('_')
        assert oc.fresnel_km(float(lam), float(d)) == pytest.approx(v, rel=1e-13), k
    for k, v in s['etoile'].items():
        th, d = k.split('_')
        assert oc.etoile_km(float(th), float(d)) == pytest.approx(v, rel=1e-13), k


def test_occultation_cordes_et_ajustement():
    from coupole.modules.anim import occultation as oc
    s = sage('occultation')
    for c, aj in zip(s['cordes'], s['ajustements']):
        el = oc.Ellipse(*c['el'])
        cs = oc.cordes(el, c['ys'])
        for (y, x1, x2), attendu in zip(cs, c['cordes']):
            if attendu is None:
                assert x1 is None, y
            else:
                assert (x1, x2) == pytest.approx(tuple(attendu), abs=1e-9), y
        sig = {0: 1.1, 1: 20.0, 2: 0.5, 3: 0.0}[s['cordes'].index(c)]
        br = oc.bruiter(cs, sig)
        for (y, x1, x2), attendu in zip(br, aj['bruitees']):
            if attendu is not None:
                assert (x1, x2) == pytest.approx(tuple(attendu), abs=1e-9), y
        f = oc.ajuster_ellipse([(x, y) for y, x1, x2 in br if x1 is not None for x in (x1, x2)])
        if aj.get('aucun'):
            assert f is None
            continue
        assert f[:4] == pytest.approx((aj['x0'], aj['y0'], aj['a'], aj['b']), rel=1e-7, abs=1e-7)
        assert math.remainder(f[4] - aj['psi'], 180.0) == pytest.approx(0.0, abs=1e-5)


def test_occultation_corde_duree_et_fraction():
    from coupole.modules.anim import occultation as oc
    el = oc.Ellipse(50.0, 50.0, 0.0)
    x1, x2 = el.corde(0.0)
    assert (x1, x2) == pytest.approx((-50.0, 50.0))
    assert el.corde(50.0001) is None
    # étoile ponctuelle : tout ou rien ; étoile projetée plus grande que l'astéroïde : jamais entièrement cachée
    assert oc.fraction_cachee(el, 0.0, 0.0, 0.0) == 1.0 and oc.fraction_cachee(el, 60.0, 0.0, 0.0) == 0.0
    f = oc.fraction_cachee(el, 0.0, 0.0, 100.0)
    assert 0.2 < f < 0.3                                            # (50/100)² = 25 % du disque
    assert len(oc.GRILLE) > 150
    assert oc.stations(3, 10.0) == [-10.0, 0.0, 10.0]
    # trop peu de cordes : pas d'ellipse
    assert oc.ajuster_ellipse([(1.0, 0.0), (-1.0, 0.0), (0.5, 1.0), (-0.5, 1.0)]) is None


def test_occultation_interface(app_qt):
    from coupole.modules.anim.animations.occultation import Occultation
    a = Occultation()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Vitesse de l’ombre (à l’opposition)'] == '10,95 km·s⁻¹'
    assert v['Observateurs qui voient l’étoile disparaître'] == '6 sur 7'
    a.objet.setCurrentIndex(a.objet.findData('eris'))
    assert a.diametre.value() == pytest.approx(2326.0)
    assert dict(a.valeurs())['Vitesse de l’ombre (à l’opposition)'] == '26,74 km·s⁻¹'
    a.n_stations.setValue(2)
    assert dict(a.valeurs())['Ellipse ajustée 2a × 2b'] == 'il faut au moins trois cordes'
    a.etoile.setValue(50.0)
    a.objet.setCurrentIndex(a.objet.findData('troyen'))
    assert 'progressive' in dict(a.valeurs())['Étoile projetée à la distance de l’astéroïde']
    tm = a.t_max()
    for _ in range(120):
        a.pas(0.1)
        assert -tm - 1e-9 <= a.instant() <= tm + 1e-9
    assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- le mécanisme de Kozai-Lidov
def test_kozai_constantes_et_tk():
    from coupole.modules.anim import kozai as kz
    s = sage('kozai')
    assert s['hamiltonien'] and s['vectoriel']
    assert kz.I_CRITIQUE == pytest.approx(s['i_critique'], abs=1e-12)
    for i0, em in s['e_max'].items():
        assert kz.e_max_circulaire(float(i0)) == pytest.approx(em, abs=1e-12)
        assert kz.i_a_e(kz.constante_c(0.0, float(i0)), em) == pytest.approx(s['i_au_max'][i0], abs=1e-8)
    assert kz.e_max_circulaire(30.0) == 0.0
    for k, m, ap, per in kz.SYSTEMES:
        assert kz.t_kozai_ans(m, ap, per) == pytest.approx(s['t_k'][k], rel=1e-12), k


def test_kozai_integration_contre_sage():
    from coupole.modules.anim import kozai as kz
    s = sage('kozai')
    for c in s['etats']:
        ev, jv = kz.vecteurs(c['e0'], c['i0'], c['w0'])
        tau = 0.0
        for tt in ('3', '7.5'):
            ev, jv = kz.integrer(ev, jv, float(tt) - tau)
            tau = float(tt)
            assert ev + jv == pytest.approx(c['etats'][tt], abs=2e-9), (c, tt)
        # C et l'énergie conservés
        e, i, w, _ = kz.elements(ev, jv)
        assert kz.constante_c(e, i) == pytest.approx(kz.constante_c(c['e0'], c['i0']), abs=1e-10)
        assert kz.energie(e, i, w) == pytest.approx(kz.energie(c['e0'], c['i0'], c['w0']), abs=1e-9)


def test_kozai_elements_aller_retour():
    from coupole.modules.anim import kozai as kz
    for e, i, w, o in ((0.3, 63.0, 40.0, 10.0), (0.6, 52.0, 230.0, -120.0), (0.01, 85.0, 359.0, 0.0)):
        e2, i2, w2, o2 = kz.elements(*kz.vecteurs(e, i, w, o))
        assert (e2, i2) == pytest.approx((e, i), abs=1e-12)
        assert math.remainder(w2 - w, 360.0) == pytest.approx(0.0, abs=1e-9)
        assert math.remainder(o2 - o, 360.0) == pytest.approx(0.0, abs=1e-9)


def test_kozai_interface_periode(app_qt):
    from coupole.modules.anim.animations.kozai import Kozai
    s = sage('kozai')
    a = Kozai()
    a.resize(1000, 700)
    a.i0.setValue(65.0)
    a.e0.setValue(0.05)
    a.w0.setValue(0.0)
    a.recommencer()
    for _ in range(140):                                  # 0,1 s × 2 t_K/s : 28 t_K
        a.pas(0.1)
    m = s['maxima']['0.05_65_0']
    # instant du maximum interpolé linéairement entre deux images (pas de 0,2 t_K ici) : à 3 × 10⁻³ près
    assert a.maxima[0] == pytest.approx(m[0], abs=3e-3) and a.maxima[1] == pytest.approx(m[1], abs=3e-3)
    v = dict(a.valeurs())
    assert v['Période des oscillations'].startswith('5,03 tₖ')
    assert v['e maximale atteinte'].startswith('0,83')
    assert v['Inclinaison critique arccos √(3/5)'] == '39,23°'
    a.i0.setValue(30.0)                                   # sous l'inclinaison critique : e reste petite
    assert a.tau == 0.0
    for _ in range(50):
        a.pas(0.1)
    assert a.e_max < 0.1
    assert not a.image(640, 420).isNull()


# ---------------------------------------------------------------- les points de Lagrange
def test_lagrange_points_et_constantes():
    from coupole.modules.anim import lagrange as lg
    s = sage('lagrange')
    assert lg.MU_ROUTH == pytest.approx(s['mu_routh'], abs=1e-15)
    for k, mu, _ in lg.SYSTEMES:
        c = s['systemes'][k]
        assert mu == pytest.approx(c['mu'], rel=1e-14), k
        L = lg.points_lagrange(mu)
        for n, (x, y) in L.items():
            assert (x, y) == pytest.approx(tuple(c['L'][n]), abs=1e-12), (k, n)
            assert lg.jacobi(mu, x, y, 0.0, 0.0) == pytest.approx(c['C'][n], abs=1e-11), (k, n)
            gx, gy = lg.gradient(mu, x, y)
            assert abs(gx) < 1e-9 and abs(gy) < 1e-9, (k, n)          # vrais équilibres
        assert lg.rayon_hill(mu) == pytest.approx(c['hill'], rel=1e-13)
        assert (mu < lg.MU_ROUTH) == c['L4_stable'], k


def test_lagrange_trajectoires_contre_sage():
    from coupole.modules.anim import lagrange as lg
    s = sage('lagrange')
    mu = lg.SYSTEMES[2][1]
    for cas, delta in (('tetard', 0.005), ('fer_a_cheval', 0.01)):
        st = lg.depart(mu, cas, delta)
        c0 = lg.jacobi(mu, *st)
        t = 0.0
        for tt in ('2', '6'):
            st, touche = lg.integrer(mu, st, float(tt) - t)
            t = float(tt)
            assert not touche
            assert st == pytest.approx(tuple(s['trajectoires'][cas][tt]), abs=1e-10), (cas, tt)
        assert lg.jacobi(mu, *st) == pytest.approx(c0, abs=1e-11)
    # régions selon C
    L = lg.points_lagrange(mu)
    cl = {k: lg.jacobi(mu, x, y, 0.0, 0.0) for k, (x, y) in L.items()}
    assert lg.regions(mu, cl['L1'] + 1e-6) == 'r_ferme'
    assert lg.regions(mu, (cl['L1'] + cl['L2']) / 2) == 'r_l1'
    assert lg.regions(mu, (cl['L2'] + cl['L3']) / 2) == 'r_l2'
    assert lg.regions(mu, (cl['L3'] + cl['L4']) / 2) == 'r_l3'
    assert lg.regions(mu, cl['L4'] - 1e-6) == 'r_partout'


def test_lagrange_interface(app_qt):
    from coupole.modules.anim.animations.lagrange import Lagrange
    a = Lagrange()
    a.resize(1000, 700)
    a.systeme.setCurrentIndex(a.systeme.findData('soleil_terre'))
    v = dict(a.valeurs())
    assert v['L2 : distance au petit astre'].endswith('1,51 millions de km')     # le JWST
    assert v['Rapport de masse μ'] == '3,040 × 10⁻⁶'
    a.systeme.setCurrentIndex(a.systeme.findData('soleil_jupiter'))
    a.cas.setCurrentIndex(a.cas.findData('fer_a_cheval'))
    assert a.delta.value() == pytest.approx(0.01)
    c0 = lg_c(a)
    for _ in range(40):
        a.pas(0.1)
    assert lg_c(a) == pytest.approx(c0, abs=1e-9) and len(a.trace) > 100
    assert dict(a.valeurs())['Son énergie lui permet d’aller'].startswith('aussi au-delà de L2')
    a.systeme.setCurrentIndex(a.systeme.findData('pluton_charon'))
    assert dict(a.valeurs())['L4 et L5'] == 'instables (μ > 0,0385)'
    a.cas.setCurrentIndex(a.cas.findData('l1'))
    for _ in range(80):
        a.pas(0.1)
    assert not a.image(640, 420).isNull()


def lg_c(a):
    from coupole.modules.anim import lagrange as lg
    return lg.jacobi(a.mu_a()[0], *a.s)


# ---------------------------------------------------------------- diagramme a–e (0.12.0)
def test_diagramme_ae_contre_sage():
    from coupole.modules.anim import diagramme_ae as ae
    s = sage('survols_impacts')
    for k, ref in s['ae'].items():
        a, e, i = {'sedna': (544.0, 0.86, 11.9)}.get(k) or [o[1:] for o in ae.OBJETS if o[0] == k][0]
        assert ae.perihelie(a, e) == pytest.approx(ref['q'], rel=1e-9), k
        assert ae.aphelie(a, e) == pytest.approx(ref['Q'], rel=1e-9), k
        assert ae.periode(a) == pytest.approx(ref['P'], rel=1e-9), k
        assert ae.tisserand(a, e, i) == pytest.approx(ref['T'], rel=1e-8, abs=1e-9), k
        assert ae.famille(a, e) == ref['famille'], k
    for pq, ref in s['resonances'].items():
        p, q = map(int, pq.split(':'))
        assert ae.resonance(p, q) == pytest.approx(ref, rel=1e-9)
    for cle, ref in s['kepler'].items():
        a, e, m = map(float, cle.split(','))
        x, y = ae.position(a, e, m)
        assert x == pytest.approx(ref[0], abs=1e-9) and y == pytest.approx(ref[1], abs=1e-9), cle


def test_diagramme_ae_familles_et_croisements():
    from coupole.modules.anim import diagramme_ae as ae
    assert ae.famille(0.741, 0.322) == 'atira' and ae.famille(0.922, 0.191) == 'aten'
    assert ae.famille(1.13, 0.204) == 'apollo' and ae.famille(1.46, 0.223) == 'amor'
    assert ae.famille(5.28, 0.0243) == 'troyen' and ae.famille(39.6, 0.252) == 'transneptunien'
    assert ae.croisees(1.13, 0.204) == ['terre'] and ae.croisees(17.9, 0.968)[-1] == 'neptune'
    assert ae.genre_tisserand(ae.tisserand(3.46, 0.641, 7.04)) == 'comete_jupiter'
    assert ae.genre_tisserand(ae.tisserand(17.9, 0.968, 162.0)) == 'comete_halley'


def test_diagramme_ae_interface(app_qt):
    from PyQt6.QtCore import QPointF
    from coupole.modules.anim.animations.diagramme_ae import DiagrammeAE
    a = DiagrammeAE()
    a.resize(1000, 700)
    a.objet.setCurrentIndex(a.objet.findData('apophis'))
    assert a.a.value() == pytest.approx(0.922) and a.e.value() == pytest.approx(0.191)
    v = dict(a.valeurs())
    assert v['Classe de l’orbite'].startswith('géocroiseur Aten') and v['Croise l’orbite de'] == 'Terre'
    assert not a.image(900, 560).isNull()
    ax = a._graphe
    assert a.presser(QPointF(ax.px(1.5), ax.py(0.5)), None)
    assert a.objet.currentData() == 'libre' and a.a.value() == pytest.approx(1.5, rel=0.02)
    assert dict(a.valeurs())['Classe de l’orbite'].startswith('géocroiseur Apollo')


# ---------------------------------------------------------------- assistance gravitationnelle (0.12.0)
def test_assistance_contre_integration_sage():
    from coupole.modules.anim import assistance as ga
    s = sage('survols_impacts')
    for cle, ref in s['survols'].items():
        pl, vinf, rp, ang, cote = cle.split(',')
        r = ga.survol(pl, float(vinf), float(rp), float(ang), cote == 'derriere')
        assert r['V'] == pytest.approx(ref['V'], rel=1e-9), cle
        assert r['delta'] == pytest.approx(ref['delta'], rel=1e-9), cle
        assert r['delta'] == pytest.approx(ref['delta_integre'], abs=1e-8), cle       # survol intégré par Sage
        assert r['u_out'][0] == pytest.approx(ref['u_out'][0], abs=1e-8), cle
        assert r['u_out'][1] == pytest.approx(ref['u_out'][1], abs=1e-8), cle
        assert r['gain'] == pytest.approx(ref['gain'], abs=1e-7), cle
        assert r['dv'] == pytest.approx(ref['dv'], rel=1e-9) and r['v_peri'] == pytest.approx(ref['v_peri'], rel=1e-9)
        for nom in ('orb_in', 'orb_out'):
            for k in ('a', 'e', 'q', 'Q'):
                if ref[nom][k] is None:
                    assert math.isinf(r[nom][k]), (cle, nom, k)
                else:
                    assert r[nom][k] == pytest.approx(ref[nom][k], rel=1e-8), (cle, nom, k)


def test_assistance_hyperbole():
    from coupole.modules.anim import assistance as ga
    gm, _, _ = ga.planete('jupiter')
    s = ga.survol('jupiter', 10.0, 5.0, 150.0, True)
    x, y = ga.hyperbole(s, gm, 0.0)
    assert math.hypot(x, y) == pytest.approx(s['r_p'], rel=1e-12)
    # loin du périastre, la direction du mouvement tend vers u_in (avant) et u_out (après)
    for f, u in ((-12.0, s['u_in']), (12.0, s['u_out'])):
        p0, p1 = ga.hyperbole(s, gm, f), ga.hyperbole(s, gm, f + 1e-3)
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        assert ((p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d) == pytest.approx(u, abs=1e-6)
    t = 3.0e4
    f = ga.anomalie(s, gm, t)
    a = s['r_p'] / (s['e'] - 1.0)
    assert s['e'] * math.sinh(f) - f == pytest.approx(math.sqrt(gm / a ** 3) * t, rel=1e-12)


def test_assistance_interface(app_qt):
    from coupole.modules.anim.animations.assistance import Assistance
    a = Assistance()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Gain'].startswith('+10,27') and v['Orbite après le survol'] == 'de 5,01 à 77,06 ua du Soleil'
    a.angle.setValue(90.0)                           # v∞ perpendiculaire : derrière accélère, devant freine
    assert dict(a.valeurs())['Gain'].startswith('+')
    a.cote.setCurrentIndex(a.cote.findData('devant'))
    assert dict(a.valeurs())['Gain'].startswith('−')
    a.planete.setCurrentIndex(a.planete.findData('venus'))
    for _ in range(30):
        a.pas(0.2)
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- cratère d'impact (0.12.0)
def test_cratere_contre_sage():
    from coupole.modules.anim import cratere as cr
    s = sage('survols_impacts')
    for cle, ref in s['crateres'].items():
        L, v, th, ri, rt = map(float, cle.split(','))
        c = cr.cratere(L, v, th, ri, rt)
        for k in ('transitoire', 'prof_transitoire', 'final', 'profondeur', 'rempart', 'breche'):
            assert c[k] == pytest.approx(ref[k], rel=1e-8, abs=1e-6), (cle, k)
        assert c['genre'] == ref['genre']
        e = cr.energie(L, ri, v)
        assert e == pytest.approx(ref['E'], rel=1e-8)
        assert cr.recurrence_ans(e / cr.MT_J) == pytest.approx(ref['recurrence'], rel=1e-8)


def test_cratere_cas_du_cours(app_qt):
    from coupole.modules.anim.animations.cratere import Cratere
    a = Cratere()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Diamètre du cratère final'] == '22,4 km'                 # « un cratère de 23 km » au cours
    assert v['Forme'].startswith('cratère complexe')
    a.exemple.setCurrentIndex(a.exemple.findData('meteor_crater'))
    v = dict(a.valeurs())
    assert v['Forme'].startswith('cratère simple') and 'Attention' in v
    for _ in range(25):
        a.pas(0.25)
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- rotation synchrone et libration (0.12.0)
def test_libration_contre_sage():
    from coupole.modules.anim import libration as lb
    s = sage('libration')
    for cle, (l_ref, b_ref) in s['libration'].items():
        M, e, I, w = map(float, cle.split(','))
        l, b = lb.libration(M, e, I, w)
        assert l == pytest.approx(l_ref, abs=1e-8) and b == pytest.approx(b_ref, abs=1e-8), cle
    lmax = max(lb.libration(k / 1000.0, lb.E_LUNE, 0.0, 0.0)[0] for k in range(3142))
    assert lmax == pytest.approx(s['l_max'], abs=1e-5)
    assert lb.rho_diurne(lb.E_LUNE) == pytest.approx(s['rho_diurne'], abs=1e-9)
    rho = lb.rho_diurne(lb.E_LUNE)
    # part vue : méthode des azimuts (Coupole) contre une grille fine de la sphère (Sage), à 10⁻³ près
    for cle, (f0, f1) in s['fractions'].items():
        if cle == 'annees':
            assert lb.fraction_annees(lb.E_LUNE, lb.I_LUNE) == pytest.approx(f0, abs=1e-3)
            assert lb.fraction_annees(lb.E_LUNE, lb.I_LUNE, rho_deg=rho) == pytest.approx(f1, abs=1e-3)
            continue
        e, I, w = map(float, cle.split(','))
        assert lb.fraction_mois(e, I, w) == pytest.approx(f0, abs=1e-3), cle
        assert lb.fraction_mois(e, I, w, rho_deg=rho) == pytest.approx(f1, abs=1e-3), cle


def test_libration_projection_et_rotation():
    from coupole.modules.anim import libration as lb
    assert lb.projection(0.0, 0.0, 0.0, 0.0) == pytest.approx((0.0, 0.0, 1.0))
    x, _, z = lb.projection(17.0, 59.1, 6.0, 0.0)              # l > 0 : la mer des Crises se rapproche du centre
    assert x < lb.projection(17.0, 59.1, 0.0, 0.0)[0] and z > 0.0
    assert lb.fraction_mois(0.0549, 6.68, 0.0, synchrone=False) == pytest.approx(1.0)
    assert lb.fraction_mois(0.0, 0.0, 0.0) == pytest.approx(0.5)


def test_libration_interface(app_qt):
    from coupole.modules.anim.animations.libration import Libration
    a = Libration()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['… au fil des années (ϖ tourne)'] == '58,0 %' and v['Libration diurne arcsin(R⊕/d)'] == '0,95°'
    for _ in range(12):
        a.pas(0.3)
    assert '(2e sin M' in dict(a.valeurs())['Libration en longitude l = ν − M']
    a.rotation.setCurrentIndex(a.rotation.findData('aucune'))
    assert dict(a.valeurs())['Surface vue au moins une fois en un mois'] == '100,0 %'
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- précession des équinoxes (0.12.0)
def test_precession_contre_sage():
    from coupole.modules.anim import precession as pr
    s = sage('precession')
    assert pr.PERIODE_ANS == pytest.approx(s['periode'], rel=1e-9) and pr.EPS == pytest.approx(s['eps'], rel=1e-9)
    for n, d in s['distances'].items():
        for t, ref in d.items():
            assert pr.distance_au_pole(n, float(t)) == pytest.approx(ref, abs=1e-8), (n, t)
    for n, (t, d) in s['minimum'].items():
        ts = [t + k for k in range(-30, 31)]
        t_min = min(ts, key=lambda x: pr.distance_au_pole(n, x))
        assert abs(t_min - t) <= 1.0 and pr.distance_au_pole(n, t_min) == pytest.approx(d, abs=1e-5), n
    assert pr.annee_entree('aqr', 2026.0) == pytest.approx(s['verseau'], abs=1e-6)
    assert pr.annee_entree('ari', -5000.0) == pytest.approx(s['taureau_belier'], abs=1e-6)


def test_precession_etoiles_polaires_et_zodiaque():
    from coupole.modules.anim import precession as pr
    assert pr.plus_proche(2100.0)[0] == 'α UMi' and pr.plus_proche(-2800.0)[0] == 'α Dra'
    assert pr.plus_proche(13800.0)[0] == 'α Lyr'
    assert pr.constellation(pr.point_vernal(2026.0)) == 'psc' and pr.constellation(pr.point_vernal(3000.0)) == 'aqr'
    assert pr.constellation(pr.point_vernal(-2800.0)) == 'tau'
    assert pr.distance_au_pole('α UMi', 2000.0 + pr.PERIODE_ANS) == pytest.approx(pr.distance_au_pole('α UMi', 2000.0))


def test_precession_interface(app_qt):
    from coupole.modules.anim.animations.precession import Precession
    a = Precession()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Étoile brillante la plus proche du pôle'] == 'Polaris (α UMi), à 0,63°'
    assert v['Constellation suivante'] == 'Verseau, à partir de 2598'
    a.annee.setValue(-2800.0)
    assert dict(a.valeurs())['Année'] == '−2800 (2801 av. J.-C.)'
    a.annee.setValue(14900.0)
    a.pas(0.5)
    assert a.annee.value() < 0.0                           # le temps reboucle après 15 000
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- résonances et chaos (0.12.0)
def test_resonances_contre_sage():
    from coupole.modules.anim import resonances as rs
    s = sage('resonances')
    for pq, a in s['resonances'].items():
        p, q = map(int, pq.split(':'))
        assert rs.A_JUPITER_UA * (q / p) ** (2.0 / 3.0) == pytest.approx(a, rel=1e-9)
    cas = {'hilda': (3.97, 0.15, 0.0), 'kirkwood': (2.5, 0.1, 0.0), 'comete': (3.6, 0.55, 150.0)}
    for k, (a, e, phi) in cas.items():
        ref = s['cas'][k]
        s1 = rs.etat_initial(a, e, phi, rs.MU_JUPITER)
        assert s1 == pytest.approx(ref['initial'], abs=1e-9), k
        assert rs.elements(s1, rs.MU_JUPITER) == pytest.approx((ref['a0'], ref['e0']), abs=1e-9), k
        s2, t = rs.jumeau(s1), 0.0
        for T in ('6', '30'):
            if k == 'comete' and T == '30':
                continue                                   # chaotique : les deux intégrateurs divergent ensuite
            s1, s2, _ = rs.avancer(rs.MU_JUPITER, s1, s2, float(T) - t)
            t = float(T)
            assert s1 == pytest.approx(ref[T]['etat'], abs=5e-9), (k, T)
            assert rs.elements(s1, rs.MU_JUPITER) == pytest.approx((ref[T]['a'], ref[T]['e']), abs=1e-8), (k, T)
            assert rs.ecart(s1, s2) == pytest.approx(ref[T]['ecart'], rel=1e-5), (k, T)


def test_resonances_regulier_contre_chaotique():
    from coupole.modules.anim import resonances as rs
    mu = rs.MU_JUPITER
    ecarts = {}
    for k, a, e, phi in rs.CAS:
        if k not in ('hilda', 'comete'):
            continue
        s1 = rs.etat_initial(a, e, phi, mu)
        s2 = rs.jumeau(s1)
        s1, s2, _ = rs.avancer(mu, s1, s2, 2.0 * math.pi * 40)
        ecarts[k] = rs.ecart(s1, s2)
    assert ecarts['hilda'] < 1e-3 < ecarts['comete']
    assert rs.resonance_proche(3.97)[0] == (3, 2) and rs.rapport_periodes(2.5011) == pytest.approx(3.0, rel=1e-3)


def test_resonances_interface(app_qt):
    from coupole.modules.anim.animations.resonances import Resonances
    a = Resonances()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Résonance la plus proche'].startswith('3:2 à 3,97 ua')
    for _ in range(10):
        a.pas(0.2)
    assert a.t == pytest.approx(2.0 * 2.0 * math.pi, rel=1e-9)
    a.repere.setCurrentIndex(a.repere.findData('fixe'))
    assert not a.image(900, 560).isNull()
    a.cas.setCurrentIndex(a.cas.findData('troyen'))
    assert a.a.value() == pytest.approx(5.2026) and a.t == 0.0
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- limite de Roche (0.12.0)
def test_roche_contre_sage():
    from coupole.modules.anim import roche as ro
    s = sage('roche')
    assert ro.K_RIGIDE == pytest.approx(s['K_rigide'], rel=1e-9)
    for k, rm, rs_, _, d0 in ro.SYSTEMES:
        ref = s['systemes'][k]
        assert ro.limite(rm / rs_, 'fluide') == pytest.approx(ref['fluide'], rel=1e-9), k
        assert ro.limite(rm / rs_, 'rigide') == pytest.approx(ref['rigide'], rel=1e-9), k
        assert ro.etirement(rm / rs_, d0) == pytest.approx(ref['etirement'], rel=1e-9), k
        assert ro.allongement(rm / rs_, d0) == pytest.approx(ref['allongement'], rel=1e-9), k
    for g in s['grains']:
        d, th, gx, gy = g['depart']
        x, y = d * math.cos(th) + gx * math.cos(th) - gy * math.sin(th), d * math.sin(th) + gx * math.sin(th) + gy * math.cos(th)
        om = d ** -1.5
        el = ro.elements(x, y, -om * y, om * x)
        for T, ref in g['positions'].items():
            assert ro.position_kepler(el, float(T)) == pytest.approx(ref, abs=1e-8), (g['depart'], T)


def test_roche_dislocation(app_qt):
    from coupole.modules.anim.animations.roche import Roche
    a = Roche()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Limite de Roche, satellite fluide 2,44 R ∛(ρₚ/ρₛ) (arrondi ; 2,455 selon Chandrasekhar)'].startswith('2,21 R')    # anneaux à 2,27 R
    assert v['État'] == 'entier'
    for _ in range(20):
        a.pas(0.25)
    assert a.debris is not None and a.d < a.limite() + 0.1
    assert dict(a.valeurs())['État'].startswith('disloqué')
    a.systeme.setCurrentIndex(a.systeme.findData('mars_phobos'))
    a.modele.setCurrentIndex(a.modele.findData('rigide'))
    a.c_descente.setChecked(False)
    for _ in range(5):
        a.pas(0.25)
    assert a.debris is None                             # Phobos, rigide, tient à 2,76 R
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- précession séculaire d'une orbite (0.12.0)
def test_seculaire_contre_sage():
    from coupole.modules.anim import seculaire as sc
    s = sage('seculaire')
    for al, b1, b2 in s['laplace']:
        assert sc.laplace_b(1.5, 1, al) == pytest.approx(b1, rel=1e-9)
        assert sc.laplace_b(1.5, 2, al) == pytest.approx(b2, rel=1e-9)
    for k, a, e, i, o, w in sc.OBJETS:
        ref = s['objets'][k]
        A = sc.frequence(a)
        assert A == pytest.approx(ref['A'], rel=1e-9), k
        assert A * sc.SEC_PAR_RAD == pytest.approx(ref['A_arcsec_an'], rel=1e-9)
        assert sc.frequence_quadrupole(a) == pytest.approx(ref['quadrupole'], rel=1e-9)
        assert sc.noeuds(a, e, w) == pytest.approx((ref['r_asc'], ref['r_desc']), rel=1e-9)
        c = sc.croisements(a, e, w, A, 0.0, 2.0 * math.pi / A)
        assert [g for _, g in c] == [g for _, g in ref['croisements']], k
        assert [t for t, _ in c] == pytest.approx([t for t, _ in ref['croisements']], abs=1e-3)
        assert sc.moid(a, e, i, w) == pytest.approx(ref['moid'], abs=1e-7), k
        for ww, m in ref['moid_w']:
            assert sc.moid(a, e, i, ww) == pytest.approx(m, abs=1e-7), (k, ww)
    # théorie contre intégration directe (Soleil + Jupiter circulaire, 3 000 ans) : à 0,2 % près
    it = s['integration']
    A_j = sc.moyen_mouvement(it['a']) / 4.0 * sc.terme(it['a'], 5.2029, 1047.348_644)
    assert A_j == pytest.approx(it['A_jupiter'], rel=1e-9)
    assert it['pente_varpi'] == pytest.approx(A_j, rel=2e-3)
    assert -it['pente_omega'] == pytest.approx(A_j, rel=2e-3)


def test_seculaire_interface(app_qt):
    from coupole.modules.anim.animations.seculaire import Seculaire
    a = Seculaire()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Date'] == 'an 2026'
    assert v['Précession A = (n/4) Σ (m/M☉) α² b(α)'] == '14,34″ par an (ordre de grandeur aux fortes excentricités)'
    assert v['Prochain croisement'] == 'an 22494 (nœud ascendant)'
    a.suivant()
    assert a.t == pytest.approx(20467.80114, abs=1e-3)
    assert float(dict(a.valeurs())['Distance minimale à l’orbite terrestre (MOID)'].split()[0].replace(',', '.')) < 1e-3
    a.objet.setCurrentIndex(a.objet.findData('phaethon'))
    assert a.a.value() == pytest.approx(1.27) and a.t == 0.0
    assert dict(a.valeurs())['Prochain croisement'] == 'an 2641 (nœud descendant)'
    a.e.setValue(0.1)
    assert dict(a.valeurs())['Prochain croisement'].startswith('jamais')
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- phénomènes mutuels des satellites galiléens (0.12.0)
def test_mutuels_contre_sage():
    from coupole.modules.anim import mutuels as mu
    s = sage('mutuels')
    for d, r1, r2, aire in s['lentilles']:
        assert mu.aire_commune(d, r1, r2) == pytest.approx(aire, rel=1e-9)
    for r in s['rencontres']:
        R = mu.Rencontre(*r['cas'])
        tol = 1e-9 if r['cas'][2] == 'occultation' else 1e-6
        for t, f in r['flux']:
            assert R.flux(t) == pytest.approx(f, abs=tol), (r['cas'], t)
        # durée tracée (flux < 1) contre premier et dernier contacts autour de 0 (pas de la courbe : 2T/240)
        ct = [x for x in r['contacts'] if abs(x) < R.demi_fenetre()]
        fmin, _, duree = mu.resume(R.courbe())
        if len(ct) == 2:
            assert duree == pytest.approx(ct[1] - ct[0], abs=4.0 * R.demi_fenetre() / 240.0), r["cas"]   # un pas à chaque bout


def test_mutuels_cas_limites():
    from coupole.modules.anim import mutuels as mu
    assert mu.aire_commune(0.0, 2.0, 1.0) == pytest.approx(math.pi)
    assert mu.aire_commune(3.0, 2.0, 1.0) == 0.0
    # occultation totale d'Europe par Io (Io plus grand) : il ne reste que l'éclat d'Io
    R = mu.Rencontre('io', 'europe', 'occultation', 0.0, 0.0, 0.5)
    fio, feu = mu.flux_propre('io'), mu.flux_propre('europe')
    assert mu.resume(R.courbe())[0] == pytest.approx(fio / (fio + feu), rel=1e-12)
    # B trop grand : rien
    R = mu.Rencontre('europe', 'io', 'occultation', 1.0, 0.0, 0.5)
    assert R.b_limite() < 1.0 and mu.resume(R.courbe())[2] == 0.0


def test_mutuels_interface(app_qt):
    from coupole.modules.anim.animations.mutuels import Mutuels
    a = Mutuels()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Phénomène'] == '2\u202fO\u202f1 : Europe occulte Io'
    assert v['Baisse d’éclat maximale'] == '38,7 % (Δm = 0,53)'
    a.genre.setCurrentIndex(a.genre.findData('eclipse'))
    assert dict(a.valeurs())['Phénomène'] == '2\u202fE\u202f1 : Europe éclipse Io'
    a.passif.setCurrentIndex(a.passif.findData('europe'))           # même satellite : on prend le suivant
    assert a.paire() == ('europe', 'ganymede')
    for _ in range(5):
        a.pas(0.5)
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- traînées de météoroïdes (0.12.0)
def test_trainees_contre_sage():
    from coupole.modules.anim import trainees as tn
    s = sage('trainees')
    for k, r in tn.TAILLES:
        assert tn.beta(r) == pytest.approx(s['beta'][k], rel=1e-9)
    for lam, an, t in s['terre']:
        assert tn.date_terre(lam, an) == pytest.approx(t, abs=1e-8)
    for cas in s['grains']:
        orb = tn.orbite_comete(cas['comete'])
        P = orb.periode()
        tk = orb.t0 + round((cas['tk'] - orb.t0) / P) * P
        assert tk == pytest.approx(cas['tk'], abs=1e-7)
        grains = tn.ejecter(orb, tk, cas['dv'], cas['beta'], n=3, graine=cas['graine'])
        genre = tn.noeud_terrestre(orb)
        for o, ref in zip(grains, cas['grains']):
            r, lam, mn = tn.noeud(o, genre)
            tau0 = tk + ((mn - o.m0) % (2.0 * math.pi)) / o.n
            for j, (t_ref, r_ref) in enumerate(ref['noeuds']):
                assert tau0 + j * o.periode() == pytest.approx(t_ref, abs=2e-7), (cas['comete'], j)
                assert r == pytest.approx(r_ref, abs=1e-8)
            for t, x, y, z in ref['positions']:
                assert o.position(t) == pytest.approx((x, y, z), abs=2e-7)


def test_trainees_essaim():
    from coupole.modules.anim import trainees as tn
    # comète fictive : son nœud descendant est exactement sur l'orbite terrestre
    orb = tn.orbite_comete('fictive')
    r, lam, _ = tn.noeud(orb, 'desc')
    assert r == pytest.approx(tn.r_terre(lam), abs=1e-12)
    # les Léonides : nœud descendant, 17 novembre, la comète passe 0,0082 ua à l'intérieur
    orb = tn.orbite_comete('tempel_tuttle')
    assert tn.noeud_terrestre(orb) == 'desc'
    r, lam, _ = tn.noeud(orb, 'desc')
    assert r - tn.r_terre(lam) == pytest.approx(-0.00819, abs=1e-5)
    assert tn.date_terre(lam, 1999) == pytest.approx(1999.8784, abs=1e-4)
    a0, a1 = tn.fenetre('fictive')
    E = tn.Essaim('fictive', 10.0, 'mm', a0, a1)
    assert len(E.ejections) == 10 and all(len(g) == tn.N_GRAINS for _, g, _ in E.traines)
    act = E.activite(a0, a1)
    meilleures = sorted(act, key=lambda y: -act[y])[:6]
    # l'activité se concentre dans les années qui suivent un retour de la comète
    assert all(min(abs(y - tk) for tk in E.ejections) < 6.0 for y in meilleures)
    assert sum(act.values()) > 100


def test_trainees_interface(app_qt):
    from coupole.modules.anim.animations.trainees import Trainees
    a = Trainees()
    a.resize(1000, 700)
    v = dict(a.valeurs())
    assert v['Essaim'] == 'Léonides (55P/Tempel-Tuttle)'
    assert v['Nœud de la comète, écart à l’orbite terrestre'] == '0,9804 ua (Δr = −0,0082 ua)'
    assert v['La Terre au nœud'] in ('16 novembre', '17 novembre')
    assert v['Année la plus riche'] == '1865 (26 grains)'
    a.t = 1999.5
    v = dict(a.valeurs())
    assert v['Traînées lâchées'] == '8' and int(v['Grains rencontrés cette année (|Δr| < 0,01 ua, |Δt| < 10 j)']) > 10
    a.comete.setCurrentIndex(a.comete.findData('swift_tuttle'))
    assert dict(a.valeurs())['La Terre au nœud'] in ('11 août', '12 août')
    a.cadrage.setCurrentIndex(a.cadrage.findData('orbite'))
    for _ in range(5):
        a.pas(0.5)
    assert not a.image(900, 560).isNull()


# ---------------------------------------------------------------- orbites de halo (points de Lagrange, 0.12.0)
def test_halo_richardson_contre_sage():
    from coupole.modules.anim import lagrange as lg
    s = sage('halo')
    mus = {k: m for k, m, _ in lg.SYSTEMES}
    for c in s['cas']:
        mu = mus[c['systeme']]
        h = lg.halo(mu, c['point'], c['delta'])
        assert h.gamma == pytest.approx(c['gamma'], rel=1e-10)
        assert (h.Ax, h.Az) == pytest.approx((c['Ax'], c['Az']), rel=1e-9)
        assert h.periode() == pytest.approx(c['periode'], rel=1e-10)
        e = h.etat(0.0)
        assert e == pytest.approx(c['richardson'], abs=1e-12)
        # vraie orbite périodique (correction différentielle sous SageMath) : Richardson en est proche
        g, amp = c['gamma'], max(c['Ax'], c['Az']) * c['gamma']
        assert abs(c['corrige'][0] - e[0]) < 0.07 * amp, c
        assert c['corrige'][4] == pytest.approx(e[4], rel=0.05)
        assert c['demi_periode_corrigee'] == pytest.approx(h.periode() / 2.0, rel=3e-3)
        assert lg.depart(mu, 'halo_' + c['point'].lower(), c['delta']) == pytest.approx(e, abs=1e-15)


def test_halo_interface(app_qt):
    from coupole.modules.anim.animations.lagrange import Lagrange
    a = Lagrange()
    a.resize(1000, 700)
    a.systeme.setCurrentIndex(a.systeme.findData('soleil_terre'))
    a.cas.setCurrentIndex(a.cas.findData('halo_l1'))
    assert a.delta.value() == pytest.approx(0.01) and len(a.s) == 6
    v = dict(a.valeurs())
    assert v['Orbite de halo : amplitudes Ax, Ay, Az ; période'].endswith('176,8 jours')
    assert v['Écart du corps à l’orbite de Richardson'] == '0 km'
    a.pas(0.05)
    assert float(dict(a.valeurs())['Écart du corps à l’orbite de Richardson'].split()[0].replace(' ', '')
                 .replace(' ', '')) < 1000.0
    assert not a.image(900, 560).isNull()
    a.cas.setCurrentIndex(a.cas.findData('tetard'))
    assert len(a.s) == 4 and 'Orbite de halo : amplitudes Ax, Ay, Az ; période' not in dict(a.valeurs())


# ---------------------------------------------------------------- anneaux de Newton (interférométrie, 0.12.0)
def test_newton_contre_sage():
    from coupole.modules.anim import interferometrie as itf
    s = sage('newton')
    for R, lam, n, cote, k, r_mince, r_exact in s['rayons']:
        r = itf.rayon_sombre(k, R, lam, n, cote)
        assert r == pytest.approx(r_mince, rel=1e-12)
        assert r == pytest.approx(r_exact, rel=2e-4)                   # lame mince : e ≈ r²/2R
        assert itf.newton(r, R, lam, n, cote) == pytest.approx(0.0, abs=1e-12)
    for n, ph, fresnel, modele, contraste in s['fresnel']:
        assert fresnel == pytest.approx(modele, abs=1e-12) and contraste < 1e-3
        e = ph * 589.0 / (4.0 * math.pi * n)
        assert itf.newton_e(e, 589.0, n, 'reflexion') == pytest.approx(modele, abs=1e-12)
    for R, lam, n, r_mm, I in s['eclairement']:
        assert itf.newton(r_mm, R, lam, n) == pytest.approx(I, abs=0.04)    # e exact contre r²/2R


def test_newton_interface(app_qt):
    from coupole.modules.anim.animations.interferometrie import Interferometrie
    a = Interferometrie()
    a.resize(1000, 700)
    assert not a.rayon.isVisible() or a.rayon.isHidden()
    a.montage.setCurrentIndex(a.montage.findData('anneaux'))
    a.lam.setValue(589.0)
    v = dict(a.valeurs())
    assert v['Anneaux sombres r₁, r₂, r₃ = √(kλR/n)'] == '0,767 ; 1,085 ; 1,329 mm'
    assert v['Épaisseur de la lame au 1ᵉʳ anneau'] == '294 nm'
    a.indice.setValue(1.33)
    assert dict(a.valeurs())['Anneaux sombres r₁, r₂, r₃ = √(kλR/n)'].startswith('0,665')
    a.c_blanche.setChecked(True)
    a.cote.setCurrentIndex(a.cote.findData('transmission'))
    assert dict(a.valeurs())['Centre (lentille au contact)'] == 'clair'
    assert not a.image(900, 560).isNull()
    a.montage.setCurrentIndex(a.montage.findData('interferometre'))
    assert 'Interfrange λ / B' in ' '.join(k for k, _ in a.valeurs()) or len(a.valeurs()) > 4


# ---------------------------------------------------------------- synthèse d'ouverture (interférométrie radio)
def test_synthese_uv_et_hauteur():
    from coupole.modules.anim import synthese as S
    s = sage('synthese')
    assert s['u_identique'] and s['v_identique'] and s['sin_h_identique'] and s['ellipse_identique']
    for c in s['uv']:
        X, Y, Z = S.xyz(c['e'], c['n'], c['lat'])
        u, v = S.uv(X, Y, Z, c['h'], c['dec'])
        assert S.kilo_lambda(u, c['lam']) == pytest.approx(c['u'], abs=1e-9), c
        assert S.kilo_lambda(v, c['lam']) == pytest.approx(c['v'], abs=1e-9), c
        assert S.sin_hauteur(c['lat'], c['dec'], c['h']) == pytest.approx(c['sin_h'], abs=1e-12), c
        U, V, M, _ = S.echantillons([(0.0, 0.0), (c['e'], c['n'])], c['lat'], c['dec'], c['h'], c['h'], c['lam'])
        assert U[0, 0] == pytest.approx(c['u'], abs=1e-9) and V[0, 0] == pytest.approx(c['v'], abs=1e-9)
        assert bool(M[0, 0]) == (c['sin_h'] > 0)


def test_synthese_ellipse_de_la_rotation():
    """Au fil de l'angle horaire, chaque base décrit l'ellipse u² + ((v − Z cos δ)/sin δ)² = X² + Y² (en kλ)."""
    from coupole.modules.anim import synthese as S
    lat, dec, lam = 34.0, 50.0, 60.0
    ant = S.reseau('trois')
    U, V, M, ts = S.echantillons(ant, lat, dec, -6.0, 6.0, lam)
    for i, (e, n) in enumerate(S.bases(ant)):
        X, Y, Z = (S.kilo_lambda(w, lam) for w in S.xyz(e, n, lat))
        d = math.radians(dec)
        for k in range(len(ts)):
            g = U[i, k] ** 2 + ((V[i, k] - Z * math.cos(d)) / math.sin(d)) ** 2
            assert g == pytest.approx(X * X + Y * Y, rel=1e-12)


def test_synthese_nombres_du_cours():
    from coupole.modules.anim import synthese as S
    from coupole.modules.anim.diffraction import FWHM_AIRY
    s = sage('synthese')
    assert S.kilo_lambda(1.0, 106.5) == pytest.approx(s['u_1km_106'], rel=1e-13)
    assert S.periode_franges(1.0 / S.kilo_lambda(1.0, 106.5) / 1000.0 * 206264.80624709636, 1, 0) == \
        pytest.approx(s['interfrange_1km_106_sec'], rel=1e-12)
    for n, b in s['bases'].items():
        assert S.n_bases(int(n)) == b
    assert S.n_bases(5) == s['ping_pong_5'] == 10
    bmin, bmax = S.longueurs(S.reseau('trois'))
    assert [bmin, bmax] == pytest.approx(s['trois_bmin_bmax'], rel=1e-14)
    assert S.resolution_sec(bmax, 100.0) == pytest.approx(s['trois_res_100mm_sec'], rel=1e-12)
    assert S.resolution_sec(bmin, 100.0) == pytest.approx(s['trois_echelle_100mm_sec'], rel=1e-12)
    assert FWHM_AIRY == pytest.approx(s['fwhm_airy'], rel=1e-12)
    assert S.champ_primaire_sec(25.0, 100.0) == pytest.approx(s['primaire_25m_100mm_sec'], rel=1e-12)
    assert S.champ_primaire_sec(25.0, 210.0) / 60 == pytest.approx(s['primaire_25m_210mm_min'], rel=1e-12)
    for cfg, v in s['y'].items():
        ant = S.reseau(cfg)
        assert len(ant) == 27 and len(S.bases(ant)) == v['n'] == 351
        bmin, bmax = S.longueurs(ant)
        assert bmin == pytest.approx(v['bmin'], rel=1e-12) and bmax == pytest.approx(v['bmax'], rel=1e-12), cfg
        assert S.resolution_sec(bmax, 210.0) == pytest.approx(v['res_210mm_sec'], rel=1e-12)
    assert S.resolution_sec(36.4, 210.0) == pytest.approx(s['vla_a_210mm_sec'], rel=1e-12)
    assert S.resolution_sec(12742.0, 1.3) * 1e6 == pytest.approx(s['vlbi_1300um_terre_microsec'], rel=1e-12)


def test_synthese_faisceau_par_somme_directe():
    """Le dirty beam (FFT) = la somme de Fourier directe de Sage sur les cases mesurées (instantané et 8 h)."""
    from coupole.modules.anim import synthese as S
    s = sage('synthese')['faisceau']
    ant = S.reseau('trois')
    c = S.N_GRILLE // 2
    for cle, (h0, h1) in (('instantane', (0.0, 0.0)), ('huit_heures', (-4.0, 4.0))):
        U, V, M, _ = S.echantillons(ant, 45.0, 45.0, h0, h1, 100.0)
        C, hors = S.couverture(U, V, M, 100.0)
        assert hors == 0
        B = S.faisceau(S.poids(C, 'naturelle'))
        for (yy, xx), v in zip(s['pixels'], s[cle]):
            assert B[c + int(yy), c + int(xx)] == pytest.approx(v, abs=1e-12), (cle, yy, xx)
        if cle == 'instantane':
            occ = sorted([p - c, q - c, int(C[p, q])] for p, q in zip(*C.nonzero()))
            assert occ == s['cases_instantane']
        else:
            assert int((C > 0).sum()) == s['n_cases_8h'] and int(C.sum()) == s['somme_8h']


def test_synthese_ponderation_robuste():
    import numpy as np
    from coupole.modules.anim import synthese as S
    s = sage('synthese')['briggs']
    C = np.array([[float(x) for x in s['n']]])
    for R, cle in ((0.0, 'R0'), (-2.0, 'Rm2'), (2.0, 'Rp2')):
        assert list(S.poids(C, 'robuste', R)[0]) == pytest.approx(s[cle], rel=1e-12)
    assert list(S.poids(C, 'uniforme')[0]) == [1.0] * 4
    assert list(S.poids(C, 'naturelle')[0]) == s['n']


def test_synthese_image_sale_et_clean():
    """Une source ponctuelle donne le dirty beam décalé à sa place (pic de 1 Jy/faisceau) ; CLEAN la retrouve."""
    import numpy as np
    from coupole.modules.anim import synthese as S
    c = S.N_GRILLE // 2
    m = S.modele('point')
    assert m.sum() == pytest.approx(1.0) and m[c + 12, c - 12] == 1.0
    U, V, M, _ = S.echantillons(S.reseau('y_d'), 34.0, 45.0, -4.0, 4.0, 60.0)
    C, _ = S.couverture(U, V, M, 100.0)
    W = S.poids(C, 'naturelle')
    B = S.faisceau(W)
    D = S.image_sale(W, S.tf(m))
    assert B[c, c] == pytest.approx(1.0) and np.allclose(D, np.roll(B, (12, -12), axis=(0, 1)), atol=1e-12)
    i, j = np.unravel_index(np.argmax(D), D.shape)
    assert (i - c, j - c) == (12, -12)
    comp, R, k = S.clean(D, B, 0.1, 200)
    assert k == 200 and comp[c + 12, c - 12] == pytest.approx(1.0, abs=1e-6)
    assert np.abs(R).max() < 1e-6
    masque, borne, second, fwhm = S.lobe_principal(B)
    assert borne and 0 < second < 0.5 and fwhm > 1.0
    # deux antennes, un instant : des franges, lobe principal non borné, lobe secondaire ≈ 100 %
    U, V, M, _ = S.echantillons(S.reseau('deux'), 45.0, 45.0, 0.0, 0.0, 100.0)
    C, _ = S.couverture(U, V, M, 100.0)
    _, borne, second, _ = S.lobe_principal(S.faisceau(S.poids(C, 'naturelle')))
    assert not borne and second > 0.99
    # tous les modèles : 1 Jy, finis
    for cle in S.MODELES:
        assert S.modele(cle).sum() == pytest.approx(1.0) and np.isfinite(S.modele(cle)).all()


def test_synthese_source_couchee_et_grille():
    from coupole.modules.anim import synthese as S
    # δ = −60° depuis 45° N : jamais levée
    U, V, M, ts = S.echantillons(S.reseau('trois'), 45.0, -60.0, -6.0, 6.0, 100.0)
    assert not M.any() and S.heures_levee(45.0, -60.0, -6.0, 6.0) == 0.0
    C, hors = S.couverture(U, V, M, 100.0)
    assert C.sum() == 0 and hors == 0 and S.faisceau(C).max() == 0.0
    assert S.instants(1.0, 1.0) == [1.0] and len(S.instants(-4.0, 4.0)) == 81
    # λ deux fois plus courte : les points (u, v) doublent (homothétie)
    U1, V1, _, _ = S.echantillons(S.reseau('anneau'), 45.0, 30.0, -2.0, 2.0, 100.0)
    U2, V2, _, _ = S.echantillons(S.reseau('anneau'), 45.0, 30.0, -2.0, 2.0, 50.0)
    assert (U2 == pytest.approx(2 * U1)) and (V2 == pytest.approx(2 * V1))
    # Y configuration A à 60 mm dans un champ de 100″ : les plus longues bases tombent hors de la grille
    U, V, M, _ = S.echantillons(S.reseau('y_a'), 34.0, 45.0, -4.0, 4.0, 60.0)
    _, hors = S.couverture(U, V, M, 100.0)
    assert hors > 0


def test_synthese_optique_de_fourier():
    import numpy as np
    from coupole.modules.anim import synthese as S
    s = sage('synthese')
    for f in s['franges']:
        assert S.periode_franges(f['champ'], f['fu'], f['fv']) == pytest.approx(f['periode'], rel=1e-13)
        assert S.orientation_franges(f['fu'], f['fv']) == pytest.approx(f['orientation'], abs=1e-12)
    img = S.modele('nebuleuse')
    V = S.tf(img)
    n = S.N_GRILLE
    tout = S.masque_fourier(n, 'tout', 8)
    assert np.allclose(S.reconstruire(V, tout), img, atol=1e-14)               # décomposition unique, inversible
    assert S.energie_gardee(V, tout) == pytest.approx(1.0)
    centre, ext = S.masque_fourier(n, 'centre', 8), S.masque_fourier(n, 'exterieur', 8)
    assert np.allclose(centre + ext, 1.0)
    assert S.energie_gardee(V, centre) + S.energie_gardee(V, ext) == pytest.approx(1.0)
    assert np.allclose(S.reconstruire(V, centre) + S.reconstruire(V, ext), img, atol=1e-14)
    # le flux total (la case centrale) est dans le centre : l'extérieur seul a une moyenne nulle
    assert abs(S.reconstruire(V, ext).sum()) < 1e-12
    # franges : une composante (4, 0) est faite de traits verticaux de période n/4 pixels
    fr = S.franges(n, 4, 0)
    assert np.allclose(fr[:, 0], fr[0, 0]) and np.allclose(fr[0, :], np.roll(fr[0, :], n // 4))


def test_synthese_interface(app_qt):
    from coupole.modules.anim.animations.synthese import Synthese
    a = Synthese()
    a.resize(1100, 760)
    v = dict(a.valeurs())
    assert v['Antennes ; bases N(N − 1)/2'] == '3 ; 3'
    assert v['Résolution λ / Bₘₐₓ'] == '18″' and v['Plus grande échelle vue λ / Bₘᵢₙ'] == '41″'
    assert v['Champ : lobe primaire 1,03 λ / D'] == '14′'
    assert v['Points (u, v) mesurés'] == '486 (2 × 3 bases × 81 instants)'
    assert v['Angle horaire'] == 'de −4,0 à 4,0 h (8,0 h)'
    # lecture : la Terre tourne, les arcs s'allongent, puis repartent de H₀
    a.pas(0.1)
    assert a.h_cour == pytest.approx(-4.0)
    n1 = int(a.calcul()['M'].sum())
    for _ in range(10):
        a.pas(0.2)
    assert a.h_cour == pytest.approx(-1.0) and int(a.calcul()['M'].sum()) > n1
    for _ in range(40):
        a.pas(0.2)
    assert a.h_cour == pytest.approx(-4.0) or a.h_cour <= 4.0
    a.reinitialiser()
    assert a.h_cour is None and len(a.antennes) == 3
    # réseaux et antennes
    a.reseau.setCurrentIndex(a.reseau.findData('y_d'))
    assert len(a.antennes) == 27 and dict(a.valeurs())['Antennes ; bases N(N − 1)/2'] == '27 ; 351'
    a.retirer()
    assert len(a.antennes) == 26
    a.ajouter()
    assert len(a.antennes) == 27
    a.reseau.setCurrentIndex(a.reseau.findData('deux'))
    v = dict(a.valeurs())
    assert len(a.antennes) == 2 and v['Antennes ; bases N(N − 1)/2'] == '2 ; 1'
    a.retirer()
    assert len(a.antennes) == 2                                                # jamais moins de deux
    a.h1.setValue(a.h0.value())
    v = dict(a.valeurs())
    assert v['Lobe principal (largeur à mi-hauteur)'] == 'non borné : des franges'
    assert v['Angle horaire'].startswith('instantané')
    a.dec.setValue(-80.0)
    assert dict(a.valeurs())['Angle horaire'] == 'source sous l’horizon : aucune mesure'
    a.dec.setValue(45.0)
    a.c_clean.setChecked(True)
    assert 'CLEAN : composantes ; flux retiré' in dict(a.valeurs())
    for k in ('naturelle', 'uniforme', 'robuste'):
        a.ponderation.setCurrentIndex(a.ponderation.findData(k))
        assert not a.image(900, 600).isNull()
    a.c_primaire.setChecked(True)
    for m in ('couple', 'disque', 'gaussienne', 'radiogalaxie', 'nebuleuse'):
        a.modele.setCurrentIndex(a.modele.findData(m))
        assert not a.image(900, 600).isNull()
    # souris : glisser l'antenne 1 dans le panneau du réseau, double-clic pour ajouter puis retirer
    from PyQt6.QtCore import QPointF
    a.image(1100, 700)
    ax = a._ax_reseau
    e, n = a.antennes[0]
    assert a.presser(QPointF(ax.px(e), ax.py(n)), None)
    a.glisser(QPointF(ax.px(0.3), ax.py(0.4)), 0, 0)
    a.relacher(QPointF(ax.px(0.3), ax.py(0.4)))
    assert a.antennes[0] == pytest.approx((0.3, 0.4), abs=0.02)
    a.image(1100, 700)
    ax = a._ax_reseau
    assert a.double_clic(QPointF(ax.px(-0.2), ax.py(-0.2)))
    assert len(a.antennes) == 3
    a.image(1100, 700)
    ax = a._ax_reseau
    assert a.double_clic(QPointF(ax.px(a.antennes[2][0]), ax.py(a.antennes[2][1])))
    assert len(a.antennes) == 2
    # optique de Fourier : clic dans le plan → point choisi
    a.montage.setCurrentIndex(a.montage.findData('fourier'))
    a.modele.setCurrentIndex(a.modele.findData('nebuleuse'))
    v = dict(a.valeurs())
    assert v['Point choisi (fu ; fv)'] == '(4 ; 0) et son symétrique'
    assert v['Ses franges'] == 'période 25″, traits orientés à 90° de l’horizontale'
    a.image(1100, 700)
    ax = a._ax_spectre
    assert a.presser(QPointF(ax.px(0.0), ax.py(6.0)), None)
    a.relacher(QPointF(0, 0))
    assert (a.fu.value(), a.fv.value()) == (0.0, 6.0)
    assert dict(a.valeurs())['Ses franges'].endswith('à 0° de l’horizontale')
    for k in ('tout', 'centre', 'exterieur'):
        a.masque.setCurrentIndex(a.masque.findData(k))
        assert not a.image(640, 900).isNull()
    a.masque.setCurrentIndex(a.masque.findData('tout'))
    assert dict(a.valeurs())['Énergie de l’image gardée (Parseval)'] == '100,0 %'


# ---------------------------------------------------------------- optique de Fourier à bricoler (synthèse, 3ᵉ montage)
def test_bricolage_petite_grille_exacte():
    """Sage, en arithmétique exacte (Q(ζ₈)) : Parseval, symétrie hermitienne, aller-retour, règle du pinceau ; la FFT
    de l'animation redit tout cela sur la même image 8 × 8, aux arrondis près."""
    import numpy as np
    from coupole.modules.anim import bricolage as BR
    s = sage('bricolage')['petit']
    assert s['parseval_exact'] and s['hermitien_exact'] and s['aller_retour_exact']
    assert s['pinceau_image_reelle'] and s['pinceau_modules']
    img = np.array(s['image'], dtype=float)
    V = BR.tf(img)
    e_i, e_v = BR.parseval(img, V)
    assert e_i == s['energie'] and e_v == pytest.approx(s['energie'], rel=1e-14)
    assert BR.ecart_hermitien(V) < 1e-15
    assert np.allclose(np.real(BR.tf_inverse_complexe(V)), img, atol=1e-13)
    # le pinceau de l'animation sur la même grille : modules posés, symétrie gardée, image réelle
    n = 8
    m = np.zeros((n, n), dtype=bool)
    for i, j in ((5, 6), (1, 4), (0, 4), (4, 4), (0, 0)):
        m[i, j] = True
    W = BR.peindre_spectre(V.copy(), m, 7.0)
    for i, j in ((5, 6), (1, 4), (0, 4), (4, 4), (0, 0)):
        mi, mj = BR.symetrique(i, j, n)
        assert abs(W[i, j]) == pytest.approx(7.0, rel=1e-15) and W[mi, mj] == np.conj(W[i, j])
    assert np.abs(np.imag(BR.tf_inverse_complexe(W))).max() < 1e-14


def test_bricolage_formes_contre_sage():
    """Fente (Dirichlet), double fente, réseau (pics tous les n/p, rien ailleurs), disque (sommes directes de Sage et
    tache d'Airy), anneau (J₀), sinusoïde : la FFT de l'animation contre les sommes de Fourier directes de Sage."""
    import numpy as np
    from coupole.modules.anim import bricolage as BR
    s = sage('bricolage')
    n = BR.N_BRICOLE
    c = n // 2
    assert BR.J0_ZERO == pytest.approx(s['j0_zero'], abs=1e-13) and BR.V1 == pytest.approx(s['j1_zero'], abs=1e-13)

    def module(img, f, fv=0):
        return abs(BR.tf(img)[(c + fv) % n, (c + f) % n])          # f = n/2 : la case de Nyquist (−n/2)
    f = s['fente']
    img = BR.forme('fente', n, f['a'], 40.0, 0.0)
    assert img.sum() == f['energie'] and BR.parseval(img, BR.tf(img))[1] == pytest.approx(f['energie'], rel=1e-12)
    for e in f['u']:
        assert module(img, int(e['f'])) == pytest.approx(e['module'], rel=1e-9, abs=1e-9), e
        assert e['direct'] == pytest.approx(e['module'], rel=1e-12, abs=1e-9)
    for e in f['v']:
        assert module(img, 0, int(e['fv'])) == pytest.approx(e['module'], rel=1e-9, abs=1e-9), e
    assert BR.attendu('fente', n, f['a'], 40.0)[1] == pytest.approx(f['premier_zero'])
    d = s['double_fente']
    img = BR.forme('double_fente', n, d['a'], d['d'], 0.0)
    assert img.sum() == d['energie']
    for e in d['u']:
        assert module(img, int(e['f'])) == pytest.approx(e['module'], rel=1e-9, abs=1e-8), e
        assert e['direct'] == pytest.approx(e['module'], rel=1e-12, abs=1e-8)
    assert BR.attendu('double_fente', n, d['a'], d['d'])[1] == pytest.approx(d['interfrange'])
    r = s['reseau']
    img = BR.forme('reseau', n, r['a'], r['p'], 0.0)
    assert img.sum() == r['energie']
    V = BR.tf(img)
    for e in r['u']:
        assert abs(V[c, (c + int(e['f'])) % n]) == pytest.approx(e['module'], abs=1e-8), e
    pics = np.argwhere(np.abs(V) > 1e-8 * np.abs(V).max())
    assert all(i == c and (j - c) % r['pas_des_pics'] == 0 for i, j in pics)      # rien hors des pics, rien hors de l'axe
    assert BR.attendu('reseau', n, r['a'], r['p'])[1] == r['pas_des_pics']
    dq = s['disque']
    img = BR.forme('disque', n, dq['R'], 40.0, 0.0)
    assert img.sum() == dq['pixels']
    V = BR.tf(img)
    for e in dq['u']:
        assert V[c, c + int(e['f'])].real == pytest.approx(e['module'], abs=1e-8), e
        assert e['module'] == pytest.approx(e['airy'], abs=0.01 * dq['pixels'])      # Airy à 1 % du pic près
    assert BR.attendu('disque', n, dq['R'], 40.0)[1] == pytest.approx(dq['premier_zero_airy_R'], rel=1e-12)
    assert dq['premier_zero'] == pytest.approx(dq['premier_zero_airy_R'], rel=0.01)
    an = s['anneau']
    img = BR.forme('anneau', n, an['R'], 40.0, 0.0)
    assert img.sum() == an['pixels']
    V = BR.tf(img)
    for e in an['u']:
        assert V[c, c + int(e['f'])].real == pytest.approx(e['module'], abs=1e-8), e
    assert BR.attendu('anneau', n, an['R'], 40.0)[1] == pytest.approx(an['premier_zero_j0_rmoyen'], rel=1e-12)
    assert an['premier_zero'] == pytest.approx(an['premier_zero_j0_rmoyen'], rel=0.01)
    si = s['sinusoide']
    img = BR.forme('sinusoide', n, 10.0, si['p'], 0.0)
    V = BR.tf(img)
    assert abs(V[c, c]) == pytest.approx(si['centre'], rel=1e-14)
    fp = int(si['f_pic'])
    assert abs(V[c, c + fp]) == pytest.approx(si['pic'], rel=1e-13)
    assert abs(V[c, c - fp]) == pytest.approx(si['pic'], rel=1e-13)
    assert (np.abs(V) > 1e-9 * si['centre']).sum() == 3
    assert BR.parseval(img, V)[0] == pytest.approx(si['energie'], rel=1e-13)


def test_bricolage_pinceau_hermitien_et_aller_retour():
    """Traits dans le spectre : le symétrique suit (V(−f) = V(f)*), l'image refaite reste réelle ; aller-retour
    exact ; une seule FFT par lecture quel que soit le nombre de traits ; échange module/phase."""
    import numpy as np
    from coupole.modules.anim import bricolage as BR
    n = BR.N_BRICOLE
    for cle in BR.FORMES:
        img = BR.forme(cle, n, 30.0, 24.0, 30.0)
        assert img.min() >= 0.0 and img.max() <= 1.0 + 1e-12, cle
        V = BR.tf(img)
        assert np.allclose(np.real(BR.tf_inverse_complexe(V)), img, atol=1e-12), cle
        e_i, e_v = BR.parseval(img, V)
        assert e_v == pytest.approx(e_i, rel=1e-12), cle
    b = BR.Bricolage()
    b.poser(BR.forme('jwst', n, 60.0))
    b.spectre()
    k = b.n_fft
    A = b.valeur_pinceau('spectre')
    pts = [(128 + 20 + t, 128 + 10 - t / 2) for t in range(40)]
    for q0, q1 in zip(pts, pts[1:]):
        b.trait('spectre', [q0, q1], 2.5, A)
    b.trait('spectre', [(0.0, 0.0), (5.0, 128.0)], 1.0, A)                      # bords de Nyquist compris
    b.trait('spectre', [(128.0, 128.0)], 0.0, 0.0)                              # le centre gommé
    assert b.n_fft == k                                                         # aucune FFT pendant les traits
    I = b.image()
    assert b.n_fft == k + 1 and b.imag_max < 1e-13
    V = b.spectre()
    assert b.n_fft == k + 1 and BR.ecart_hermitien(V) < 1e-15
    assert V[128, 128] == 0 and abs(V[128 - 10 + 20, 128 + 20]) == pytest.approx(A, rel=1e-14)
    e_i, e_v = BR.parseval(I, V)
    assert e_v == pytest.approx(e_i, rel=1e-12)
    # pinceau dans l'image : la valeur posée, les cases touchées
    b.zero()
    b.trait('image', [(10.0, 10.0), (30.0, 10.0)], 2.0, 1.0)
    I = b.image()
    assert I[10, 10] == 1.0 and I[10, 30] == 1.0 and I[12, 20] == 1.0 and I[13, 20] == 0.0 and I[10, 33] == 0.0
    assert BR.cases_pinceau(n, [(5.2, 7.7)], 0.0).sum() == 1
    assert b.valeur_pinceau('image') == 1.0 and b.valeur_pinceau('spectre') == pytest.approx(I.sum())
    # échange module/phase : chaque hybride ressemble à l'image qui lui donne sa phase
    A_ = BR.forme('radiogalaxie', n)
    B_ = BR.forme('jwst', n, 60.0)
    ab, ba = BR.echange(BR.tf(A_), BR.tf(B_))
    assert BR.correlation(ab, B_) > 0.5 > BR.correlation(ab, A_)
    assert BR.correlation(ba, A_) > 0.3 > BR.correlation(ba, B_)
    assert BR.correlation(A_, A_) == pytest.approx(1.0)
    # image chargée : luminance Rec. 601, ligne 0 en bas ; place gardant les proportions
    rgba = np.zeros((n, n, 4), dtype=np.uint8)
    rgba[0, :, :] = (255, 0, 0, 255)
    rgba[n - 1, :, :] = (0, 0, 255, 128)
    g = BR.niveaux_de_gris(rgba.ravel(), n)
    assert g[n - 1, 0] == pytest.approx(0.299) and g[0, 0] == pytest.approx(0.114 * 128 / 255)
    assert BR.place_image(2, 1, n) == (0, 64, 256, 128) and BR.place_image(300, 600, n) == (64, 0, 128, 256)


def test_bricolage_durees():
    """Chaque opération (forme, trait, FFT, échange, rendu du panneau) en moins de 100 ms."""
    import time
    from coupole.modules.anim import bricolage as BR
    n = BR.N_BRICOLE

    def duree(f):
        t = time.perf_counter()
        f()
        return time.perf_counter() - t
    b = BR.Bricolage()
    for cle in BR.FORMES:
        assert duree(lambda: b.poser(BR.forme(cle, n, 60.0, 24.0, 15.0))) < 0.1, cle
    assert duree(b.spectre) < 0.1
    A = b.valeur_pinceau('spectre')
    assert duree(lambda: b.trait('spectre', [(140.0, 130.0), (200.0, 180.0)], 30.0, A)) < 0.1
    assert duree(b.image) < 0.1
    V = b.spectre()
    assert duree(lambda: BR.echange(V, V)) < 0.1


def test_bricolage_interface(app_qt):
    """Troisième montage : réglages montrés, forme posée, trait à la souris dans l'image puis dans le spectre (FFT à
    l'affichage seulement), gomme, remise à zéro, image chargée, échange module/phase."""
    import time
    import numpy as np
    from PyQt6.QtCore import QPointF
    from PyQt6.QtGui import QColor, QImage
    from coupole.modules.anim.animations.synthese import Synthese
    a = Synthese()
    a.resize(1100, 760)
    a.montage.setCurrentIndex(a.montage.findData('bricoler'))
    assert not a.forme._boite.isHidden() and a.masque._boite.isHidden() and a.modele._boite.isHidden()
    v = dict(a.valeurs())
    assert v['L’image'] == 'double fente (largeur a, écart d = p)'
    assert v['La théorie annonce'] == 'des franges tous les n / d = 6,4 cycles par champ, sous l’enveloppe de la fente'
    assert v['Énergie : Σ I² et Σ |V|² / n² (Parseval)'] == '1\u202f280 et 1\u202f280'
    assert v['Image réelle (symétrie hermitienne)'].startswith('oui')
    a.forme.setCurrentIndex(a.forme.findData('disque'))
    assert dict(a.valeurs())['La théorie annonce'].endswith('= 15,6 cycles par champ')     # 3,832 × 256 / (2π × 10)
    a.taille.setValue(20.0)
    assert dict(a.valeurs())['Énergie : Σ I² et Σ |V|² / n² (Parseval)'] == '1\u202f257 et 1\u202f257'
    t = time.perf_counter()
    a.image(1100, 700)
    assert time.perf_counter() - t < 0.1
    ax = a._ax_image
    n0 = a.brico.n_fft
    t = time.perf_counter()
    assert a.presser(QPointF(ax.px(-60), ax.py(-60)), None)
    for k in range(20):
        a.glisser(QPointF(ax.px(-60 + 3 * k), ax.py(-60)), 0, 0)
    assert time.perf_counter() - t < 0.1 and a.brico.n_fft == n0                  # aucune FFT pendant le trait
    a.relacher(QPointF(0, 0))
    assert a.brico.n_fft == n0 + 1
    assert dict(a.valeurs())['L’image'] == 'disque (rayon a), retouchée'
    assert 'La théorie annonce' not in dict(a.valeurs())
    a.image(1100, 700)
    ax = a._ax_module
    a.outil.setCurrentIndex(a.outil.findData('gommer'))
    assert a.presser(QPointF(ax.px(40), ax.py(40)), None)
    a.glisser(QPointF(ax.px(60), ax.py(20)), 0, 0)
    a.relacher(QPointF(0, 0))
    V = a.brico.spectre()
    assert V[128 + 40, 128 + 40] == 0 and V[128 - 40, 128 - 40] == 0
    assert dict(a.valeurs())['Image réelle (symétrie hermitienne)'].startswith('oui')
    a.remettre_a_zero()
    v = dict(a.valeurs())
    assert v['L’image'] == 'vide' and v['Énergie : Σ I² et Σ |V|² / n² (Parseval)'] == '0 et 0'
    a.outil.setCurrentIndex(a.outil.findData('dessiner'))
    a.image(1100, 700)
    ax = a._ax_module
    assert a.presser(QPointF(ax.px(8), ax.py(0)), None)                          # un point du spectre vide
    a.relacher(QPointF(0, 0))
    assert dict(a.valeurs())['L’image'] == 'un dessin'
    I = a.brico.image()
    assert I.max() > 0 and I.min() < 0 and a.brico.imag_max < 1e-12             # des franges réelles
    # image chargée : PNG écrit ici, moitié blanche
    import tempfile, os
    q = QImage(40, 20, QImage.Format.Format_RGB32)
    q.fill(QColor('black'))
    for x in range(20):
        for y in range(20):
            q.setPixelColor(x, y, QColor('white'))
    chemin = os.path.join(tempfile.mkdtemp(), 'essai.png')
    assert q.save(chemin)
    assert a.charger_fichier(chemin)
    v = dict(a.valeurs())
    assert v['L’image'] == 'l’image chargée'
    e = float(v['Énergie : Σ I² et Σ |V|² / n² (Parseval)'].split(' et ')[0].replace('\u202f', '').replace('\xa0', '')
              .replace(' ', '').replace(',', '.'))
    assert 12000 < e < 21000
    assert not a.charger_fichier(chemin + '.absent')
    # échange module/phase
    a.forme.setCurrentIndex(a.forme.findData('jwst'))
    a.taille.setValue(60.0)
    a.c_echange.setChecked(True)
    v = dict(a.valeurs())
    assert v['Module de l’image, phase de B'].startswith('corrélation ')
    assert not a.image(1100, 700).isNull() and not a.image(420, 900).isNull()
    a.reinitialiser()
    assert a.montage.currentData() == 'synthese' and a.contenu == 'forme'


# ---------------------------------------------------------------- les miroirs du JWST
def test_jwst_airy_et_anneau_par_fft():
    """Disque plein de 6,5 m et anneau de Hubble (sans bras) : la FFT de la pupille échantillonnée redonne la tache
    d'Airy et celle d'un anneau, calculées par Sage aux mêmes cases."""
    from coupole.modules.anim import pupille as P
    s = sage('jwst')
    d = P.psf(P.disque(6.5), 2.0, 64)
    for k, v in s['airy_65'].items():
        assert d[64, 64 + int(k)] == pytest.approx(v, abs=3e-4), k
        assert d[64 + int(k), 64] == pytest.approx(v, abs=3e-4), k
    h = P.psf(P.hubble(bras=False), 0.6, 64)
    for k, v in s['anneau_24_033'].items():
        assert h[64, 64 + int(k)] == pytest.approx(v, abs=1e-3), k


def test_jwst_dix_huit_segments_figure_exacte():
    """Les 18 segments sans secondaire : figure de diffraction exacte (TF d'un hexagone × facteur de réseau, Sage) le
    long des axes, des aigrettes (perpendiculaires aux bords) et des taches du réseau."""
    from coupole.modules.anim import pupille as P
    s = sage('jwst')
    I = P.psf(P.jwst(secondaire=False), 2.0, 64)
    for cle, v in s['hex18'].items():
        qx, qy = (int(x) for x in cle.split(','))
        assert I[64 + qy, 64 + qx] == pytest.approx(v, abs=2e-4, rel=0.02), cle
    assert P.jwst(secondaire=False).aire == pytest.approx(s['aire_18'], rel=1e-3)
    # aigrettes : à 32 cases, la direction perpendiculaire aux bords (90°) l'emporte de loin sur 0°
    assert s['hex18']['0,32'] > 10 * s['hex18']['32,0']


def test_jwst_strehl_piston_et_marechal():
    from coupole.modules.anim import pupille as P
    s = sage('jwst')
    for t in s['strehl_piston']:
        p = P.jwst(piston=t['pistons'], secondaire=False)
        assert P.strehl_axe(p, t['lambda']) == pytest.approx(t['exact'], abs=1e-4), t['graine']
        assert P.marechal(p, t['lambda']) == pytest.approx(t['marechal'], abs=1e-4), t['graine']
        assert p.sigma_ddm() == pytest.approx(t['sigma_ddm_nm'], rel=1e-3), t['graine']
        # erreurs modérées : le maximum de l'image est sur l'axe (pistons seuls) ; fortes, la lumière part en tavelures
        if t['exact'] > 0.5:
            assert P.strehl(P.psf(p, t['lambda'])) == pytest.approx(P.strehl_axe(p, t['lambda']), rel=1e-9)
    # petites erreurs : exp(−σ²) à 1 % près ; grandes : Maréchal sous-estime
    petit, grand = s['strehl_piston'][0], s['strehl_piston'][4]
    assert abs(petit['exact'] - petit['marechal']) < 0.01
    assert grand['exact'] > grand['marechal'] + 0.01
    pi, ti, tl = P.erreurs_hasard(7, 20.0)
    for a, b in zip(pi + ti + tl, sum(s['tirage_7_20'], [])):
        assert a == pytest.approx(b, abs=1e-12)


def test_jwst_chaine_paraxiale_et_bras():
    from coupole.modules.anim import jwst_optique as J, pupille as P
    s = sage('jwst')
    c = J.chaine()
    for k in ('f1', 'b2', 'm2', 'z_inter', 'b3', 'm3', 'z_foyer', 'efl12', 'efl', 'f_nombre'):
        assert c[k] == pytest.approx(s['chaine'][k], rel=1e-12), k
    assert abs(s['chaine']['ecart_efl12']) < 0.003 and abs(s['chaine']['ecart_efl']) < 0.012
    # le faisceau du bord du primaire tient dans le secondaire (0,369 m) et le pointage fin (0,086 m)
    assert s['chaine']['y_secondaire'] < 0.738 / 2 and s['chaine']['y_fsm'] < 0.1725 / 2
    r = J.rayon(3.3026)
    assert abs(r[2][1]) < 0.369 and abs(r[5][1]) < 0.0863
    assert r[3] == (pytest.approx(c['z_inter']), 0.0) and r[-1] == (pytest.approx(c['z_foyer']), 0.0)
    # largeur des bras déduite des 0,9 m² cachés
    assert P.aire_cachee_par_bras(0.125) == pytest.approx(s['bras']['aire_0.125'], rel=2e-3)
    assert P.LARGEUR_BRAS == pytest.approx(s['bras']['largeur_deduite'], abs=0.002)
    n = s['nombres']
    assert P.lambda_sur_d_mas(2.0, 6.5) == pytest.approx(n['ld_2um_mas'], rel=1e-12)
    assert P.pixel_mas(2.0) == pytest.approx(n['pixel_2um_mas'], rel=1e-12)
    p = P.jwst(piston=[150.0 / 2 * (1 if k % 2 else -1) for k in range(18)], secondaire=False)
    assert P.marechal(p, 2.0) == pytest.approx(n['marechal_150nm_2um'], abs=1e-3)


def test_jwst_pupilles_et_segments():
    from coupole.modules.anim import pupille as P
    assert len(P.CENTRES) == 18 and len(set(P.CENTRES)) == 18
    # numéros : 1 en haut de l'anneau intérieur, 7 en haut de l'anneau extérieur ; clic → segment
    assert P.segment_sous(*P.CENTRES[0]) == 0 and P.CENTRES[0][0] == pytest.approx(0.0, abs=1e-12)
    assert P.CENTRES[6][1] == pytest.approx(2 * P.PAS_SEGMENTS)
    assert P.segment_sous(0.0, 0.0) is None                     # trou central
    assert P.segment_sous(0.0, P.PAS_SEGMENTS - P.SEGMENT_PLATS / 2 - 0.0035) is None   # interstice
    sans = P.jwst(presents=[k != 3 for k in range(18)], secondaire=False)
    assert sans.aire == pytest.approx(17 / 18 * P.jwst(secondaire=False).aire, rel=2e-3)
    # le secondaire tient dans le trou central : il ne cache aucun segment ; décalé, si
    a0 = P.jwst(largeur=0.0).aire
    assert a0 == pytest.approx(P.jwst(secondaire=False).aire, rel=1e-9)
    assert P.jwst(largeur=0.0, decal=(0.8, 0.0)).aire < a0 - 0.1
    # tip seul : l'image du segment se déplace, le Strehl (pic) baisse
    q = P.jwst(tip=[3000.0 if k == 0 else 0.0 for k in range(18)])
    assert P.strehl(P.psf(q, 2.0)) < 0.95
    # même surface : le disque équivalent
    d = P.disque_meme_aire(P.jwst())
    assert d.aire == pytest.approx(P.jwst().aire, rel=3e-3)
    # Hubble : anneau moins les bras et les patins
    h = P.hubble()
    assert 3.80 < h.aire < 3.90


def test_jwst_interface(app_qt):
    from PyQt6.QtCore import QPointF
    from coupole.modules.anim.animations.jwst import Jwst
    a = Jwst()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Focale primaire + secondaire'] == '59,5 m (publiée : 59,4 m)'
    assert v['Focale du télescope'] == '132,8 m (publiée : 131,4 m)'
    assert v['Rôle'].startswith('Collecter la lumière')
    assert not a.image(1100, 700).isNull()
    # clic sur le secondaire → son rôle
    ax = a._ax_trajet[0]
    assert a.presser(QPointF(ax.px(7.17), ax.py(0.0)), None)
    assert a.miroir.currentData() == 'secondaire'
    assert dict(a.valeurs())['Rôle'].startswith('Renvoyer la lumière')
    for k in ('tertiaire', 'fsm', 'instruments'):
        a.miroir.setCurrentIndex(a.miroir.findData(k))
        assert not a.image(700, 900).isNull()
    a.montage.setCurrentIndex(a.montage.findData('pupille'))
    v = dict(a.valeurs())
    assert v['Rapport de Strehl (pic)'] == '1,000' and v['Erreur de front d’onde (rms)'] == '0 nm'
    assert v['λ / D (D = 6,5 m)'] == '63,5 mas'
    assert v['Surface collectrice (modèle)'].startswith('26,28 m², 18 segments hexagonaux parfaits (publiée : 25,4 m²')
    assert not a.image(1100, 760).isNull()
    # clic sur le segment 9, piston de 500 nm : 1 µm de front d'onde, une demi-onde à 2 µm → (16/18)² ≈ 0,79
    ax = a._ax_pupille
    from coupole.modules.anim import pupille as P
    x, y = P.CENTRES[8]
    assert a.presser(QPointF(ax.px(x), ax.py(y)), None)
    assert a.segment.value() == 9.0
    a.piston.setValue(500.0)
    assert a.pistons[8] == 500.0
    s1 = float(dict(a.valeurs())['Rapport de Strehl (pic)'].replace(',', '.'))
    assert s1 == pytest.approx((16 / 18) ** 2, abs=0.01)
    # changer de segment : les réglages montrent le nouveau, le 9 garde son piston
    a.segment.setValue(2.0)
    assert a.piston.value() == 0.0 and a.pistons[8] == 500.0
    a.segment.setValue(9.0)
    assert a.piston.value() == 500.0
    # double-clic : retire le segment
    a.image(1100, 760)
    ax = a._ax_pupille
    assert a.double_clic(QPointF(ax.px(x), ax.py(y)))
    assert not a.presents[8] and not a.c_present.isChecked()
    assert dict(a.valeurs())['Surface collectrice (modèle)'].startswith('24,77 m², 17 segments hexagonaux parfaits')
    a.phaser()
    assert all(a.presents) and not any(a.pistons) and a.piston.value() == 0.0
    a.sigma.setValue(40.0)
    a.hasard()
    v = dict(a.valeurs())
    assert v['Erreur de front d’onde (rms)'] != '0 nm'
    for k in ('parfait', 'disque', 'hubble'):
        a.comparer.setCurrentIndex(a.comparer.findData(k))
        for ch in (8, 16, 32):
            a.champ.setCurrentIndex(a.champ.findData(ch))
            assert not a.image(900, 700).isNull()
    a.c_secondaire.setChecked(False)
    a.rotation.setValue(30.0)
    a.decal_x.setValue(0.5)
    a.c_etirer.setChecked(False)
    a.lam.setValue(28.0)
    assert not a.image(640, 900).isNull()
    a.reinitialiser()
    assert all(a.presents) and not any(a.pistons) and a.montage.currentData() == 'trajet'


# ---------------------------------------------------------------- seeing contre diffraction
def test_seeing_constantes_et_tirages():
    from coupole.modules.anim import pupille as P, turbulence as T
    s = sage('seeing')
    c = s['constantes']
    assert T.COEF_D == pytest.approx(c['coef_D'], rel=1e-14)
    assert T.C_SPECTRE == pytest.approx(c['C_spectre'], rel=1e-14)
    assert c['coef_D_par_integrale'] == pytest.approx(c['coef_D'], rel=1e-6)        # 6,88 = 2 ∫∫ Φ (1 − cos)
    assert T.COEF_FTM == pytest.approx(3.44, abs=0.005) and abs(c['C_spectre'] - 0.023) < 2e-4
    assert T.FWHM_SEEING == pytest.approx(s['fwhm_seeing'], abs=1e-4)
    assert T.normales(5, 20) == pytest.approx(s['normales_5'], abs=1e-12)
    g = P.Aleatoire(9)
    assert T.normales(9, 9000) == pytest.approx([g.gauss() for _ in range(9000)], abs=1e-12)


def test_seeing_fonction_de_structure():
    """Écran FFT + sous-harmoniques : moyenne sur 8 écrans de la fonction de structure, comparée à l'espérance exacte
    calculée par Sage pour la même grille, elle-même proche de Fried 6,88 (r/r₀)^(5/3) (à 11 % jusqu'à 4 r₀)."""
    import numpy as np
    from coupole.modules.anim import turbulence as T
    s = sage('seeing')['structure']
    dec = s['decalages']
    haut = np.zeros(len(dec))
    for g in range(1, 9):
        e = T.Ecran(g, s['r0'], s['dx'])
        haut += T.structure(e.haut, dec)
    haut /= 8
    for k, d in enumerate(dec):
        if d <= 16:
            assert haut[k] == pytest.approx(s['sans_sous_harmoniques'][k], rel=0.06), d
        if d <= 16:                                       # r ≤ 4 r₀
            assert 0.88 < s['moyenne'][k] / s['fried'][k] < 0.95, d
        assert s['moyenne'][k] / s['fried'][k] > 0.8, d
    # sous-harmoniques seules : espérance exacte retrouvée sur 400 tirages (les grandes échelles varient beaucoup)
    v = np.arange(T.N) * s['dx']
    acc = np.zeros(len(dec))
    for g in range(1, 401):
        e = T.Ecran.__new__(T.Ecran)
        e.n, e.dx = T.N, s['dx']
        gg = T.normales(g, 2 * 8 * T.N_SOUS)
        df = 1.0 / (T.N * s['dx'])
        e.modes, o = [], 0
        for p in range(1, T.N_SOUS + 1):
            dfp = df / 3 ** p
            for iy in (-1, 0, 1):
                for ix in (-1, 0, 1):
                    if ix or iy:
                        fx, fy = ix * dfp, iy * dfp
                        amp = math.sqrt(T.C_SPECTRE * s['r0'] ** (-5 / 3) * math.hypot(fx, fy) ** (-11 / 3)) * dfp
                        e.modes.append((fx, fy, complex(gg[o], gg[o + 1]) * amp))
                        o += 2
        acc += T.structure(e.bas(v, v[:1]), dec)
    acc /= 400
    attendu = [a - b for a, b in zip(s['moyenne'], s['sans_sous_harmoniques'])]
    for k, d in enumerate(dec):
        if d >= 8:
            assert acc[k] == pytest.approx(attendu[k], rel=0.15), d


def test_seeing_pose_longue_theorique():
    from coupole.modules.anim import diffraction as D, turbulence as T
    s = sage('seeing')
    for dr, c in s['pose_longue'].items():
        dr = float(dr)
        for t, v in c['points'].items():
            assert T.pose_longue(float(t), dr) == pytest.approx(v, abs=2e-5 + 1e-3 * v), (dr, t)
        assert T.fwhm_pose_longue(dr) == pytest.approx(c['fwhm_lambda_sur_D'], rel=2e-4), dr
    # D ≫ r₀ : 0,976 λ/r₀ ; D ≪ r₀ : la tache d'Airy (FWHM 1,029 λ/D)
    assert T.fwhm_pose_longue(68.0) / 68.0 == pytest.approx(0.9787, abs=5e-4)
    assert T.fwhm_pose_longue(300.0) / 300.0 == pytest.approx(s['fwhm_seeing'], abs=2e-3)
    assert s['fwhm_seeing'] == pytest.approx(0.98, abs=0.005)
    for t, v in s['limite_airy'].items():
        assert v['pose_longue_D_sur_r0_0.001'] == pytest.approx(v['airy'], abs=1e-4), t
        assert T.pose_longue(float(t), 0.001) == pytest.approx(D.airy(math.pi * float(t)), abs=3e-5), t
    assert T.fwhm_pose_longue(0.001) == pytest.approx(s['fwhm_airy'], rel=1e-4)
    assert s['norme_ftm'] == pytest.approx(1.0, rel=1e-6)
    n = s['nombres']
    assert n['seeing_500_r0_12cm_sec'] == pytest.approx(0.84, abs=0.005)
    assert n['r0_2200_m'] == pytest.approx(T.r0_lambda(0.12, 2.2), rel=1e-12) and n['r0_2200_m'] == pytest.approx(0.71, abs=0.005)
    assert n['seeing_2200_sec'] == pytest.approx(0.62, abs=0.005)
    assert n['rayleigh_82_2200_sec'] == pytest.approx(0.068, abs=0.001)
    assert T.tau0_ms(0.12, 10.0) == pytest.approx(n['tau0_ms_r0_12cm_v10'], rel=1e-12)


def test_seeing_poses_simulees():
    """Pose longue simulée (écrans indépendants) contre la théorie ; D ≪ r₀ : tache d'Airy qui se déplace."""
    import numpy as np
    from coupole.modules.anim import turbulence as T
    # D ≫ r₀ (un 8,2 m, r₀ = 12 cm) : 60 écrans indépendants, à 8 % de la théorie (le basculement du front d'onde,
    # tiré au hasard, converge lentement : 0,93″ après 20 écrans, 0,83″ après 60)
    acc = None
    for g in range(1, 61):
        s = T.Simulation(8.2, 0.12, 0.5, g)
        I = s.pose_courte()
        acc = I if acc is None else acc + I
        assert I.max() < 0.05                              # tavelures : Strehl instantané faible
    f = T.fwhm_mesuree(acc) * s.pixel_sec
    th = T.fwhm_pose_longue(s.d / s.r0l) * s.lam * 1e-6 / s.d * T.SEC_PAR_RAD
    assert f == pytest.approx(th, rel=0.08) and th == pytest.approx(0.84, abs=0.01)
    assert T.champ_tronque(s.r0l, s.dx)
    # D ≪ r₀ (5 cm, r₀ = 40 cm) : la pose courte est une tache d'Airy presque parfaite
    s = T.Simulation(0.05, 0.40, 0.5, 3)
    I = s.pose_courte()
    assert I.max() > 0.85 and not T.champ_tronque(s.r0l, s.dx)
    assert T.fwhm_mesuree(s.diffraction()) * s.pixel_sec == pytest.approx(
        1.029 * 0.5e-6 / 0.05 * T.SEC_PAR_RAD, rel=0.03)
    # le vent déplace l'écran : la phase au temps t est celle de t = 0 décalée de v t
    s = T.Simulation(1.0, 0.12, 0.5, 4, vent=10.0)
    a = s.phase(0.0)
    b = s.phase(3 * s.dx / 10.0)
    assert np.allclose(b[:, 3:], a[:, :-3], atol=1e-9)
    # même écran, autre λ : phase × 500 nm / λ
    assert np.allclose(T.Simulation(1.0, 0.12, 1.0, 4).ecran.haut, T.Simulation(1.0, 0.12, 1.0, 4).ecran.haut)
    assert T.pas_pupille(1.0, 0.12) == pytest.approx(0.03) and T.pas_pupille(0.1, 0.12) == pytest.approx(0.1 / 32)
    assert T.pas_pupille(8.2, 0.05) == pytest.approx(8.2 / 256)


def test_seeing_interface(app_qt):
    from coupole.modules.anim.animations.seeing import Seeing
    a = Seeing()
    a.arreter() if a.en_lecture else None
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['r₀ à cette longueur d’onde'] == '12,0 cm à 0,50 µm'
    assert v['Régime'] == 'D/r₀ = 8,33 > 1 : turbulence ; tavelures'
    assert v['Turbulence λ/r₀'] == '0,86″ (seeing 0,98 λ/r₀ : 0,84″)'
    assert v['Diffraction λ/D'] == '103 mas (Rayleigh 1,22 λ/D : 126 mas)'
    assert v['Temps de cohérence τ₀ = 0,314 r₀/v'] == '3,8 ms'
    assert v['Largeur de la pose longue (simulée)'].endswith('une seule pose courte')
    assert not a.image(1100, 760).isNull()
    for _ in range(5):
        a.pas(0.1)
    assert a._n == 6 and a.temps == pytest.approx(0.01)
    assert dict(a.valeurs())['Temps simulé'] == '10,0 ms'
    assert dict(a.valeurs())['Largeur de la pose longue (simulée)'].endswith(', 6 poses courtes')
    a.effacer()
    assert dict(a.valeurs())['Largeur de la pose longue (simulée)'].endswith('une seule pose courte')
    a.d.setValue(0.1)
    v = dict(a.valeurs())
    assert v['Régime'].startswith('D/r₀ = 0,83 < 1') and v['Nombre de tavelures ≈ (D/r₀)²'] == 'une seule tache'
    a.nouvel_ecran()
    assert a.graine == 2
    a.c_etirer.setChecked(True)
    a.d.setValue(8.2)
    a.r0.setValue(3.0)
    assert 'champ de l’image réduit' in dict(a.valeurs())['Échantillonnage']
    assert not a.image(640, 900).isNull()
    a.lam.setValue(2.2)
    assert 'champ' not in dict(a.valeurs())['Échantillonnage']
    a.vent.setValue(0.0)
    assert dict(a.valeurs())['Temps de cohérence τ₀ = 0,314 r₀/v'] == '—'
    a.reinitialiser()
    assert a.graine == 1 and a.d.value() == 1.0


# ---------------------------------------------------------------- foyers et trains de miroirs
def test_foyers_chaine_paraxiale_vlt():
    """Focales Nasmyth et Cassegrain recalculées depuis le Report 58 (Sage, rationnels exacts) et comparées aux
    valeurs de l'ESO ; M3 retombe à 2,5 m (Report 61) et le foyer Cassegrain à 5 m sous M3 (Report 58)."""
    from coupole.modules.anim import trains_miroirs as T
    s = sage('foyers')['chaine']
    n, c = T.chaine(), T.chaine(T.DEPLACEMENT_M2)
    for k in ('a2', 'b2', 'm', 'efl', 'z_foyer'):
        kk = 'y_foyer' if k == 'z_foyer' else k
        assert n[kk] == pytest.approx(s['nasmyth'][k], rel=1e-12), k
        assert c[kk] == pytest.approx(s['cassegrain'][k], rel=1e-12), k
    assert T.y_m3() == pytest.approx(s['z_m3'], rel=1e-12)
    assert abs(T.y_m3() - 2.5) < 0.003 and abs(s['ecart_cass_mm']) < 4.0
    assert abs(s['ecart_nasmyth_publie']) < 2e-4 and abs(s['ecart_cass_publie']) < 5e-4
    assert T.foyer('nasmyth')['f_d'] == pytest.approx(s['f_nasmyth'], rel=1e-12)
    assert T.foyer('cassegrain')['f_d'] == pytest.approx(s['f_cass_8115'], rel=1e-12)
    assert T.foyer('cassegrain')['f_d'] == pytest.approx(T.F_CASSEGRAIN_PUBLIE, abs=0.006)
    assert T.foyer('nasmyth')['echelle_um'] == pytest.approx(s['echelle_nasmyth_um'], rel=1e-12)
    assert round(T.foyer('nasmyth')['echelle_um']) == T.ECHELLE_PUBLIEE['nasmyth']
    assert abs(T.foyer('cassegrain')['echelle_um'] - T.ECHELLE_PUBLIEE['cassegrain']) < 1.0
    assert T.foyer('primaire')['f_d'] == pytest.approx(s['f_primaire'])


def test_foyers_coude_et_transmissions():
    from coupole.modules.anim import trains_miroirs as T
    s = sage('foyers')
    c = s['coude']
    # distances entre miroirs recalculées des coordonnées : à 1 mm des valeurs publiées
    assert c['ecart_max_mm'] <= 1.0
    assert T.foyer('coude')['echelle_um'] == pytest.approx(c['echelle_um'], rel=1e-12)
    assert abs(c['echelle_um'] - T.ECHELLE_PUBLIEE['coude']) < 2.0
    for k, r in T.REVETEMENTS:
        for n in (1, 2, 3, 8):
            assert T.transmission(r, n) == pytest.approx(s['transmission'][k][str(n)], rel=1e-12), (k, n)
    t = s['transmission']
    assert T.R_ARGENT_VISIBLE == pytest.approx(t['r_ag_deduit'], rel=1e-12)
    # 0,85 redonne les 72 % et 61 % du Report 58 (racines à 0,2 % près)
    assert abs(t['racines_report58']['cass_72'] - 0.85) < 0.002 and abs(t['racines_report58']['nasmyth_61'] - 0.85) < 0.002
    assert T.obstruction() == pytest.approx(s['obstruction'], rel=1e-12)
    assert [T.N_MIROIRS[k] for k in T.FOYERS] == [1, 2, 3, 8]


def test_foyers_trace_exact_et_coniques():
    """Tracé exact (Sage : racines du polynôme en 100 bits) : éventails aux mêmes points, étalements, mise au point ;
    coniques du Ritchey-Chrétien (3ᵉ ordre de Schroeder, Sage) proches des valeurs publiées."""
    import math as m
    from coupole.modules.anim import trains_miroirs as T
    s = sage('foyers')
    ev = s['eventails']
    assert T.N_EVENTAIL == ev['grille_n']
    for comb, cas in ev['cas'].items():
        for th, w in cas.items():
            t = float(th) / 60.0 * m.pi / 180.0
            ref = 0.5 * (T.tracer(comb, 1e-3, t)[1] + T.tracer(comb, -1e-3, t)[1])
            for p, e in zip(ev['p'], w['eps_um']):
                assert (T.tracer(comb, p, t)[1] - ref) * 1e6 == pytest.approx(e, abs=1e-6), (comb, th, p)
            e = T.eventail(comb, float(th))
            assert e['etalement'] * 1e6 == pytest.approx(w['etalement_um'], abs=1e-6)
            assert e['etalement_net'] * 1e6 == pytest.approx(w['etalement_net_um'], abs=1e-6)
            assert e['mise_au_point'] * 1e3 == pytest.approx(w['mise_au_point_mm'], abs=1e-6)
    # sur l'axe : Newton et Cassegrain classique parfaits ; RC publié à quelques µm
    assert ev['cas']['newton']['0']['etalement_um'] < 1e-6 and ev['cas']['cassegrain']['0']['etalement_um'] < 1e-5
    assert ev['cas']['rc']['0']['etalement_um'] < 5.0
    # à 10′ au meilleur plan : Newton ≈ 35″, Cassegrain ≈ coma d'un f/15 (0,5″), RC < 0,01″
    assert 34 < ev['cas']['newton']['10']['etalement_net_sec'] < 36
    assert ev['cas']['cassegrain']['10']['etalement_net_sec'] == pytest.approx(
        T.coma_parabole_sec(10, T.chaine()['efl'] / 8.0), rel=0.03)
    assert ev['cas']['rc']['10']['etalement_net_sec'] < 0.01
    co = s['coma']
    assert T.coma_parabole_sec(10, 1.8) == pytest.approx(co['newton_10'], rel=1e-12)
    assert co['cassegrain_2_mesure_sec'] == pytest.approx(co['cassegrain_2_theorie_sec'], rel=0.005)
    rc = s['rc']
    k1, k2 = T.rc_troisieme_ordre()
    assert k1 == pytest.approx(rc['K1_3e_ordre'], rel=1e-12) and k2 == pytest.approx(rc['K2_3e_ordre'], rel=1e-12)
    assert T.k2_cassegrain_classique() == pytest.approx(rc['K2_cassegrain_classique'], rel=1e-12)
    for k in ('K1', 'K2'):
        assert abs(rc[k + '_exact'] - rc[k + '_publie']) < abs(rc[k + '_3e_ordre'] - rc[k + '_publie'])
    assert (T.K1, T.K2) == (rc['K1_publie'], rc['K2_publie'])


def test_foyers_rotation_de_champ():
    """Formules du Report 63 confirmées par dérivation symbolique ; tableau 1 du Report 63 refait (Sage) ; positions,
    vitesses et rotation pendant une pose comparées à Sage (intégrale numérique)."""
    from coupole.modules.anim import trains_miroirs as T
    import math as m
    s = sage('foyers')
    r = s['rotation']
    assert r['formules_ecart_max'] < 1e-20
    assert T.OMEGA_SEC == pytest.approx(r['omega_sec'], rel=1e-12)
    for c in r['cas']:
        a, A, p = T.positions(c['phi'], c['dec'], c['h'])
        assert m.degrees(a) == pytest.approx(c['hauteur'], abs=1e-9)
        assert m.degrees(A) == pytest.approx(c['azimut_sud'], abs=1e-9)
        assert m.degrees(p) == pytest.approx(c['parallactique'], abs=1e-9)
        assert T.taux_rotation(c['foyer'], c['phi'], c['dec'], c['h']) == pytest.approx(c['taux_sec'], rel=1e-9)
        assert T.rotation_pendant(c['foyer'], c['phi'], c['dec'], c['h'], c['pose']) == pytest.approx(
            c['rotation_deg'], abs=1e-6), c
    t = s['report63']
    assert t['cass_ON_min_par_s'] == pytest.approx(t['publie']['cass_ON'], rel=0.002)
    assert t['nasmyth_ON_min_par_s'] == pytest.approx(t['publie']['nasmyth_ON'], rel=0.002)
    assert t['cass_OS_min_par_s'] == pytest.approx(t['publie']['cass_OS'], rel=0.002)
    assert t['coude_ON_sec_par_s'] == pytest.approx(t['publie']['coude_ON'], rel=0.001)
    assert t['coude_OS_sec_par_s'] == pytest.approx(t['publie']['coude_OS'], rel=0.001)
    # le noyau avec ω₀ = 15″/s redonne la même chose
    lat = -(24 + 37 / 60)
    assert T.taux_rotation('cassegrain', lat, -(24 + 7 / 60), 0.0) / T.OMEGA_SEC * 15 / 60 == pytest.approx(
        t['cass_ON_min_par_s'], rel=1e-9)
    assert T.taux_rotation('coude', lat, -(24 + 7 / 60), -6.0) / T.OMEGA_SEC * 15 == pytest.approx(
        t['coude_ON_sec_par_s'], rel=1e-9)
    # courbe déroulée : continue malgré le passage près du zénith
    c = T.courbe_angle('cassegrain', -24.62, -24.0, -1.0, 1.0, 240)
    assert all(abs(c[i + 1][1] - c[i][1]) < 30.0 for i in range(len(c) - 1))
    assert 150.0 < abs(c[-1][1] - c[0][1]) < 180.0          # presque un demi-tour en deux heures


def test_foyers_interface(app_qt):
    import time
    from coupole.modules.anim.animations.foyers import Foyers
    a = Foyers()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Focale équivalente'] == '120,01 m calculée (publiée : 120 m)'
    assert v['Transmission des miroirs Rⁿ'] == '61,4 % (R = 0,850, n = 3)'
    assert v['Échelle au foyer'] == '582 µm par seconde d’arc, soit 1,72″ par mm (publiée : 582 µm)'
    assert v['Champ total (publié)'] == '30′, soit 1 047 mm au foyer'
    assert not a.image(1100, 700).isNull()
    a.foyer.setCurrentIndex(a.foyer.findData('cassegrain'))
    assert dict(a.valeurs())['Rapport f/D'] == 'f/13,41 (publié : f/13,4106, pupille de 8,115 m)'
    a.foyer.setCurrentIndex(a.foyer.findData('coude'))
    a.revetement.setCurrentIndex(a.revetement.findData('ag_visible'))
    v = dict(a.valeurs())
    assert v['Focale équivalente'].startswith('399 m') and v['Transmission des miroirs Rⁿ'].startswith('60,6 %')
    assert not a.image(700, 900).isNull()
    a.montage.setCurrentIndex(a.montage.findData('combinaisons'))
    # réglages sans effet : masqués (pas grisés) ; M2 masqué pour le Newton
    assert a.latitude.isHidden() and not a.champ.isHidden() and a.foyer._boite.isHidden()
    assert not a.ecart.isHidden() and not a.decentre.isHidden()
    assert dict(a.valeurs())['M2 déplacé'].startswith('à sa place')
    v = dict(a.valeurs())
    assert v['Coniques K₁, K₂'] == 'K₁ = −1,00469 ; K₂ = −1,66926 (publiées, VLT Report 58)'
    assert v['Étalement au meilleur plan pour ce champ (rayons méridiens)'].startswith('4,4 µm = 0,008″')
    for k in ('newton', 'cassegrain', 'rc'):
        a.combinaison.setCurrentIndex(a.combinaison.findData(k))
        for th in (0.0, 15.0):
            a.champ.setValue(th)
            assert not a.image(900, 700).isNull()
    a.combinaison.setCurrentIndex(a.combinaison.findData('newton'))
    a.champ.setValue(10.0)
    assert dict(a.valeurs())['Coma d’un paraboloïde 3θ/(16 N²)'] == '34,72″'
    assert a.ecart.isHidden() and a.decentre.isHidden()
    a.montage.setCurrentIndex(a.montage.findData('rotation'))
    a.foyer.setCurrentIndex(a.foyer.findData('nasmyth'))
    assert a.champ.isHidden() and a.combinaison._boite.isHidden() and a.revetement._boite.isHidden()
    assert not a.latitude.isHidden() and not a.foyer._boite.isHidden()
    v = dict(a.valeurs())
    assert v['Vitesse en ce moment'] == '24,70″ par seconde, soit 24,70° par heure'
    assert v['Rotation pendant la pose'] == '25,45° en 60 min'
    a.declinaison.setValue(-24.6)
    a.horaire.setValue(0.0)
    assert 'zénith' in dict(a.valeurs())['Position (azimut compté du sud vers l’ouest)']
    a.horaire.setValue(6.0)
    a.declinaison.setValue(60.0)
    assert 'horizon' in dict(a.valeurs())['Position (azimut compté du sud vers l’ouest)']
    # budget : chaque dessin bien sous 100 ms
    for m in ('foyers', 'combinaisons', 'rotation'):
        a.montage.setCurrentIndex(a.montage.findData(m))
        t0 = time.perf_counter()
        assert not a.image(1100, 760).isNull()
        assert time.perf_counter() - t0 < 0.1, m
    a.reinitialiser()
    assert a.montage.currentData() == 'foyers' and a.declinaison.value() == -40.0



def test_foyers_m2_deplace_contre_sage():
    """M2 écarté ou décentré : foyer paraxial (rationnels exacts), éventail au plan nominal et au meilleur plan,
    déplacement de l'image (tracé en 100 bits, Sage)."""
    from coupole.modules.anim import trains_miroirs as T
    s = sage('foyers')['m2']
    for ec, v in s['foyer_deplace_mm'].items():
        assert 1000.0 * T.foyer_deplace('rc', float(ec)) == pytest.approx(v, abs=1e-9)
    assert T.foyer_deplace('newton', 0.01) == 0.0
    # 1 + m² ≈ 70 ; M2 écarté de 28,2 mm : le foyer arrive au Cassegrain du VLT (à 4 mm près)
    assert 70.0 < s['un_plus_m2'] < 71.0 and abs(s['cass_par_m2_mm']) < 4.0
    for c in s['cas']:
        args = (c['comb'], c['champ'], c['ecart'], c['decentre'])
        e = T.eventail(*args)
        assert 1000.0 * e['image'] == pytest.approx(c['image_mm'], abs=1e-6)
        assert 1e6 * e['etalement'] == pytest.approx(c['etalement_um'], abs=1e-5)
        assert 1e6 * e['etalement_net'] == pytest.approx(c['etalement_net_um'], abs=1e-5)
        assert 1000.0 * e['mise_au_point'] == pytest.approx(c['mise_au_point_mm'], abs=1e-6)
        dx = T.image_paraxiale(*args) - T.image_paraxiale(c['comb'], c['champ'])
        assert 1000.0 * dx == pytest.approx(c['deplacement_image_mm'], abs=1e-6)
    # sans déplacement, rien ne change (mêmes valeurs qu'avant les réglages de M2)
    assert T.eventail('rc', 10.0, 0.0, 0.0) == T.eventail('rc', 10.0)


def test_foyers_image_de_l_etoile():
    """Le point dessiné est l'image de l'étoile : les rayons de l'éventail y convergent (étalement minimal près de ce
    plan), hors de l'axe à θ ≠ 0 ; il suit le foyer quand M2 est écarté."""
    import math as m
    from coupole.modules.anim import trains_miroirs as T
    for comb, th, ec in (('rc', 10.0, 0.0), ('cassegrain', 15.0, 0.0), ('rc', 10.0, 0.0282), ('rc', 5.0, -0.02),
                         ('newton', 10.0, 0.0)):
        e = T.eventail(comb, th, ec)
        x, y = T.image_etoile(comb, th, ec, 0.0, e)
        t = th / 60.0 * m.pi / 180.0

        def etalement(yp):
            xs = []
            for p in e['p']:
                pts, _ = T.tracer(comb, p, t, ec)
                (xa, ya), (xb, yb) = pts[-2], pts[-1]
                xs.append(xb + (yp - yb) * (xb - xa) / (yb - ya))
            return max(xs) - min(xs), sum(xs) / len(xs)
        w0, xm = etalement(y)
        assert xm == pytest.approx(x, abs=1e-12)
        for dy in (-0.05, 0.05):                       # 5 cm de part et d'autre : plus étalé
            assert etalement(y + dy)[0] > w0
        assert x == pytest.approx(T.focale(comb, ec) * t, abs=0.003)   # f θ : hors de l'axe, pas au foyer sur l'axe
    y0 = T.image_etoile('rc', 0.0)[1]
    assert T.image_etoile('rc', 0.0, 0.0282)[1] - y0 == pytest.approx(T.foyer_deplace('rc', 0.0282), rel=0.03)


def test_foyers_etiquettes_dans_leur_cadre(app_qt):
    """Étiquettes des foyers (VLT) et de l'image de l'étoile : dans leur cadre, jamais sur le cadre voisin (le « foyer
    Nasmyth » débordait sur le graphique des transmissions), à 1000 et 1366 px de large."""
    from coupole.modules.anim import dessin
    from coupole.modules.anim.animations.foyers import Foyers
    a = Foyers()
    for m, regl in (('foyers', {'foyer': 'nasmyth'}), ('foyers', {'foyer': 'coude'}), ('foyers', {'foyer': 'cassegrain'}),
                    ('combinaisons', {'combinaison': 'rc'}), ('combinaisons', {'combinaison': 'newton'})):
        a.montage.setCurrentIndex(a.montage.findData(m))
        for k, v in regl.items():
            w = getattr(a, k)
            w.setCurrentIndex(w.findData(v))
        for l, h in ((1000, 330), (1366, 640), (700, 900)):
            assert not a.image(l, h).isNull()
            panneaux = [t['panneau'] for t in dessin.titres_poses()]
            assert len(panneaux) == 2
            for bx, by, bw, bh in dessin.etiquettes_posees():
                assert any(px - 1 <= bx and bx + bw <= px + pw + 1 and py - 1 <= by and by + bh <= py + ph + 1
                           for px, py, pw, ph in panneaux), (m, regl, l, h, (bx, by, bw, bh), panneaux)


# ---------------------------------------------------------------- optique adaptative et étoile laser
def test_oa_fitting_contre_sage():
    """Résidu du miroir idéal (vent nul, étoile sur l'axe) : moyenne sur 6 écrans contre l'espérance exacte de la grille
    filtrée (Sage), elle-même proche de a (d/r₀)^(5/3), a = 0,274 (filtre idéal) ≈ 0,28 (Hardy 1998)."""
    import numpy as np
    from coupole.modules.anim import optique_adaptative as O
    s = sage('optique_adaptative')
    f = s['fitting']
    assert O.A_FILTRE == pytest.approx(f['a_disque'], rel=1e-13)
    assert f['a_disque_par_integrale'] == pytest.approx(f['a_disque'], rel=1e-9)
    assert abs(f['ecart_hardy_disque']) < 0.03 and f['a_carre'] == pytest.approx(0.231, abs=0.001)
    g = s['grille']
    for n, c in g['cas'].items():
        acc = []
        for graine in range(1, 7):
            sy = O.Systeme(g['d'], g['r0'], g['lambda'], int(n), vent=0.0, graine=graine)
            assert sy.dx == pytest.approx(g['dx'], rel=1e-14) and sy.kc2 == c['kc2']
            acc.append(O.variance(sy.residu(), sy.t))
        assert np.mean(acc) == pytest.approx(c['variance_grille'], rel=0.08), n
        # la grille ne contient pas les fréquences plus fines que 1/(2 dx) : 88 à 99 % de la formule
        assert 0.85 < c['variance_grille'] / c['formule_disque'] < 1.0, n


def test_oa_marechal_tau0_theta0():
    import numpy as np
    from coupole.modules.anim import optique_adaptative as O, pupille as P, turbulence as T
    s = sage('optique_adaptative')
    # défocalisation pure sur une pupille de 128 cases : Strehl sur l'axe (FFT) contre la valeur exacte de Sage
    t = T.disque(1.0, 1.0 / 128)
    m = t.shape[0]
    v = (np.arange(m) - (m - 1) / 2.0) / 64.0
    X, Y = np.meshgrid(v, v)
    for sig, c in s['marechal']['cas'].items():
        sig = float(sig)
        phi = sig * math.sqrt(3) * (2 * (X * X + Y * Y) - 1)
        F = P.champ_focal(t * np.exp(1j * phi), 16, 512)
        axe = float(abs(F[16, 16]) ** 2) / float(t.sum()) ** 2
        assert axe == pytest.approx(c['exact_defocalisation'], rel=2e-3), sig
        assert abs(c['marechal'] - c['exact_defocalisation']) < (0.006 if sig <= 0.5 else 0.03)
    assert s['marechal']['controle_symbolique'] < 1e-12
    # résidu simulé : pic de l'image contre exp(−σ²) (σ² petit, bande K)
    sy = O.Systeme(8.2, 0.12, 2.2)
    v1 = O.variance(sy.residu(), sy.t)
    assert float(sy.image_avec().max()) == pytest.approx(math.exp(-v1), abs=0.01)
    n = s['nombres']
    assert n['coef_0314'] == pytest.approx(0.314, abs=5e-4) and n['exposant_lambda'] == '2'
    assert T.tau0_ms(0.12, 10.0) == pytest.approx(n['tau0_ms_500'], rel=1e-12)
    assert O.modele(8.2, n['r0_2200'], 20, 1000.0, 10.0, 0, 3000.0)['tau0_ms'] == pytest.approx(n['tau0_ms_2200'],
                                                                                                    rel=1e-12)
    assert O.theta0_sec(0.12, 3000.0) == pytest.approx(n['theta0_sec_500_h3km'], rel=1e-12)
    assert O.theta0_sec(n['r0_2200'], 3000.0) == pytest.approx(n['theta0_sec_2200_h3km'], rel=1e-12)
    mo = O.modele(8.2, T.r0_lambda(0.12, 2.2), 20, 1000.0, 10.0, 0.0, 3000.0)
    for k in ('fitting', 'temporel', 'strehl'):
        assert mo[k] == pytest.approx(n['vlt_k_20'][k], rel=1e-12), k
    # θ = θ₀ : 1 rad² ; σ² ∝ λ⁻²
    th0 = O.theta0_sec(T.r0_lambda(0.12, 1.65), 3000.0)
    assert O.modele(8.2, T.r0_lambda(0.12, 1.65), 20, 1e9, 10.0, th0, 3000.0)['aniso'] == pytest.approx(1.0)
    a, b = O.modele(8.2, T.r0_lambda(0.12, 0.5), 20, 500.0, 10.0, 7.0, 3000.0), \
        O.modele(8.2, T.r0_lambda(0.12, 2.2), 20, 500.0, 10.0, 7.0, 3000.0)
    assert a['total'] / b['total'] == pytest.approx((2.2 / 0.5) ** 2, rel=1e-12)
    g = s['laser']
    assert O.Systeme(8.2, 0.12, 2.2, guide='laser').alpha * 8.2 == pytest.approx(g['empreinte_8_2_h3km'], rel=1e-14)
    for d, c in g['recouvrement'].items():
        assert O.recouvrement(4.1, 4.1, float(d)) == pytest.approx(c['formule'], rel=1e-12)
    assert O.recouvrement(4.1, 3.0, 2.0) == pytest.approx(g['recouvrement_inegal']['r1_4.1_r2_3_s_2'], rel=1e-12)
    assert g['photons_22W_589nm'] == pytest.approx(6.5e19, rel=0.01)


def test_oa_comportements():
    """Ce que l'animation doit montrer : infrarouge meilleur, actionneurs, retard, anisoplanétisme, laser."""
    from coupole.modules.anim import optique_adaptative as O
    S = lambda **k: O.Systeme(**{'d': 8.2, 'r0_500': 0.12, 'lam': 2.2, **k})
    st = lambda s: float(s.image_avec(0.0).max())
    assert st(S(lam=0.5)) < 0.2 < 0.8 < st(S())
    assert st(S(n_act=6)) < st(S(n_act=20)) < st(S(n_act=40))
    assert st(S(lam=1.0, f_boucle=50.0, vent=30.0)) < st(S(lam=1.0, f_boucle=3000.0, vent=30.0))
    th0 = O.theta0_sec(O.T.r0_lambda(0.12, 1.65), 3000.0)
    assert st(S(lam=1.65, theta_sec=2 * th0)) < 0.5 * st(S(lam=1.65))
    # même écran sans vent : la correction mesurée sur l'axe est la partie basse elle-même (résidu = partie haute)
    s = S(vent=0.0)
    assert O.variance(s.correction(), s.t) + O.variance(s.residu(), s.t) == pytest.approx(
        O.variance(s.phase(), s.t), rel=0.02)
    # laser : cône (empreinte réduite) ; sans étoile naturelle, le basculement reste : pic décalé, image nette
    sans = S(guide='laser', tt_naturel=False, h=8000.0)
    avec = S(guide='laser', tt_naturel=True, h=8000.0)
    assert O.variance(sans.residu(), sans.t) > 5 * O.variance(avec.residu(), avec.t)
    assert sans.decalage_sec(sans.image_avec()) > 0.02 and avec.decalage_sec(avec.image_avec()) < 0.01
    assert st(sans) > 0.7 * st(avec)                          # nette, seulement déplacée
    assert st(avec) < st(S(h=8000.0))                         # l'effet de cône coûte (couche à 8 km)
    assert S(guide='laser', h=8000.0).recouvrement() == pytest.approx((1 - 8 / 90) ** 2)
    assert S(theta_sec=0.0).recouvrement() == 1.0 and S(theta_sec=60.0, h=15000.0).recouvrement() < 0.5
    assert S().actionneurs() == 316 and S(n_act=40).actionneurs() == 1264
    # fronts d'onde du vent : la phase à t est celle de 0 décalée de v t (même écran que « seeing »)
    import numpy as np
    s = S(vent=10.0)
    assert np.allclose(s.phase(3 * s.dx / 10.0)[:, 3:], S(vent=10.0).phase(0.0)[:, :-3], atol=1e-9)


def test_oa_interface(app_qt):
    from coupole.modules.anim.animations.optique_adaptative import OptiqueAdaptative
    a = OptiqueAdaptative()
    a.arreter() if a.en_lecture else None
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['r₀ et seeing à λ (diffraction λ/D)'] == '71,0 cm ; seeing 0,62″ (55 mas)'
    assert v['Miroir déformable'] == '20 × 20, 316 dans la pupille ; pas d = 41,0 cm, d/r₀ = 0,58'
    assert v['Boucle'] == '1 000 Hz : retard 1,00 ms ; τ₀ = 0,314 r₀/v = 22,3 ms'
    assert v['Bilan du modèle (rad² à λ)'] == ('fitting 0,112 + retard 0,006 + anisoplanétisme 0,000 = 0,118 ; '
                                               'Strehl exp(−σ²) = 0,889')
    assert v['Strehl simulé (pic)'].endswith('pic à 0,0 mas du centre')
    assert v['Angle isoplanétique θ₀ = 0,314 r₀/h'] == '15,3″ (couche à 3,0 km) ; empreintes communes : 100 %'
    assert a.c_tt.isHidden()
    assert not a.image(1100, 760).isNull()
    for _ in range(3):
        a.pas(0.1)
    assert a.temps == pytest.approx(0.006)
    assert dict(a.valeurs())['Échantillonnage, temps simulé'] == '6,41 cm par case, 130 cases sur la pupille ; 6,0 ms'
    a.guide.setCurrentIndex(1)
    assert not a.c_tt.isHidden()
    assert 'cône et tip-tilt : simulés seulement' in dict(a.valeurs())['Bilan du modèle (rad² à λ)']
    a.c_tt.setChecked(False)
    assert dict(a.valeurs())['Étoile guide'].endswith('tip-tilt non corrigé')
    a.nouvel_ecran()
    assert a.graine == 2 and a.temps == 0.0
    a.c_etirer.setChecked(True)
    a.d.setValue(0.5)
    a.lam.setValue(0.5)
    assert 'cm dans la couche' in dict(a.valeurs())['Étoile guide']
    assert not a.image(640, 900).isNull()
    a.vent.setValue(0.0)
    assert dict(a.valeurs())['Boucle'].endswith('= ∞ ms')
    a.reinitialiser()
    assert a.graine == 1 and a.d.value() == 8.2 and a.guide.currentData() == 'naturelle' and a.c_tt.isHidden()


# ---------------------------------------------------------------- lentilles, chromatisme et rapport f/D
def test_lentilles_indices_sellmeier():
    """Indices de N-BK7 et F2 (Sellmeier, catalogue SCHOTT 2017) recalculés par Sage en rationnels exacts ; n_d et ν_d
    retombent sur les valeurs publiées du catalogue."""
    from coupole.modules.anim import lentilles as L
    s = sage('lentilles')
    for v in L.VERRES:
        for k, n in s['verres'][v]['n'].items():
            assert L.indice(v, L.RAIES[k]) == pytest.approx(n, rel=1e-14), (v, k)
        for lam, n in zip((400, 500, 600, 700, 750), s['verres'][v]['n_400_750']):
            assert L.indice(v, lam) == pytest.approx(n, rel=1e-14)
        assert L.abbe(v) == pytest.approx(s['verres'][v]['nu_d'], rel=1e-12)
        assert L.partielle(v) == pytest.approx(s['verres'][v]['P_gF'], rel=1e-12)
        assert abs(s['verres'][v]['ecart_nd_catalogue']) < 5e-7
        assert abs(s['verres'][v]['ecart_nu_catalogue']) < 0.005
        nd, vd = L.CATALOGUE[v]
        assert round(L.indice(v, L.RAIES['d']), 5) == pytest.approx(nd) and round(L.abbe(v), 2) == pytest.approx(vd)


def test_lentilles_foyers_doublet_et_taches():
    from coupole.modules.anim import lentilles as L
    s = sage('lentilles')
    for v in L.VERRES:
        for k, f in s['simples'][v]['f'].items():
            assert L.focale(v, 1000.0, L.RAIES[k]) == pytest.approx(f, rel=1e-12)
        assert L.chromatisme(v, 1000.0, 100.0)['ecart_fc'] == pytest.approx(s['simples'][v]['ecart_fc'], rel=1e-10)
        # l'écart F–C d'une lentille simple vaut presque f/ν (à 2 % près)
        assert s['simples'][v]['ecart_fc'] == pytest.approx(s['simples'][v]['f_sur_nu'], rel=0.02)
    d = s['doublet']
    k1, k2 = L.courbures('doublet', 1000.0)
    assert k1 == pytest.approx(d['K1'], rel=1e-12) and k2 == pytest.approx(d['K2'], rel=1e-12)
    c = L.chromatisme('doublet', 1000.0, 100.0)
    for k, f in d['f'].items():
        assert c['f'][k] == pytest.approx(f, rel=1e-12)
    assert abs(c['ecart_fc']) < 1e-9 and c['secondaire'] == pytest.approx(d['secondaire'], rel=1e-9)
    assert c['lambda_min'] == pytest.approx(d['lambda_min'], abs=1e-4)
    assert c['f_min'] == pytest.approx(d['f_min'], rel=1e-12)
    assert 1900 < 1000.0 / c['secondaire'] < 2100                      # spectre secondaire ≈ f/2 000
    assert d['g_moins_F'] == pytest.approx(d['classique_g_moins_F'], rel=0.01)   # formule (P₂ − P₁)/(ν₁ − ν₂)
    for lam, df in d['courbe']:
        assert L.focale('doublet', 1000.0, lam) - 1000.0 == pytest.approx(df, abs=1e-9)
    for k in L.LENTILLES:
        t = L.chromatisme(k, 1000.0, 100.0)['taches_um']
        for r in ('F', 'C'):
            assert t[r] == pytest.approx(s['taches'][k][r], rel=1e-9)
    assert c['airy_sec'] == pytest.approx(s['taches']['airy_sec_100mm'], rel=1e-12)
    assert L.AIRY_FWHM == pytest.approx(s['airy_fwhm_lambda_sur_d'], abs=1e-8)
    assert [x for x, _ in L.courbe_decalage('nbk7', 1000.0, 7)] == [400.0, 450.0, 500.0, 550.0, 600.0, 650.0, 700.0, 750.0]


def test_lentilles_rapport_fd():
    """Échelle et échantillonnage (exemple du cours : 250 mm à f/8, pixels de 3,76 µm → 103″/mm, 0,39″), largeur de
    l'étoile, part du flux dans le pixel central (intégrale de Sage), éclairement 1/N²."""
    import math as m
    from coupole.modules.anim import lentilles as L
    s = sage('lentilles')
    assert L.SEC_PAR_RAD == pytest.approx(s['sec_par_rad'], rel=1e-15)
    co = s['fd']['cours']
    assert L.echelle_sec_mm(2000.0) == pytest.approx(co['echelle_250_f8'], rel=1e-14)
    assert L.echantillonnage(3.76, 2000.0) == pytest.approx(co['pixel_376'], rel=1e-14)
    assert round(co['echelle_250_f8']) == 103 and round(co['pixel_376'], 2) == 0.39
    for c in s['fd']['cas']:
        r = L.rapport_fd(c['d'], c['n'], c['p'], c['seeing'], c['lam'])
        assert r['pixel'] == pytest.approx(c['pixel'], rel=1e-13)
        assert r['fwhm'] == pytest.approx(c['fwhm'], rel=1e-8)
        assert r['diffraction'] == pytest.approx(c['diffraction'], rel=1e-13)
        assert r['pixels_par_fwhm'] == pytest.approx(c['pixels_par_fwhm'], rel=1e-8)
        assert r['part_centrale'] == pytest.approx(c['part_centrale'], rel=1e-7)
        assert r['eclairement'] == pytest.approx(c['eclairement'], rel=1e-15)
    r = L.rapport_fd(250.0, 8.0, 3.76, 2.5, 550.0)
    assert r['etendu_relatif'] == r['pic_etoile_relatif'] == r['pose_relative'] == pytest.approx(1.0)
    assert r['etat'] == 'sur'
    r4 = L.rapport_fd(250.0, 4.0, 3.76, 2.5, 550.0)
    assert r4['etendu_relatif'] == pytest.approx(4.0) and r4['pose_relative'] == pytest.approx(0.25)
    assert L.rapport_fd(500.0, 8.0, 3.76, 2.5, 550.0)['flux_etoile_relatif'] == pytest.approx(4.0)
    g = L.pixels_etoile(0.39, 2.5, 4)
    assert g[4][4] == pytest.approx(L.part_pixel_central(0.39, 2.5), rel=1e-12)
    assert sum(map(sum, g)) == pytest.approx(m.erf(9 * 0.39 / 2 / (m.sqrt(2) * 2.5 / 2.354820045)) ** 2, rel=1e-9)
    assert [L.etat_echantillonnage(x) for x in (1.5, 2.0, 2.5, 3.0, 3.5)] == ['sous', 'bien', 'bien', 'bien', 'sur']


def test_lentilles_interface(app_qt):
    import time
    from coupole.modules.anim.animations.lentilles import Lentilles
    a = Lentilles()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Constringence ν = (n(d) − 1)/(n(F) − n(C))'] == '64,17 (catalogue : ν = 64,17, n(d) = 1,5168)'
    assert v['Écart des foyers du rouge et du bleu'] == 'f(C) − f(F) = 15,49 mm, presque f/ν = 15,6 mm'
    assert a.diametre_fd.isHidden() and not a.focale.isHidden()
    a.lentille.setCurrentIndex(a.lentille.findData('doublet'))
    v = dict(a.valeurs())
    assert v['Spectre secondaire'] == 'f(F) − f(d) = 0,500 mm, soit f/2 002 ; focale la plus courte à 557 nm'
    assert v['Écart des foyers du rouge et du bleu'] == '0,000 mm : F et C au même foyer'
    for k in ('nbk7', 'f2', 'doublet'):
        a.lentille.setCurrentIndex(a.lentille.findData(k))
        for f in (200.0, 3000.0):
            a.focale.setValue(f)
            assert not a.image(900, 700).isNull()
    a.montage.setCurrentIndex(a.montage.findData('fd'))
    assert not a.diametre_fd.isHidden() and a.focale.isHidden()
    v = dict(a.valeurs())
    assert v['Échantillonnage 206 265 p/f'] == '0,388″ par pixel'
    assert v['Pixels sur la largeur de l’étoile'].startswith('6,6 : suréchantillonné')
    a.rapport.setValue(4.0)
    v = dict(a.valeurs())
    assert v['Objet étendu : (D/f)², signal par pixel, pose'].startswith('0,0625 ; × 4,00 par pixel ; pose × 0,25')
    a.rapport.setValue(1.5)
    assert 'sous-échantillonné' in dict(a.valeurs())['Pixels sur la largeur de l’étoile']
    for m in ('chromatisme', 'fd'):
        a.montage.setCurrentIndex(a.montage.findData(m))
        t0 = time.perf_counter()
        assert not a.image(1100, 760).isNull()
        assert time.perf_counter() - t0 < 0.1, m
    a.reinitialiser()
    assert a.montage.currentData() == 'chromatisme' and a.rapport.value() == 8.0


# ---------------------------------------------------------------- spectrographe et résolution spectrale
def test_spectrographe_si_et_profil():
    """Si (sin_integral de Sage), largeur de sinc², creux de Rayleigh 8/π² ; profil fente × sinc² comparé à
    l'intégrale numérique de Sage, et sa largeur à mi-hauteur."""
    from coupole.modules.anim import spectrographe as S
    s = sage('spectrographe')
    for x, v in s['si']:
        assert S.si(x) == pytest.approx(v, rel=1e-14, abs=1e-15)
        assert S.si(-x) == pytest.approx(-v, rel=1e-14, abs=1e-15)
    assert S.largeur_profil(1e-9, 1.0) == pytest.approx(s['fwhm_sinc2'], rel=1e-12)
    assert S.RAYLEIGH_CREUX == pytest.approx(s['rayleigh_creux'], rel=1e-14) == pytest.approx(s['rayleigh_8_pi2'])
    for c in s['profils']:
        assert S.profil(0.0, c['a'], c['d']) == pytest.approx(c['p0'], rel=1e-12)
        assert S.largeur_profil(c['a'], c['d']) == pytest.approx(c['fwhm'], rel=1e-10)
        for x, v in c['valeurs']:
            assert S.profil(x * c['d'], c['a'], c['d']) == pytest.approx(v, rel=1e-10, abs=1e-14)


def test_spectrographe_reseau_et_cours():
    """Équation des réseaux, N, R = m N, image de la fente, dispersion, fente sur le ciel (Sage) ; exemples du cours :
    1 200 traits/mm sur 5 cm → 60 000 traits, 0,01 nm à 600 nm ; CD au pas de 1,6 µm : 14,5° et 25,9°."""
    from coupole.modules.anim import spectrographe as S
    s = sage('spectrographe')
    for c in s['reseau']:
        d = S.instrument(*c['cas'])
        assert d['possible']
        for k in ('beta', 'n', 'r_diff', 'delta', 'fente_nm', 'r_fente', 'dispersion', 'image_fente', 'faisceau',
                  'f_tel', 'fente_ciel'):
            assert d[k] == pytest.approx(c[k], rel=1e-12), k
        assert d['r_instr'] <= min(d['r_fente'], d['r_diff'] / S.largeur_profil(0.0, 1.0)) + 1e-6
    co = s['cours']
    d = S.instrument(600.0, 1200, 1, 0.0, 50.0, 5.0, 500.0, 500.0, 8.2)
    assert d['n'] == co['n_1200_5cm'] and d['delta'] == pytest.approx(co['dlambda_600'])
    assert S.angle_sortie(400.0, 625.0, 1, 0.0) == pytest.approx(co['cd_violet'], rel=1e-12)
    assert S.angle_sortie(700.0, 625.0, 1, 0.0) == pytest.approx(co['cd_rouge'], rel=1e-12)
    assert S.angle_sortie(589.0, 1800.0, 2, 10.0) is None
    assert not S.instrument(589.0, 1800, 2, 10.0, 50.0, 50.0, 500.0, 500.0, 8.2)['possible']


def test_spectrographe_paires_et_creux():
    from coupole.modules.anim import spectrographe as S
    s = sage('spectrographe')
    for k, p in s['paires'].items():
        assert S.r_necessaire(k) == pytest.approx(p['r_necessaire'], rel=1e-12)
        if 'thermique_nm' in p:
            assert S.largeur_thermique(k) == pytest.approx(p['thermique_nm'], rel=1e-12)
        else:
            assert S.largeur_thermique(k) is None
    assert s['nii_rapport'] == pytest.approx(2.963, abs=5e-4)
    for c in s['creux']:
        r = S.separation(c['source'], c['a'], c['d'])
        if c['creux'] > 0.999:
            assert r['etat'] == 'confondues'
        else:
            assert r['creux'] == pytest.approx(c['creux'], rel=1e-6, abs=1e-9), c
            assert r['x_min'] == pytest.approx(c['x_min'], abs=1e-4)
    # le cours (II.54) : R = 1 000 confond les deux raies à 0,32 nm, R = 4 000 les sépare (largeur à mi-hauteur)
    for r_voulu, etat in ((1000.0, 'confondues'), (4000.0, 'resolues')):
        delta = 500.0 / r_voulu / S.largeur_profil(0.0, 1.0)
        assert S.separation('cours', 1e-9, delta)['etat'] == etat
    xs = [588.7 + 0.001 * k for k in range(1201)]
    y = S.spectre('sodium', xs, 0.05, 0.01)
    assert sum(y) * 0.001 == pytest.approx(1.5, rel=0.01)          # aires 1 et 0,5


def test_spectrographe_interface(app_qt):
    import time
    from coupole.modules.anim.animations.spectrographe import Spectrographe
    a = Spectrographe()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Traits éclairés N ; R = m N ; δ = λ/(m N)'] == '60 000 ; 60 000 ; 0,0098 nm'
    assert v['Profil : largeur à mi-hauteur ; R = λ/Δλ ; Δv = c/R'] == '0,0591 nm ; 9 973 ; 30,1 km·s⁻¹'
    assert v['Les deux raies'].startswith('résolues')
    assert v['La fente sur le ciel'] == '0,09″ au télescope de 8,2 m (VLT), à f/14,1 (faisceau de 35 mm)'
    a.source.setCurrentIndex(a.source.findData('cours'))
    a.reseau.setCurrentIndex(a.reseau.findData('300'))
    a.longueur.setValue(10.0)
    a.fente.setValue(500.0)
    a.f_coll.setValue(300.0)
    assert dict(a.valeurs())['Les deux raies'] == 'confondues : une seule bosse'
    a.reseau.setCurrentIndex(a.reseau.findData('1800'))
    a.ordre.setCurrentIndex(a.ordre.findData('4'))
    v = dict(a.valeurs())
    assert v['Angle de sortie β (m λ ρ = sin α + sin β)'].startswith('cet ordre n’existe pas')
    assert v['Les deux raies'] == '—'
    assert not a.image(900, 700).isNull()
    a.reinitialiser()
    a.source.setCurrentIndex(a.source.findData('halpha'))
    a.fente.setValue(5.0)
    a.longueur.setValue(200.0)
    a.reseau.setCurrentIndex(a.reseau.findData('1800'))
    assert 'plus large que le profil' in dict(a.valeurs())['Largeur propre des raies']
    for src in ('cours', 'sodium', 'mercure', 'halpha', 'oii'):
        a.source.setCurrentIndex(a.source.findData(src))
        for m in ('spectrographe', 'resolution'):
            a.montage.setCurrentIndex(a.montage.findData(m))
            t0 = time.perf_counter()
            assert not a.image(1100, 760).isNull()
            assert time.perf_counter() - t0 < 0.1, (src, m)
    a.reinitialiser()
    assert a.montage.currentData() == 'spectrographe' and a.fente.value() == 50.0


# ---------------------------------------------------------------- microlentille gravitationnelle
def test_microlentille_paczynski_et_images():
    from coupole.modules.anim import microlentille as ml
    s = sage('microlentille')
    for u, a in s['paczynski']:
        assert ml.amplification(u) == pytest.approx(a, rel=1e-12), u
    for u, a in s['cours'].items():
        assert ml.amplification(float(u)) == pytest.approx(a, rel=1e-12)
    assert round(ml.amplification(0.15), 1) == 6.7 and round(ml.amplification(0.6), 1) == 1.9   # cours III.13
    for c in s['images']:
        tp, tm, ap, am = ml.images_ponctuelle(c['u'])
        assert (tp, tm, ap, am) == pytest.approx((c['tp'], c['tm'], c['ap'], c['am']), rel=1e-12)
        assert ap + am == pytest.approx(c['a'], rel=1e-12)
    for c in s['einstein']:
        m, dl, ds, te = c['cas']
        th = ml.theta_e_mas(m, dl, ds)
        assert th == pytest.approx(c['theta_mas'], rel=1e-10)
        assert ml.rayon_einstein_ua(th, dl) == pytest.approx(c['r_e_ua'], rel=1e-10)
        assert ml.mouvement_mas_an(th, te) == pytest.approx(c['mu'], rel=1e-10)
    assert ml.theta_e_mas(0.3, 8.0, 8.0) == 0.0
    assert ml.TERRES_PAR_SOLEIL == pytest.approx(s['terres_par_soleil'], rel=1e-12)
    e, o = ml.EVENEMENTS['ogle390'], s['ogle']
    assert e['rho'] == pytest.approx(o['rho'], rel=1e-12) and e['alpha'] == pytest.approx(o['alpha_deg'], rel=1e-12)
    assert ml.amplification(e['u0']) == pytest.approx(o['a_max_paczynski'], rel=1e-12)
    assert round(ml.amplification(e['u0']), 1) == pytest.approx(o['a_max_publie'], abs=0.11)    # publié : 3,0
    assert 10 ** e['logq'] * e['masse'] * ml.TERRES_PAR_SOLEIL == pytest.approx(o['planete_terres'], rel=1e-12)


def test_microlentille_lentille_double():
    import numpy as np
    from coupole.modules.anim import microlentille as ml
    s = sage('microlentille')
    for c in s['double']:
        z = complex(*c['zeta'])
        ims, amps, garde = ml.images_double(np.array([z]), c['q'], c['s'])
        assert int(garde.sum()) == c['n_images'], c
        trouve = sorted([[w.real, w.imag] for w in ims[0][garde[0]]])
        assert np.allclose(trouve, c['images'], atol=1e-7), c
        assert ml.amplification_double(np.array([z]), c['q'], c['s'])[0] == pytest.approx(c['a'], rel=1e-9), c
    q0 = s['q_nul']
    assert ml.amplification_double(np.array([0.3 + 0.1j]), 1e-12, 1.5)[0] == pytest.approx(q0['paczynski'], rel=1e-9)
    cr = s['critiques']
    crit, caus = ml.critiques_caustiques(cr['q'], cr['s'])
    assert len(crit) == cr['n']
    assert caus.real.max() == pytest.approx(cr['caustique_xmax'], abs=1e-9)
    assert caus.real.min() == pytest.approx(cr['caustique_xmin'], abs=1e-9)
    assert caus.imag.max() == pytest.approx(cr['caustique_ymax'], abs=1e-9)


def test_microlentille_source_finie_et_ogle():
    import numpy as np
    from coupole.modules.anim import microlentille as ml
    s = sage('microlentille')
    for c in s['source_finie']:
        z = complex(*c['zeta'])
        if c['q'] is None:
            a = ml.amplification_finie_seule(np.array([z]), c['rho'])[0]
            assert a == pytest.approx(c['a_contour'], rel=1e-9), c
            assert a == pytest.approx(c['a_integrale'], rel=2e-4), c          # 40 points du bord contre l'intégrale
        else:
            bord, Z = ml.suivre_bord(np.array([z]), c['rho'], c['q'], c['s'])
            a = ml.aire_images(bord, Z, c['q'], c['s'], c['rho'])[0][0] / ml.aire_polygone(c['rho'])
            assert a == pytest.approx(c['a_contour_2000'], rel=1e-2), c       # 2 000 points : écart < 1 %
            assert c['a_contour_2000'] == pytest.approx(c['a_grille_fine'], rel=1e-2), c
    e = ml.EVENEMENTS['ogle390']
    q = 10 ** e['logq']
    caus = ml.critiques_caustiques(q, e['s'])[1]
    for c in s['ogle_courbe']:
        z = ml.trajectoire(np.array([c['tau']]), e['u0'], e['alpha'])
        a = ml.amplification_source(z, e['rho'], q, e['s'], caus)[0]
        assert a == pytest.approx(c['a'], rel=3e-3 if c['fini'] else 1e-9), c
    courbe = ml.courbe(e['u0'], e['rho'], q, e['s'], e['alpha'])
    d, t = ml.ecart_planete(courbe)
    m = s['ogle_ecart_max']
    assert d == pytest.approx(m['ecart'], abs=0.01) and t * e['te'] == pytest.approx(m['jours_apres_t0'], abs=0.3)
    assert 9.0 < t * e['te'] < 11.0      # pic vu le 9 août 2005, maximum le 31 juillet (Beaulieu et al. 2006)


def test_microlentille_temps_de_calcul():
    import time
    from coupole.modules.anim import microlentille as ml
    e = ml.EVENEMENTS['ogle390']
    for args in ((e['u0'], e['rho'], 10 ** e['logq'], e['s'], e['alpha']), (0.0, 0.05, 1e-2, 1.0, 0.0),
                 (0.02, 0.05, 1e-2, 1.0, 30.0), (0.1, 0.05, 1e-2, 0.6, 90.0), (0.005, 0.05, None, 1.0, 0.0)):
        ml.courbe(*args)
        t0 = time.perf_counter()
        c = ml.courbe(*args)
        assert time.perf_counter() - t0 < (0.3 if os.environ.get('CI') else 0.1), args
        assert (c['a'] >= 0.99).all()


def test_microlentille_interface(app_qt):
    import time
    from coupole.modules.anim.animations.microlentille import Microlentille
    a = Microlentille()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Rayon d’Einstein θE = √(4GM/c² · (Dₛ − Dₗ)/(Dₗ Dₛ))'] == '0,553 mas, soit 2,21 ua à la distance de la lentille'
    assert v['Au plus près : A(u₀) = (u₀² + 2)/(u₀ √(u₀² + 4))'].startswith('6,72 pour u₀ = 0,150')
    assert v['Pic de la planète'] == '—'
    assert a.logq.isHidden() and a.s.isHidden()
    a.evenement.setCurrentIndex(a.evenement.findData('ogle390'))
    assert a.c_planete.isChecked() and not a.logq.isHidden()
    assert a.te.value() == pytest.approx(11.03) and a.u0.value() == pytest.approx(0.359)
    v = dict(a.valeurs())
    assert v['Planète'].startswith('q = 7,6 × 10⁻⁵ : 5,6 M⊕ ; s = 1,610 θE')
    assert v['Pic de la planète'].startswith('14,7 % d’écart au plus, à t − t₀ = 10,1')
    assert v['Au plus près : A(u₀) = (u₀² + 2)/(u₀ √(u₀² + 4))'] == '2,92 pour u₀ = 0,359 (publié : A max = 3,0)'
    for k in range(12):
        a.avancer(1.0)
        t0 = time.perf_counter()
        assert not a.image(1100, 760).isNull()
        assert time.perf_counter() - t0 < 0.1, k
    a.ds.setValue(3.0)
    a.dl.setValue(5.0)
    assert dict(a.valeurs())['Rayon d’Einstein θE = √(4GM/c² · (Dₛ − Dₗ)/(Dₗ Dₛ))'].startswith('la lentille doit')
    assert not a.image(900, 700).isNull()
    a.reinitialiser()
    assert a.evenement.currentData() == 'libre' and not a.c_planete.isChecked() and a.u0.value() == 0.15


# ---------------------------------------------------------------- ondes gravitationnelles : le chirp
def test_chirp_loi_et_evenements():
    from coupole.modules.anim import chirp as ch
    s = sage('chirp')
    sy = s['symbolique']
    assert sy['tau_f_egal_formule'] and sy['f_tau_reciproque'] and sy['dphi_egal_2pi_f'] and sy['cycles_egal_formule']
    assert sy['exposant_f'] == '-3/8' and sy['exposant_h'] == '-1/4'               # cours : (t_c − t)^(−3/8), ^(−1/4)
    assert ch.T_SOLEIL == pytest.approx(s['t_soleil'], rel=1e-14)
    for c in s['cas']:
        mc, mt, d, f = c['mc'], c['m_tot'], c['d'], c['f']
        assert ch.tau_de_f(f, mc) == pytest.approx(c['tau'], rel=1e-12)
        assert ch.f_de_tau(c['tau'], mc) == pytest.approx(f, rel=1e-12)
        assert ch.fdot(f, mc) == pytest.approx(c['fdot'], rel=1e-12)
        assert ch.phase(c['tau'], mc) == pytest.approx(c['phase'], rel=1e-12)
        assert ch.amplitude(f, mc, d) == pytest.approx(c['h'], rel=1e-12)
        assert ch.separation_km(f, mt) == pytest.approx(c['a_km'], rel=1e-12)
        assert ch.f_isco(mt) == pytest.approx(c['f_isco'], rel=1e-12)
        if c['cycles_isco']:
            assert ch.cycles(f, ch.f_isco(mt), mc) == pytest.approx(c['cycles_isco'], rel=1e-11)
        assert ch.dans_la_bande(mc, mt) == pytest.approx(tuple(c['bande']), rel=1e-11)
    for m1, m2, mc in s['mc']:
        assert ch.masse_chirp(m1, m2) == pytest.approx(mc, rel=1e-12)
    for m, rs in s['rs_km']:
        assert ch.rayon_schwarzschild_km(m) == pytest.approx(rs, rel=1e-12)
    g, n = s['evenements']['gw150914'], s['evenements']['gw170817']
    e = ch.EVENEMENTS['gw150914']
    assert ch.cycles(35.0, 150.0, e['mc']) == pytest.approx(g['cycles_35_150'], rel=1e-11)
    assert round(g['cycles_35_150']) in (8, 9) and abs(g['duree_35_150'] - 0.2) < 0.05     # publié : ≈ 8 cycles, 0,2 s
    assert g['a_150_km_70'] == pytest.approx(g['publie_a_75_orbite_km'], rel=0.02)          # publié : ≃ 350 km
    assert ch.masse_chirp(36, 29) == pytest.approx(g['mc_36_29'], rel=1e-12)
    assert ch.f_isco(e['m_tot']) == pytest.approx(g['f_isco'], rel=1e-12)
    e = ch.EVENEMENTS['gw170817']
    assert ch.tau_de_f(24.0, e['mc']) == pytest.approx(n['tau_24'], rel=1e-12)
    assert n['tau_24'] == pytest.approx(n['publie_tau_24'], rel=0.01)                        # publié : ≈ 100 s
    assert ch.dans_la_bande(e['mc'], e['m_tot']) == pytest.approx((n['bande_duree'], n['bande_cycles']), rel=1e-11)


def test_chirp_etat_et_onde():
    from coupole.modules.anim import chirp as ch
    e = ch.EVENEMENTS['gw150914']
    E0, E1 = ch.etat(e['mc'], e['m_tot'], e['d'], 30.0, 0.0), ch.etat(e['mc'], e['m_tot'], e['d'], 30.0, 1.0)
    assert E0['f'] == pytest.approx(30.0, rel=1e-12) and E1['f'] == pytest.approx(ch.f_isco(e['m_tot']), rel=1e-9)
    assert E1['cycles'] == pytest.approx(0.0, abs=1e-6) and E0['cycles'] == pytest.approx(E0['cycles_total'])
    assert E1['h'] > E0['h'] and E1['a'] < E0['a']
    assert not ch.etat(e['mc'], e['m_tot'], e['d'], 100.0, 0.5)['possible']
    pts = ch.forme_onde(e['mc'], e['m_tot'], e['d'], 30.0, 2000)
    assert len(pts) == 2001 and pts[-1][0] == pytest.approx(0.0, abs=1e-12)
    assert max(abs(h) for _, h in pts) <= E1['h'] * (1 + 1e-12)
    pi = ch.piste(e['mc'], e['m_tot'], 10.0, 50)
    assert pi[0][1] == pytest.approx(10.0) and all(a[0] > b[0] for a, b in zip(pi, pi[1:]))


def test_chirp_interface(app_qt):
    import time
    from coupole.modules.anim.animations.chirp import Chirp
    a = Chirp()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Masse de chirp ℳ, avec ℳ⁵ = (m₁ m₂)³/(m₁ + m₂)'].startswith('30,40 M☉ vue par le détecteur, 28,00 M☉')
    assert v['Dans la bande de LIGO et Virgo (30 Hz – 2 kHz)'] == '0,216 s, 8,5 cycles avant la dernière orbite stable'
    assert v['Comparaison publiée'].endswith('(calcul : 8,5 cycles en 0,16 s, formule prolongée au-delà de la dernière '
                                            'orbite stable, 62,3 Hz)')
    assert v['Fin du modèle : dernière orbite stable'] == 'f = 62,3 Hz, séparation 625 km'
    assert a.m1.isHidden()
    a.systeme.setCurrentIndex(a.systeme.findData('gw170817'))
    v = dict(a.valeurs())
    assert v['Comparaison publiée'].startswith('≈ 100 s dans la bande à partir de 24 Hz') and '(calcul : 99,9 s' in v['Comparaison publiée']
    assert v['Dans la bande de LIGO et Virgo (30 Hz – 2 kHz)'].startswith('55,1 s, 2\u202f642 cycles')
    a.systeme.setCurrentIndex(a.systeme.findData('libre'))
    assert not a.m1.isHidden() and not a.distance.isHidden()
    a.m1.setValue(100.0)
    a.m2.setValue(100.0)
    a.f0.setValue(50.0)
    assert dict(a.valeurs())['Maintenant'].startswith('f₀ dépasse déjà')
    assert not a.image(900, 700).isNull()
    a.f0.setValue(10.0)
    for cle in ('gw150914', 'gw170817', 'libre'):
        a.systeme.setCurrentIndex(a.systeme.findData(cle))
        for k in range(10):
            a.avancer(0.9)
            t0 = time.perf_counter()
            assert not a.image(1100, 760).isNull()
            assert time.perf_counter() - t0 < (0.3 if os.environ.get('CI') else 0.1), (cle, k)
    a.reinitialiser()
    assert a.systeme.currentData() == 'gw150914' and a.f0.value() == 30.0


# ---------------------------------------------------------------- télescopes X : l'incidence rasante
def test_rayons_x_indices_et_reflectivites():
    from coupole.modules.anim import rayons_x as X
    s = sage('rayons_x')
    assert X.HC_EV_M * 1e9 == pytest.approx(s['hc_ev_nm'], rel=1e-15)
    for rev, pts in s['indices'].items():
        for p in pts:
            d, b = X.indice(rev, p['E'])
            assert d == pytest.approx(p['delta'], rel=1e-12) and b == pytest.approx(p['beta'], rel=1e-12)
            assert p['ecart_delta'] < 1e-6 and p['ecart_beta'] < 5e-4          # contre le calculateur du CXRO
    for p in s['reflectivites']:
        r = X.reflectivite(p['rev'], p['E'], math.radians(p['deg']))
        assert r == pytest.approx(p['R'], abs=1e-10)
        assert r == pytest.approx(p['cxro'], abs=1e-4), p                    # sorties du CXRO
    for rev, pts in s['angles_critiques_arcmin'].items():
        for e, tc in pts:
            assert X.angle_critique(rev, e) / X.ARCMIN == pytest.approx(tc, rel=1e-12)
    assert s['fresnel']['theta_c_sur_racine_2delta'].startswith('3/160*de^2 + 1/12*de + 1')
    # sous θc, presque tout est réfléchi ; à 3 θc, presque rien
    tc = X.angle_critique('au', 6400.0)
    assert X.reflectivite('au', 6400.0, 0.5 * tc) > 0.8 and X.reflectivite('au', 6400.0, 3 * tc) < 0.01


def test_rayons_x_wolter():
    from coupole.modules.anim import rayons_x as X
    s = sage('rayons_x')
    assert s['parabole_focale'] and s['hyperbole_focale']
    for c in s['traces']:
        r0, F, L, r = c['cas']
        q = X.coquille(r0, F, L)
        t = X.tracer(q, r)
        assert q['r_entree'] == pytest.approx(c['re'], rel=1e-12)
        for k in ('z2', 'r2', 'a1', 'a2', 'sortie'):
            assert t[k] == pytest.approx(c[k], rel=1e-9), (c['cas'], k)
        assert t['dans_miroir']
    x = s['xmm']
    assert X.jeu_xmm() == pytest.approx(x['jeu_mm'], rel=1e-9) and 0.0 < x['jeu_mm'] < 1.0
    a = X.angles_coquilles('xmm')
    assert len(a) == 58 and [a[0], a[-1]] == pytest.approx(x['alpha_arcmin'], rel=1e-10)
    assert a[0] < x['publie_angle_arcmin'] < a[-1]                                 # ESA : « 30′ »
    assert X.surface_geometrique('xmm') == pytest.approx(x['surface_geometrique'], rel=1e-10)
    for e, v, pub in x['surfaces']:
        assert X.surface_efficace('xmm', 'au', e) == pytest.approx(v, rel=1e-10)
        assert 1.0 < v / pub < 1.25                                               # modèle sans défauts
    c = s['chandra']
    assert X.surface_geometrique('chandra') == pytest.approx(c['surface_geometrique'], rel=1e-10)
    assert c['surface_geometrique'] == pytest.approx(c['publie_surface_libre'], rel=0.01)
    for e, v, pub in c['surfaces']:
        assert X.surface_efficace('chandra', 'ir', e) == pytest.approx(v, rel=1e-10)
        assert 1.0 < v / pub < 1.25
    for (h, b), (sh, sb), pc, pd in zip(X.cones_sortie('chandra'), c['cones'], c['publie_cones_c'], c['publie_cones_d']):
        assert h == pytest.approx(sh, rel=1e-9) and b == pytest.approx(sb, rel=1e-9)
        assert abs(h - pd) < 0.06 and abs(b - pc) < 0.06                          # tableau 4.1 du guide de Chandra
    assert X.angles_coquilles('chandra') == pytest.approx(c['alpha_arcmin'], rel=1e-10)
    courbe = X.courbe_surface('xmm', 'au')
    assert courbe[0][1] > courbe[-1][1] and len(courbe) == 120


def test_rayons_x_masque_code():
    from coupole.modules.anim import rayons_x as X
    m = sage('rayons_x')['masque']
    M, G = X.motif_mura(), X.decodage(X.motif_mura())
    assert sum(M) == m['ouverts'] == 26 and sum(G) == m['somme_G']
    corr = [sum(M[i] * G[(i + k) % 53] for i in range(53)) for k in range(53)]
    assert corr[0] == m['pic'] and sorted(set(corr)) == m['correlation'] == [0, 26]
    assert X.resolution_arcmin() == pytest.approx(m['resolution_arcmin'], rel=1e-12)
    assert round(m['resolution_arcmin']) == m['publie_resolution_arcmin']
    sc = m['scene']
    d = X.ombre([tuple(x) for x in sc['sources']], sc['fond'])
    assert d == sc['D'] and X.correler(d) == sc['correlation']
    r = X.reconstruire(d)
    assert r[3] == pytest.approx(200.0) and r[10] == pytest.approx(100.0)
    assert all(abs(v) < 1e-9 for k, v in enumerate(r) if k not in (3, 10))
    src = X.scene('trois', -20, 500.0)
    assert src[0][0] == -20 and src[1][0] == -9 and src[2][0] == 15
    assert X.scene('une', 26, 1.0)[0][0] == 26 and X.scene('deux', 20, 1.0)[1][0] == 7
    bruit = X.bruiter(X.ombre(src, 250.0), 1234)
    pic = X.reconstruire(bruit)
    assert max(range(53), key=lambda k: pic[k]) == (-20) % 53


def test_rayons_x_interface(app_qt):
    import time
    from coupole.modules.anim.animations.rayons_x import RayonsX
    a = RayonsX()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Photon'].startswith('E = 1,00 keV, λ = hc/E = 1,240 nm')
    assert v['Angle critique θc ≈ √(2δ)'].startswith('223,1′')
    a.montage.setCurrentIndex(a.montage.findData('wolter'))
    v = dict(a.valeurs())
    assert v['Télescope'].startswith('XMM-Newton : 58 miroirs')
    assert v['Angles rasants à la jonction'].startswith('de 17,4′ (coquille intérieure) à 39,7′')
    assert a.angle.isHidden() and not a.telescope._boite.isHidden()
    a.telescope.setCurrentIndex(a.telescope.findData('chandra'))
    assert a.revetement.currentData() == 'ir'
    v = dict(a.valeurs())
    assert v['Surface géométrique (anneaux d’entrée)'] == '1\u202f154 cm² (publiée : 1\u202f145 cm²)'
    a.revetement.setCurrentIndex(a.revetement.findData('au'))
    assert dict(a.valeurs())['Surface efficace sur l’axe'].endswith('(le vrai revêtement est l’iridium)')
    a.montage.setCurrentIndex(a.montage.findData('masque'))
    v = dict(a.valeurs())
    assert v['Résolution'].startswith('arctan(11,2 mm / 3\u202f200 mm) = 12,0′')
    for mont in ('reflexion', 'wolter', 'masque'):
        a.montage.setCurrentIndex(a.montage.findData(mont))
        for e in (0.1, 2.0, 12.0):
            a.energie.setValue(e)
            t0 = time.perf_counter()
            assert not a.image(1100, 760).isNull()
            assert time.perf_counter() - t0 < 0.1, (mont, e)
    a.reinitialiser()
    assert a.montage.currentData() == 'reflexion' and a.energie.value() == 1.0


# ---------------------------------------------------------------- simulation numérique : pas de temps et stabilité
def test_simulation_num_oscillateur():
    from coupole.modules.anim import simulation_num as S
    o = sage('simulation_num')['oscillateur']
    assert o['symplectique']['det'] == o['leapfrog']['det'] == '1'
    assert o['euler']['det'] == 'h^2 + 1' and o['symplectique']['seuil'] == o['leapfrog']['seuil'] == ['2']
    assert o['rk4']['seuil'] == ['2*sqrt(2)'] and o['rk4']['module_carre'] == '1/576*h^8 - 1/72*h^6 + 1'
    assert S.H_LIMITE['rk4'] == pytest.approx(2.0 * math.sqrt(2.0))
    for h, *rayons in o['rayons']:
        for sch, r in zip(S.SCHEMAS, rayons):
            assert S.rayon_spectral(sch, h) == pytest.approx(r, rel=1e-12), (sch, h)
    # Euler explicite : énergie multipliée exactement par 1 + h² à chaque pas
    tr_ = S.integrer('oscillateur', 'euler', 0.0, 20, 1.0)
    h = S.DEUX_PI / 20
    for k in (1, 7, 20):
        assert S.energie('oscillateur', tr_[k]) == pytest.approx(0.5 * (1 + h * h) ** k, rel=1e-12)
    # au-delà du seuil, la solution diverge et le calcul s'arrête
    assert len(S.integrer('oscillateur', 'leapfrog', 0.0, 3, 10.0)) < 31
    assert len(S.integrer('oscillateur', 'leapfrog', 0.0, 4, 10.0)) == 41


def test_simulation_num_kepler():
    from coupole.modules.anim import simulation_num as S
    s = sage('simulation_num')
    assert S.energie('kepler', S.depart('kepler', 0.6)) == pytest.approx(s['energie_kepler'], rel=1e-14)
    for e, t, ref in s['exact']:
        assert S.exact('kepler', e, t) == pytest.approx(tuple(ref), abs=1e-12)
    for c in s['cas']:
        tr_ = S.integrer(c['systeme'], c['schema'], c['e'], c['N'], c['n'] / c['N'])
        assert len(tr_) == c['n'] + 1
        assert tr_[-1] == pytest.approx(tuple(c['etat']), rel=1e-9, abs=1e-11), (c['systeme'], c['schema'], c['N'])
        assert S.energie(c['systeme'], tr_[-1]) == pytest.approx(c['energie'], rel=1e-9, abs=1e-12)
        t = S.DEUX_PI * c['n'] / c['N']
        assert S.ecart_position(c['systeme'], c['e'], tr_[-1], t) == pytest.approx(c['ecart'], rel=1e-6, abs=1e-11)
    p = s['pentes_kepler_e03']
    assert round(p['euler']) == 1 and round(p['leapfrog']) == 2 and round(p['rk4']) == 4
    for sch, pente in p.items():
        e1 = S.erreur_une_periode('kepler', sch, 0.3, 256)
        e2 = S.erreur_une_periode('kepler', sch, 0.3, 1024)
        assert math.log(e1 / e2) / math.log(4) == pytest.approx(pente, abs=1e-3), sch
    # les schémas symplectiques ne dérivent pas : |ΔE/E| borné sur 10 périodes ; Euler dérive
    for sch in ('symplectique', 'leapfrog'):
        de = S.derive_energie('kepler', S.integrer('kepler', sch, 0.5, 200, 10.0))
        assert max(de[-200:]) < 2.0 * max(de[:200])
    assert S.derive_energie('kepler', S.integrer('kepler', 'euler', 0.5, 200, 3.0))[-1] > 0.1


def test_simulation_num_advection():
    import numpy as np
    from coupole.modules.anim import simulation_num as S
    s = sage('simulation_num')
    vn = s['von_neumann']
    assert vn['amont']['moins_un'] == '-2*(Cn - 1)*Cn*(cos(th) - 1)'
    assert vn['ftcs']['moins_un'] == '-1/2*Cn^2*(cos(2*th) - 1)'
    for sch, c, g in s['amplification_max']:
        assert S.amplification_max(sch, c) == pytest.approx(g, rel=1e-12), (sch, c)
        assert (g <= 1 + 1e-12) == (sch != 'ftcs' and c <= 1.0)
    for c in s['advection_exacte']:
        u = np.array([0.0, 1, 1, 0, 0, 0, 0, 0])
        for _ in range(5):
            u = S.pas_advection(c['schema'], u, c['C'])
        assert u.tolist() == pytest.approx(c['u5'], abs=1e-12) and u.sum() == pytest.approx(c['masse'], abs=1e-12)
    a = S.Advection('amont', 'gauss', 100, 1.0)                 # C = 1 : décalage exact d'une case par pas
    a.avancer_jusqua(S.pas_pour(100, 1.0, 1.0))
    assert a.k == 100 and a.erreur() < 1e-12 and a.masse() == pytest.approx(a.masse0, rel=1e-12)
    a = S.Advection('lax_wendroff', 'creneau', 100, 1.2)
    a.avancer_jusqua(2000)
    assert a.explose is not None and a.explose < 2000
    assert S.gain_resolution(1000.0, 3) == pytest.approx(s['cout']['gain_1000_3d'], rel=1e-14)
    assert S.cout_relatif(2.0, 3) == 16 == int(s['cout']['doubler_3d'])


def test_simulation_num_interface(app_qt):
    import time
    from coupole.modules.anim.animations.simulation_num import SimulationNum
    a = SimulationNum()
    a.arreter()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Pas de temps'].startswith('h = 0,1571 (40 pas par période)')
    assert v['Stabilité d’un pas'].startswith('choisissez l’oscillateur')
    a.systeme.setCurrentIndex(a.systeme.findData('oscillateur'))
    a.pas_n.setValue(3.0)
    assert a.excentricite.isHidden()
    assert '|λ| = 1,844271' in dict(a.valeurs())['Stabilité d’un pas']
    a.montage.setCurrentIndex(a.montage.findData('advection'))
    assert not a.courant.isHidden() and a.pas_n.isHidden()
    a.courant.setValue(1.2)
    assert dict(a.valeurs())['Amplification maximale |g| (von Neumann)'].endswith('à chaque pas')
    a.courant.setValue(1.0)
    a.schema.setCurrentIndex(a.schema.findData('amont'))
    a.x = 1.0
    assert dict(a.valeurs())['Résultat'].startswith('écart quadratique')
    v = dict(a.valeurs())
    assert v['Coût selon la résolution (cours)'].endswith('grille que 5,6 fois plus fine en 3D (10,0 en 2D, 31,6 en 1D)')
    for mont in ('orbite', 'advection'):
        a.montage.setCurrentIndex(a.montage.findData(mont))
        for k in range(8):
            a.avancer(1.3)
            t0 = time.perf_counter()
            assert not a.image(1100, 760).isNull()
            assert time.perf_counter() - t0 < 0.1, (mont, k)
    a.reinitialiser()
    assert a.montage.currentData() == 'orbite' and a.pas_n.value() == 40.0


# ---------------------------------------------------------------- les aberrations optiques (Seidel)
def _co_sage(c):
    return dict(zip(('a', 'c', 's', 'k', 't'), c['co']))


def test_seidel_formes_et_variances():
    """Formes des fronts d'onde et rayons (Wyant et Creath, éq. 29-48), variances exactes de chaque terme sur le disque
    unité (tableau VI), formule générale par les Zernike et correspondance Seidel ↔ Zernike (tableau V) : Sage."""
    from fractions import Fraction
    from coupole.modules.anim import seidel as S
    s = sage('seidel')
    assert all(s['formes'].values()) and all(s['tableau_v'].values())
    assert s['formule_generale_exacte'] and s['formule_avec_basculement_exacte'] and s['zernike_exact']
    assert all(v[2] for v in s['tableau_vi'].values())
    v = {k: Fraction(x) for k, x in s['variances'].items()}
    assert v['spherique'] == Fraction(4, 45) and v['spherique_defocus'] == Fraction(1, 180)
    assert v['coma'] == Fraction(1, 8) and v['coma_tilt'] == Fraction(1, 72)
    assert v['astig'] == Fraction(1, 16) and v['astig_defocus'] == Fraction(1, 24)
    assert v['courbure'] == Fraction(1, 12) and v['distorsion'] == Fraction(1, 4)
    un = lambda **k: dict(dict.fromkeys('acskt', 0.0), **k)    # noqa: E731
    assert S.variance(un(a=1.0), 0.0) == pytest.approx(4 / 45, rel=1e-14)
    assert S.variance(un(a=1.0), -1.0) == pytest.approx(1 / 180, rel=1e-14)
    assert S.variance(un(c=1.0), 0.0, True) == pytest.approx(1 / 8, rel=1e-14)
    assert S.variance(un(c=1.0), 0.0) == pytest.approx(1 / 72, rel=1e-14)
    assert S.variance(un(s=1.0), 0.0) == pytest.approx(1 / 16, rel=1e-14)
    assert S.variance(un(s=1.0), -0.5) == pytest.approx(1 / 24, rel=1e-14)
    assert S.variance(un(k=1.0), 0.0) == pytest.approx(1 / 12, rel=1e-14)
    assert S.variance(un(t=1.0), 0.0, True) == pytest.approx(1 / 4, rel=1e-14) and S.variance(un(t=1.0), 0.0) == 0
    for c in s['cas']:
        co = _co_sage(c)
        assert S.variance(co, c['d']) == pytest.approx(c['variance'], rel=1e-12, abs=1e-15)
        assert S.variance(co, c['d'], True) == pytest.approx(c['variance_avec_basculement'], rel=1e-12, abs=1e-15)
        assert S.meilleur_foyer(co) == pytest.approx(c['meilleur_foyer'], rel=1e-12, abs=1e-15)
        assert S.marechal(S.sigma(co, c['d'])) == pytest.approx(c['marechal'], rel=1e-12)
    # meilleur foyer de la sphérique : −W₀₄₀ ; Maréchal 0,8 pour σ = λ/14
    assert s['meilleur_foyer_spherique'] == '-a' and s['meilleur_foyer'] == '-a - k - 1/2*s'
    assert S.meilleur_foyer(un(a=0.7)) == -0.7
    assert S.marechal(1 / 14) == pytest.approx(s['marechal_lambda_14'], rel=1e-14)
    assert 0.81 < S.marechal(1 / 14) < 0.82


def test_seidel_zernike_et_rayons():
    import numpy as np
    from coupole.modules.anim import seidel as S
    co = {'a': 0.3, 'c': 0.4, 's': -0.25, 'k': 0.2, 't': 0.6}
    z = S.zernike(co, -0.1)
    rng = np.random.default_rng(3)
    x, y = rng.uniform(-0.7, 0.7, 50), rng.uniform(-0.7, 0.7, 50)
    r2 = x * x + y * y
    somme = (z['Z0'] + z['Z1'] * x + z['Z3'] * (2 * r2 - 1) + z['Z4'] * (x * x - y * y) + z['Z6'] * (3 * r2 - 2) * x
             + z['Z8'] * (6 * r2 * r2 - 6 * r2 + 1))
    assert np.allclose(somme, S.front(co, -0.1, x, y), rtol=0, atol=1e-14)
    # gradient analytique contre différences finies
    h = 1e-6
    gx, gy = S.gradient(co, -0.1, x, y)
    assert np.allclose(gx, (S.front(co, -0.1, x + h, y) - S.front(co, -0.1, x - h, y)) / (2 * h), atol=1e-8)
    assert np.allclose(gy, (S.front(co, -0.1, x, y + h) - S.front(co, -0.1, x, y - h)) / (2 * h), atol=1e-8)
    # coefficients effectifs : lois en ouverture et en champ
    w = dict(w040=1.0, w131=1.0, w222=1.0, w220=1.0, w311=1.0)
    e = S.effectifs(w, 0.5, 16.0)
    assert e == pytest.approx({'a': 0.5 ** 4, 'c': 0.5 * 0.5 ** 3, 's': 0.25 * 0.25, 'k': 0.25 * 0.25,
                               't': 0.125 * 0.5}, rel=1e-15)


def test_seidel_taches_geometriques():
    """Taille des taches (λ/D) : Sage (maximum sur le disque et intégrales exactes) et formules publiées."""
    from coupole.modules.anim import seidel as S
    s = sage('seidel')
    assert all(v[2] for v in s['taches_publiees'].values())
    un = lambda **k: dict(dict.fromkeys('acskt', 0.0), **k)    # noqa: E731
    cas = {'spherique_paraxial': (un(a=1.0), 0.0), 'spherique_moindre_diffusion': (un(a=1.0), -1.5),
           'spherique_meilleur_foyer': (un(a=1.0), -1.0), 'coma': (un(c=1.0), 0.0), 'astig_sagittal': (un(s=1.0), 0.0),
           'astig_tangentiel': (un(s=1.0), -1.0), 'astig_median': (un(s=1.0), -0.5), 'courbure': (un(k=1.0), 0.0),
           'distorsion': (un(t=1.0), 0.0)}
    for nom, (co, d) in cas.items():
        t = S.tache(co, d)                                       # grille : ρ = 1 et 1/2, 0° et 90° compris
        ref = s['taches'][nom]
        for q in ('largeur_x', 'largeur_y', 'rayon_max'):
            assert t[q] == pytest.approx(ref[q], abs=1e-9), (nom, q)
        m = S.moments_tache(co, d)                               # quadrature exacte
        assert m['cx'] == pytest.approx(ref['cx'], abs=1e-12) and m['cy'] == pytest.approx(ref['cy'], abs=1e-12)
        assert m['rms'] == pytest.approx(ref['rms'], rel=1e-12, abs=1e-12), nom
    assert s['coma_largeur_y'] == pytest.approx(4.0)             # cercle de ρ = 1 : rayon 2 (coma sagittale)
    for c in s['cas']:
        m = S.moments_tache(_co_sage(c), c['d'])
        assert m['rms'] == pytest.approx(c['rms'], rel=1e-12, abs=1e-12)
        assert m['cx'] == pytest.approx(c['cx'], abs=1e-12) and m['cy'] == pytest.approx(c['cy'], abs=1e-12)


def test_seidel_fft_strehl():
    """Tache de diffraction par la FFT de pupille.py : Strehl contre l'intégrale exacte de Sage (|∫∫ e^{2iπW}|²/π²),
    position de l'image (distorsion : −2 W₃₁₁ H³ λ/D), échantillonnage, durée."""
    import time
    import numpy as np
    from coupole.modules.anim import seidel as S
    s = sage('seidel')
    for c in s['cas']:
        if c['strehl_axe'] is None:
            continue
        co = _co_sage(c)
        img = S.psf(co, c['d'])
        assert S.strehl_fft(img) == pytest.approx(c['strehl_axe'], abs=1e-3), c['co']
        assert img[S.DEMI, S.DEMI] == pytest.approx(c['strehl_axe'], abs=1e-3)
    for w4, exact, mar in s['strehl_spherique']:
        co = {'a': w4, 'c': 0.0, 's': 0.0, 'k': 0.0, 't': 0.0}
        assert S.strehl_fft(S.psf(co, -w4)) == pytest.approx(exact, abs=1e-3)
        assert S.marechal(S.sigma(co, -w4)) == pytest.approx(mar, rel=1e-12)
        assert exact <= mar + 1e-12                              # Maréchal surestime un peu à fort σ
    sans = S.psf({'a': 0.0, 'c': 0.0, 's': 0.0, 'k': 0.0, 't': 0.0}, 0.0)
    assert S.strehl_fft(sans) == pytest.approx(1.0, abs=1e-12)
    img = S.psf({'a': 0.0, 'c': 0.0, 's': 0.0, 'k': 0.0, 't': 1.5}, 0.0)
    i, j = np.unravel_index(int(np.argmax(img)), img.shape)
    assert (i - S.DEMI, j - S.DEMI) == (0, -12)                  # −2 × 1,5 = −3 λ/D = −12 cases
    assert S.CASES_PAR_LD == 4.0 and S.DEMI_LD == 20.0
    # Strehl au centre de la tache recentrée (somme sur la pupille, basculement ôté) : intégrale exacte de Sage,
    # pour tous les cas (coma comprise, dont le pic tombe entre deux cases de l'image)
    for c in s['cas']:
        assert S.strehl(_co_sage(c), c['d']) == pytest.approx(c['strehl'], abs=3e-4), c['co']
        if c['marechal'] > 0.6:                                  # exp(−(2πσ)²) : bonne approximation à faible σ
            assert c['strehl'] == pytest.approx(c['marechal'], abs=0.01)
    assert S.fft_possible({'a': 2.0, 'c': 0.0, 's': 0.0, 'k': 0.0, 't': 0.0}, 0.0)
    assert not S.fft_possible({'a': 32.0, 'c': 0.0, 's': 0.0, 'k': 0.0, 't': 0.0}, 0.0)
    t0 = time.perf_counter()
    S.psf({'a': 0.5, 'c': 0.5, 's': 0.25, 'k': 0.25, 't': 0.5}, -0.3)
    assert time.perf_counter() - t0 < 0.1


def test_seidel_champ_et_combinaisons():
    import math as m
    import numpy as np
    from coupole.modules.anim import seidel as S, trains_miroirs as T
    w = dict(w040=0.0, w131=0.0, w222=0.4, w220=0.3, w311=0.5)
    f = S.surfaces_focales(w, 8.0, 1.0)
    assert f == pytest.approx({'sagittale': -0.3, 'tangentielle': -0.7, 'petzval': -0.1, 'meilleure': -0.5})
    # tangentielle trois fois plus loin de Petzval que la sagittale (Wyant et Creath, fig. 33)
    assert (f['tangentielle'] - f['petzval']) == pytest.approx(3 * (f['sagittale'] - f['petzval']))
    assert S.distorsion(w, 8.0, 1.0) == -1.0 and S.distorsion(w, 8.0, 0.5) == -0.125
    # le champ tourné : un point en (0, h) a sa coma le long de y
    wc = dict(w040=0.0, w131=1.0, w222=0.0, w220=0.0, w311=0.0)
    x, y = S.grille_rayons(8, 32)
    ex, ey = S.rayon_champ(wc, 8.0, 0.0, 0.0, 1.0, x, y)
    assert np.ptp(ey) == pytest.approx(6.0) and np.ptp(ex) == pytest.approx(4.0)
    assert S.illustration('rc') == {'w040': 0.0, 'w131': 0.0, 'w222': 1.0, 'w220': 1.0, 'w311': 0.0}
    assert S.illustration('tma') == dict.fromkeys(S.TERMES, 0.0)
    assert S.coma_sec('cassegrain', 10.0, 15.0) == S.coma_sec('newton', 10.0, 15.0) == T.coma_parabole_sec(10.0, 15.0)
    assert S.coma_sec('rc', 10.0, 8.0) == 0.0 == S.coma_sec('tma', 10.0, 8.0)
    assert S.coma_sec('newton', 10.0, 8.0) == pytest.approx(3 * 600 / (16 * 64))
    assert S.ld_um(8.0) == pytest.approx(4.4) and m.isclose(S.N_REF, 8.0)


def test_seidel_interface(app_qt):
    import time
    from coupole.modules.anim.animations.seidel import Seidel
    a = Seidel()
    a.resize(1100, 820)
    v = dict(a.valeurs())
    assert v['Défocalisation W₀₂₀ ρ²'] == '0,00 λ ; meilleur foyer (σ minimal) : W₀₂₀ = −0,500 λ'
    assert v['Écart type du front d’onde σ'] == '0,149 λ (basculement ôté) ; 0,037 λ au meilleur foyer'
    assert v['Rapport de Strehl'] == '0,395 (calcul sur la pupille, basculement ôté) ; exp(−(2πσ)²) : 0,416'
    assert v['Tache de diffraction'].startswith('FFT d’une pupille de 128 cases')
    assert v['Tache géométrique (rayon quadratique moyen)'].startswith('2,00 λ/D')
    a.b_foyer.click()
    assert a.defocus.value() == -0.5
    assert dict(a.valeurs())['Rapport de Strehl'].startswith('0,946 (calcul')
    a.champ.setValue(1.0)
    v = dict(a.valeurs())
    assert v['Coma W₁₃₁ H ρ³ cos θ (∝ D³ H)'] == '0,500 λ'
    assert v['Distorsion de l’image'] == 'image rapprochée de l’axe de 1,000 λ/D : en barillet'
    a.ouverture.setValue(16.0)
    assert dict(a.valeurs())['Sphérique W₀₄₀ ρ⁴ (∝ D⁴)'] == '0,031 λ'
    a.ouverture.setValue(4.0)
    a.w040.setValue(2.0)
    assert dict(a.valeurs())['Tache de diffraction'].startswith('trop étalée')
    for m in ('point', 'champ', 'telescopes'):
        a.montage.setCurrentIndex(a.montage.findData(m))
        for o in (4.0, 8.0, 32.0):
            a.ouverture.setValue(o)
            t0 = time.perf_counter()
            assert not a.image(1100, 760).isNull()
            assert time.perf_counter() - t0 < 0.1, (m, o)
    assert a.w040.isHidden() and not a.telescope._boite.isHidden()
    a.telescope.setCurrentIndex(a.telescope.findData('newton'))
    a.ouverture.setValue(8.0)
    v = dict(a.valeurs())
    assert v['Coma à 10′ du centre (Schroeder)'] == '3θ/(16 N²) = 1,76″ à f/8,0, à 10′ du centre'
    assert v['Restent'] == 'coma, astigmatisme, courbure de champ'
    a.telescope.setCurrentIndex(a.telescope.findData('tma'))
    assert dict(a.valeurs())['Restent'] == 'aucune des quatre'
    a.reinitialiser()
    assert a.montage.currentData() == 'point' and a.w040.value() == 0.5 and a.defocus.value() == 0.0


def test_vue_ensemble_soleil_etapes_et_heure(app_qt):
    """Non-régression (« seulement le sol et la sphère, l'heure ne fait rien ») : sans étape cochée la sphère est vide,
    c'est voulu ; l'heure reste masquée et ne change rien ; dès l'étape 3 elle apparaît et fait tourner le Soleil."""
    from coupole.modules.anim.animations.trajectoires_soleil import VueEnsembleSoleil
    a = VueEnsembleSoleil()
    a.resize(1000, 700)
    assert a.heure.isHidden() and not any(c.isChecked() for c in a.etapes)
    a.heure.setValue(9.0)
    i9 = a.image(900, 600)
    a.heure.setValue(15.0)
    assert a.image(900, 600) == i9
    a.etapes[2].setChecked(True)
    assert not a.heure.isHidden()
    i15 = a.image(900, 600)
    a.heure.setValue(9.0)
    assert a.image(900, 600) != i15
    a.etapes[2].setChecked(False)
    a.etapes[3].setChecked(True)
    assert not a.heure.isHidden()
    a.etapes[3].setChecked(False)
    assert a.heure.isHidden()


def test_reglages_sans_effet_masques_ou_signales(app_qt):
    """Un réglage sans effet est masqué ; s'il reste pertinent (verrou, ω à e = 0, termes en H à H = 0), son libellé dit
    pourquoi."""
    from coupole.modules.anim.animations.binaire_eclipses import BinaireEclipses
    from coupole.modules.anim.animations.configurations import Configurations
    from coupole.modules.anim.animations.interferometrie import Interferometrie
    from coupole.modules.anim.animations.module_distance import ModuleDistance
    from coupole.modules.anim.animations.seidel import Seidel
    s = Seidel()
    assert s.w131.texte.endswith('(sans effet à H = 0)')
    s.champ.setValue(0.5)
    assert s.w131.texte == 'Coma W₁₃₁'
    b = BinaireEclipses()
    assert b.w.texte.endswith('(sans effet si e = 0)')
    b.e.setValue(0.2)
    assert not b.w.texte.endswith(')')
    m = ModuleDistance()
    verrou = [w for w in (m.m, m.M, m.d) if not w.isEnabled()]
    assert len(verrou) == 1 and verrou[0].texte.endswith('(verrouillée)')
    c = Configurations()
    assert c.duree_pause.isHidden()
    c.action.setCurrentIndex(c.action.findData('pause'))
    assert not c.duree_pause.isHidden()
    i = Interferometrie()
    i.objet.setCurrentIndex(i.objet.findData('point'))
    assert i.taille.isHidden() and i.dmag.isHidden()
    i.objet.setCurrentIndex(i.objet.findData('capella'))
    assert not i.taille.isHidden() and not i.dmag.isHidden()

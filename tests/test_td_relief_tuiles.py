"""Relief par les tuiles de terrain (td/relief.py) : jumeaux des essais du web (tests/unit/td_relief_tuiles.test.ts) —
géométrie, décodage Terrarium, décodage PNG par Qt sans conversion de couleur, relief plan exact, repli sur Open-Meteo,
annulation — et parité avec le web sur une tuile synthétique (tests/relief_tuiles_parite.json, relu par le web)."""
import importlib.util
import io
import json
import re
import threading
import time
from pathlib import Path

import numpy as np
import pytest

from coupole.modules.td import relief as R

ICI = Path(__file__).resolve().parent
REL = json.loads((ICI / 'relief_chamonix.json').read_text(encoding='utf-8'))
PARITE = json.loads((ICI / 'relief_tuiles_parite.json').read_text(encoding='utf-8'))
_spec = importlib.util.spec_from_file_location('parite', ICI.parent / 'outils' / 'verif_meteores' / 'relief_tuiles_parite.py')
OUTIL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OUTIL)
T = R.TAILLE_TUILE


def _png(rgb: np.ndarray, **options) -> bytes:
    from PIL import Image                                  # tests seulement : l'appli décode par Qt
    b = io.BytesIO()
    Image.fromarray(rgb).save(b, 'PNG', **options)
    return b.getvalue()


def _xy(url: str) -> tuple[int, int]:
    m = re.search(r'/(\d+)/(\d+)/(\d+)\.png$', url)
    assert int(m.group(1)) == R.ZOOM_TUILES
    return int(m.group(2)), int(m.group(3))


def _plan(x: int, y: int, a: float, b: float, c: float) -> np.ndarray:
    """Tuile d'un relief plan a + b·X + c·Y (pixels monde au centre du pixel), encodée comme dans le test du web."""
    i = np.arange(T)
    z = a + b * (x * T + i[None, :] + 0.5) + c * (y * T + i[:, None] + 0.5) + 32768
    r = np.floor(z / 256)
    g = np.floor(z - 256 * r)
    bb = np.minimum(255, np.round((z - 256 * r - g) * 256))
    return np.stack([r, g, bb], axis=-1).astype(np.uint8)


def test_pixel_monde_et_terrarium():
    X, Y = R.pixel_monde(48.8361, 2.3364)                  # Observatoire de Paris, niveau 10
    assert X == pytest.approx(132773.31, abs=0.05) and Y == pytest.approx(90207.67, abs=0.05)
    assert R.altitude_terrarium(128, 0, 0) == 0
    assert R.altitude_terrarium(131, 232, 128) == pytest.approx(1000.5, abs=1e-12)
    assert R.altitude_terrarium(127, 255, 0) == -1


def test_tuiles_necessaires_peu_nombreuses():
    pts = [(REL['lat'], REL['lon'])] + [(p[2], p[3]) for p in R.points(REL['lat'], REL['lon'])]
    t = R.tuiles_necessaires(pts)
    assert 4 <= len(t) <= 16 and len(set(t)) == len(t)
    assert [list(x) for x in t] == PARITE['tuiles']


def test_decodage_png_par_qt_a_l_octet_pres():
    """Les octets RVB décodés par QImage sont ceux de la tuile, quels que soient les blocs de couleur du PNG (gAMA,
    sRGB, profil ICC) : aucune conversion de couleur ; RGBA lu de même (canal alpha ignoré)."""
    cx, cy = PARITE['sommet']
    rgb = OUTIL.tuile_synthetique(*PARITE['tuiles'][0], cx, cy)
    import struct
    from PIL import ImageCms
    from PIL.PngImagePlugin import PngInfo
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    gamma, srgb = PngInfo(), PngInfo()
    gamma.add(b'gAMA', struct.pack('>I', 30000))           # gamma 0,3 : très loin de 1/2,2
    srgb.add(b'sRGB', b'\x00')
    variantes = [_png(rgb), _png(rgb, optimize=True), _png(rgb, pnginfo=gamma), _png(rgb, pnginfo=srgb),
                 _png(rgb, icc_profile=icc)]
    rgba = np.concatenate([rgb, np.full((T, T, 1), 200, np.uint8)], axis=-1)
    variantes.append(_png(rgba))
    for octets in variantes:
        assert np.array_equal(R.decoder_png(octets), rgb)
    for faux in (b'', b'pas une image', _png(rgb[:128])):
        with pytest.raises(R.ReliefIndisponible):
            R.decoder_png(faux)


def test_relief_plan_exact():
    """Interpolation bilinéaire exacte sur un relief plan : même horizon qu'avec les altitudes exactes du plan."""
    a, b, c = 1000.0, 0.02, -0.01
    vues = []

    def lire(url):
        x, y = _xy(url)
        vues.append((x, y))
        return _png(_plan(x, y, a, b, c))
    H = R.telecharger_tuiles(REL['lat'], REL['lon'], lire_tuile=lire)
    assert R.fournisseur(H) == 'tuiles' and len(H.az) == 72 and len(set(vues)) == len(vues)
    X0, Y0 = R.pixel_monde(REL['lat'], REL['lon'])
    assert H.z0 == pytest.approx(a + b * X0 + c * Y0, abs=0.01)
    z = [a + b * X + c * Y for X, Y in (R.pixel_monde(p[2], p[3]) for p in R.points(REL['lat'], REL['lon']))]
    h, _ = R.depuis_altitudes(a + b * X0 + c * Y0, z)
    assert np.max(np.abs(H.h - h)) < 0.01


def test_parite_avec_le_web():
    """Tuile synthétique en entiers (la même dans tests/unit/td_relief_tuiles.test.ts du web) : altitudes et horizon
    identiques à la référence, en mémoire comme après un aller-retour PNG → QImage, quatre tuiles à la fois."""
    lat, lon = PARITE['lieu']
    cx, cy = PARITE['sommet']
    assert [cx, cy] == list(OUTIL.sommet(lat, lon))
    ref = OUTIL.calculer()
    # égalité au dernier bit près seulement sur la plateforme qui a écrit la référence : sin, log et atan de la
    # bibliothèque mathématique diffèrent d'un ulp entre Linux, macOS et Windows (constaté en CI)
    assert ref['z0'] == pytest.approx(PARITE['z0'], abs=1e-9)
    assert ref['z'] == pytest.approx(PARITE['z'], abs=1e-9)
    assert ref['h'] == pytest.approx(PARITE['h'], abs=1e-9)
    assert ref['d'] == PARITE['d']
    en_vol, pic, verrou = [0], [0], threading.Lock()

    def lire(url):
        with verrou:
            en_vol[0] += 1
            pic[0] = max(pic[0], en_vol[0])
        time.sleep(0.02)
        with verrou:
            en_vol[0] -= 1
        return _png(OUTIL.tuile_synthetique(*_xy(url), cx, cy))
    prog = []
    H = R.telecharger_tuiles(lat, lon, lire_tuile=lire, progression=lambda k, n: prog.append((k, n)))
    assert H.z0 == pytest.approx(PARITE['z0'], abs=1e-9) and list(H.h) == pytest.approx(PARITE['h'], abs=1e-9)
    assert list(H.d_sommet) == PARITE['d']
    n = len(PARITE['tuiles'])
    assert pic[0] == min(R.TUILES_SIMULTANEES, n) and sorted(prog) == [(k, n) for k in range(1, n + 1)]
    assert max(PARITE['h']) > 5                            # le sommet synthétique se voit bien sur l'horizon


def test_tuile_illisible_ou_absente():
    with pytest.raises(R.ReliefIndisponible) as e:
        R.telecharger_tuiles(REL['lat'], REL['lon'], lire_tuile=lambda u: b'\x89PNG pas une tuile')
    assert e.value.cle == 'rl_err_incomplet'
    from coupole.core import reseau

    def absente(u):
        raise reseau.ServiceInjoignable('HTTP 404')
    with pytest.raises(R.ReliefIndisponible) as e:
        R.telecharger_tuiles(REL['lat'], REL['lon'], lire_tuile=absente)
    assert e.value.cle == 'rl_err_reseau' and '404' in e.value.valeurs['detail']


def test_repli_sur_open_meteo():
    """Les tuiles échouent : bascule (une fois), puis les 16 requêtes d'Open-Meteo ; même profil que le MNT enregistré."""
    zz = [REL['z0']] + REL['z']
    i, bascules = [0], []

    def lire(url):
        k = url.split('latitude=')[1].split('&')[0].count(',') + 1
        out = zz[i[0]:i[0] + k]
        i[0] += k
        return out

    def sans_tuiles(u):
        raise OSError('HTTP 503')
    H, du_cache = R.obtenir(REL['lat'], REL['lon'], lire=lire, attendre=lambda s: None, lire_tuile=sans_tuiles,
                            bascule=lambda: bascules.append(1))
    assert i[0] == len(zz) and bascules == [1] and not du_cache and R.fournisseur(H) == 'open-meteo'
    assert np.max(np.abs(H.h - R.depuis_mnt(REL['z0'], REL['z']).h)) < 1e-12


def test_annulation():
    """Annulé avant ou pendant : rl_err_annule, sans repli sur Open-Meteo, sans attendre les lectures en vol."""
    arret = threading.Event()
    arret.set()
    with pytest.raises(R.ReliefIndisponible) as e:
        R.telecharger_tuiles(REL['lat'], REL['lon'], lire_tuile=lambda u: _png(np.zeros((T, T, 3), np.uint8)),
                             arret=arret)
    assert e.value.cle == 'rl_err_annule'
    arret, lues, bascules = threading.Event(), [], []

    def lente(u):
        lues.append(u)
        arret.set()                                         # l'utilisateur annule pendant la première lecture
        time.sleep(0.5)
        return _png(np.zeros((T, T, 3), np.uint8))
    t0 = time.monotonic()
    with pytest.raises(R.ReliefIndisponible) as e:
        R.obtenir(REL['lat'], REL['lon'], lire=lambda u: pytest.fail('repli'), lire_tuile=lente, arret=arret,
                  bascule=lambda: bascules.append(1))
    assert e.value.cle == 'rl_err_annule' and not bascules and time.monotonic() - t0 < 0.45
    assert len(lues) <= R.TUILES_SIMULTANEES
    # Open-Meteo annulé pendant une attente de 10 s : rendu tout de suite
    arret = threading.Event()
    zz = [REL['z0']] + REL['z']
    n = [0]

    def lire(url):
        k = url.split('latitude=')[1].split('&')[0].count(',') + 1
        n[0] += k
        if n[0] >= 500:
            threading.Timer(0.05, arret.set).start()
        return zz[n[0] - k:n[0]]
    t0 = time.monotonic()
    with pytest.raises(R.ReliefIndisponible) as e:
        R.telecharger(REL['lat'], REL['lon'], lire=lire, arret=arret)
    assert e.value.cle == 'rl_err_annule' and time.monotonic() - t0 < 2


def test_textes_et_cache(tmp_path, monkeypatch):
    """Fournisseur gardé dans le cache (même fichier, même version) et affiché ; textes FR/EN à jour."""
    from coupole.core import config
    from coupole.core.i18n import tr
    monkeypatch.setattr(config, 'dossier_cache', lambda: tmp_path)
    cx, cy = PARITE['sommet']
    H = R.telecharger_tuiles(*PARITE['lieu'], lire_tuile=lambda u: _png(OUTIL.tuile_synthetique(*_xy(u), cx, cy)))
    R.garder(*PARITE['lieu'], H)
    H2 = R.lire_cache(*PARITE['lieu'])
    assert R.fournisseur(H2) == 'tuiles' and np.allclose(H2.h, H.h, atol=1e-4)
    for lg in ('fr', 'en'):
        assert 'AWS' in tr('rl_mnt_aide', lg) and 'Open-Meteo' in tr('rl_mnt_aide', lg)
        assert 'AWS' in tr('rl_obtenu_tuiles', lg) and 'Open-Meteo' in tr('rl_bascule', lg)
    assert 'quelques secondes' in tr('rl_mnt_aide', 'fr') and 'a few seconds' in tr('rl_mnt_aide', 'en')
    from coupole.core import sources
    assert sources.valeur('relief.tuiles').startswith('https://elevation-tiles-prod.s3.amazonaws.com/terrarium/')
    assert not sources.valider({'format': 1, 'version': 99, 'valeurs': {'relief.tuiles': sources.valeur('relief.tuiles')}})

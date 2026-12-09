"""Captures d'écran du planificateur « Pluies de météores » pour les manuels (Chamonix, nuit du 13 au 14/12/2026,
relief enregistré dans tests/relief_chamonix.json, aucune requête vers l'extérieur).

    QT_QPA_PLATFORM=offscreen python outils/captures_meteores.py fr docs/manuel/img
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['COUPOLE_HOME'] = tempfile.mkdtemp(prefix='coupole-captures-')
os.environ['COUPOLE_SANS_RESEAU'] = '1'
os.environ['COUPOLE_SANS_DIALOGUE'] = '1'


def attendre(app, delai):
    fin = time.time() + delai
    while time.time() < fin:
        app.processEvents()
        time.sleep(0.01)


def main(langue: str, dossier: str):
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(['coupole'])
    from coupole.cli import initialiser
    initialiser(langue)
    from coupole.gui import theme
    theme.appliquer(app)
    from coupole.modules.td import relief as RL
    rel = json.loads((RACINE / 'tests' / 'relief_chamonix.json').read_text(encoding='utf-8'))
    RL.garder(rel['lat'], rel['lon'], RL.depuis_mnt(rel['z0'], rel['z'], '2026-12-09T10:07Z'))
    sortie = Path(dossier)
    sortie.mkdir(parents=True, exist_ok=True)
    from coupole.modules.td.gui import Panneau
    t = Panneau()
    t.resize(1600, 1000)
    t.show()
    t.liste.setCurrentRow(2)
    p = t.meteores
    from PyQt6.QtWidgets import QSplitter
    t.findChildren(QSplitter)[0].setSizes([200, 1400])
    p.findChildren(QSplitter)[0].setSizes([430, 970])
    p.e['nom'].setText('Chamonix')
    p.e['alt'].setText('%d' % rel['z0'])
    p.e['p'].setText('%.4f N, %.4f E' % (rel['lat'], rel['lon']))
    p.e_lueurs.setText('200-260')
    p.c_relief.setChecked(True)
    p.c_meteo.setChecked(False)
    p.s_lm.setValue(6.2)
    p.e_nuit.setText('2026-12-13')
    p.c_pluie.setCurrentIndex(p.c_pluie.findData('GEM'))
    p.onglets.setCurrentIndex(1)
    p.calculer_nuit()
    attendre(app, 0.5)
    t.grab().save(str(sortie / ('td_meteores_nuit_%s.png' % langue)))
    b = p.d_nuit.verticalScrollBar()
    b.setValue(int(0.45 * b.maximum()))
    attendre(app, 0.3)
    t.grab().save(str(sortie / ('td_meteores_horaire_%s.png' % langue)))
    p.vider_seance()
    for h, c, m, lm in (('01:00', '', '', '6.1'), ('01:15', 'GEM:21 SPO:4', 'GEM 1:3 2:5.5 3:7.5 4:5', ''),
                        ('01:30', 'GEM:18 SPO:3', 'GEM 1:2 2:5 3:7 4:4', '6.0'),
                        ('01:45', 'GEM:24 SPO:2', '', '')):
        p.e_s['heure'].setText(h)
        p.e_s['comptes'].setText(c)
        p.e_s['mags'].setText(m)
        p.e_s['lm'].setText(lm)
        p.ajouter_repere()
    p.calculer_seance()
    p.onglets.setCurrentIndex(4)
    attendre(app, 0.5)
    t.grab().save(str(sortie / ('td_meteores_seance_%s.png' % langue)))
    t.close()
    print('captures dans', sortie)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

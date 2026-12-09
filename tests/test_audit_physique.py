"""Audit physique de décembre 2026 : libellés exacts des valeurs (jumeau de tests/unit/audit_physique.test.ts de
Coupole Web)."""
import pytest


def test_precession_decalage_signe(app_qt):
    from coupole.modules.anim.animations.precession import Precession
    a = Precession()
    a.annee.setValue(2026)
    v = dict(a.valeurs())
    assert v['Décalage du point vernal depuis l’an 2000 (négatif : recul)'].startswith('−0,36')
    a.annee.setValue(-6957)
    assert dict(a.valeurs())['Décalage du point vernal depuis l’an 2000 (négatif : recul)'].startswith('125,1')


def test_libration_sans_rotation_libelle(app_qt):
    from coupole.modules.anim import libration as lb
    from coupole.modules.anim.animations.libration import Libration
    a = Libration()
    assert 'Libration en longitude l = ν − M' in dict(a.valeurs())
    a.jours = 4.4
    a.rotation.setCurrentIndex(a.rotation.findData('aucune'))
    v = dict(a.valeurs())
    assert 'Libration en longitude l = ν − M' not in v
    l, _ = lb.libration(a.m(), a.e.value(), a.i.value(), a.varpi.value(), False)
    assert l > 5.0
    assert v['Libration en longitude, Lune sans rotation : l = ν'].startswith(('%.1f' % l).replace('.', ','))

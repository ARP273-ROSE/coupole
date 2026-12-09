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


# ---------------------------------------------------------------- suite donnée aux APPROX. et NON SOURCÉ (déc. 2026)
def _tt(cle):
    from coupole.modules.anim import textes
    t = textes.TEXTES[cle]
    return t['fr'], t['en']


def test_foyers_sources_et_libelles(app_qt):
    from coupole.modules.anim.animations.foyers import Foyers
    rc = _tt('anim_telescopefoci_comb_rc')
    assert '2\u202f089,6 mm' in rc[0] and '2,089.6 mm' in rc[1]
    assert all('VLT-SPE-ESO-10000-2723' in t and 'surface' in t for t in rc) and '2,09 m' not in rc[0]
    pose = _tt('anim_telescopefoci_pose_aide')
    assert '0,1″' in pose[0] and '0.1″' in pose[1] and all('§ 3.3.6, p. 16' in t for t in pose)
    ag = _tt('anim_telescopefoci_src_ag_visible')
    assert '90 à 93 % à 470 nm' in ag[0] and '90 to 93 % at 470 nm' in ag[1] and all('p. 12' in t for t in ag)
    a = Foyers()
    a.montage.setCurrentIndex(a.montage.findData('combinaisons'))
    v = dict(a.valeurs())
    assert v['Étalement au meilleur plan pour ce champ (rayons méridiens)'].startswith('4,4 µm')


def test_jwst_surface_hexagones_parfaits(app_qt):
    from coupole.modules.anim.animations.jwst import Jwst
    a = Jwst()
    a.montage.setCurrentIndex(a.montage.findData('pupille'))
    v = dict(a.valeurs())['Surface collectrice (modèle)']
    assert v.startswith('26,28 m², 18 segments hexagonaux parfaits') and '25,4 m²' in v and '3 %' in v
    assert 'aucune source trouvée' in _tt('anim_jwstmirrors_largeur_aide')[0]


def test_optique_adaptative_marechal_signale_au_dela_de_1(app_qt):
    from coupole.modules.anim.animations.optique_adaptative import OptiqueAdaptative
    a = OptiqueAdaptative()
    a.arreter() if a.en_lecture else None
    assert 'approximation' not in dict(a.valeurs())['Bilan du modèle (rad² à λ)']
    a.lam.setValue(0.5)
    b = dict(a.valeurs())['Bilan du modèle (rad² à λ)']
    assert b.endswith('(approximation : σ² > 1 rad², hors du domaine de Maréchal)')


def test_chirp_au_dela_de_l_isco(app_qt):
    from coupole.modules.anim.animations.chirp import Chirp
    v = dict(Chirp().valeurs())['Comparaison publiée']
    assert v.endswith('cycles en 0,16 s, formule prolongée au-delà de la dernière orbite stable, 62,3 Hz)')


def test_roche_coefficient_de_chandrasekhar(app_qt):
    from coupole.modules.anim.animations.roche import Roche
    assert 'Limite de Roche, satellite fluide 2,44 R ∛(ρₚ/ρₛ) (arrondi ; 2,455 selon Chandrasekhar)' in dict(
        Roche().valeurs())
    assert all('2,455' in t or '2.455' in t for t in _tt('anim_roche_modele_aide'))


def test_rayons_x_longueur_d_onde_et_atomes(app_qt):
    from coupole.modules.anim.animations.rayons_x import RayonsX
    v = dict(RayonsX().valeurs())['Photon']
    assert v.startswith('E = 1,00 keV, λ = hc/E = 1,240 nm') and 'entre 4 et 12 keV ;' in v


def test_resolution_convention_airy_seeing(app_qt):
    from coupole.modules.anim.animations.resolution import Resolution
    a = Resolution()
    a.seeing.setValue(1.0)
    assert any(k == 'Diamètre où le rayon d’Airy 1,22 λ/D égale le seeing (largeur à mi-hauteur)'
               for k, _ in a.valeurs())


def test_cratere_diametres_reels_et_megatonne(app_qt):
    from coupole.modules.anim.animations.cratere import Cratere
    a = Cratere()
    v = dict(a.valeurs())
    assert 'Cratère réel' not in v and v['Énergie ½ m v²'].endswith('définition : 4,184 × 10¹⁵ J)')
    a.exemple.setCurrentIndex(a.exemple.findData('meteor_crater'))
    v = dict(a.valeurs())
    assert v['Cratère réel'].startswith('Meteor Crater : 1,18 km') and v['Cratère réel'].endswith('1,52 km (+29 %)')
    assert v['Attention'].startswith('impacteur de moins de 200 m environ (ordre de grandeur')
    a.exemple.setCurrentIndex(a.exemple.findData('chicxulub'))
    v = dict(a.valeurs())
    assert '180 km (Hildebrand et al. 1991' in v['Cratère réel']
    assert v['Cratère réel'].endswith('(−21 % par rapport à 150 km)')
    a.v.setValue(25.0)                       # réglages changés : plus de comparaison au vrai cratère
    assert 'Cratère réel' not in dict(a.valeurs())


def test_seculaire_ordre_de_grandeur_aux_fortes_e(app_qt):
    from coupole.modules.anim.animations.seculaire import Seculaire
    a = Seculaire()
    vit = 'Précession A = (n/4) Σ (m/M☉) α² b(α)'
    assert dict(a.valeurs())[vit].endswith('par an (ordre de grandeur aux fortes excentricités)')
    a.e.setValue(0.1)
    assert dict(a.valeurs())[vit].endswith('″ par an')


def test_mutuels_angle_de_phase_12(app_qt):
    from coupole.modules.anim.animations.mutuels import Mutuels
    a = Mutuels()
    assert a.phase.maxi == 12.0
    aide = _tt('anim_mutualevents_phase_aide')
    assert '12° au plus' in aide[0] and '12° at most' in aide[1] and '11°' not in aide[0]


def test_orion_alnitak_source(app_qt):
    aide = _tt('anim_orion3d_barres_aide')
    assert all('387 ± 54 pc' in t and 'Hummel et al. 2013 (A&A 554, A52, § 3)' in t for t in aide)

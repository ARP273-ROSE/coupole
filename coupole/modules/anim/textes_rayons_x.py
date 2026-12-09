"""Textes FR/EN de l'animation « Télescopes X : l'incidence rasante ».  Fusionnés dans ``textes.TEXTES`` (et exportés
tels quels vers Coupole Web).  Valeurs et sources : ``rayons_x.py`` et le fichier NOTICE."""

ANIM_RAYONS_X = {
    # ------------------------------------------------------------ réglages
    'anim_xraymirrors_montage': ('Montage', 'Set-up'),
    'anim_xraymirrors_montage_aide': (
        'Réflexion : un rayon X sur un miroir d’or ou d’iridium, selon l’angle et l’énergie. Wolter : les miroirs '
        'emboîtés de XMM-Newton et de Chandra. Masque codé : comment on localise les rayons γ.',
        'Reflection: an X-ray on a gold or iridium mirror, versus angle and energy. Wolter: the nested mirrors of '
        'XMM-Newton and Chandra. Coded mask: how gamma rays are located.'),
    'anim_xraymirrors_m_reflexion': ('réflexion rasante', 'grazing reflection'),
    'anim_xraymirrors_m_wolter': ('optique de Wolter', 'Wolter optics'),
    'anim_xraymirrors_m_masque': ('masque codé (γ)', 'coded mask (γ)'),
    'anim_xraymirrors_revetement': ('Revêtement', 'Coating'),
    'anim_xraymirrors_revetement_aide': (
        'Métal déposé sur le miroir : l’or (XMM-Newton) ou l’iridium (Chandra), lourds et denses, donc riches en '
        'électrons.',
        'Metal deposited on the mirror: gold (XMM-Newton) or iridium (Chandra), heavy and dense, hence rich in '
        'electrons.'),
    'anim_xraymirrors_r_au': ('or', 'gold'),
    'anim_xraymirrors_r_ir': ('iridium', 'iridium'),
    'anim_xraymirrors_energie': ('Énergie du photon', 'Photon energy'),
    'anim_xraymirrors_energie_aide': ('Énergie des rayons X, en kiloélectronvolts : 1 keV correspond à λ = 1,24 nm.',
                                      'X-ray energy, in kiloelectronvolts: 1 keV corresponds to λ = 1.24 nm.'),
    'anim_xraymirrors_angle': ('Angle rasant θ', 'Grazing angle θ'),
    'anim_xraymirrors_angle_aide': ('Angle entre le rayon et la surface du miroir, en minutes d’arc (60′ = 1°).',
                                    'Angle between the ray and the mirror surface, in arcminutes (60′ = 1°).'),
    'anim_xraymirrors_telescope': ('Télescope', 'Telescope'),
    'anim_xraymirrors_telescope_aide': (
        'XMM-Newton (ESA, 1999) : 58 coquilles d’or par module. Chandra (NASA, 1999) : 4 paires de miroirs en iridium. '
        'Changer de télescope remet son vrai revêtement.',
        'XMM-Newton (ESA, 1999): 58 gold shells per module. Chandra (NASA, 1999): 4 pairs of iridium mirrors. '
        'Changing telescope restores its real coating.'),
    'anim_xraymirrors_t_xmm': ('XMM-Newton', 'XMM-Newton'),
    'anim_xraymirrors_t_chandra': ('Chandra', 'Chandra'),
    'anim_xraymirrors_scene': ('Ciel', 'Sky'),
    'anim_xraymirrors_scene_aide': ('Une, deux ou trois sources γ dans le champ du masque.',
                                    'One, two or three gamma-ray sources in the field of the mask.'),
    'anim_xraymirrors_s_une': ('une source', 'one source'),
    'anim_xraymirrors_s_deux': ('deux sources', 'two sources'),
    'anim_xraymirrors_s_trois': ('trois sources', 'three sources'),
    'anim_xraymirrors_decalage': ('Position de la source 1', 'Position of source 1'),
    'anim_xraymirrors_decalage_aide': (
        'Décalage de la première source, en éléments du masque : un élément vu du détecteur fait 12′.',
        'Offset of the first source, in mask elements: one element seen from the detector spans 12′.'),
    'anim_xraymirrors_coups': ('Photons par élément', 'Photons per element'),
    'anim_xraymirrors_coups_aide': (
        'Photons de la source 1 reçus derrière chaque élément ouvert (le fond en ajoute moitié autant par pixel) : peu '
        'de photons, beaucoup de bruit.',
        'Photons of source 1 received behind each open element (the background adds half as many per pixel): few '
        'photons, much noise.'),
    # ------------------------------------------------------------ valeurs : réflexion
    'anim_xraymirrors_v_photon': ('Photon', 'Photon'),
    'anim_xraymirrors_photon': ('E = {e} keV, λ = hc/E = {l} nm (comparable à la distance entre atomes, 0,1 à 0,3 nm, '
                                'entre 4 et 12 keV ; plus grande à plus basse énergie)',
                                'E = {e} keV, λ = hc/E = {l} nm (comparable to the distance between atoms, 0.1 to '
                                '0.3 nm, between 4 and 12 keV; longer at lower energy)'),
    'anim_xraymirrors_v_indice': ('Indice n = 1 − δ − iβ', 'Index n = 1 − δ − iβ'),
    'anim_xraymirrors_indice': ('{rev} : δ = {d}, β = {b} — l’indice est un peu inférieur à 1',
                                '{rev}: δ = {d}, β = {b} — the index is slightly below 1'),
    'anim_xraymirrors_v_critique': ('Angle critique θc ≈ √(2δ)', 'Critical angle θc ≈ √(2δ)'),
    'anim_xraymirrors_critique': ('{t}′ = {g}° (avec l’{rev} : {a}′) ; au-dessous, réflexion presque totale',
                                  '{t}′ = {g}° (with {rev}: {a}′); below it, almost total reflection'),
    'anim_xraymirrors_v_reflectivite': ('Réflectivité sous θ', 'Reflectivity at θ'),
    'anim_xraymirrors_reflectivite': ('R = {r} % à θ = {t}′ ({k} θc) ; après deux réflexions (Wolter) : {r2} %',
                                      'R = {r} % at θ = {t}′ ({k} θc); after two reflections (Wolter): {r2} %'),
    'anim_xraymirrors_v_projection': ('Distance entre atomes vue sous θ', 'Distance between atoms seen at θ'),
    'anim_xraymirrors_projection': ('d sin θ = {f} d, soit {n} fois plus petite (cours : 0,017 d sous 1°)',
                                    'd sin θ = {f} d, i.e. {n} times smaller (course: 0.017 d at 1°)'),
    'anim_xraymirrors_v_constantes': ('Constantes', 'Constants'),
    'anim_xraymirrors_constantes': (
        'facteurs de diffusion de Henke (CXRO), ρ = 19,32 g·cm⁻³ (or) et 22,42 g·cm⁻³ (iridium), rₑ (CODATA 2018)',
        'Henke scattering factors (CXRO), ρ = 19.32 g·cm⁻³ (gold) and 22.42 g·cm⁻³ (iridium), rₑ (CODATA 2018)'),
    'anim_xraymirrors_v_hypotheses': ('Hypothèses', 'Assumptions'),
    'anim_xraymirrors_hypotheses_reflexion': (
        'surface parfaitement lisse, métal épais, polarisation s (formule de Fresnel exacte)',
        'perfectly smooth surface, thick metal, s polarisation (exact Fresnel formula)'),
    # ------------------------------------------------------------ valeurs : Wolter
    'anim_xraymirrors_v_telescope': ('Télescope', 'Telescope'),
    'anim_xraymirrors_desc_xmm': (
        'XMM-Newton : 58 miroirs de Wolter I dorés emboîtés, focale 7,5 m, rayons 153 à 350 mm (ESA)',
        'XMM-Newton: 58 nested gold-coated Wolter I mirrors, focal length 7.5 m, radii 153 to 350 mm (ESA)'),
    'anim_xraymirrors_desc_chandra': (
        'Chandra : 4 paires paraboloïde-hyperboloïde en iridium, diamètres 0,65 à 1,23 m, focale 10,07 m (CXC)',
        'Chandra: 4 iridium paraboloid-hyperboloid pairs, diameters 0.65 to 1.23 m, focal length 10.07 m (CXC)'),
    'anim_xraymirrors_v_angles': ('Angles rasants à la jonction', 'Grazing angles at the junction'),
    'anim_xraymirrors_angles': ('de {a}′ (coquille intérieure) à {b}′ (extérieure), {n} coquilles ; tan 4α = r/F',
                                'from {a}′ (inner shell) to {b}′ (outer), {n} shells; tan 4α = r/F'),
    'anim_xraymirrors_v_geo': ('Surface géométrique (anneaux d’entrée)', 'Geometric area (entrance annuli)'),
    'anim_xraymirrors_geo_xmm': ('{g} cm² (modèle)', '{g} cm² (model)'),
    'anim_xraymirrors_geo_chandra': ('{g} cm² (publiée : 1 145 cm²)', '{g} cm² (published: 1 145 cm²)'),
    'anim_xraymirrors_v_surface': ('Surface efficace sur l’axe', 'On-axis effective area'),
    'anim_xraymirrors_surface': ('{a} cm² à {e} keV avec l’{rev}, soit {p} % de la surface géométrique',
                                 '{a} cm² at {e} keV with {rev}, i.e. {p} % of the geometric area'),
    'anim_xraymirrors_pas_le_vrai': (' (le vrai revêtement est l’{rev})', ' (the real coating is {rev})'),
    'anim_xraymirrors_v_coquilles': ('Coquilles sous l’angle critique', 'Shells below the critical angle'),
    'anim_xraymirrors_coquilles': ('{n} sur {N} (θc = {t}′) : les plus grandes, plus inclinées, lâchent les premières',
                                   '{n} out of {N} (θc = {t}′): the largest, more inclined, give up first'),
    'anim_xraymirrors_v_publie': ('Valeurs publiées (modèle)', 'Published values (model)'),
    'anim_xraymirrors_pub_point': ('{a} cm² à {e} keV ({m})', '{a} cm² at {e} keV ({m})'),
    'anim_xraymirrors_v_controle': ('Contrôle de la géométrie', 'Geometry check'),
    'anim_xraymirrors_cones': ('cônes de sortie calculés {c} (publiés 3,42–3,50°, 2,75–2,82°, 2,42–2,49°, 1,80–1,90°)',
                               'computed exit cones {c} (published 3.42–3.50°, 2.75–2.82°, 2.42–2.49°, 1.80–1.90°)'),
    'anim_xraymirrors_jeu': ('jeu de {j} mm entre deux coquilles voisines pour loger les 58 entre 153 et 350 mm',
                             'gap of {j} mm between neighbouring shells to fit all 58 between 153 and 350 mm'),
    'anim_xraymirrors_hypotheses_xmm': (
        'paraboloïde et hyperboloïde de 300 mm chacun, épaisseur linéaire de 0,47 à 1,07 mm, coquilles serrées sans '
        's’ombrer, jeu constant ajusté ; araignée, rugosité et défauts ignorés : le modèle dépasse les valeurs '
        'publiées de 10 à 20 %',
        '300 mm paraboloid and hyperboloid each, thickness linear from 0.47 to 1.07 mm, shells packed without '
        'shadowing, constant fitted gap; spider, roughness and defects ignored: the model exceeds the published '
        'values by 10 to 20 %'),
    'anim_xraymirrors_hypotheses_chandra': (
        'iridium épais (couche de 33 nm sur Zerodur), diamètres publiés = bords d’entrée ; rugosité, supports et '
        'défauts ignorés : le modèle dépasse les valeurs publiées de 10 à 20 %',
        'thick iridium (33 nm layer on Zerodur), published diameters = entrance edges; roughness, supports and '
        'defects ignored: the model exceeds the published values by 10 to 20 %'),
    # ------------------------------------------------------------ valeurs : masque codé
    'anim_xraymirrors_v_masque': ('Masque', 'Mask'),
    'anim_xraymirrors_masque': (
        'motif MURA d’ordre 53 (celui d’IBIS sur INTEGRAL, ici sur une ligne) : 26 éléments ouverts sur 53, répliqué',
        'MURA pattern of order 53 (that of IBIS on INTEGRAL, here along one line): 26 open elements out of 53, '
        'replicated'),
    'anim_xraymirrors_v_resolution': ('Résolution', 'Resolution'),
    'anim_xraymirrors_resolution': ('arctan(11,2 mm / 3 200 mm) = {r}′ : un élément vu du détecteur (IBIS : 12′)',
                                    'arctan(11.2 mm / 3 200 mm) = {r}′: one element seen from the detector (IBIS: 12′)'),
    'anim_xraymirrors_v_sources': ('Sources (position, photons par élément)', 'Sources (position, photons per element)'),
    'anim_xraymirrors_source': ('{p}′ : {f}', '{p}′: {f}'),
    'anim_xraymirrors_v_detecteur': ('Détecteur', 'Detector'),
    'anim_xraymirrors_detecteur': ('{n} photons en tout, dont {f} de fond par pixel : l’ombre seule ne montre rien',
                                   '{n} photons in all, including {f} background per pixel: the shadow alone shows '
                                   'nothing'),
    'anim_xraymirrors_v_reconstruction': ('Reconstruction S′ = D ⋆ G', 'Reconstruction S′ = D ⋆ G'),
    'anim_xraymirrors_reconstruction': ('source 1 : {s} (vrai : {v}), bruit ± {b}, rapport signal sur bruit {r}',
                                        'source 1: {s} (true: {v}), noise ± {b}, signal-to-noise ratio {r}'),
    'anim_xraymirrors_hypotheses_masque': (
        'une dimension, pixels de la taille d’un élément, sources sur la grille, fond uniforme, bruit de Poisson '
        'approché par une loi normale',
        'one dimension, pixels the size of an element, sources on the grid, uniform background, Poisson noise '
        'approximated by a normal law'),
    # ------------------------------------------------------------ dessin
    'anim_xraymirrors_t_angle': ('Réflectivité selon l’angle rasant', 'Reflectivity versus grazing angle'),
    'anim_xraymirrors_t_energie': ('Réflectivité selon l’énergie', 'Reflectivity versus energy'),
    'anim_xraymirrors_t_rasant': ('Pourquoi rasant ?', 'Why grazing?'),
    'anim_xraymirrors_t_coupe': ('Coupe du télescope', 'Cross-section of the telescope'),
    'anim_xraymirrors_t_surface': ('Surface efficace', 'Effective area'),
    'anim_xraymirrors_t_angles': ('Angle de chaque coquille', 'Angle of each shell'),
    'anim_xraymirrors_t_masque': ('Masque et détecteur', 'Mask and detector'),
    'anim_xraymirrors_t_ciel': ('Ciel reconstruit', 'Reconstructed sky'),
    'anim_xraymirrors_t_correlation': ('Pourquoi ça marche : M ⋆ G', 'Why it works: M ⋆ G'),
    'anim_xraymirrors_axe_angle': ('angle rasant θ (′)', 'grazing angle θ (′)'),
    'anim_xraymirrors_axe_r': ('réflectivité R', 'reflectivity R'),
    'anim_xraymirrors_etiq_tc': ('θc ({rev})', 'θc ({rev})'),
    'anim_xraymirrors_legende_rev': ('jaune : or ; bleu : iridium', 'yellow: gold; blue: iridium'),
    'anim_xraymirrors_axe_e': ('énergie (keV)', 'energy (keV)'),
    'anim_xraymirrors_legende_e': ('sous θ = {t}′ ; creux : seuils d’absorption', 'at θ = {t}′; dips: absorption edges'),
    'anim_xraymirrors_dsin': ('d sin θ = {f} d', 'd sin θ = {f} d'),
    'anim_xraymirrors_exagere': ('angle exagéré sur le dessin', 'angle exaggerated in the drawing'),
    'anim_xraymirrors_lambda': ('λ = {l} nm', 'λ = {l} nm'),
    'anim_xraymirrors_axe_z': ('distance au foyer (mm)', 'distance from focus (mm)'),
    'anim_xraymirrors_axe_rayon': ('rayon (mm)', 'radius (mm)'),
    'anim_xraymirrors_foyer': ('foyer', 'focus'),
    'anim_xraymirrors_legende_coupe': (
        'jaune : paraboloïdes ; violet : hyperboloïdes ; rouge : rayons (pâles : peu réfléchis) ; '
        'échelle des rayons très agrandie',
        'yellow: paraboloids; purple: hyperboloids; red: rays (faint: poorly reflected); radial scale greatly '
        'enlarged'),
    'anim_xraymirrors_axe_surface': ('surface (cm²)', 'area (cm²)'),
    'anim_xraymirrors_etiq_geo': ('surface géométrique', 'geometric area'),
    'anim_xraymirrors_legende_surface': ('courbes : modèle ; points rouges : valeurs publiées',
                                         'curves: model; red dots: published values'),
    'anim_xraymirrors_axe_coquille': ('coquille (de l’intérieur vers l’extérieur)', 'shell (from inside to outside)'),
    'anim_xraymirrors_axe_alpha': ('angle rasant (′)', 'grazing angle (′)'),
    'anim_xraymirrors_etiq_tc_e': ('θc = {t}′', 'θc = {t}′'),
    'anim_xraymirrors_etiq_source': ('source {i}', 'source {i}'),
    'anim_xraymirrors_etiq_masque': ('masque (plein : tungstène)', 'mask (solid: tungsten)'),
    'anim_xraymirrors_etiq_detecteur': ('détecteur : photons par pixel', 'detector: photons per pixel'),
    'anim_xraymirrors_axe_ciel': ('position sur le ciel (′)', 'position on the sky (′)'),
    'anim_xraymirrors_axe_coups': ('photons par élément', 'photons per element'),
    'anim_xraymirrors_legende_ciel': ('barres : reconstruction ; points : vraies sources',
                                      'bars: reconstruction; dots: true sources'),
    'anim_xraymirrors_axe_decalage': ('décalage (éléments)', 'shift (elements)'),
    'anim_xraymirrors_axe_mg': ('M ⋆ G', 'M ⋆ G'),
    'anim_xraymirrors_legende_correlation': ('{n} au centre, 0 partout ailleurs : un pic parfait',
                                             '{n} at the centre, 0 everywhere else: a perfect peak'),
    'anim_xraymirrors_sep': (' ; ', '; '),
    'anim_xraymirrors_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux',
                                'Specific to Coupole (not in ClassAction): original code, figures and texts'),
    'anim_xraymirrors_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

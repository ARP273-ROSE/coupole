"""Textes FR/EN de l'animation « Optique adaptative et étoile laser ».  Fusionnés dans ``textes.TEXTES`` (et exportés
tels quels vers Coupole Web).  Valeurs, hypothèses et sources : ``optique_adaptative.py`` et le fichier NOTICE."""

ANIM_OPTIQUE_ADAPTATIVE = {
    'anim_adaptiveoptics_d': ('Diamètre du télescope D', 'Telescope diameter D'),
    'anim_adaptiveoptics_d_aide': (
        'De 50 cm à 8,2 m (un télescope du VLT). Plus le télescope est grand devant r₀, plus il faut d’actionneurs '
        'pour une même correction.',
        'From 50 cm to 8.2 m (a VLT unit telescope). The larger the telescope compared with r₀, the more actuators '
        'are needed for the same correction.'),
    'anim_adaptiveoptics_r0': ('Paramètre de Fried r₀ (à 500 nm)', 'Fried parameter r₀ (at 500 nm)'),
    'anim_adaptiveoptics_r0_aide': (
        'Taille des « cellules » de turbulence à 500 nm : 12 cm par défaut, la valeur du cours (seeing moyen du VLT). '
        'À la longueur d’onde choisie, r₀ croît comme λ à la puissance 6/5.',
        'Size of the turbulence “cells” at 500 nm: 12 cm by default, the value used in the course (mean seeing of '
        'the VLT). At the chosen wavelength, r₀ grows as λ to the power 6/5.'),
    'anim_adaptiveoptics_lambda': ('Longueur d’onde λ', 'Wavelength λ'),
    'anim_adaptiveoptics_lambda_aide': (
        'De 0,5 µm (visible) à 2,2 µm (bande K). Les trois erreurs du bilan varient comme 1/λ² : la correction est '
        'bien meilleure dans l’infrarouge, où l’optique adaptative s’est d’abord imposée.',
        'From 0.5 µm (visible) to 2.2 µm (K band). The three errors of the budget vary as 1/λ²: the correction is '
        'much better in the infrared, where adaptive optics first took hold.'),
    'anim_adaptiveoptics_actionneurs': ('Actionneurs sur un diamètre n', 'Actuators across the diameter n'),
    'anim_adaptiveoptics_actionneurs_aide': (
        'Le miroir déformable a n × n actionneurs, l’analyseur autant de micro-lentilles (hypothèse : une sous-pupille '
        'par actionneur). Le miroir ne corrige que les détails plus grands que deux fois l’écart d entre actionneurs '
        '(fréquences spatiales jusqu’à 1/(2d)). Pour comparaison, le miroir secondaire déformable du télescope UT4 du '
        'VLT a 1 170 actionneurs (ESO).',
        'The deformable mirror has n × n actuators, the sensor as many lenslets (assumption: one subaperture per '
        'actuator). The mirror only corrects details larger than twice the actuator spacing d (spatial frequencies up '
        'to 1/(2d)). For comparison, the deformable secondary mirror of the VLT unit telescope UT4 has 1 170 '
        'actuators (ESO).'),
    'anim_adaptiveoptics_frequence': ('Fréquence de la boucle', 'Loop frequency'),
    'anim_adaptiveoptics_frequence_aide': (
        'Nombre de corrections par seconde (le cours : environ 1 000). Hypothèse : la correction appliquée est celle '
        'mesurée une période plus tôt (retard τ = 1/f) ; elle doit rester petite devant le temps de cohérence τ₀.',
        'Number of corrections per second (the course: about 1 000). Assumption: the correction applied is the one '
        'measured one period earlier (delay τ = 1/f); it must stay small compared with the coherence time τ₀.'),
    'anim_adaptiveoptics_vent': ('Vent v', 'Wind v'),
    'anim_adaptiveoptics_vent_aide': (
        'Vitesse de la couche turbulente (une seule couche, figée : hypothèse de Taylor ; 10 m·s⁻¹ est un ordre de '
        'grandeur). Le temps défile 50 fois moins vite qu’en vrai : 1 s d’animation = 20 ms.',
        'Speed of the turbulent layer (a single frozen layer: Taylor’s hypothesis; 10 m·s⁻¹ is an order of '
        'magnitude). Time runs 50 times slower than in reality: 1 s of animation = 20 ms.'),
    'anim_adaptiveoptics_theta': ('Distance de l’étoile naturelle θ', 'Natural star distance θ'),
    'anim_adaptiveoptics_theta_aide': (
        'Écart angulaire entre la cible et l’étoile guide naturelle (avec le laser : l’étoile qui donne le '
        'tip-tilt). Au-delà de l’angle isoplanétique θ₀, elle ne sonde plus la même turbulence : la correction se '
        'dégrade (anisoplanétisme).',
        'Angular distance between the target and the natural guide star (with the laser: the star that gives the '
        'tip-tilt). Beyond the isoplanatic angle θ₀, it no longer probes the same turbulence: the correction degrades '
        '(anisoplanatism).'),
    'anim_adaptiveoptics_h': ('Altitude de la couche turbulente h', 'Altitude of the turbulent layer h'),
    'anim_adaptiveoptics_h_aide': (
        'Hypothèse : toute la turbulence dans une seule couche à cette altitude (3 km par défaut, un ordre de '
        'grandeur, pas une mesure). Elle fixe θ₀ = 0,314 r₀/h et l’effet de cône de l’étoile laser.',
        'Assumption: all the turbulence in a single layer at this altitude (3 km by default, an order of magnitude, '
        'not a measurement). It sets θ₀ = 0.314 r₀/h and the cone effect of the laser star.'),
    'anim_adaptiveoptics_guide': ('Étoile guide', 'Guide star'),
    'anim_adaptiveoptics_guide_aide': (
        'Une étoile naturelle à θ de la cible, ou une étoile laser allumée dans la couche de sodium, à 90 km, '
        'au-dessus du télescope.',
        'A natural star at θ from the target, or a laser star lit in the sodium layer, at 90 km, above the '
        'telescope.'),
    'anim_adaptiveoptics_g_naturelle': ('naturelle', 'natural'),
    'anim_adaptiveoptics_g_laser': ('laser sodium (90 km)', 'sodium laser (90 km)'),
    'anim_adaptiveoptics_tiptilt': ('Étoile naturelle pour le tip-tilt', 'Natural star for the tip-tilt'),
    'anim_adaptiveoptics_tiptilt_aide': (
        'Avec le laser seulement. Le faisceau montant traverse la même turbulence que la lumière qui redescend : le '
        'basculement d’ensemble mesuré sur l’étoile laser n’a pas de sens. Il faut une étoile naturelle, même faible, '
        'à θ de la cible ; sans elle, l’image corrigée reste nette mais danse autour du centre.',
        'With the laser only. The upgoing beam crosses the same turbulence as the light coming back down: the overall '
        'tilt measured on the laser star is meaningless. A natural star is needed, even a faint one, at θ from the '
        'target; without it, the corrected image stays sharp but dances around the centre.'),
    'anim_adaptiveoptics_etirer': ('Échelle logarithmique', 'Logarithmic scale'),
    'anim_adaptiveoptics_etirer_aide': (
        'Montre trois décades d’intensité (sinon : racine carrée de l’intensité) ; chaque image est rapportée à son '
        'propre maximum.',
        'Shows three decades of intensity (otherwise: square root of the intensity); each image is scaled to its own '
        'maximum.'),
    'anim_adaptiveoptics_nouvel_ecran': ('Nouvel écran de turbulence', 'New turbulence screen'),
    'anim_adaptiveoptics_nouvel_ecran_aide': ('Tire un autre écran de phase (mêmes r₀ et statistique, autres hasards).',
                                              'Draws another phase screen (same r₀ and statistics, other random '
                                              'numbers).'),
    'anim_adaptiveoptics_v_r0': ('r₀ et seeing à λ (diffraction λ/D)', 'r₀ and seeing at λ (diffraction λ/D)'),
    'anim_adaptiveoptics_r0_a': ('{r} cm ; seeing {s} ({l})', '{r} cm; seeing {s} ({l})'),
    'anim_adaptiveoptics_v_actionneurs': ('Miroir déformable', 'Deformable mirror'),
    'anim_adaptiveoptics_actionneurs_n': ('{n} × {n}, {k} dans la pupille ; pas d = {d} cm, d/r₀ = {q}',
                                          '{n} × {n}, {k} in the pupil; pitch d = {d} cm, d/r₀ = {q}'),
    'anim_adaptiveoptics_v_boucle': ('Boucle', 'Loop'),
    'anim_adaptiveoptics_boucle_t': ('{f} Hz : retard {r} ms ; τ₀ = 0,314 r₀/v = {t} ms',
                                     '{f} Hz: delay {r} ms; τ₀ = 0.314 r₀/v = {t} ms'),
    'anim_adaptiveoptics_v_guide': ('Étoile guide', 'Guide star'),
    'anim_adaptiveoptics_guide_naturelle': ('naturelle, à {t}″ de la cible', 'natural, {t}″ from the target'),
    'anim_adaptiveoptics_guide_laser_tt': (
        'laser à 90 km : empreinte de {a} {u} dans la couche (effet de cône) ; tip-tilt sur une étoile à {t}″',
        'laser at 90 km: footprint of {a} {u} in the layer (cone effect); tip-tilt on a star at {t}″'),
    'anim_adaptiveoptics_guide_laser_sans_tt': (
        'laser à 90 km : empreinte de {a} {u} dans la couche (effet de cône) ; tip-tilt non corrigé',
        'laser at 90 km: footprint of {a} {u} in the layer (cone effect); tip-tilt not corrected'),
    'anim_adaptiveoptics_v_theta0': ('Angle isoplanétique θ₀ = 0,314 r₀/h', 'Isoplanatic angle θ₀ = 0.314 r₀/h'),
    'anim_adaptiveoptics_theta0_t': ('{t}″ (couche à {h} km) ; empreintes communes : {p} %',
                                     '{t}″ (layer at {h} km); common footprints: {p}%'),
    'anim_adaptiveoptics_v_bilan': ('Bilan du modèle (rad² à λ)', 'Model budget (rad² at λ)'),
    'anim_adaptiveoptics_bilan': ('fitting {f} + retard {r} + anisoplanétisme {a} = {s} ; Strehl exp(−σ²) = {e}',
                                  'fitting {f} + delay {r} + anisoplanatism {a} = {s}; Strehl exp(−σ²) = {e}'),
    'anim_adaptiveoptics_bilan_laser': (
        'fitting {f} + retard {r} = {s} ; Strehl exp(−σ²) = {e} (cône et tip-tilt : simulés seulement)',
        'fitting {f} + delay {r} = {s}; Strehl exp(−σ²) = {e} (cone and tip-tilt: simulated only)'),
    'anim_adaptiveoptics_hors_marechal': ('{e} (approximation : σ² > 1 rad², hors du domaine de Maréchal)',
                                          '{e} (approximation: σ² > 1 rad², outside Maréchal’s range)'),
    'anim_adaptiveoptics_v_residu': ('Résidu simulé', 'Simulated residual'),
    'anim_adaptiveoptics_residu_t': ('{n} nm rms, {v} rad² (sans OA : {w} rad²)',
                                     '{n} nm rms, {v} rad² (without AO: {w} rad²)'),
    'anim_adaptiveoptics_v_strehl': ('Strehl simulé (pic)', 'Simulated Strehl (peak)'),
    'anim_adaptiveoptics_strehl_t': ('{a} sans OA → {b} avec OA (Maréchal sur le résidu : {m}) ; pic à {c} du centre',
                                     '{a} without AO → {b} with AO (Maréchal on the residual: {m}); peak {c} from '
                                     'the centre'),
    'anim_adaptiveoptics_v_echantillon': ('Échantillonnage, temps simulé', 'Sampling, simulated time'),
    'anim_adaptiveoptics_echantillon_t': ('{dx} cm par case, {m} cases sur la pupille ; {t} ms',
                                          '{dx} cm per cell, {m} cells across the pupil; {t} ms'),
    'anim_adaptiveoptics_t_sh': ('① Étoile guide : front d’onde et taches du Shack-Hartmann',
                                 '① Guide star: wavefront and Shack-Hartmann spots'),
    'anim_adaptiveoptics_t_miroir': ('② Calcul → miroir déformable ({n} × {n})',
                                     '② Computation → deformable mirror ({n} × {n})'),
    'anim_adaptiveoptics_t_corrige': ('③ Front d’onde corrigé (mêmes couleurs)',
                                      '③ Corrected wavefront (same colours)'),
    'anim_adaptiveoptics_t_geometrie': ('Étoile guide et couche turbulente (hauteurs en racine carrée)',
                                        'Guide star and turbulent layer (heights on a square-root scale)'),
    'anim_adaptiveoptics_t_sans': ('Image sans OA : Strehl {s}', 'Image without AO: Strehl {s}'),
    'anim_adaptiveoptics_t_avec': ('Image avec OA : Strehl {s}', 'Image with AO: Strehl {s}'),
    'anim_adaptiveoptics_t_bilan': ('Bilan d’erreur : modèle classique et simulation',
                                    'Error budget: classical model and simulation'),
    'anim_adaptiveoptics_t_lambda': ('Strehl selon la longueur d’onde', 'Strehl versus wavelength'),
    'anim_adaptiveoptics_axe_m': ('m', 'm'),
    'anim_adaptiveoptics_axe_sec': ('″', '″'),
    'anim_adaptiveoptics_axe_rad2': ('σ² (rad²)', 'σ² (rad²)'),
    'anim_adaptiveoptics_axe_lambda': ('λ (µm)', 'λ (µm)'),
    'anim_adaptiveoptics_axe_strehl': ('Strehl', 'Strehl'),
    'anim_adaptiveoptics_geo_sodium': ('couche de sodium (90 km)', 'sodium layer (90 km)'),
    'anim_adaptiveoptics_geo_couche': ('couche turbulente ({h} km)', 'turbulent layer ({h} km)'),
    'anim_adaptiveoptics_geo_telescope': ('télescope', 'telescope'),
    'anim_adaptiveoptics_geo_cible': ('cible', 'target'),
    'anim_adaptiveoptics_geo_naturelle': ('étoile guide', 'guide star'),
    'anim_adaptiveoptics_geo_laser': ('étoile laser', 'laser star'),
    'anim_adaptiveoptics_barre_fitting': ('fitting', 'fitting'),
    'anim_adaptiveoptics_barre_temporel': ('retard', 'delay'),
    'anim_adaptiveoptics_barre_aniso': ('aniso.', 'aniso.'),
    'anim_adaptiveoptics_barre_total': ('total', 'total'),
    'anim_adaptiveoptics_barre_simule': ('simulé', 'simulated'),
    'anim_adaptiveoptics_v_hypotheses': ('Hypothèses de la simulation', 'Simulation assumptions'),
    'anim_adaptiveoptics_hypotheses_t': (
        'une couche figée à h ; analyseur sans bruit ni repliement ; miroir idéal jusqu’à 1/(2d) ; retard 1/f',
        'one frozen layer at h; sensor without noise or aliasing; ideal mirror up to 1/(2d); delay 1/f'),
    'anim_adaptiveoptics_legende_modele': ('modèle exp(−σ²)', 'model exp(−σ²)'),
    'anim_adaptiveoptics_legende_simule': ('simulation (ici)', 'simulation (here)'),
    'anim_adaptiveoptics_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; '
                                   'écran de Kolmogorov de « Seeing contre diffraction », bilan d’erreur classique '
                                   '(Hardy 1998, Roddier 1999, Fried, Noll)',
                                   'Specific to Coupole (not in ClassAction): original code, figures and texts; '
                                   'Kolmogorov screen of “Seeing versus diffraction”, classical error budget '
                                   '(Hardy 1998, Roddier 1999, Fried, Noll)'),
    'anim_adaptiveoptics_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

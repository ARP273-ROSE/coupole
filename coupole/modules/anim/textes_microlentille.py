"""Textes FR/EN de l'animation « Microlentille gravitationnelle ».  Fusionnés dans ``textes.TEXTES`` (et exportés tels
quels vers Coupole Web).  Valeurs et sources : ``microlentille.py`` et le fichier NOTICE."""

ANIM_MICROLENTILLE = {
    # ------------------------------------------------------------ réglages
    'anim_microlensing_evenement': ('Événement', 'Event'),
    'anim_microlensing_evenement_aide': (
        'Libre : valeurs choisies (lentille de 0,3 M☉ à 4 kpc, source du bulbe à 8 kpc). OGLE-2005-BLG-390 : les '
        'paramètres publiés de l’événement où une planète de 5,5 masses terrestres a été découverte (Beaulieu et al. '
        '2006, Nature 439, 437).',
        'Free: chosen values (a 0.3 M☉ lens at 4 kpc, a bulge source at 8 kpc). OGLE-2005-BLG-390: the published '
        'parameters of the event in which a 5.5 Earth-mass planet was discovered (Beaulieu et al. 2006, Nature 439, '
        '437).'),
    'anim_microlensing_e_libre': ('libre', 'free'),
    'anim_microlensing_e_ogle390': ('OGLE-2005-BLG-390 (planète)', 'OGLE-2005-BLG-390 (planet)'),
    'anim_microlensing_u0': ('Paramètre d’impact u₀', 'Impact parameter u₀'),
    'anim_microlensing_u0_aide': (
        'Plus petite distance entre la source et la lentille, en rayons d’Einstein. Le cours (III.13) montre u₀ = 0,15 ; '
        '0,3 et 0,6.',
        'Smallest distance between the source and the lens, in Einstein radii. The course (III.13) shows u₀ = 0.15, 0.3 '
        'and 0.6.'),
    'anim_microlensing_te': ('Durée tE', 'Timescale tE'),
    'anim_microlensing_te_aide': (
        'Temps que met la source pour parcourir un rayon d’Einstein (jours) : tE = θE/μ, μ étant le mouvement relatif '
        'de la lentille et de la source sur le ciel.',
        'Time taken by the source to cross one Einstein radius (days): tE = θE/μ, μ being the relative motion of the '
        'lens and the source on the sky.'),
    'anim_microlensing_masse': ('Masse de la lentille', 'Lens mass'),
    'anim_microlensing_masse_aide': (
        'Masse de l’étoile lentille, en masses solaires : le rayon d’Einstein croît comme sa racine carrée.',
        'Mass of the lens star, in solar masses: the Einstein radius grows as its square root.'),
    'anim_microlensing_dl': ('Distance de la lentille Dₗ', 'Lens distance Dₗ'),
    'anim_microlensing_dl_aide': (
        'Distance de l’étoile lentille (kpc). Elle doit être plus proche que la source.',
        'Distance of the lens star (kpc). It must be closer than the source.'),
    'anim_microlensing_ds': ('Distance de la source Dₛ', 'Source distance Dₛ'),
    'anim_microlensing_ds_aide': (
        'Distance de l’étoile source (kpc) ; le centre de la Galaxie est à environ 8 kpc.',
        'Distance of the source star (kpc); the Galactic centre is about 8 kpc away.'),
    'anim_microlensing_rho': ('Rayon de la source ρ', 'Source radius ρ'),
    'anim_microlensing_rho_aide': (
        'Rayon angulaire de l’étoile source, en rayons d’Einstein. Il compte quand la source frôle la lentille ou une '
        'caustique : il arrondit alors le pic.',
        'Angular radius of the source star, in Einstein radii. It matters when the source grazes the lens or a '
        'caustic: it then rounds off the peak.'),
    'anim_microlensing_planete': ('Planète', 'Planet'),
    'anim_microlensing_planete_aide': (
        'Donne une planète à l’étoile lentille : la lentille devient double (étoile + planète), avec ses caustiques.',
        'Gives the lens star a planet: the lens becomes binary (star + planet), with its caustics.'),
    'anim_microlensing_logq': ('log₁₀ q (planète/étoile)', 'log₁₀ q (planet/star)'),
    'anim_microlensing_logq_aide': (
        'Rapport des masses de la planète et de l’étoile, en logarithme : −3 pour une planète mille fois moins massive '
        '(Jupiter autour du Soleil), −5,5 pour la Terre.',
        'Planet-to-star mass ratio, as a logarithm: −3 for a planet a thousand times less massive (Jupiter around the '
        'Sun), −5.5 for the Earth.'),
    'anim_microlensing_s': ('Écart s', 'Separation s'),
    'anim_microlensing_s_aide': (
        'Distance projetée de la planète à son étoile, en rayons d’Einstein. Près de s = 1, la planète agit le plus '
        'souvent.',
        'Projected distance of the planet from its star, in Einstein radii. Near s = 1, the planet acts most often.'),
    'anim_microlensing_alpha': ('Angle de la trajectoire α', 'Trajectory angle α'),
    'anim_microlensing_alpha_aide': (
        'Angle entre la trajectoire de la source et l’axe qui va de la planète à l’étoile.',
        'Angle between the source trajectory and the axis from the planet to the star.'),
    # ------------------------------------------------------------ valeurs
    'anim_microlensing_v_evenement': ('Événement', 'Event'),
    'anim_microlensing_desc_libre': ('valeurs choisies : lentille de 0,3 M☉ à 4 kpc, source du bulbe à 8 kpc',
                                     'chosen values: a 0.3 M☉ lens at 4 kpc, a bulge source at 8 kpc'),
    'anim_microlensing_desc_ogle390': (
        'OGLE-2005-BLG-390 : naine M de 0,22 M☉ à 6,6 kpc, source géante à 8,5 kpc, planète de 5,5 M⊕ (Beaulieu et al. '
        '2006)',
        'OGLE-2005-BLG-390: a 0.22 M☉ M dwarf at 6.6 kpc, a giant source at 8.5 kpc, a 5.5 M⊕ planet (Beaulieu et al. '
        '2006)'),
    'anim_microlensing_v_einstein': ('Rayon d’Einstein θE = √(4GM/c² · (Dₛ − Dₗ)/(Dₗ Dₛ))',
                                     'Einstein radius θE = √(4GM/c² · (Dₛ − Dₗ)/(Dₗ Dₛ))'),
    'anim_microlensing_einstein': ('{t} mas, soit {r} ua à la distance de la lentille',
                                   '{t} mas, i.e. {r} au at the distance of the lens'),
    'anim_microlensing_devant': ('la lentille doit être plus proche que la source', 'the lens must be closer than the source'),
    'anim_microlensing_v_mu': ('Mouvement relatif μ = θE/tE', 'Relative motion μ = θE/tE'),
    'anim_microlensing_mu': ('{m} mas par an', '{m} mas per year'),
    'anim_microlensing_v_amax': ('Au plus près : A(u₀) = (u₀² + 2)/(u₀ √(u₀² + 4))',
                                 'Closest approach: A(u₀) = (u₀² + 2)/(u₀ √(u₀² + 4))'),
    'anim_microlensing_amax_libre': ('{a} pour u₀ = {u} (cours : 6,7 ; 3,4 ; 1,9 pour 0,15 ; 0,3 ; 0,6)',
                                     '{a} for u₀ = {u} (course: 6.7, 3.4, 1.9 for 0.15, 0.3, 0.6)'),
    'anim_microlensing_amax_ogle390': ('{a} pour u₀ = {u} (publié : A max = 3,0)',
                                       '{a} for u₀ = {u} (published: A max = 3.0)'),
    'anim_microlensing_v_instant': ('Maintenant', 'Now'),
    'anim_microlensing_instant': ('t − t₀ = {t} j ; u = {u} ; A = {a}', 't − t₀ = {t} d; u = {u}; A = {a}'),
    'anim_microlensing_v_images': ('Images', 'Images'),
    'anim_microlensing_images': (
        'θ₊ = {p} θE et θ₋ = −{m} θE, éclats {ap} et {am} ; {e} mas d’écart : non séparées au télescope',
        'θ₊ = {p} θE and θ₋ = −{m} θE, brightness {ap} and {am}; {e} mas apart: not resolved by telescopes'),
    'anim_microlensing_images_double': ('{n} images (3 ou 5 avec une planète)', '{n} images (3 or 5 with a planet)'),
    'anim_microlensing_v_planete': ('Planète', 'Planet'),
    'anim_microlensing_sans_planete': ('aucune (cochez « Planète »)', 'none (tick “Planet”)'),
    'anim_microlensing_planete_val': ('q = {q} : {m} M⊕ ; s = {s} θE, soit {a} ua projetées',
                                  'q = {q}: {m} M⊕; s = {s} θE, i.e. {a} au projected'),
    'anim_microlensing_v_ecart': ('Pic de la planète', 'Planet’s peak'),
    'anim_microlensing_ecart': ('{d} % d’écart au plus, à t − t₀ = {t} j', 'at most {d}% deviation, at t − t₀ = {t} d'),
    'anim_microlensing_v_source': ('Taille de la source', 'Source size'),
    'anim_microlensing_source': ('ρ = {r} θE, soit {x} µas ; comptée près des caustiques',
                                 'ρ = {r} θE, i.e. {x} µas; taken into account near caustics'),
    'anim_microlensing_v_roman': ('Et Roman ?', 'And Roman?'),
    'anim_microlensing_roman': (
        'son relevé du bulbe devrait trouver environ 1 400 planètes par microlentille (Penny et al. 2019)',
        'its bulge survey should find about 1,400 planets by microlensing (Penny et al. 2019)'),
    'anim_microlensing_v_hypotheses': ('Hypothèses', 'Assumptions'),
    'anim_microlensing_hypotheses': (
        'source uniforme (sans assombrissement centre-bord), mouvement rectiligne, sans parallaxe ni mouvement de la '
        'planète ; OGLE : sens de l’axe choisi pour que le pic tombe après le maximum, comme observé',
        'uniform source (no limb darkening), straight-line motion, no parallax and no planet motion; OGLE: axis '
        'direction chosen so that the peak falls after the maximum, as observed'),
    # ------------------------------------------------------------ dessin
    'anim_microlensing_t_ciel': ('Sur le ciel (en rayons d’Einstein)', 'On the sky (in Einstein radii)'),
    'anim_microlensing_t_courbe': ('Courbe de lumière', 'Light curve'),
    'anim_microlensing_t_geometrie': ('Géométrie (angles exagérés)', 'Geometry (angles exaggerated)'),
    'anim_microlensing_t_zoom': ('Le pic de la planète, agrandi', 'The planet’s peak, magnified'),
    'anim_microlensing_n_planete': ('planète', 'planet'),
    'anim_microlensing_n_source': ('source', 'source'),
    'anim_microlensing_n_lentille': ('lentille', 'lens'),
    'anim_microlensing_n_anneau': ('anneau d’Einstein', 'Einstein ring'),
    'anim_microlensing_n_observateur': ('Terre', 'Earth'),
    'anim_microlensing_legende_images': ('en bleu : les images de la source', 'blue: the images of the source'),
    'anim_microlensing_legende_caustiques': ('points jaunes : caustiques ; gris : courbes critiques',
                                             'yellow dots: caustics; grey: critical curves'),
    'anim_microlensing_echelle_ciel': ('source à l’échelle (rayon ρ)', 'source to scale (radius ρ)'),
    'anim_microlensing_axe_t': ('t − t₀ (jours)', 't − t₀ (days)'),
    'anim_microlensing_axe_a': ('amplification A', 'magnification A'),
    'anim_microlensing_legende_cours': ('gris : u₀ = 0,15 ; 0,3 ; 0,6 (cours)', 'grey: u₀ = 0.15, 0.3, 0.6 (course)'),
    'anim_microlensing_legende_courbe': ('trait plein : ce passage ; pointillés : sans planète',
                                         'solid: this pass; dotted: without planet'),
    'anim_microlensing_g_dl': ('Dₗ = {d} kpc', 'Dₗ = {d} kpc'),
    'anim_microlensing_g_ds': ('Dₛ − Dₗ = {d} kpc', 'Dₛ − Dₗ = {d} kpc'),
    'anim_microlensing_geom_theta': ('θE = {t} mas', 'θE = {t} mas'),
    'anim_microlensing_echelle_geom': ('distances à l’échelle, angles non', 'distances to scale, angles not'),
    'anim_microlensing_legende_zoom': ('écart maximal : {d} %', 'largest deviation: {d}%'),
    'anim_microlensing_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux',
                                 'Specific to Coupole (not in ClassAction): original code, figures and texts'),
    'anim_microlensing_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

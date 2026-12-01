"""Textes FR/EN de l'animation « Synthèse d'ouverture (interférométrie radio) » (et de son second montage, l'optique de
Fourier).  Fusionnés dans ``textes.TEXTES`` (et exportés tels quels vers Coupole Web)."""

ANIM_SYNTHESE = {
    'anim_aperturesynthesis_montage': ('Montage', 'Set-up'),
    'anim_aperturesynthesis_montage_aide': (
        'Synthèse d’ouverture : un réseau d’antennes radio, le plan (u, v) qu’il mesure et les images qu’il en tire. '
        'Optique de Fourier : une image décomposée en réseaux de franges, dont on garde le centre ou l’extérieur.',
        'Aperture synthesis: an array of radio antennas, the (u, v) plane it measures and the images it makes from it. '
        'Fourier optics: an image broken down into fringe patterns, keeping the centre or the outside.'),
    'anim_aperturesynthesis_m_synthese': ('synthèse d’ouverture (réseau d’antennes)', 'aperture synthesis (antenna array)'),
    'anim_aperturesynthesis_m_fourier': ('optique de Fourier (image et franges)', 'Fourier optics (image and fringes)'),
    'anim_aperturesynthesis_reseau': ('Réseau', 'Array'),
    'anim_aperturesynthesis_reseau_aide': (
        'Disposition des antennes au sol (km). Chaque couple d’antennes est une ligne de base, qui mesure un point du '
        'plan (u, v) et son symétrique. On peut ensuite déplacer les antennes à la souris, en ajouter ou en retirer.',
        'Layout of the antennas on the ground (km). Each pair of antennas is a baseline, which measures one point of '
        'the (u, v) plane and its mirror image. Antennas can then be moved with the mouse, added or removed.'),
    'anim_aperturesynthesis_r_deux': ('2 antennes (une base de 1 km est-ouest)', '2 antennas (one 1 km east–west baseline)'),
    'anim_aperturesynthesis_r_trois': ('3 antennes (1 km est-ouest, 0,5 km nord-sud)',
                                       '3 antennas (1 km east–west, 0.5 km north–south)'),
    'anim_aperturesynthesis_r_ligne': ('ligne est-ouest de 8 antennes', 'east–west line of 8 antennas'),
    'anim_aperturesynthesis_r_anneau': ('anneau de 8 antennes (1 km de rayon)', 'ring of 8 antennas (1 km radius)'),
    'anim_aperturesynthesis_r_aleatoire': ('12 antennes au hasard (disque de 1 km)', '12 random antennas (1 km disc)'),
    'anim_aperturesynthesis_r_y_d': ('Y façon VLA, configuration D (Bₘₐₓ = 1,03 km)',
                                     'VLA-like Y, D configuration (Bₘₐₓ = 1.03 km)'),
    'anim_aperturesynthesis_r_y_c': ('Y façon VLA, configuration C (Bₘₐₓ = 3,4 km)',
                                     'VLA-like Y, C configuration (Bₘₐₓ = 3.4 km)'),
    'anim_aperturesynthesis_r_y_b': ('Y façon VLA, configuration B (Bₘₐₓ = 11,1 km)',
                                     'VLA-like Y, B configuration (Bₘₐₓ = 11.1 km)'),
    'anim_aperturesynthesis_r_y_a': ('Y façon VLA, configuration A (Bₘₐₓ = 36,4 km)',
                                     'VLA-like Y, A configuration (Bₘₐₓ = 36.4 km)'),
    'anim_aperturesynthesis_modele': ('Ciel', 'Sky'),
    'anim_aperturesynthesis_modele_aide': (
        'Modèle du ciel observé (synthétique, 1 Jy au total), qui remplit le champ de l’image : changer le champ '
        'revient à changer la taille de l’objet.',
        'Model of the observed sky (synthetic, 1 Jy in total), filling the image field: changing the field amounts to '
        'changing the size of the object.'),
    'anim_aperturesynthesis_o_point': ('source ponctuelle', 'point source'),
    'anim_aperturesynthesis_o_couple': ('deux sources ponctuelles', 'two point sources'),
    'anim_aperturesynthesis_o_disque': ('disque uniforme', 'uniform disc'),
    'anim_aperturesynthesis_o_gaussienne': ('source gaussienne', 'Gaussian source'),
    'anim_aperturesynthesis_o_radiogalaxie': ('radiogalaxie à deux lobes et jets (façon Cygnus A)',
                                              'radio galaxy with two lobes and jets (Cygnus A-like)'),
    'anim_aperturesynthesis_o_nebuleuse': ('nébuleuse étendue (arc et nodules)', 'extended nebula (arc and knots)'),
    'anim_aperturesynthesis_lat': ('Latitude du réseau', 'Latitude of the array'),
    'anim_aperturesynthesis_lat_aide': (
        'Latitude du site. Avec la déclinaison, elle décide de la forme des arcs que la rotation de la Terre fait '
        'décrire aux bases, et des heures où la source est levée.',
        'Latitude of the site. Together with the declination, it decides the shape of the arcs that the Earth’s '
        'rotation makes the baselines trace, and the hours when the source is up.'),
    'anim_aperturesynthesis_dec': ('Déclinaison de la source δ', 'Declination of the source δ'),
    'anim_aperturesynthesis_dec_aide': (
        'Près du pôle (δ = 90°), les bases tournent en cercles dans le plan (u, v) ; à l’équateur (δ = 0), les '
        'ellipses s’aplatissent en segments : une ligne est-ouest ne mesure plus que des fréquences selon u.',
        'Near the pole (δ = 90°), the baselines turn in circles in the (u, v) plane; at the equator (δ = 0), the '
        'ellipses flatten into segments: an east–west line then only measures frequencies along u.'),
    'anim_aperturesynthesis_h0': ('Angle horaire du début H₀', 'Starting hour angle H₀'),
    'anim_aperturesynthesis_h0_aide': (
        'Début de l’observation, en heures avant (−) ou après (+) le passage de la source au méridien. H₁ ≤ H₀ : une '
        'seule mesure (un instantané).',
        'Start of the observation, in hours before (−) or after (+) the source crosses the meridian. H₁ ≤ H₀: a single '
        'measurement (a snapshot).'),
    'anim_aperturesynthesis_h1': ('Angle horaire de fin H₁', 'Ending hour angle H₁'),
    'anim_aperturesynthesis_h1_aide': (
        'Fin de l’observation. Plus elle dure, plus la Terre tourne et plus les arcs s’allongent dans le plan (u, v) : '
        'c’est la super-synthèse. Lancez la lecture pour voir les arcs se dessiner.',
        'End of the observation. The longer it lasts, the more the Earth turns and the longer the arcs in the (u, v) '
        'plane: this is Earth-rotation synthesis. Press play to watch the arcs being drawn.'),
    'anim_aperturesynthesis_lambda': ('Longueur d’onde λ', 'Wavelength λ'),
    'anim_aperturesynthesis_lambda_aide': (
        'Les points (u, v) sont les bases mesurées en longueurs d’onde : diviser λ par deux double toutes les '
        'fréquences (homothétie du plan (u, v)) et donne deux fois plus de détails. 210 mm : raie de l’hydrogène.',
        'The (u, v) points are the baselines measured in wavelengths: halving λ doubles every frequency (scaling of '
        'the (u, v) plane) and gives twice the detail. 210 mm: the hydrogen line.'),
    'anim_aperturesynthesis_champ': ('Champ de l’image F', 'Image field F'),
    'anim_aperturesynthesis_champ_aide': (
        'Largeur de l’image en secondes d’arc. La grille (u, v) a un pas de 1/F : un champ plus large resserre la '
        'grille, mais les bases les plus longues finissent par tomber hors de la grille (détails plus fins qu’un pixel).',
        'Width of the image in arcseconds. The (u, v) grid has a spacing of 1/F: a wider field packs the grid more '
        'tightly, but the longest baselines eventually fall off the grid (details finer than a pixel).'),
    'anim_aperturesynthesis_diametre': ('Diamètre d’une antenne D', 'Diameter of one antenna D'),
    'anim_aperturesynthesis_diametre_aide': (
        'Chaque antenne ne voit qu’un petit morceau du ciel, son lobe primaire (largeur à mi-hauteur 1,03 λ / D) : '
        'c’est le champ de l’interféromètre. 25 m comme au VLA.',
        'Each antenna only sees a small patch of sky, its primary beam (full width at half maximum 1.03 λ / D): this '
        'is the field of the interferometer. 25 m as at the VLA.'),
    'anim_aperturesynthesis_ponderation': ('Pondération', 'Weighting'),
    'anim_aperturesynthesis_ponderation_aide': (
        'Poids donné à chaque case du plan (u, v). Naturelle : autant que de mesures (meilleure sensibilité, lobe '
        'plus large, les bases courtes dominent). Uniforme : une case = un poids (lobe plus fin, plus de lobes '
        'secondaires). Robuste (Briggs) : entre les deux.',
        'Weight given to each cell of the (u, v) plane. Natural: as many as measurements (best sensitivity, wider '
        'beam, short baselines dominate). Uniform: one cell = one weight (sharper beam, more sidelobes). Robust '
        '(Briggs): in between.'),
    'anim_aperturesynthesis_p_naturelle': ('naturelle', 'natural'),
    'anim_aperturesynthesis_p_uniforme': ('uniforme', 'uniform'),
    'anim_aperturesynthesis_p_robuste': ('robuste (Briggs)', 'robust (Briggs)'),
    'anim_aperturesynthesis_robuste': ('Paramètre robuste R', 'Robust parameter R'),
    'anim_aperturesynthesis_robuste_aide': (
        'Pondération robuste seulement : R = −2 donne presque l’uniforme, R = +2 presque la naturelle.',
        'Robust weighting only: R = −2 is nearly uniform, R = +2 nearly natural.'),
    'anim_aperturesynthesis_primaire': ('Lobe primaire', 'Primary beam'),
    'anim_aperturesynthesis_primaire_aide': (
        'Multiplie le ciel par la réponse d’une antenne (tache d’Airy de diamètre D) : ce qui sort du lobe primaire '
        'disparaît de l’image. Le cercle pointillé en montre la largeur à mi-hauteur.',
        'Multiplies the sky by the response of one antenna (Airy pattern of diameter D): what lies outside the '
        'primary beam disappears from the image. The dotted circle shows its full width at half maximum.'),
    'anim_aperturesynthesis_clean': ('CLEAN', 'CLEAN'),
    'anim_aperturesynthesis_clean_aide': (
        'Nettoyage de Högbom : on cherche le point le plus brillant de l’image sale, on retire une fraction (gain 0,1) '
        'du dirty beam centrée là, on recommence ; les composantes retirées, lissées par un faisceau propre, plus le '
        'résidu donnent l’image restaurée (dernier panneau).',
        'Högbom cleaning: find the brightest point of the dirty image, subtract a fraction (gain 0.1) of the dirty '
        'beam centred there, repeat; the removed components, smoothed by a clean beam, plus the residual give the '
        'restored image (last panel).'),
    'anim_aperturesynthesis_niter': ('Itérations de CLEAN', 'CLEAN iterations'),
    'anim_aperturesynthesis_niter_aide': (
        'Nombre de composantes retirées au plus. Trop peu : il reste des lobes secondaires ; trop : on nettoie le bruit.',
        'Maximum number of components removed. Too few: sidelobes remain; too many: you clean the noise.'),
    'anim_aperturesynthesis_ajouter': ('Ajouter une antenne', 'Add an antenna'),
    'anim_aperturesynthesis_ajouter_aide': ('Ajoute une antenne au hasard dans le panneau du réseau (40 au plus).',
                                            'Adds an antenna at random in the array panel (40 at most).'),
    'anim_aperturesynthesis_retirer': ('Retirer une antenne', 'Remove an antenna'),
    'anim_aperturesynthesis_retirer_aide': ('Retire la dernière antenne (il en reste au moins deux).',
                                            'Removes the last antenna (at least two remain).'),
    'anim_aperturesynthesis_masque': ('Composantes gardées', 'Components kept'),
    'anim_aperturesynthesis_masque_aide': (
        'Garder le centre du plan de Fourier (les franges larges : les grandes structures), l’extérieur (les franges '
        'serrées : les détails) ou tout (l’image revient exactement : la décomposition est unique).',
        'Keep the centre of the Fourier plane (wide fringes: large structures), the outside (tight fringes: the '
        'details) or everything (the image comes back exactly: the decomposition is unique).'),
    'anim_aperturesynthesis_k_tout': ('tout', 'everything'),
    'anim_aperturesynthesis_k_centre': ('le centre (grandes structures)', 'the centre (large structures)'),
    'anim_aperturesynthesis_k_exterieur': ('l’extérieur (détails)', 'the outside (details)'),
    'anim_aperturesynthesis_rayon': ('Rayon du masque r (cycles par champ)', 'Mask radius r (cycles per field)'),
    'anim_aperturesynthesis_rayon_aide': (
        'Fréquence limite : r cycles sur la largeur de l’image, donc des franges de période F / r. Agrandissez le '
        'cercle : les détails apparaissent peu à peu.',
        'Cut-off frequency: r cycles across the width of the image, hence fringes of period F / r. Enlarge the '
        'circle: details appear little by little.'),
    'anim_aperturesynthesis_fu': ('Point du plan : fu', 'Point of the plane: fu'),
    'anim_aperturesynthesis_fu_aide': (
        'Fréquence horizontale du point choisi (cycles par champ ; un clic dans le plan de Fourier la règle). Un '
        'point écarté horizontalement du centre donne des franges verticales.',
        'Horizontal frequency of the chosen point (cycles per field; a click in the Fourier plane sets it). A point '
        'moved horizontally away from the centre gives vertical fringes.'),
    'anim_aperturesynthesis_fv': ('Point du plan : fv', 'Point of the plane: fv'),
    'anim_aperturesynthesis_fv_aide': (
        'Fréquence verticale du point choisi. Plus le point est loin du centre, plus les franges sont serrées ; elles '
        'sont toujours perpendiculaires à la direction du point.',
        'Vertical frequency of the chosen point. The farther the point from the centre, the tighter the fringes; they '
        'are always perpendicular to the direction of the point.'),
    # titres des panneaux
    'anim_aperturesynthesis_t_reseau': ('Le réseau ({n} antennes)', 'The array ({n} antennas)'),
    'anim_aperturesynthesis_t_uv': ('Le plan (u, v) mesuré (kλ)', 'The measured (u, v) plane (kλ)'),
    'anim_aperturesynthesis_t_faisceau': ('Dirty beam : réponse à un point', 'Dirty beam: response to a point'),
    'anim_aperturesynthesis_t_modele': ('Le ciel (modèle)', 'The sky (model)'),
    'anim_aperturesynthesis_t_sale': ('Dirty image : le ciel vu par le réseau', 'Dirty image: the sky seen by the array'),
    'anim_aperturesynthesis_t_clean': ('Image restaurée par CLEAN', 'Image restored by CLEAN'),
    'anim_aperturesynthesis_t_lisse': ('Le ciel lissé à λ / Bₘₐₓ (le but)', 'The sky smoothed to λ / Bₘₐₓ (the goal)'),
    'anim_aperturesynthesis_t_image': ('L’image', 'The image'),
    'anim_aperturesynthesis_t_spectre': ('Sa transformée de Fourier (module) et le masque',
                                         'Its Fourier transform (modulus) and the mask'),
    'anim_aperturesynthesis_t_refaite': ('L’image refaite avec les composantes gardées',
                                         'The image rebuilt from the components kept'),
    'anim_aperturesynthesis_t_franges': ('Les franges du point ({u} ; {v})', 'The fringes of point ({u}; {v})'),
    'anim_aperturesynthesis_axe_x': ('décalage (″), est à gauche', 'offset (″), east to the left'),
    'anim_aperturesynthesis_axe_e': ('vers l’est (km)', 'east (km)'),
    'anim_aperturesynthesis_axe_n': ('nord (km)', 'north (km)'),
    'anim_aperturesynthesis_axe_u': ('u (kλ), vers l’est à gauche', 'u (kλ), east to the left'),
    'anim_aperturesynthesis_axe_v': ('v (kλ)', 'v (kλ)'),
    'anim_aperturesynthesis_axe_f': ('cycles par champ', 'cycles per field'),
    # valeurs affichées
    'anim_aperturesynthesis_v_antennes': ('Antennes ; bases N(N − 1)/2', 'Antennas; baselines N(N − 1)/2'),
    'anim_aperturesynthesis_n_bases': ('{n} ; {b}', '{n}; {b}'),
    'anim_aperturesynthesis_v_bases': ('Bases au sol, de Bₘᵢₙ à Bₘₐₓ', 'Baselines on the ground, from Bₘᵢₙ to Bₘₐₓ'),
    'anim_aperturesynthesis_de_a': ('{a} à {b}', '{a} to {b}'),
    'anim_aperturesynthesis_v_resolution': ('Résolution λ / Bₘₐₓ', 'Resolution λ / Bₘₐₓ'),
    'anim_aperturesynthesis_v_echelle': ('Plus grande échelle vue λ / Bₘᵢₙ', 'Largest scale seen λ / Bₘᵢₙ'),
    'anim_aperturesynthesis_v_champ': ('Champ : lobe primaire 1,03 λ / D', 'Field: primary beam 1.03 λ / D'),
    'anim_aperturesynthesis_v_points': ('Points (u, v) mesurés', 'Measured (u, v) points'),
    'anim_aperturesynthesis_points': ('{n} (2 × {b} bases × {t} instants)', '{n} (2 × {b} baselines × {t} times)'),
    'anim_aperturesynthesis_v_couvert': ('Plan (u, v) couvert jusqu’à Bₘₐₓ / λ', '(u, v) plane covered up to Bₘₐₓ / λ'),
    'anim_aperturesynthesis_v_lobe': ('Lobe principal (largeur à mi-hauteur)', 'Main lobe (full width at half maximum)'),
    'anim_aperturesynthesis_aucune': ('aucune mesure', 'no measurement'),
    'anim_aperturesynthesis_non_borne': ('non borné : des franges', 'unbounded: fringes'),
    'anim_aperturesynthesis_v_second': ('Lobe secondaire le plus fort', 'Strongest sidelobe'),
    'anim_aperturesynthesis_v_heure': ('Angle horaire', 'Hour angle'),
    'anim_aperturesynthesis_couchee': ('source sous l’horizon : aucune mesure', 'source below the horizon: no measurement'),
    'anim_aperturesynthesis_instantane': ('instantané à H = {h} h', 'snapshot at H = {h} h'),
    'anim_aperturesynthesis_h_courant': ('H = {h} h (de {a} à {b} h : la Terre tourne)',
                                         'H = {h} h (from {a} to {b} h: the Earth turns)'),
    'anim_aperturesynthesis_plage': ('de {a} à {b} h ({d} h)', 'from {a} to {b} h ({d} h)'),
    'anim_aperturesynthesis_v_hors': ('Mesures hors de la grille (plus fines qu’un pixel)',
                                      'Measurements off the grid (finer than a pixel)'),
    'anim_aperturesynthesis_v_clean': ('CLEAN : composantes ; flux retiré', 'CLEAN: components; flux removed'),
    'anim_aperturesynthesis_clean_res': ('{k} ; {f} Jy', '{k}; {f} Jy'),
    'anim_aperturesynthesis_v_garde': ('Composantes gardées', 'Components kept'),
    'anim_aperturesynthesis_garde_tout': ('toutes : l’image revient à l’identique', 'all: the image comes back unchanged'),
    'anim_aperturesynthesis_garde_centre': ('celles à moins de {r} cycles par champ du centre',
                                            'those within {r} cycles per field of the centre'),
    'anim_aperturesynthesis_garde_exterieur': ('celles à plus de {r} cycles par champ du centre',
                                               'those beyond {r} cycles per field from the centre'),
    'anim_aperturesynthesis_v_fin': ('Franges les plus serrées gardées (période F / r)',
                                     'Tightest fringes kept (period F / r)'),
    'anim_aperturesynthesis_v_grand': ('Franges les plus larges gardées (période F / r)',
                                       'Widest fringes kept (period F / r)'),
    'anim_aperturesynthesis_v_energie': ('Énergie de l’image gardée (Parseval)', 'Image energy kept (Parseval)'),
    'anim_aperturesynthesis_v_point': ('Point choisi (fu ; fv)', 'Chosen point (fu; fv)'),
    'anim_aperturesynthesis_point_fu': ('({u} ; {v}) et son symétrique', '({u}; {v}) and its mirror point'),
    'anim_aperturesynthesis_v_periode': ('Ses franges', 'Its fringes'),
    'anim_aperturesynthesis_periode': ('période {p}, traits orientés à {a}° de l’horizontale',
                                       'period {p}, lines at {a}° from the horizontal'),
    'anim_aperturesynthesis_fond_uniforme': ('le centre : un fond uniforme (l’éclat moyen)',
                                             'the centre: a uniform background (the mean brightness)'),
    'anim_aperturesynthesis_souris': (
        'Synthèse : glissez une antenne pour la déplacer ; double-clic dans le réseau pour en ajouter une, sur une '
        'antenne pour la retirer. Optique de Fourier : cliquez ou glissez dans le plan de Fourier pour choisir le point '
        'dont on voit les franges.',
        'Synthesis: drag an antenna to move it; double-click in the array to add one, on an antenna to remove it. '
        'Fourier optics: click or drag in the Fourier plane to choose the point whose fringes are shown.'),
    'anim_aperturesynthesis_adapte': (
        'Propre à Coupole (pas dans ClassAction), inspirée des simulateurs de synthèse d’ouverture comme APSYNSIM '
        '(I. Martí-Vidal, GPL v3) ; code et modèles de ciel propres',
        'Specific to Coupole (not in ClassAction), inspired by aperture synthesis simulators such as APSYNSIM '
        '(I. Martí-Vidal, GPL v3); own code and sky models'),
    'anim_aperturesynthesis_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

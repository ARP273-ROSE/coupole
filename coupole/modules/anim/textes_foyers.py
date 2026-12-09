"""Textes FR/EN de l'animation « Foyers et trains de miroirs ».  Fusionnés dans ``textes.TEXTES`` (et exportés tels
quels vers Coupole Web).  Valeurs et sources : ``trains_miroirs.py`` et le fichier NOTICE."""

ANIM_FOYERS = {
    # ------------------------------------------------------------ réglages
    'anim_telescopefoci_montage': ('Montage', 'Set-up'),
    'anim_telescopefoci_montage_aide': (
        'Foyers du VLT : le télescope à l’échelle, ses quatre foyers et la lumière perdue à chaque miroir. '
        'Combinaisons : Newton, Cassegrain et Ritchey-Chrétien comparés par tracé exact de rayons. Rotation de '
        'champ : ce que voit un instrument au foyer d’une monture alt-azimutale au fil de la nuit.',
        'VLT foci: the telescope to scale, its four foci and the light lost at each mirror. Combinations: Newtonian, '
        'Cassegrain and Ritchey-Chrétien compared by exact ray tracing. Field rotation: what an instrument sees at '
        'the focus of an alt-azimuth mount through the night.'),
    'anim_telescopefoci_m_foyers': ('foyers du VLT', 'VLT foci'),
    'anim_telescopefoci_m_combinaisons': ('Newton, Cassegrain, Ritchey-Chrétien', 'Newtonian, Cassegrain, Ritchey-Chrétien'),
    'anim_telescopefoci_m_rotation': ('rotation de champ', 'field rotation'),
    'anim_telescopefoci_foyer': ('Foyer', 'Focus'),
    'anim_telescopefoci_foyer_aide': (
        'Primaire (M1 seul), Cassegrain (M1, M2), Nasmyth (M1, M2, M3) ou coudé (huit miroirs). Le VLT a un '
        'Cassegrain, deux Nasmyth et un coudé, pas de foyer primaire.',
        'Prime (M1 alone), Cassegrain (M1, M2), Nasmyth (M1, M2, M3) or coudé (eight mirrors). The VLT has one '
        'Cassegrain, two Nasmyth and one coudé focus, no prime focus.'),
    'anim_telescopefoci_f_primaire': ('primaire', 'prime'),
    'anim_telescopefoci_f_cassegrain': ('Cassegrain', 'Cassegrain'),
    'anim_telescopefoci_f_nasmyth': ('Nasmyth', 'Nasmyth'),
    'anim_telescopefoci_f_coude': ('coudé', 'coudé'),
    'anim_telescopefoci_revetement': ('Revêtement des miroirs', 'Mirror coating'),
    'anim_telescopefoci_revetement_aide': (
        'La réflectivité R d’un miroir ; la transmission d’un train de n miroirs vaut Rⁿ. Chaque valeur vient d’une '
        'source publiée (ou en est déduite, c’est dit) : ESO pour l’aluminium du VLT, Gemini pour l’argent protégé.',
        'The reflectivity R of one mirror; the transmission of a train of n mirrors is Rⁿ. Each value comes from a '
        'published source (or is deduced from one, as stated): ESO for the VLT’s aluminium, Gemini for protected '
        'silver.'),
    'anim_telescopefoci_r_al_visible': ('aluminium, visible (0,85)', 'aluminium, visible (0.85)'),
    'anim_telescopefoci_r_al_neuf': ('aluminium neuf, 670 nm (0,90)', 'fresh aluminium, 670 nm (0.90)'),
    'anim_telescopefoci_r_ag_visible': ('argent protégé, visible (0,94, déduit)', 'protected silver, visible (0.94, deduced)'),
    'anim_telescopefoci_r_al_10um': ('aluminium, 10 µm (0,987)', 'aluminium, 10 µm (0.987)'),
    'anim_telescopefoci_r_ag_10um': ('argent protégé, 10 µm (0,991)', 'protected silver, 10 µm (0.991)'),
    'anim_telescopefoci_combinaison': ('Combinaison', 'Combination'),
    'anim_telescopefoci_combinaison_aide': (
        'Le même primaire de 8 m : en Newton (paraboloïde et miroir plan) ; ou avec le secondaire du VLT, en '
        'Cassegrain classique (paraboloïde et hyperboloïde) ou en Ritchey-Chrétien (deux hyperboloïdes, le vrai VLT).',
        'The same 8 m primary: as a Newtonian (paraboloid and flat mirror); or with the VLT’s secondary, as a classical '
        'Cassegrain (paraboloid and hyperboloid) or as a Ritchey-Chrétien (two hyperboloids, the real VLT).'),
    'anim_telescopefoci_c_newton': ('Newton', 'Newtonian'),
    'anim_telescopefoci_c_cassegrain': ('Cassegrain classique', 'classical Cassegrain'),
    'anim_telescopefoci_c_rc': ('Ritchey-Chrétien', 'Ritchey-Chrétien'),
    'anim_telescopefoci_champ': ('Angle de champ θ', 'Field angle θ'),
    'anim_telescopefoci_champ_aide': (
        'Écart de l’étoile à l’axe, en minutes d’arc : 15′, c’est le bord du champ Nasmyth du VLT (30′ de champ '
        'total).',
        'Distance of the star from the axis, in arcminutes: 15′ is the edge of the VLT’s Nasmyth field (30′ total '
        'field).'),
    'anim_telescopefoci_ecart': ('Écartement de M2', 'M2 spacing'),
    'anim_telescopefoci_ecart_aide': (
        'M2 éloigné de M1 (+) ou rapproché (−) le long de l’axe, en mm. Le foyer bouge environ 1 + m² ≈ 70 fois '
        'plus (m = 8,33, grandissement de M2) : c’est ainsi qu’on met au point un Cassegrain. À +28,2 mm, le foyer '
        'arrive au Cassegrain du VLT. Le détecteur reste au plan nominal : l’image s’y étale (défocalisation), et '
        'les coniques, accordées pour la position nominale, laissent un peu d’aberration sphérique.',
        'M2 moved away from M1 (+) or towards it (−) along the axis, in mm. The focus moves about 1 + m² ≈ 70 times '
        'as much (m = 8.33, magnification of M2): that is how a Cassegrain is focused. At +28.2 mm, the focus reaches '
        'the VLT’s Cassegrain focus. The detector stays at the nominal plane: the image spreads there (defocus), '
        'and the conic constants, matched for the nominal position, leave some spherical aberration.'),
    'anim_telescopefoci_decentre': ('Décentrement de M2', 'M2 decentre'),
    'anim_telescopefoci_decentre_aide': (
        'M2 déplacé de côté, dans le plan du schéma, en mm. L’image se déplace d’environ (m − 1) fois autant et '
        'devient comète (coma) même au centre du champ : c’est pourquoi on règle le centrage de M2 (la collimation).',
        'M2 shifted sideways, in the plane of the drawing, in mm. The image moves about (m − 1) times as much and '
        'turns comet-shaped (coma) even at the centre of the field: that is why M2 is kept centred (collimation).'),
    'anim_telescopefoci_latitude': ('Latitude du site φ', 'Site latitude φ'),
    'anim_telescopefoci_latitude_aide': (
        'Par défaut Paranal, −24°37′ (VLT Report 63). Essayez aussi la latitude de chez vous.',
        'Paranal by default, −24°37′ (VLT Report 63). Try your own latitude as well.'),
    'anim_telescopefoci_declinaison': ('Déclinaison δ', 'Declination δ'),
    'anim_telescopefoci_declinaison_aide': (
        'Plus l’astre passe près du zénith (δ proche de φ), plus le champ tourne vite au passage au méridien.',
        'The closer the object passes to the zenith (δ close to φ), the faster the field rotates when it crosses the '
        'meridian.'),
    'anim_telescopefoci_horaire': ('Angle horaire H', 'Hour angle H'),
    'anim_telescopefoci_horaire_aide': (
        'Temps écoulé depuis le passage au méridien (négatif avant), en heures : l’astre est à l’est avant, à '
        'l’ouest après.',
        'Time since the meridian crossing (negative before), in hours: the object is in the east before, in the west '
        'after.'),
    'anim_telescopefoci_pose': ('Durée de la pose', 'Exposure time'),
    'anim_telescopefoci_pose_aide': (
        'Pose centrée sur l’angle horaire choisi (bande colorée des graphiques) : rotation du champ pendant ce temps, '
        'et arc décrit par une étoile au bord du champ si rien ne la compense. Au VLT, la correction de la rotation '
        'garde l’erreur d’une étoile au bord du champ sous 0,1″ en une heure de pose (ESO, VLT-SPE-ESO-10000-2723, '
        '§ 3.3.6, p. 16).',
        'Exposure centred on the chosen hour angle (coloured band on the graphs): field rotation during that time, and '
        'the arc described by a star at the edge of the field if nothing compensates it. At the VLT, the field '
        'rotation correction keeps the error of a star at the edge of the field below 0.1″ in a one-hour exposure '
        '(ESO, VLT-SPE-ESO-10000-2723, § 3.3.6, p. 16).'),
    # ------------------------------------------------------------ valeurs : foyers
    'anim_telescopefoci_v_foyer': ('Foyer', 'Focus'),
    'anim_telescopefoci_desc_primaire': (
        'Primaire : la lumière converge au foyer de M1 (R/2). Un seul miroir, grand champ, mais l’instrument est dans '
        'le faisceau, en haut du tube, peu accessible ; le VLT n’en a pas.',
        'Prime: light converges at the focus of M1 (R/2). A single mirror and a wide field, but the instrument sits in '
        'the beam, at the top of the tube, hard to reach; the VLT has none.'),
    'anim_telescopefoci_desc_cassegrain': (
        'Cassegrain : le secondaire convexe renvoie la lumière par le trou du primaire ; foyer accessible derrière M1, '
        'mais l’instrument, porté par le tube, fléchit. Au VLT, M3 est relevé et M2 éloigné de 28,2 mm.',
        'Cassegrain: the convex secondary sends the light back through the hole of the primary; the focus is easy to '
        'reach behind M1, but the instrument, carried by the tube, flexes. At the VLT, M3 is turned upright and M2 '
        'moved 28.2 mm away.'),
    'anim_telescopefoci_desc_nasmyth': (
        'Nasmyth : le tertiaire plan, à 45°, renvoie le faisceau le long de l’axe d’élévation vers une plate-forme '
        'fixe : instrument lourd et stable, mais le champ tourne.',
        'Nasmyth: the flat tertiary, at 45°, sends the beam along the elevation axis to a fixed platform: a heavy, '
        'stable instrument, but the field rotates.'),
    'anim_telescopefoci_desc_coude': (
        'Coudé : cinq miroirs de plus (M4 à M8, dont un miroir déformable) mènent la lumière sous le télescope, dans '
        'une salle fixe ; le plus stable, mais huit réflexions.',
        'Coudé: five more mirrors (M4 to M8, one of them deformable) take the light below the telescope, into a fixed '
        'room; the most stable, but eight reflections.'),
    'anim_telescopefoci_v_miroirs': ('Miroirs traversés', 'Mirrors used'),
    'anim_telescopefoci_miroirs_primaire': ('1 (M1)', '1 (M1)'),
    'anim_telescopefoci_miroirs_cassegrain': ('2 (M1, M2)', '2 (M1, M2)'),
    'anim_telescopefoci_miroirs_nasmyth': ('3 (M1, M2, M3)', '3 (M1, M2, M3)'),
    'anim_telescopefoci_miroirs_coude': ('8 (M1, M2, M3, puis M4 à M8)', '8 (M1, M2, M3, then M4 to M8)'),
    'anim_telescopefoci_v_focale': ('Focale équivalente', 'Equivalent focal length'),
    'anim_telescopefoci_focale_primaire': ('{v} m (R₁/2 ; le VLT n’a pas de foyer primaire)',
                                           '{v} m (R₁/2; the VLT has no prime focus)'),
    'anim_telescopefoci_focale_coude': ('{v} m (publiée, VLT Report 61 ; non recalculée)',
                                        '{v} m (published, VLT Report 61; not recomputed)'),
    'anim_telescopefoci_focale_calculee': ('{v} m calculée (publiée : {p} m)', '{v} m computed (published: {p} m)'),
    'anim_telescopefoci_v_fd': ('Rapport f/D', 'Focal ratio f/D'),
    'anim_telescopefoci_fd_primaire': ('f/{v} (faisceau de 8 m)', 'f/{v} (8 m beam)'),
    'anim_telescopefoci_fd_cassegrain': ('f/{v} (publié : f/{p}, pupille de 8,115 m)',
                                         'f/{v} (published: f/{p}, 8.115 m pupil)'),
    'anim_telescopefoci_fd_nasmyth': ('f/{v} (publié : f/15)', 'f/{v} (published: f/15)'),
    'anim_telescopefoci_fd_coude': ('f/{v} (publié)', 'f/{v} (published)'),
    'anim_telescopefoci_v_echelle': ('Échelle au foyer', 'Plate scale'),
    'anim_telescopefoci_echelle': ('{u} µm par seconde d’arc, soit {s}″ par mm', '{u} µm per arcsecond, i.e. {s}″ per mm'),
    'anim_telescopefoci_echelle_publiee': ('{e} (publiée : {p} µm)', '{e} (published: {p} µm)'),
    'anim_telescopefoci_v_champ': ('Champ total (publié)', 'Total field (published)'),
    'anim_telescopefoci_champ_total': ('{c}′, soit {mm} mm au foyer', '{c}′, i.e. {mm} mm at the focus'),
    'anim_telescopefoci_v_transmission': ('Transmission des miroirs Rⁿ', 'Mirror transmission Rⁿ'),
    'anim_telescopefoci_transmission': ('{t} % (R = {r}, n = {n})', '{t} % (R = {r}, n = {n})'),
    'anim_telescopefoci_v_revetement': ('Revêtement', 'Coating'),
    'anim_telescopefoci_src_al_visible': (
        'aluminium, visible : 0,85, moyenne qui redonne les rendements du VLT Report 58 (72 % au Cassegrain, 61 % au '
        'Nasmyth) ; c’est aussi la réflectivité de M1 et M3 après 18 mois (ESO, 2005)',
        'aluminium, visible: 0.85, the mean that gives back the efficiencies of VLT Report 58 (72 % at Cassegrain, '
        '61 % at Nasmyth); it is also the reflectivity of M1 and M3 after 18 months (ESO, 2005)'),
    'anim_telescopefoci_src_al_neuf': (
        'aluminium neuf : « au-dessus de 90 % à 670 nm » (ESO, 2005) ; 0,90 est la borne basse',
        'fresh aluminium: “above 90 % at 670 nm” (ESO, 2005); 0.90 is the lower bound'),
    'anim_telescopefoci_src_ag_visible': (
        'argent protégé, visible : 0,94, déduit du Report 58 (M1 en aluminium, M2 et M3 en argent protégé : '
        '« environ 75 % » au Nasmyth) ; valeur déduite, non mesurée. Mesure publiée de l’argent protégé neuf de '
        'Gemini : 90 à 93 % à 470 nm, contre 97,8 % pour l’argent nu (Boccas, Gemini Newsletter 29, 2004, p. 12)',
        'protected silver, visible: 0.94, deduced from Report 58 (M1 aluminium, M2 and M3 protected silver: “about '
        '75 %” at Nasmyth); a deduced value, not a measurement. Published measurement of Gemini’s fresh protected '
        'silver: 90 to 93 % at 470 nm, against 97.8 % for bare silver (Boccas, Gemini Newsletter 29, 2004, p. 12)'),
    'anim_telescopefoci_src_al_10um': ('aluminium neuf à 10 µm : 98,7 % (Gemini, Boccas 2004)',
                                       'fresh aluminium at 10 µm: 98.7 % (Gemini, Boccas 2004)'),
    'anim_telescopefoci_src_ag_10um': ('argent protégé à 10 µm : 99,1 % en production (Gemini, Boccas 2004)',
                                       'protected silver at 10 µm: 99.1 % in production (Gemini, Boccas 2004)'),
    'anim_telescopefoci_v_obstruction': ('Obstruction centrale', 'Central obstruction'),
    'anim_telescopefoci_obstruction': ('{o} % de la surface (M2 de {d} m devant un faisceau de 8 m)',
                                       '{o} % of the area (a {d} m M2 in front of an 8 m beam)'),
    'anim_telescopefoci_v_rotation': ('Rotation de champ (monture alt-azimutale)', 'Field rotation (alt-azimuth mount)'),
    'anim_telescopefoci_rot_primaire': ('le champ tourne avec l’angle parallactique, comme au Cassegrain',
                                        'the field rotates with the parallactic angle, as at Cassegrain'),
    'anim_telescopefoci_rot_cassegrain': ('le champ tourne avec l’angle parallactique : un rotateur fait tourner '
                                          'l’instrument', 'the field rotates with the parallactic angle: a rotator '
                                          'turns the instrument'),
    'anim_telescopefoci_rot_nasmyth': ('angle parallactique et hauteur : un dérotateur sur la plate-forme',
                                       'parallactic angle and altitude: a derotator on the platform'),
    'anim_telescopefoci_rot_coude': ('angle parallactique, hauteur et azimut (salle fixe, VLT Report 63)',
                                     'parallactic angle, altitude and azimuth (fixed room, VLT Report 63)'),
    # ------------------------------------------------------------ valeurs : combinaisons
    'anim_telescopefoci_v_combinaison': ('Combinaison', 'Combination'),
    'anim_telescopefoci_comb_newton': (
        'Newton : primaire paraboloïde (facile à fabriquer), miroir plan à 45° qui renvoie le foyer sur le côté. '
        'Le primaire du VLT (f/1,8) monté ainsi, pour comparer : image parfaite sur l’axe, coma énorme hors de l’axe.',
        'Newtonian: a paraboloidal primary (easy to make), a flat mirror at 45° that sends the focus to the side. The '
        'VLT’s primary (f/1.8) mounted that way, for comparison: a perfect image on axis, huge coma off axis.'),
    'anim_telescopefoci_comb_cassegrain': (
        'Cassegrain classique (1672) : paraboloïde et hyperboloïde convexe, aux positions et courbures du VLT. Focale '
        'allongée 8,3 fois dans un tube court, image parfaite sur l’axe ; reste la coma du paraboloïde, celle d’un '
        'f/15.',
        'Classical Cassegrain (1672): a paraboloid and a convex hyperboloid, with the VLT’s positions and curvatures. '
        'Focal length lengthened 8.3 times in a short tube, a perfect image on axis; the coma of the paraboloid '
        'remains, that of an f/15.'),
    'anim_telescopefoci_comb_rc': (
        'Ritchey-Chrétien (1927) : deux hyperboloïdes (coniques publiées du VLT) ; ni aberration sphérique ni coma, '
        'donc un grand champ. Restent l’astigmatisme et la courbure de champ : au Nasmyth, surface focale de '
        '2 089,6 mm de rayon, concave vers M2 (ESO, VLT-SPE-ESO-10000-2723, tab. 3, p. 10), soit la surface '
        'médiane du 3ᵉ ordre, entre focales tangentielle et sagittale (≈ 2,07 m recalculé) ; les rayons méridiens '
        'tracés ici se focalisent sur la surface tangentielle, plus courbe (≈ 1,85 m).',
        'Ritchey-Chrétien (1927): two hyperboloids (the VLT’s published conic constants); neither spherical aberration '
        'nor coma, hence a wide field. Astigmatism and field curvature remain: at Nasmyth, a focal surface of '
        '2,089.6 mm radius, concave towards M2 (ESO, VLT-SPE-ESO-10000-2723, table 3, p. 10), i.e. the third-order '
        'medial surface, between the tangential and sagittal foci (≈ 2.07 m recomputed); the meridional rays traced '
        'here focus on the tangential surface, more curved (≈ 1.85 m).'),
    'anim_telescopefoci_v_coniques': ('Coniques K₁, K₂', 'Conic constants K₁, K₂'),
    'anim_telescopefoci_coniques_newton': ('K₁ = −1 (paraboloïde) ; secondaire plan',
                                           'K₁ = −1 (paraboloid); flat secondary'),
    'anim_telescopefoci_coniques_cassegrain': ('K₁ = −1 ; K₂ = {k2} = −((m + 1)/(m − 1))²',
                                               'K₁ = −1; K₂ = {k2} = −((m + 1)/(m − 1))²'),
    'anim_telescopefoci_coniques_rc': ('K₁ = {k1} ; K₂ = {k2} (publiées, VLT Report 58)',
                                       'K₁ = {k1}; K₂ = {k2} (published, VLT Report 58)'),
    'anim_telescopefoci_v_rc3': ('Ritchey-Chrétien au 3ᵉ ordre', 'Ritchey-Chrétien to third order'),
    'anim_telescopefoci_rc3': ('K₁ = {k1} ; K₂ = {k2} (formules de Schroeder)',
                               'K₁ = {k1}; K₂ = {k2} (Schroeder’s formulae)'),
    'anim_telescopefoci_v_focale_comb': ('Focale, rapport f/D', 'Focal length, focal ratio'),
    'anim_telescopefoci_focale_comb': ('{f} m, f/{n}', '{f} m, f/{n}'),
    'anim_telescopefoci_v_image': ('Image de l’étoile', 'Image of the star'),
    'anim_telescopefoci_image': ('à {h} mm de l’axe (image paraxiale)', '{h} mm from the axis (paraxial image)'),
    'anim_telescopefoci_v_etalement': ('Étalement des rayons, plan focal nominal (paraxial)',
                                       'Ray spread, nominal (paraxial) focal plane'),
    'anim_telescopefoci_etalement': ('{u} µm = {s}″', '{u} µm = {s}″'),
    'anim_telescopefoci_v_etalement_net': ('Étalement au meilleur plan pour ce champ (rayons méridiens)',
                                           'Ray spread at the best plane for this field (meridional rays)'),
    'anim_telescopefoci_etalement_net': ('{u} µm = {s}″ (mise au point de {z} mm : le champ est courbe)',
                                         '{u} µm = {s}″ (refocused by {z} mm: the field is curved)'),
    'anim_telescopefoci_etalement_net_m2': ('{u} µm = {s}″ (mise au point de {z} mm : champ courbe et M2 déplacé)',
                                            '{u} µm = {s}″ (refocused by {z} mm: curved field and M2 displaced)'),
    'anim_telescopefoci_v_coma': ('Coma d’un paraboloïde 3θ/(16 N²)', 'Coma of a paraboloid 3θ/(16 N²)'),
    'anim_telescopefoci_coma_corrigee': ('corrigée (nulle au 3ᵉ ordre)', 'corrected (zero to third order)'),
    'anim_telescopefoci_coma_corrigee_decentre': ('corrigée par construction, mais M2 décentré la fait revenir',
                                                  'corrected by design, but the decentred M2 brings it back'),
    'anim_telescopefoci_v_m2': ('M2 déplacé', 'M2 displaced'),
    'anim_telescopefoci_m2_place': ('à sa place (réglages « Écartement » et « Décentrement de M2 »)',
                                    'in place (“M2 spacing” and “M2 decentre” settings)'),
    'anim_telescopefoci_m2_newton': ('miroir plan : le déplacer ne fait que déplacer le foyer, sans aberration',
                                     'flat mirror: moving it only moves the focus, with no aberration'),
    'anim_telescopefoci_m2': ('écarté de {e} mm, décentré de {d} mm : foyer sur l’axe déplacé de {f} mm (paraxial), '
                              'image de l’étoile de {x} mm de côté',
                              'spacing {e} mm, decentre {d} mm: on-axis focus moved by {f} mm (paraxial), image of '
                              'the star by {x} mm sideways'),
    # ------------------------------------------------------------ valeurs : rotation
    'anim_telescopefoci_v_position': ('Position (azimut compté du sud vers l’ouest)',
                                      'Position (azimuth from south towards west)'),
    'anim_telescopefoci_position': ('hauteur {a}, azimut {z}', 'altitude {a}, azimuth {z}'),
    'anim_telescopefoci_sous_horizon': ('hauteur {a}, azimut {z} : sous l’horizon', 'altitude {a}, azimuth {z}: below '
                                        'the horizon'),
    'anim_telescopefoci_zenith': ('hauteur {a}, azimut {z} : à moins de 1° du zénith, zone évitée au VLT',
                                  'altitude {a}, azimuth {z}: within 1° of the zenith, a zone avoided at the VLT'),
    'anim_telescopefoci_v_parallactique': ('Angle parallactique p', 'Parallactic angle p'),
    'anim_telescopefoci_v_formule': ('Vitesse de rotation du champ', 'Field rotation rate'),
    'anim_telescopefoci_formule_primaire': ('−dp/dt = −ω cos φ cos A / cos a', '−dp/dt = −ω cos φ cos A / cos a'),
    'anim_telescopefoci_formule_cassegrain': ('−dp/dt = −ω cos φ cos A / cos a', '−dp/dt = −ω cos φ cos A / cos a'),
    'anim_telescopefoci_formule_nasmyth': ('d(p + a)/dt = ω cos φ (cos A / cos a − sin A)',
                                           'd(p + a)/dt = ω cos φ (cos A / cos a − sin A)'),
    'anim_telescopefoci_formule_coude': ('d(−p − a + A)/dt, avec dA/dt = ω (sin φ + tan a cos A cos φ)',
                                         'd(−p − a + A)/dt, with dA/dt = ω (sin φ + tan a cos A cos φ)'),
    'anim_telescopefoci_v_taux': ('Vitesse en ce moment', 'Rate right now'),
    'anim_telescopefoci_taux': ('{v}″ par seconde, soit {v}° par heure', '{v}″ per second, i.e. {v}° per hour'),
    'anim_telescopefoci_v_pendant': ('Rotation pendant la pose', 'Rotation during the exposure'),
    'anim_telescopefoci_pendant': ('{r}° en {t} min', '{r}° in {t} min'),
    'anim_telescopefoci_v_trainee': ('Sans dérotateur : arc d’une étoile au bord du champ',
                                     'Without derotator: arc of a star at the edge of the field'),
    'anim_telescopefoci_trainee': ('{t}″ (bord du champ publié, à {r}′ du centre)',
                                   '{t}″ (edge of the published field, {r}′ from the centre)'),
    'anim_telescopefoci_v_omega': ('Rotation de la Terre', 'Earth’s rotation'),
    'anim_telescopefoci_omega': ('ω = {w}″ par seconde (IERS)', 'ω = {w}″ per second (IERS)'),
    # ------------------------------------------------------------ toile
    'anim_telescopefoci_t_vlt': ('Un télescope du VLT, à l’échelle (pointé au zénith)',
                                 'A VLT unit telescope, to scale (pointing at the zenith)'),
    'anim_telescopefoci_t_transmission': ('Lumière transmise par les miroirs, Rⁿ', 'Light transmitted by the mirrors, Rⁿ'),
    'anim_telescopefoci_t_trace': ('Tracé exact de rayons : {c}', 'Exact ray tracing: {c}'),
    'anim_telescopefoci_t_eventail': ('Aberration transverse des rayons méridiens', 'Transverse aberration of meridional '
                                      'rays'),
    'anim_telescopefoci_t_angle': ('Orientation du champ au fil de la nuit', 'Field orientation through the night'),
    'anim_telescopefoci_t_taux': ('Vitesse de rotation du champ', 'Field rotation rate'),
    'anim_telescopefoci_axe_x': ('le long de l’axe d’élévation (m)', 'along the elevation axis (m)'),
    'anim_telescopefoci_axe_y': ('hauteur (m)', 'height (m)'),
    'anim_telescopefoci_axe_foyers': ('foyer (nombre de miroirs)', 'focus (number of mirrors)'),
    'anim_telescopefoci_axe_transmission': ('transmission', 'transmission'),
    'anim_telescopefoci_axe_pupille': ('hauteur du rayon sur la pupille (m)', 'ray height on the pupil (m)'),
    'anim_telescopefoci_axe_eps': ('écart au foyer (µm)', 'offset at the focus (µm)'),
    'anim_telescopefoci_axe_h': ('angle horaire (h)', 'hour angle (h)'),
    'anim_telescopefoci_axe_taux': ('″ par seconde', '″ per second'),
    'anim_telescopefoci_axe_angle': ('orientation (°)', 'orientation (°)'),
    'anim_telescopefoci_n_primaire': ('foyer primaire', 'prime focus'),
    'anim_telescopefoci_n_cassegrain': ('foyer Cassegrain', 'Cassegrain focus'),
    'anim_telescopefoci_n_nasmyth': ('foyer Nasmyth', 'Nasmyth focus'),
    'anim_telescopefoci_n_coude': ('foyer coudé', 'coudé focus'),
    'anim_telescopefoci_image_etoile': ('image de l’étoile à {t}′', 'image of the star at {t}′'),
    'anim_telescopefoci_barre_primaire': ('primaire ({n})', 'prime ({n})'),
    'anim_telescopefoci_barre_cassegrain': ('Cassegrain ({n})', 'Cassegrain ({n})'),
    'anim_telescopefoci_barre_nasmyth': ('Nasmyth ({n})', 'Nasmyth ({n})'),
    'anim_telescopefoci_barre_coude': ('coudé ({n})', 'coudé ({n})'),
    'anim_telescopefoci_legende_barres': ('revêtement choisi', 'chosen coating'),
    'anim_telescopefoci_legende_points': ('points : les autres revêtements', 'dots: the other coatings'),
    'anim_telescopefoci_legende_paraxial': ('plan focal nominal (paraxial)', 'nominal (paraxial) focal plane'),
    'anim_telescopefoci_legende_meilleur': ('meilleur plan pour ce champ (rayons méridiens)',
                                            'best plane for this field (meridional rays)'),
    'anim_telescopefoci_legende_loupe': ('{t} (× {k})', '{t} (× {k})'),
    'anim_telescopefoci_n_axe': ('foyer sur l’axe', 'on-axis focus'),
    'anim_telescopefoci_n_detecteur': ('détecteur', 'detector'),
    'anim_telescopefoci_legende_autres': ('pointillés : les autres foyers', 'dotted: the other foci'),
    'anim_telescopefoci_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; '
                                  'valeurs des VLT Reports 58, 61 et 63 de l’ESO',
                                  'Specific to Coupole (not in ClassAction): original code, figures and texts; values '
                                  'from ESO’s VLT Reports 58, 61 and 63'),
    'anim_telescopefoci_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

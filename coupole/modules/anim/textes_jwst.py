"""Textes FR/EN de l'animation « Les miroirs du JWST, à bricoler ».  Fusionnés dans ``textes.TEXTES`` (et exportés tels
quels vers Coupole Web).  Valeurs et sources : ``pupille.py`` et ``jwst_optique.py``."""

ANIM_JWST = {
    'anim_jwstmirrors_montage': ('Montage', 'Set-up'),
    'anim_jwstmirrors_montage_aide': (
        'Trajet de la lumière : les cinq étapes, du primaire aux instruments, avec le rôle de chaque miroir. Pupille : '
        'les 18 segments et le secondaire, à modifier, et la tache image qu’ils donnent.',
        'Light path: the five stages, from the primary to the instruments, with the role of each mirror. Pupil: the 18 '
        'segments and the secondary, to be modified, and the image spot they produce.'),
    'anim_jwstmirrors_m_trajet': ('trajet de la lumière', 'light path'),
    'anim_jwstmirrors_m_pupille': ('pupille et tache image', 'pupil and image spot'),
    'anim_jwstmirrors_miroir': ('Miroir', 'Mirror'),
    'anim_jwstmirrors_miroir_aide': ('Le miroir dont le rôle s’affiche sous le schéma (on peut aussi cliquer dessus).',
                                     'The mirror whose role is shown below the diagram (you can also click on it).'),
    'anim_jwstmirrors_mi_primaire': ('primaire (M1)', 'primary (M1)'),
    'anim_jwstmirrors_mi_secondaire': ('secondaire (M2)', 'secondary (M2)'),
    'anim_jwstmirrors_mi_tertiaire': ('tertiaire (M3)', 'tertiary (M3)'),
    'anim_jwstmirrors_mi_fsm': ('miroir de pointage fin', 'fine steering mirror'),
    'anim_jwstmirrors_mi_instruments': ('instruments', 'instruments'),
    'anim_jwstmirrors_n_primaire': ('M1 primaire', 'M1 primary'),
    'anim_jwstmirrors_n_secondaire': ('M2 secondaire', 'M2 secondary'),
    'anim_jwstmirrors_n_tertiaire': ('M3 tertiaire', 'M3 tertiary'),
    'anim_jwstmirrors_n_fsm': ('pointage fin', 'fine steering'),
    'anim_jwstmirrors_n_instruments': ('instruments', 'instruments'),
    'anim_jwstmirrors_role_primaire': (
        'Collecter la lumière : 18 segments hexagonaux de béryllium doré, de 1,32 m entre plats, séparés de 7 mm, '
        'qui forment un seul miroir concave de 6,5 m (25,4 m² utiles). Chaque segment se règle en six degrés de '
        'liberté et en courbure : c’est le phasage, qui en fait un seul miroir à quelques dizaines de nanomètres près.',
        'Collect the light: 18 hexagonal gold-coated beryllium segments, 1.32 m flat to flat, 7 mm apart, forming a '
        'single 6.5 m concave mirror (25.4 m² of useful area). Each segment is adjusted in six degrees of freedom and '
        'in curvature: this is phasing, which makes them one mirror to within a few tens of nanometres.'),
    'anim_jwstmirrors_role_secondaire': (
        'Renvoyer la lumière vers le centre du primaire : miroir convexe de 0,74 m, à 7,2 m devant le primaire, porté '
        'par trois bras ; il allonge la focale (× 7,5) et se règle en position par six actionneurs. Son ombre et celle '
        'de ses bras font partie de la pupille.',
        'Send the light back towards the centre of the primary: a 0.74 m convex mirror, 7.2 m in front of the primary, '
        'held by three struts; it lengthens the focal length (× 7.5) and is positioned by six actuators. Its shadow '
        'and that of its struts are part of the pupil.'),
    'anim_jwstmirrors_role_tertiaire': (
        'Corriger l’image : miroir concave de 0,73 × 0,52 m, caché derrière le centre du primaire. Avec le primaire et '
        'le secondaire, il forme un anastigmat à trois miroirs, sans aberration sphérique, coma, astigmatisme ni '
        'courbure de champ, et donne l’image finale à f/20.',
        'Correct the image: a 0.73 × 0.52 m concave mirror, hidden behind the centre of the primary. With the primary '
        'and the secondary it forms a three-mirror anastigmat, free of spherical aberration, coma, astigmatism and '
        'field curvature, and gives the final image at f/20.'),
    'anim_jwstmirrors_role_fsm': (
        'Tenir l’image immobile : miroir plan de 17 cm, orientable. Le guidage fin (capteur FGS) mesure le pointage et '
        'ce miroir corrige les petits écarts, si bien que l’image reste fixe sur les détecteurs pendant les poses.',
        'Hold the image still: a 17 cm flat, steerable mirror. Fine guidance (the FGS sensor) measures the pointing and '
        'this mirror corrects small errors, so that the image stays fixed on the detectors during exposures.'),
    'anim_jwstmirrors_role_instruments': (
        'Analyser la lumière : NIRCam, NIRSpec, NIRISS et MIRI (et le guidage FGS), derrière le primaire ; chacun '
        'prélève par un petit miroir sa propre partie du champ, près du plan focal, de 0,6 à 28 µm.',
        'Analyse the light: NIRCam, NIRSpec, NIRISS and MIRI (and the FGS guider), behind the primary; each one picks '
        'off its own part of the field with a small mirror near the focal plane, from 0.6 to 28 µm.'),
    'anim_jwstmirrors_v_role': ('Rôle', 'Role'),
    'anim_jwstmirrors_v_f1': ('Focale du primaire (R/2)', 'Focal length of the primary (R/2)'),
    'anim_jwstmirrors_v_efl12': ('Focale primaire + secondaire', 'Focal length primary + secondary'),
    'anim_jwstmirrors_v_efl': ('Focale du télescope', 'Focal length of the telescope'),
    'anim_jwstmirrors_publie': ('{v} m (publiée : {p} m)', '{v} m (published: {p} m)'),
    'anim_jwstmirrors_v_fnombre': ('Rapport d’ouverture (6,6 m)', 'Focal ratio (6.6 m)'),
    'anim_jwstmirrors_t_ensemble': ('Vue d’ensemble (coupe, à l’échelle)', 'Overview (cross-section, to scale)'),
    'anim_jwstmirrors_t_coeur': ('Le cœur : foyer intermédiaire, tertiaire, pointage fin (hauteurs × 8)',
                                 'The core: intermediate focus, tertiary, fine steering (heights × 8)'),
    'anim_jwstmirrors_axe_v1': ('le long de l’axe (m)', 'along the axis (m)'),
    'anim_jwstmirrors_axe_v3': ('hauteur (m)', 'height (m)'),
    'anim_jwstmirrors_foyer_inter': ('foyer intermédiaire', 'intermediate focus'),
    'anim_jwstmirrors_foyer_final': ('foyer', 'focus'),
    'anim_jwstmirrors_comparer': ('Comparer avec', 'Compare with'),
    'anim_jwstmirrors_comparer_aide': (
        'La troisième image : la même pupille sans erreur de phasage, un miroir circulaire plein de même surface, ou '
        'Hubble (2,4 m, obstruction 0,33, deux bras croisés et trois patins), à la même échelle.',
        'The third image: the same pupil without phasing errors, a filled circular mirror of the same area, or Hubble '
        '(2.4 m, obstruction 0.33, two crossed struts and three pads), on the same scale.'),
    'anim_jwstmirrors_c_parfait': ('même pupille, en phase', 'same pupil, phased'),
    'anim_jwstmirrors_c_disque': ('disque plein de même surface', 'filled disc of the same area'),
    'anim_jwstmirrors_c_hubble': ('Hubble', 'Hubble'),
    'anim_jwstmirrors_champ': ('Champ', 'Field'),
    'anim_jwstmirrors_champ_aide': (
        'Demi-largeur des images, en λ / D environ. Près du centre, les six taches en hexagone viennent du réseau '
        'régulier des segments ; plus loin dominent les aigrettes, perpendiculaires aux bords des segments et aux bras.',
        'Half-width of the images, in about λ / D. Near the centre, the six spots in a hexagon come from the regular '
        'array of segments; farther out the spikes dominate, perpendicular to the segment edges and to the struts.'),
    'anim_jwstmirrors_ch_8': ('± 8 λ/D', '± 8 λ/D'),
    'anim_jwstmirrors_ch_16': ('± 16 λ/D', '± 16 λ/D'),
    'anim_jwstmirrors_ch_32': ('± 32 λ/D', '± 32 λ/D'),
    'anim_jwstmirrors_lambda': ('Longueur d’onde λ', 'Wavelength λ'),
    'anim_jwstmirrors_lambda_aide': (
        'De 0,6 à 28 µm, le domaine du JWST. La tache grandit comme λ (l’échelle des images suit) ; une même erreur de '
        'phasage, en nanomètres, compte moins aux grandes longueurs d’onde.',
        'From 0.6 to 28 µm, the range of JWST. The spot grows as λ (the image scale follows); the same phasing error, '
        'in nanometres, matters less at long wavelengths.'),
    'anim_jwstmirrors_segment': ('Segment', 'Segment'),
    'anim_jwstmirrors_segment_aide': ('Le segment à régler (numéros sur la pupille ; on peut aussi cliquer dessus).',
                                      'The segment to adjust (numbers on the pupil; you can also click on it).'),
    'anim_jwstmirrors_present': ('Segment en place', 'Segment in place'),
    'anim_jwstmirrors_present_aide': ('Décocher retire le segment de la pupille (double-clic sur un segment : idem).',
                                      'Unticking removes the segment from the pupil (double-click on a segment: same).'),
    'anim_jwstmirrors_piston': ('Piston', 'Piston'),
    'anim_jwstmirrors_piston_aide': (
        'Avance ou recul du segment le long de l’axe, en nanomètres de surface : le front d’onde réfléchi est décalé du '
        'double.',
        'Forward or backward shift of the segment along the axis, in nanometres of surface: the reflected wavefront is '
        'shifted by twice as much.'),
    'anim_jwstmirrors_tip': ('Tip (selon x)', 'Tip (along x)'),
    'anim_jwstmirrors_tip_aide': ('Inclinaison du segment : écart de hauteur entre ses deux bords opposés, selon x, en '
                                  'nanomètres de surface. Elle déplace l’image que donne ce segment.',
                                  'Tilt of the segment: height difference between its two opposite edges, along x, in '
                                  'nanometres of surface. It moves the image given by this segment.'),
    'anim_jwstmirrors_tilt': ('Tilt (selon y)', 'Tilt (along y)'),
    'anim_jwstmirrors_tilt_aide': ('Inclinaison du segment selon y (écart de hauteur entre ses plats haut et bas, en '
                                   'nanomètres de surface).',
                                   'Tilt of the segment along y (height difference between its top and bottom flats, '
                                   'in nanometres of surface).'),
    'anim_jwstmirrors_phaser': ('Tout remettre en phase', 'Phase everything'),
    'anim_jwstmirrors_phaser_aide': ('Remet tous les segments en place, sans piston ni inclinaison.',
                                     'Puts all the segments back, with no piston or tilt.'),
    'anim_jwstmirrors_sigma': ('Erreurs au hasard σ', 'Random errors σ'),
    'anim_jwstmirrors_sigma_aide': (
        'Écart type des pistons tirés au hasard (nm de surface ; tip et tilt : moitié). Le bouton suivant les tire.',
        'Standard deviation of the random pistons (nm of surface; tip and tilt: half). The next button draws them.'),
    'anim_jwstmirrors_hasard': ('Déphaser au hasard', 'Random dephasing'),
    'anim_jwstmirrors_hasard_aide': ('Tire de nouvelles erreurs de piston, tip et tilt pour les 18 segments.',
                                     'Draws new piston, tip and tilt errors for the 18 segments.'),
    'anim_jwstmirrors_secondaire': ('Secondaire et bras', 'Secondary and struts'),
    'anim_jwstmirrors_secondaire_aide': (
        'L’ombre du secondaire (0,74 m, dans le trou central) et de ses trois bras ; décocher les retire.',
        'The shadow of the secondary (0.74 m, inside the central hole) and of its three struts; untick to remove them.'),
    'anim_jwstmirrors_decal_x': ('Décalage du secondaire x', 'Secondary offset x'),
    'anim_jwstmirrors_decal_x_aide': ('Déplace le secondaire et ses bras d’un bloc, selon x.',
                                      'Moves the secondary and its struts as one block, along x.'),
    'anim_jwstmirrors_decal_y': ('Décalage du secondaire y', 'Secondary offset y'),
    'anim_jwstmirrors_decal_y_aide': ('Déplace le secondaire et ses bras d’un bloc, selon y.',
                                      'Moves the secondary and its struts as one block, along y.'),
    'anim_jwstmirrors_rotation': ('Rotation des bras', 'Strut rotation'),
    'anim_jwstmirrors_rotation_aide': (
        'Fait pivoter les trois bras autour du secondaire. Dans le JWST, les deux bras du bas passent le long des '
        'interstices : leurs aigrettes se confondent avec celles des segments.',
        'Rotates the three struts around the secondary. In JWST, the two lower struts run along the gaps: their spikes '
        'coincide with those of the segments.'),
    'anim_jwstmirrors_largeur': ('Largeur des bras', 'Strut width'),
    'anim_jwstmirrors_largeur_aide': (
        'Largeur non publiée (aucune source trouvée) : 12,5 cm est une estimation du modèle, déduite des 0,9 m² que '
        'les bras cachent (26,3 m² polis, 25,4 m² utiles). Ordre de grandeur seulement.',
        'Width not published (no source found): 12.5 cm is the model’s estimate, deduced from the 0.9 m² hidden by '
        'the struts (26.3 m² polished, 25.4 m² useful). Order of magnitude only.'),
    'anim_jwstmirrors_etirer': ('Échelle logarithmique', 'Logarithmic scale'),
    'anim_jwstmirrors_etirer_aide': (
        'Montre cinq décades d’intensité : les anneaux et les aigrettes, mille à cent mille fois plus faibles que le '
        'centre, deviennent visibles.',
        'Shows five decades of intensity: the rings and spikes, a thousand to a hundred thousand times fainter than the '
        'centre, become visible.'),
    'anim_jwstmirrors_t_pupille': ('La pupille (couleur : retard ou avance du front d’onde)',
                                   'The pupil (colour: wavefront lag or lead)'),
    'anim_jwstmirrors_t_tache': ('La tache image du JWST à {l} µm', 'The JWST image spot at {l} µm'),
    'anim_jwstmirrors_t_compare': ('Comparaison : {c}', 'Comparison: {c}'),
    'anim_jwstmirrors_t_profils': ('Profils moyens (1 = pic sans erreur)', 'Mean profiles (1 = peak without error)'),
    'anim_jwstmirrors_axe_m': ('m', 'm'),
    'anim_jwstmirrors_axe_mas': ('mas', 'mas'),
    'anim_jwstmirrors_axe_sec': ('″', '″'),
    'anim_jwstmirrors_axe_rayon_mas': ('distance au centre (mas)', 'distance from the centre (mas)'),
    'anim_jwstmirrors_axe_rayon_sec': ('distance au centre (″)', 'distance from the centre (″)'),
    'anim_jwstmirrors_axe_intensite': ('intensité', 'intensity'),
    'anim_jwstmirrors_legende_jwst': ('JWST', 'JWST'),
    'anim_jwstmirrors_v_ld': ('λ / D (D = 6,5 m)', 'λ / D (D = 6.5 m)'),
    'anim_jwstmirrors_v_strehl': ('Rapport de Strehl (pic)', 'Strehl ratio (peak)'),
    'anim_jwstmirrors_v_marechal': ('Maréchal exp(−σ²)', 'Maréchal exp(−σ²)'),
    'anim_jwstmirrors_v_sigma': ('Erreur de front d’onde (rms)', 'Wavefront error (rms)'),
    'anim_jwstmirrors_v_aire': ('Surface collectrice (modèle)', 'Collecting area (model)'),
    'anim_jwstmirrors_aire': ('{a} m², {n} segments hexagonaux parfaits (publiée : 25,4 m² ; les vrais segments, aux '
                              'coins abattus, ont environ 3 % de surface en moins)',
                              '{a} m², {n} perfect hexagonal segments (published: 25.4 m²; the real segments, with '
                              'trimmed corners, have about 3 % less area)'),
    'anim_jwstmirrors_v_deq': ('Diamètre du disque de même surface', 'Diameter of the disc of equal area'),
    'anim_jwstmirrors_v_pic': ('Pic JWST / pic comparé', 'JWST peak / compared peak'),
    'anim_jwstmirrors_v_pixel': ('Case de l’image', 'Image pixel'),
    'anim_jwstmirrors_souris': (
        'Trajet : cliquez sur un miroir pour lire son rôle. Pupille : cliquez sur un segment pour le choisir, '
        'double-cliquez pour le retirer ou le remettre.',
        'Light path: click on a mirror to read its role. Pupil: click on a segment to select it, double-click to '
        'remove it or put it back.'),
    'anim_jwstmirrors_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; valeurs '
                                'du JWST publiées par la NASA et le STScI',
                                'Specific to Coupole (not in ClassAction): original code, figures and texts; JWST '
                                'values published by NASA and STScI'),
    'anim_jwstmirrors_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

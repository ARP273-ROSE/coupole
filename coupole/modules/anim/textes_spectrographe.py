"""Textes FR/EN de l'animation « Spectrographe et résolution spectrale ».  Fusionnés dans ``textes.TEXTES`` (et exportés
tels quels vers Coupole Web).  Valeurs et sources : ``spectrographe.py`` et le fichier NOTICE."""

ANIM_SPECTROGRAPHE = {
    # ------------------------------------------------------------ réglages
    'anim_spectrograph_montage': ('Montage', 'Set-up'),
    'anim_spectrograph_montage_aide': (
        'Spectrographe : le trajet de la lumière, de la fente au détecteur, et le spectre obtenu. Résolution : '
        'comment la largeur de la fente et le réseau limitent R = λ/Δλ.',
        'Spectrograph: the light path, from the slit to the detector, and the spectrum obtained. Resolution: how the '
        'slit width and the grating limit R = λ/Δλ.'),
    'anim_spectrograph_m_spectrographe': ('spectrographe et spectre', 'spectrograph and spectrum'),
    'anim_spectrograph_m_resolution': ('résolution selon la fente', 'resolution versus slit'),
    'anim_spectrograph_source': ('Source', 'Source'),
    'anim_spectrograph_source_aide': (
        'Deux raies proches à séparer : les deux raies du cours (transparent II.54), le doublet du sodium d’une lampe, '
        'le doublet jaune du mercure, Hα et les raies [N II] d’une nébuleuse, le doublet [O II] d’une galaxie '
        '(transparent II.69). Longueurs d’onde dans l’air du NIST.',
        'Two close lines to separate: the two lines of the course (slide II.54), the sodium doublet of a lamp, the '
        'yellow mercury doublet, Hα and the [N II] lines of a nebula, the [O II] doublet of a galaxy (slide II.69). Air '
        'wavelengths from NIST.'),
    'anim_spectrograph_s_cours': ('deux raies du cours (II.54)', 'two lines of the course (II.54)'),
    'anim_spectrograph_s_sodium': ('lampe à sodium : doublet D', 'sodium lamp: D doublet'),
    'anim_spectrograph_s_mercure': ('lampe à mercure : doublet jaune', 'mercury lamp: yellow doublet'),
    'anim_spectrograph_s_halpha': ('nébuleuse : Hα et [N II]', 'nebula: Hα and [N II]'),
    'anim_spectrograph_s_oii': ('galaxie : doublet [O II]', 'galaxy: [O II] doublet'),
    'anim_spectrograph_reseau': ('Réseau', 'Grating'),
    'anim_spectrograph_reseau_aide': (
        'Nombre de traits par millimètre du réseau (valeurs courantes).',
        'Number of grooves per millimetre of the grating (common values).'),
    'anim_spectrograph_r_300': ('300 traits/mm', '300 grooves/mm'),
    'anim_spectrograph_r_600': ('600 traits/mm', '600 grooves/mm'),
    'anim_spectrograph_r_1200': ('1 200 traits/mm', '1,200 grooves/mm'),
    'anim_spectrograph_r_1800': ('1 800 traits/mm', '1,800 grooves/mm'),
    'anim_spectrograph_ordre': ('Ordre m', 'Order m'),
    'anim_spectrograph_ordre_aide': (
        'Ordre de diffraction : R = m N grandit avec m, mais l’ordre n’existe que si |m λ ρ − sin α| ≤ 1.',
        'Diffraction order: R = m N grows with m, but the order exists only if |m λ ρ − sin α| ≤ 1.'),
    'anim_spectrograph_o_1': ('1', '1'),
    'anim_spectrograph_o_2': ('2', '2'),
    'anim_spectrograph_o_3': ('3', '3'),
    'anim_spectrograph_o_4': ('4', '4'),
    'anim_spectrograph_telescope': ('Télescope', 'Telescope'),
    'anim_spectrograph_telescope_aide': (
        'Pour traduire la fente en secondes d’arc sur le ciel : le télescope de 1,93 m de l’Observatoire de '
        'Haute-Provence (ELODIE, SOPHIE) ou un télescope de 8,2 m du VLT, au rapport f/D adapté au collimateur.',
        'To turn the slit into arcseconds on the sky: the 1.93 m telescope of Haute-Provence Observatory (ELODIE, '
        'SOPHIE) or an 8.2 m VLT telescope, at the focal ratio matched to the collimator.'),
    'anim_spectrograph_t_t193': ('1,93 m (OHP)', '1.93 m (OHP)'),
    'anim_spectrograph_t_vlt': ('8,2 m (VLT)', '8.2 m (VLT)'),
    'anim_spectrograph_incidence': ('Incidence α', 'Incidence α'),
    'anim_spectrograph_incidence_aide': (
        'Angle du faisceau collimaté avec la normale au réseau. Équation des réseaux : m λ ρ = sin α + sin β.',
        'Angle of the collimated beam with the grating normal. Grating equation: m λ ρ = sin α + sin β.'),
    'anim_spectrograph_longueur': ('Longueur éclairée L', 'Illuminated length L'),
    'anim_spectrograph_longueur_aide': (
        'Longueur du réseau couverte par le faisceau : N = ρ L traits travaillent ensemble. Exemple du cours : '
        '1 200 traits/mm sur 5 cm, 60 000 traits.',
        'Length of the grating covered by the beam: N = ρ L grooves work together. Course example: 1,200 grooves/mm '
        'over 5 cm, 60,000 grooves.'),
    'anim_spectrograph_fente': ('Largeur de fente s', 'Slit width s'),
    'anim_spectrograph_fente_aide': (
        'Une fente large laisse passer plus de lumière, mais son image dans le spectre, s cos α/(m ρ f) avec f la '
        'focale du collimateur, élargit chaque raie.',
        'A wide slit lets more light through, but its image in the spectrum, s cos α/(m ρ f) with f the collimator '
        'focal length, broadens each line.'),
    'anim_spectrograph_f_coll': ('Focale du collimateur', 'Collimator focal length'),
    'anim_spectrograph_f_coll_aide': (
        'Le collimateur rend parallèle la lumière issue de la fente ; plus il est long, plus l’image de la fente est '
        'fine dans le spectre.',
        'The collimator makes the light from the slit parallel; the longer it is, the narrower the slit image in the '
        'spectrum.'),
    'anim_spectrograph_f_cam': ('Focale de la caméra', 'Camera focal length'),
    'anim_spectrograph_f_cam_aide': (
        'La caméra refait une image du spectre sur le détecteur : elle fixe l’étalement en nm par mm, pas la '
        'résolution.',
        'The camera re-images the spectrum on the detector: it sets the spread in nm per mm, not the resolution.'),
    # ------------------------------------------------------------ valeurs
    'anim_spectrograph_v_source': ('Raies', 'Lines'),
    'anim_spectrograph_desc_cours': ('499,84 et 500,16 nm, égales (exemple du cours)',
                                     '499.84 and 500.16 nm, equal (course example)'),
    'anim_spectrograph_desc_sodium': ('Na I : D2 à 588,995 nm et D1 à 589,592 nm (NIST, intensités 2 : 1)',
                                      'Na I: D2 at 588.995 nm and D1 at 589.592 nm (NIST, intensities 2:1)'),
    'anim_spectrograph_desc_mercure': ('Hg I 576,961 et 579,067 nm (NIST, intensités 10 : 9)',
                                       'Hg I 576.961 and 579.067 nm (NIST, intensities 10:9)'),
    'anim_spectrograph_desc_halpha': ('[N II] 654,805, Hα 656,279, [N II] 658,345 nm (NIST ; [N II]/Hα = 1/3 choisi)',
                                      '[N II] 654.805, Hα 656.279, [N II] 658.345 nm (NIST; [N II]/Hα = 1/3 chosen)'),
    'anim_spectrograph_desc_oii': ('[O II] 372,603 et 372,882 nm (NIST ; rapport 1 : 1,5 choisi, gaz peu dense)',
                                   '[O II] 372.603 and 372.882 nm (NIST; ratio 1:1.5 chosen, low-density gas)'),
    'anim_spectrograph_v_beta': ('Angle de sortie β (m λ ρ = sin α + sin β)', 'Exit angle β (m λ ρ = sin α + sin β)'),
    'anim_spectrograph_beta': ('{b}° pour λ = {l} nm', '{b}° for λ = {l} nm'),
    'anim_spectrograph_impossible': ('cet ordre n’existe pas : sin β vaudrait {s}', 'this order does not exist: sin β would be {s}'),
    'anim_spectrograph_v_traits': ('Traits éclairés N ; R = m N ; δ = λ/(m N)', 'Illuminated grooves N; R = m N; δ = λ/(m N)'),
    'anim_spectrograph_traits': ('{n} ; {r} ; {d} nm', '{n}; {r}; {d} nm'),
    'anim_spectrograph_v_fente': ('Image de la fente Δλ ; R de la fente', 'Slit image Δλ; slit R'),
    'anim_spectrograph_fente_val': ('{a} nm ; {r}', '{a} nm; {r}'),
    'anim_spectrograph_v_profil': ('Profil : largeur à mi-hauteur ; R = λ/Δλ ; Δv = c/R', 'Profile: FWHM; R = λ/Δλ; Δv = c/R'),
    'anim_spectrograph_profil': ('{w} nm ; {r} ; {v} km·s⁻¹', '{w} nm; {r}; {v} km·s⁻¹'),
    'anim_spectrograph_v_limite': ('Ce qui limite', 'What limits'),
    'anim_spectrograph_limite_fente': ('la fente : la rétrécir (ou allonger le collimateur) affine les raies',
                                       'the slit: narrowing it (or lengthening the collimator) sharpens the lines'),
    'anim_spectrograph_limite_reseau': ('le réseau : il faut plus de traits éclairés ou un ordre plus élevé',
                                        'the grating: more illuminated grooves or a higher order are needed'),
    'anim_spectrograph_v_paire': ('Écart des deux raies ; R nécessaire', 'Separation of the two lines; R needed'),
    'anim_spectrograph_paire': ('{s} nm ; R ≈ {r}', '{s} nm; R ≈ {r}'),
    'anim_spectrograph_v_etat': ('Les deux raies', 'The two lines'),
    'anim_spectrograph_etat_resolues': ('résolues : le creux descend à {c} % (critère de Rayleigh : 81 %)',
                                        'resolved: the dip goes down to {c}% (Rayleigh criterion: 81%)'),
    'anim_spectrograph_etat_a_peine': ('à peine séparées : creux à {c} %, au-dessus des 81 % de Rayleigh',
                                       'barely separated: dip at {c}%, above Rayleigh’s 81%'),
    'anim_spectrograph_etat_confondues': ('confondues : une seule bosse', 'blended: a single bump'),
    'anim_spectrograph_v_dispersion': ('Sur le détecteur : nm par mm ; image de la fente ; écart des raies',
                                       'On the detector: nm per mm; slit image; line separation'),
    'anim_spectrograph_dispersion': ('{d} nm par mm ; {i} µm ; {x} µm', '{d} nm per mm; {i} µm; {x} µm'),
    'anim_spectrograph_v_ciel': ('La fente sur le ciel', 'The slit on the sky'),
    'anim_spectrograph_ciel': ('{p}″ au télescope de {t}, à f/{n} (faisceau de {w} mm)',
                               '{p}″ on the {t} telescope, at f/{n} ({w} mm beam)'),
    'anim_spectrograph_v_thermique': ('Largeur propre des raies', 'Intrinsic line width'),
    'anim_spectrograph_thermique_lampe': ('négligée (lampe : raies bien plus fines que le profil)',
                                          'neglected (lamp: lines much narrower than the profile)'),
    'anim_spectrograph_thermique': ('{t} nm ({v} km·s⁻¹) à 10 000 K, non simulée, plus fine que le profil',
                                    '{t} nm ({v} km·s⁻¹) at 10,000 K, not simulated, narrower than the profile'),
    'anim_spectrograph_thermique_large': ('{t} nm ({v} km·s⁻¹) à 10 000 K, non simulée : ici plus large que le profil, '
                                          'c’est elle qui fixerait la largeur vue',
                                          '{t} nm ({v} km·s⁻¹) at 10,000 K, not simulated: here wider than the profile, '
                                          'it would set the observed width'),
    'anim_spectrograph_v_ifu': ('Et en intégrale de champ ?', 'And integral field?'),
    'anim_spectrograph_ifu': ('MUSE au VLT découpe 1′ × 1′ en 90 000 éléments de 0,2″, chacun avec son spectre (cours, II.67)',
                              'MUSE at the VLT cuts 1′ × 1′ into 90,000 elements of 0.2″, each with its own spectrum (course, II.67)'),
    # ------------------------------------------------------------ dessin
    'anim_spectrograph_t_schema': ('Fente, collimateur, réseau, caméra, détecteur', 'Slit, collimator, grating, camera, detector'),
    'anim_spectrograph_t_resolution': ('Résolution R selon la largeur de fente', 'Resolution R versus slit width'),
    'anim_spectrograph_t_spectre': ('Le spectre obtenu (en haut : sur le détecteur)', 'The spectrum obtained (top: on the detector)'),
    'anim_spectrograph_n_fente': ('fente', 'slit'),
    'anim_spectrograph_n_collimateur': ('collimateur', 'collimator'),
    'anim_spectrograph_n_reseau': ('réseau', 'grating'),
    'anim_spectrograph_n_camera': ('caméra', 'camera'),
    'anim_spectrograph_n_detecteur': ('détecteur', 'detector'),
    'anim_spectrograph_pas_d_ordre': ('cet ordre n’existe pas à cette longueur d’onde', 'this order does not exist at this wavelength'),
    'anim_spectrograph_echelle_schema': ('angles à l’échelle, longueurs non ; éventail : 400 à 700 nm',
                                         'angles to scale, lengths not; fan: 400 to 700 nm'),
    'anim_spectrograph_axe_lambda': ('longueur d’onde dans l’air (nm)', 'air wavelength (nm)'),
    'anim_spectrograph_axe_intensite': ('intensité', 'intensity'),
    'anim_spectrograph_etat_court_resolues': ('résolues', 'resolved'),
    'anim_spectrograph_etat_court_a_peine': ('à peine séparées', 'barely separated'),
    'anim_spectrograph_etat_court_confondues': ('confondues', 'blended'),
    'anim_spectrograph_pas_de_spectre': ('pas de spectre : cet ordre n’existe pas', 'no spectrum: this order does not exist'),
    'anim_spectrograph_legende_raies': ('traits fins : longueurs d’onde émises', 'thin lines: emitted wavelengths'),
    'anim_spectrograph_axe_fente': ('largeur de fente (µm)', 'slit width (µm)'),
    'anim_spectrograph_axe_r': ('R = λ/Δλ', 'R = λ/Δλ'),
    'anim_spectrograph_i_spectro_ohp': ('SOPHIE 75 000', 'SOPHIE 75,000'),
    'anim_spectrograph_i_narval': ('NARVAL 65 000', 'NARVAL 65,000'),
    'anim_spectrograph_i_giraffe': ('FLAMES-GIRAFFE ≈ 13 000', 'FLAMES-GIRAFFE ≈ 13,000'),
    'anim_spectrograph_r_necessaire': ('R nécessaire', 'R needed'),
    'anim_spectrograph_r_mn': ('R = m N', 'R = m N'),
    'anim_spectrograph_legende_fente': ('pointillés : limite de la fente', 'dotted: slit limit'),
    'anim_spectrograph_legende_fwhm': ('trait plein : R = λ/Δλ du profil', 'solid: R = λ/Δλ of the profile'),
    'anim_spectrograph_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; raies du '
                                 'NIST',
                                 'Specific to Coupole (not in ClassAction): original code, figures and texts; lines from '
                                 'NIST'),
    'anim_spectrograph_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

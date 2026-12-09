"""Textes FR/EN de l'animation « Lentilles, chromatisme et rapport f/D ».  Fusionnés dans ``textes.TEXTES`` (et exportés
tels quels vers Coupole Web).  Valeurs et sources : ``lentilles.py`` et le fichier NOTICE."""

ANIM_LENTILLES = {
    # ------------------------------------------------------------ réglages
    'anim_lenses_montage': ('Montage', 'Set-up'),
    'anim_lenses_montage_aide': (
        'Chromatisme : une lentille simple ne focalise pas toutes les couleurs au même point ; le doublet achromatique '
        'corrige presque tout. Rapport f/D : ce que la focale change pour une nébuleuse, pour une étoile et pour '
        'l’échantillonnage par les pixels du capteur.',
        'Chromatism: a single lens does not focus all colours at the same point; the achromatic doublet corrects '
        'almost everything. Focal ratio: what the focal length changes for a nebula, for a star and for the sampling by '
        'the sensor’s pixels.'),
    'anim_lenses_m_chromatisme': ('chromatisme d’une lentille', 'chromatism of a lens'),
    'anim_lenses_m_fd': ('rapport f/D et échantillonnage', 'focal ratio and sampling'),
    'anim_lenses_lentille': ('Lentille', 'Lens'),
    'anim_lenses_lentille_aide': (
        'Lentille simple en verre crown N-BK7 ou en verre flint F2 (indices de Sellmeier du catalogue SCHOTT), ou '
        'doublet achromatique accolé N-BK7 + F2, calculé pour que les raies F (486 nm, bleu) et C (656 nm, rouge) aient '
        'le même foyer.',
        'Single lens in N-BK7 crown glass or F2 flint glass (Sellmeier indices from the SCHOTT catalogue), or cemented '
        'N-BK7 + F2 achromatic doublet, computed so that the F (486 nm, blue) and C (656 nm, red) lines share the '
        'same focus.'),
    'anim_lenses_l_nbk7': ('lentille simple N-BK7 (crown)', 'single N-BK7 lens (crown)'),
    'anim_lenses_l_f2': ('lentille simple F2 (flint)', 'single F2 lens (flint)'),
    'anim_lenses_l_doublet': ('doublet achromatique N-BK7 + F2', 'N-BK7 + F2 achromatic doublet'),
    'anim_lenses_focale': ('Focale f (raie d)', 'Focal length f (d line)'),
    'anim_lenses_focale_aide': (
        'Focale de la lentille à la raie d de l’hélium (587,6 nm, jaune) ; les autres couleurs ont leur propre foyer.',
        'Focal length of the lens at the helium d line (587.6 nm, yellow); the other colours have their own focus.'),
    'anim_lenses_diametre': ('Diamètre D', 'Diameter D'),
    'anim_lenses_diametre_aide': (
        'Diamètre de la lentille : il fixe la taille des taches colorées (D |Δf|/f) et celle de la tache d’Airy '
        '(2,44 λ/D).',
        'Diameter of the lens: it sets the size of the coloured blur spots (D |Δf|/f) and of the Airy spot '
        '(2.44 λ/D).'),
    'anim_lenses_diametre_fd': ('Diamètre D', 'Diameter D'),
    'anim_lenses_diametre_fd_aide': (
        'Diamètre de l’instrument, de 5 cm à 10 m : il fixe le flux d’une étoile (∝ D²) et la diffraction λ/D.',
        'Diameter of the instrument, from 5 cm to 10 m: it sets the flux of a star (∝ D²) and the diffraction λ/D.'),
    'anim_lenses_rapport': ('Rapport f/D', 'Focal ratio f/D'),
    'anim_lenses_rapport_aide': (
        'Rapport de la focale au diamètre (« ouverture » f/D). Par défaut f/8 avec 250 mm et des pixels de 3,76 µm, '
        'l’exemple du cours (transparent II.37).',
        'Ratio of focal length to diameter (f-number). By default f/8 with 250 mm and 3.76 µm pixels, the course '
        'example (slide II.37).'),
    'anim_lenses_pixel': ('Taille des pixels p', 'Pixel size p'),
    'anim_lenses_pixel_aide': (
        'Côté d’un pixel du capteur, en micromètres.',
        'Side of one sensor pixel, in micrometres.'),
    'anim_lenses_seeing': ('Seeing', 'Seeing'),
    'anim_lenses_seeing_aide': (
        'Largeur à mi-hauteur de l’image d’une étoile due à la turbulence (2,5″ dans l’exemple du cours ; voir '
        '« Seeing contre diffraction »).',
        'Full width at half maximum of a star image due to turbulence (2.5″ in the course example; see “Seeing '
        'versus diffraction”).'),
    'anim_lenses_lambda': ('Longueur d’onde λ', 'Wavelength λ'),
    'anim_lenses_lambda_aide': (
        'Longueur d’onde de l’observation, pour la diffraction λ/D.',
        'Observing wavelength, for the diffraction λ/D.'),
    # ------------------------------------------------------------ valeurs : chromatisme
    'anim_lenses_v_lentille': ('Lentille', 'Lens'),
    'anim_lenses_desc_nbk7': ('lentille mince simple en N-BK7, verre crown peu dispersif',
                              'thin single lens in N-BK7, a low-dispersion crown glass'),
    'anim_lenses_desc_f2': ('lentille mince simple en F2, verre flint très dispersif',
                            'thin single lens in F2, a high-dispersion flint glass'),
    'anim_lenses_desc_doublet': ('crown N-BK7 convergent accolé à un flint F2 divergent (lentilles minces)',
                                 'converging N-BK7 crown cemented to a diverging F2 flint (thin lenses)'),
    'anim_lenses_v_indices': ('Indices n(F), n(d), n(C) (Sellmeier, SCHOTT)', 'Indices n(F), n(d), n(C) (Sellmeier, SCHOTT)'),
    'anim_lenses_indices': ('{f} ; {d} ; {c}', '{f}; {d}; {c}'),
    'anim_lenses_indices_doublet': ('n(d) = {c1} et {c2} ; ν = {n1} et {n2}',
                                    'n(d) = {c1} and {c2}; ν = {n1} and {n2}'),
    'anim_lenses_v_abbe': ('Constringence ν = (n(d) − 1)/(n(F) − n(C))', 'Abbe number ν = (n(d) − 1)/(n(F) − n(C))'),
    'anim_lenses_abbe': ('{v} (catalogue : ν = {vp}, n(d) = {n})', '{v} (catalogue: ν = {vp}, n(d) = {n})'),
    'anim_lenses_v_courbures': ('Courbures 1/R₁ − 1/R₂ du crown et du flint', 'Curvatures 1/R₁ − 1/R₂ of crown and flint'),
    'anim_lenses_courbures': ('{k1} m⁻¹ et {k2} m⁻¹', '{k1} m⁻¹ and {k2} m⁻¹'),
    'anim_lenses_v_foyers': ('Foyers g, F, d, C', 'Foci g, F, d, C'),
    'anim_lenses_foyers': ('{g} ; {f} ; {d} ; {c} mm', '{g}; {f}; {d}; {c} mm'),
    'anim_lenses_v_ecart': ('Écart des foyers du rouge et du bleu', 'Distance between red and blue foci'),
    'anim_lenses_ecart': ('f(C) − f(F) = {e} mm, presque f/ν = {r} mm', 'f(C) − f(F) = {e} mm, close to f/ν = {r} mm'),
    'anim_lenses_ecart_doublet': ('{e} mm : F et C au même foyer', '{e} mm: F and C at the same focus'),
    'anim_lenses_v_secondaire': ('Spectre secondaire', 'Secondary spectrum'),
    'anim_lenses_secondaire': ('f(F) − f(d) = {s} mm, soit f/{r} ; focale la plus courte à {l} nm',
                               'f(F) − f(d) = {s} mm, i.e. f/{r}; shortest focal length at {l} nm'),
    'anim_lenses_secondaire_simple': ('sans objet : rien n’est corrigé', 'not applicable: nothing is corrected'),
    'anim_lenses_v_tache': ('Tache du bleu ou du rouge au foyer jaune', 'Blue or red blur at the yellow focus'),
    'anim_lenses_tache': ('{u} µm, soit {s}″', '{u} µm, i.e. {s}″'),
    'anim_lenses_v_airy': ('Tache d’Airy 2,44 λ/D (raie d)', 'Airy spot 2.44 λ/D (d line)'),
    'anim_lenses_airy': ('{s}″ à f/{n} ; la tache colorée fait {x} fois plus', '{s}″ at f/{n}; the coloured blur is {x} times larger'),
    'anim_lenses_v_miroirs': ('Et les miroirs ?', 'What about mirrors?'),
    'anim_lenses_miroirs': ('un miroir n’a pas de chromatisme ; ses aberrations (coma, sphérique) sont dans « Foyers et '
                            'trains de miroirs »',
                            'a mirror has no chromatism; its aberrations (coma, spherical) are in “Telescope foci and '
                            'mirror trains”'),
    # ------------------------------------------------------------ valeurs : rapport f/D
    'anim_lenses_v_focale': ('Focale f = N D', 'Focal length f = N D'),
    'anim_lenses_focale_fd': ('{f} mm à f/{n}', '{f} mm at f/{n}'),
    'anim_lenses_v_echelle': ('Échelle 206 265″/f', 'Plate scale 206 265″/f'),
    'anim_lenses_echelle': ('{e}″ par mm', '{e}″ per mm'),
    'anim_lenses_v_pixel': ('Échantillonnage 206 265 p/f', 'Sampling 206 265 p/f'),
    'anim_lenses_pixel_val': ('{p}″ par pixel', '{p}″ per pixel'),
    'anim_lenses_v_etoile': ('Largeur de l’étoile (mi-hauteur)', 'Star width (half maximum)'),
    'anim_lenses_etoile': ('{w}″ (seeing et Airy {a}″ ajoutés en quadrature)', '{w}″ (seeing and Airy {a}″ added in quadrature)'),
    'anim_lenses_v_diffraction': ('Diffraction λ/D ; Nyquist λ/(2D)', 'Diffraction λ/D; Nyquist λ/(2D)'),
    'anim_lenses_diffraction': ('{d}″ ; {q}″ par pixel suffiraient sans turbulence',
                                '{d}″; {q}″ per pixel would do without turbulence'),
    'anim_lenses_v_echantillonnage': ('Pixels sur la largeur de l’étoile', 'Pixels across the star width'),
    'anim_lenses_ech_sous': ('{k} : sous-échantillonné (moins de 2), l’étoile tient dans un pixel',
                             '{k}: undersampled (fewer than 2), the star fits in one pixel'),
    'anim_lenses_ech_bien': ('{k} : bien échantillonné (2 à 3)', '{k}: well sampled (2 to 3)'),
    'anim_lenses_ech_sur': ('{k} : suréchantillonné (plus de 3), le flux s’étale sur trop de pixels',
                            '{k}: oversampled (more than 3), the flux is spread over too many pixels'),
    'anim_lenses_v_etendu': ('Objet étendu : (D/f)², signal par pixel, pose', 'Extended object: (D/f)², signal per pixel, exposure'),
    'anim_lenses_etendu': ('{u} ; × {x} par pixel ; pose × {t} (par rapport au départ)',
                           '{u}; × {x} per pixel; exposure × {t} (relative to the start)'),
    'anim_lenses_v_etoile_signal': ('Étoile : flux ∝ D², part du pixel central, pic', 'Star: flux ∝ D², central pixel share, peak'),
    'anim_lenses_etoile_signal': ('× {d} ; {p} % ; pic × {x} (par rapport au départ)',
                                  '× {d}; {p}%; peak × {x} (relative to the start)'),
    'anim_lenses_v_hypotheses': ('Hypothèses', 'Assumptions'),
    'anim_lenses_hypotheses': ('étoile gaussienne centrée sur un pixel ; départ : 250 mm, f/8, 3,76 µm, mêmes seeing et λ',
                               'Gaussian star centred on a pixel; start: 250 mm, f/8, 3.76 µm, same seeing and λ'),
    # ------------------------------------------------------------ dessin
    'anim_lenses_t_zoom': ('Près du foyer : les rayons du bord de la lentille, couleur par couleur',
                           'Near the focus: rays from the edge of the lens, colour by colour'),
    'anim_lenses_t_schema': ('La lentille et ses foyers (à l’échelle en longueur)', 'The lens and its foci (length to scale)'),
    'anim_lenses_t_decalage': ('Foyer selon la longueur d’onde : f(λ) − f(d)', 'Focus versus wavelength: f(λ) − f(d)'),
    'anim_lenses_t_capteur': ('Sur le capteur : 9 × 9 pixels', 'On the sensor: 9 × 9 pixels'),
    'anim_lenses_t_echantillonnage': ('Échantillonnage selon f/D', 'Sampling versus f/D'),
    'anim_lenses_t_signaux': ('Signal par pixel selon f/D (1 = départ)', 'Signal per pixel versus f/D (1 = start)'),
    'anim_lenses_zone_zoom': ('zone agrandie', 'enlarged area'),
    'anim_lenses_axe_z': ('distance au foyer jaune (mm)', 'distance to the yellow focus (mm)'),
    'anim_lenses_axe_y': ('hauteur (µm)', 'height (µm)'),
    'anim_lenses_foyer_raie': ('{r} ({l} nm)', '{r} ({l} nm)'),
    'anim_lenses_plan_d': ('trait vertical : plan du foyer d', 'vertical line: plane of the d focus'),
    'anim_lenses_axe_lambda': ('longueur d’onde (nm)', 'wavelength (nm)'),
    'anim_lenses_axe_df': ('décalage du foyer (mm)', 'focus shift (mm)'),
    'anim_lenses_legende_autres': ('pointillés : les deux autres lentilles', 'dotted: the other two lenses'),
    'anim_lenses_capteur_etoile': ('une étoile', 'a star'),
    'anim_lenses_capteur_nebuleuse': ('une nébuleuse', 'a nebula'),
    'anim_lenses_capteur_pic': ('pixel central × {x}', 'central pixel × {x}'),
    'anim_lenses_capteur_niveau': ('chaque pixel × {x}', 'each pixel × {x}'),
    'anim_lenses_capteur_legende': ('gris moyen = réglage de départ ; cercle : largeur à mi-hauteur de l’étoile',
                                    'mid grey = starting setting; circle: star full width at half maximum'),
    'anim_lenses_axe_n': ('rapport f/D', 'focal ratio f/D'),
    'anim_lenses_axe_pixel': ('″ par pixel', '″ per pixel'),
    'anim_lenses_ligne_fwhm': ('largeur de l’étoile', 'star width'),
    'anim_lenses_ligne_nyquist': ('λ/(2D)', 'λ/(2D)'),
    'anim_lenses_bande': ('bande : 2 à 3 pixels par largeur', 'band: 2 to 3 pixels per width'),
    'anim_lenses_axe_signal': ('signal relatif', 'relative signal'),
    'anim_lenses_legende_etendu': ('nébuleuse : ∝ (p D/f)²', 'nebula: ∝ (p D/f)²'),
    'anim_lenses_legende_etoile': ('pointillés : pic de l’étoile', 'dotted: star peak'),
    'anim_lenses_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; indices du '
                           'catalogue SCHOTT (N-BK7, F2)',
                           'Specific to Coupole (not in ClassAction): original code, figures and texts; indices from the '
                           'SCHOTT catalogue (N-BK7, F2)'),
    'anim_lenses_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

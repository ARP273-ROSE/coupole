"""Textes FR/EN de l'animation « Seeing contre diffraction ».  Fusionnés dans ``textes.TEXTES`` (et exportés tels quels
vers Coupole Web).  Valeurs et sources : ``turbulence.py`` et le fichier NOTICE."""

ANIM_SEEING = {
    'anim_seeing_d': ('Diamètre du télescope D', 'Telescope diameter D'),
    'anim_seeing_d_aide': (
        'De 5 cm (une petite lunette) à 8,2 m (un télescope du VLT). Au-dessous de r₀, la turbulence ne fait que '
        'déplacer la tache d’Airy ; au-dessus, elle la brise en tavelures.',
        'From 5 cm (a small refractor) to 8.2 m (a VLT telescope). Below r₀, turbulence only moves the Airy spot '
        'around; above it, it breaks the spot into speckles.'),
    'anim_seeing_r0': ('Paramètre de Fried r₀ (à 500 nm)', 'Fried parameter r₀ (at 500 nm)'),
    'anim_seeing_r0_aide': (
        'Taille des « cellules » de turbulence, donnée à 500 nm : 12 cm par défaut, la valeur du cours (seeing moyen '
        'de 0,85″ à Paranal) ; 5 cm, une mauvaise nuit de plaine ; 20 à 30 cm, un excellent site. À une autre '
        'longueur d’onde, r₀ croît comme λ à la puissance 6/5.',
        'Size of the turbulence “cells”, given at 500 nm: 12 cm by default, the value used in the course (mean '
        'seeing of 0.85″ at Paranal); 5 cm, a poor night in the lowlands; 20 to 30 cm, an excellent site. At another '
        'wavelength, r₀ grows as λ to the power 6/5.'),
    'anim_seeing_lambda': ('Longueur d’onde λ', 'Wavelength λ'),
    'anim_seeing_lambda_aide': (
        'De 0,4 µm (bleu) à 2,2 µm (bande K). La diffraction λ/D grandit comme λ, le seeing λ/r₀ décroît lentement '
        '(comme λ à la puissance −1/5) : l’infrarouge est plus près de la limite de diffraction.',
        'From 0.4 µm (blue) to 2.2 µm (K band). Diffraction λ/D grows as λ, the seeing λ/r₀ decreases slowly (as '
        'λ to the power −1/5): the infrared is closer to the diffraction limit.'),
    'anim_seeing_vent': ('Vent v', 'Wind v'),
    'anim_seeing_vent_aide': (
        'Vitesse à laquelle l’écran de turbulence passe devant le télescope (une seule couche, figée : hypothèse de '
        'Taylor ; 10 m·s⁻¹ est un ordre de grandeur, pas une mesure). Le temps défile 50 fois moins vite qu’en '
        'vrai : 1 s d’animation = 20 ms.',
        'Speed at which the turbulence screen moves across the telescope (a single frozen layer: Taylor’s '
        'hypothesis; 10 m·s⁻¹ is an order of magnitude, not a measurement). Time runs 50 times slower than in '
        'reality: 1 s of animation = 20 ms.'),
    'anim_seeing_etirer': ('Échelle logarithmique', 'Logarithmic scale'),
    'anim_seeing_etirer_aide': (
        'Montre trois décades d’intensité (sinon : racine carrée de l’intensité) ; chaque image est rapportée à son '
        'propre maximum.',
        'Shows three decades of intensity (otherwise: square root of the intensity); each image is scaled to its own '
        'maximum.'),
    'anim_seeing_nouvel_ecran': ('Nouvel écran de turbulence', 'New turbulence screen'),
    'anim_seeing_nouvel_ecran_aide': ('Tire un autre écran de phase (mêmes r₀ et statistique, autres hasards).',
                                      'Draws another phase screen (same r₀ and statistics, other random numbers).'),
    'anim_seeing_effacer': ('Effacer la pose longue', 'Clear the long exposure'),
    'anim_seeing_effacer_aide': ('Recommence l’accumulation des poses courtes.',
                                 'Starts the accumulation of short exposures again.'),
    'anim_seeing_v_r0': ('r₀ à cette longueur d’onde', 'r₀ at this wavelength'),
    'anim_seeing_r0_a': ('{r} cm à {l} µm', '{r} cm at {l} µm'),
    'anim_seeing_v_regime': ('Régime', 'Regime'),
    'anim_seeing_regime_diffraction': ('D/r₀ = {q} < 1 : diffraction ; l’image danse',
                                       'D/r₀ = {q} < 1: diffraction; the image dances'),
    'anim_seeing_regime_turbulence': ('D/r₀ = {q} > 1 : turbulence ; tavelures',
                                      'D/r₀ = {q} > 1: turbulence; speckles'),
    'anim_seeing_v_diffraction': ('Diffraction λ/D', 'Diffraction λ/D'),
    'anim_seeing_ld': ('{a} (Rayleigh 1,22 λ/D : {b})', '{a} (Rayleigh 1.22 λ/D: {b})'),
    'anim_seeing_v_seeing': ('Turbulence λ/r₀', 'Turbulence λ/r₀'),
    'anim_seeing_lr': ('{a} (seeing 0,98 λ/r₀ : {b})', '{a} (seeing 0.98 λ/r₀: {b})'),
    'anim_seeing_v_fwhm_theorie': ('Largeur de la pose longue (théorie)', 'Width of the long exposure (theory)'),
    'anim_seeing_v_fwhm_mesuree': ('Largeur de la pose longue (simulée)', 'Width of the long exposure (simulated)'),
    'anim_seeing_mesure': ('{f}, {n} poses courtes', '{f}, {n} short exposures'),
    'anim_seeing_mesure_un': ('{f}, une seule pose courte', '{f}, a single short exposure'),
    'anim_seeing_v_strehl': ('Rapport de Strehl instantané', 'Instantaneous Strehl ratio'),
    'anim_seeing_v_tavelures': ('Nombre de tavelures ≈ (D/r₀)²', 'Number of speckles ≈ (D/r₀)²'),
    'anim_seeing_une_tache': ('une seule tache', 'a single spot'),
    'anim_seeing_v_tau0': ('Temps de cohérence τ₀ = 0,314 r₀/v', 'Coherence time τ₀ = 0.314 r₀/v'),
    'anim_seeing_v_temps': ('Temps simulé', 'Simulated time'),
    'anim_seeing_v_echantillon': ('Échantillonnage', 'Sampling'),
    'anim_seeing_echantillon_ok': ('{dx} cm par case, {m} cases sur la pupille', '{dx} cm per cell, {m} cells across the pupil'),
    'anim_seeing_echantillon_tronque': (
        '{dx} cm par case, {m} cases : D/r₀ > 64, champ de l’image réduit (moins de ± 2 λ/r₀)',
        '{dx} cm per cell, {m} cells: D/r₀ > 64, reduced image field (less than ± 2 λ/r₀)'),
    'anim_seeing_t_phase': ('Le front d’onde sur la pupille (bleu : retard, rouge : avance, à ± 2 σ)',
                            'The wavefront on the pupil (blue: lag, red: lead, at ± 2 σ)'),
    'anim_seeing_t_courte': ('Pose courte (instantanée)', 'Short exposure (instantaneous)'),
    'anim_seeing_t_longue': ('Pose longue : {n} poses courtes', 'Long exposure: {n} short exposures'),
    'anim_seeing_t_longue_un': ('Pose longue : une seule pose courte pour l’instant',
                                'Long exposure: a single short exposure so far'),
    'anim_seeing_t_profils': ('Profils moyens (rapportés à leur pic)', 'Mean profiles (scaled to their peak)'),
    'anim_seeing_axe_m': ('m', 'm'),
    'anim_seeing_axe_sec': ('″', '″'),
    'anim_seeing_axe_rayon': ('distance au centre (″)', 'distance from the centre (″)'),
    'anim_seeing_axe_intensite': ('intensité', 'intensity'),
    'anim_seeing_legende_mesure': ('pose longue simulée', 'simulated long exposure'),
    'anim_seeing_legende_theorie': ('pose longue théorique', 'theoretical long exposure'),
    'anim_seeing_legende_airy': ('diffraction seule', 'diffraction only'),
    'anim_seeing_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux ; écran de '
                           'Kolmogorov par la méthode classique de McGlamery (1976) et Lane et al. (1992)',
                           'Specific to Coupole (not in ClassAction): original code, figures and texts; Kolmogorov '
                           'screen by the classic method of McGlamery (1976) and Lane et al. (1992)'),
    'anim_seeing_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

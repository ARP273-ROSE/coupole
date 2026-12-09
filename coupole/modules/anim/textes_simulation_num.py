"""Textes FR/EN de l'animation « Simulation numérique : pas de temps et stabilité ».  Fusionnés dans ``textes.TEXTES``
(et exportés tels quels vers Coupole Web).  Calculs et sources : ``simulation_num.py`` et le fichier NOTICE."""

ANIM_SIMULATION_NUM = {
    # ------------------------------------------------------------ réglages
    'anim_numericalsim_montage': ('Montage', 'Set-up'),
    'anim_numericalsim_montage_aide': (
        'Orbite : quatre schémas d’intégration à pas fixe comparés à la solution exacte. Advection : un profil '
        'transporté sur une grille, et la condition de Courant.',
        'Orbit: four fixed-step integration schemes compared with the exact solution. Advection: a profile carried '
        'along a grid, and the Courant condition.'),
    'anim_numericalsim_m_orbite': ('orbite et pas de temps', 'orbit and time step'),
    'anim_numericalsim_m_advection': ('advection sur une grille', 'advection on a grid'),
    'anim_numericalsim_systeme': ('Système', 'System'),
    'anim_numericalsim_systeme_aide': (
        'Kepler : une planète autour d’une étoile (GM = 1, demi-grand axe 1, période 2π). Oscillateur : un ressort '
        '(ω = 1), dont un pas de calcul est une simple matrice : idéal pour voir l’instabilité.',
        'Kepler: a planet around a star (GM = 1, semi-major axis 1, period 2π). Oscillator: a spring (ω = 1), for '
        'which one computing step is a simple matrix: ideal to see instability.'),
    'anim_numericalsim_s_kepler': ('orbite de Kepler', 'Kepler orbit'),
    'anim_numericalsim_s_oscillateur': ('oscillateur harmonique', 'harmonic oscillator'),
    'anim_numericalsim_excentricite': ('Excentricité', 'Eccentricity'),
    'anim_numericalsim_excentricite_aide': (
        'Plus l’orbite est allongée, plus le passage au plus près est rapide et plus un pas fixe y est grossier.',
        'The more elongated the orbit, the faster the closest approach and the coarser a fixed step there.'),
    'anim_numericalsim_pas': ('Pas par période N', 'Steps per period N'),
    'anim_numericalsim_pas_aide': ('Nombre de pas de calcul par période : le pas de temps vaut h = 2π/N.',
                                   'Number of computing steps per period: the time step is h = 2π/N.'),
    'anim_numericalsim_periodes': ('Périodes calculées', 'Periods computed'),
    'anim_numericalsim_periodes_aide': ('Durée de la simulation, en périodes de l’orbite ou de l’oscillateur.',
                                        'Length of the simulation, in periods of the orbit or oscillator.'),
    'anim_numericalsim_schema': ('Schéma', 'Scheme'),
    'anim_numericalsim_schema_aide': (
        'Décentré amont : prend le voisin d’où vient l’onde. Lax-Friedrichs : moyenne des voisins. Lax-Wendroff : '
        'ordre 2. Centré (FTCS) : le plus naïf, toujours instable.',
        'Upwind: uses the neighbour the wave comes from. Lax-Friedrichs: average of the neighbours. Lax-Wendroff: '
        'second order. Centred (FTCS): the most naive, always unstable.'),
    'anim_numericalsim_a_amont': ('décentré amont', 'upwind'),
    'anim_numericalsim_a_lax_friedrichs': ('Lax-Friedrichs', 'Lax-Friedrichs'),
    'anim_numericalsim_a_lax_wendroff': ('Lax-Wendroff', 'Lax-Wendroff'),
    'anim_numericalsim_a_ftcs': ('centré (FTCS)', 'centred (FTCS)'),
    'anim_numericalsim_profil': ('Profil', 'Profile'),
    'anim_numericalsim_profil_aide': ('Ce que l’onde transporte : une bosse lisse ou un créneau aux bords raides.',
                                      'What the wave carries: a smooth bump or a square pulse with sharp edges.'),
    'anim_numericalsim_p_gauss': ('bosse gaussienne', 'Gaussian bump'),
    'anim_numericalsim_p_creneau': ('créneau', 'square pulse'),
    'anim_numericalsim_cases': ('Cases N', 'Cells N'),
    'anim_numericalsim_cases_aide': ('Nombre de cases de la grille : Δx = 1/N.', 'Number of grid cells: Δx = 1/N.'),
    'anim_numericalsim_courant': ('Nombre de Courant C', 'Courant number C'),
    'anim_numericalsim_courant_aide': (
        'C = c Δt/Δx : de combien de cases l’onde avance à chaque pas. Au-delà de 1, elle saute une case en un pas : '
        'le schéma explose.',
        'C = c Δt/Δx: how many cells the wave moves per step. Beyond 1, it skips a cell in one step: the scheme '
        'blows up.'),
    # ------------------------------------------------------------ valeurs : orbite
    'anim_numericalsim_c_euler': ('Euler', 'Euler'),
    'anim_numericalsim_c_symplectique': ('Euler sympl.', 'sympl. Euler'),
    'anim_numericalsim_c_leapfrog': ('saute-mouton', 'leapfrog'),
    'anim_numericalsim_c_rk4': ('RK4', 'RK4'),
    'anim_numericalsim_parti': ('{s} parti au pas {k}', '{s} lost at step {k}'),
    'anim_numericalsim_v_systeme': ('Système', 'System'),
    'anim_numericalsim_desc_kepler': ('orbite de Kepler d’excentricité {e} (GM = 1, a = 1, énergie −1/2)',
                                      'Kepler orbit of eccentricity {e} (GM = 1, a = 1, energy −1/2)'),
    'anim_numericalsim_desc_oscillateur': ('oscillateur harmonique ω = 1 (x₀ = 1, v₀ = 0, énergie 1/2)',
                                           'harmonic oscillator ω = 1 (x₀ = 1, v₀ = 0, energy 1/2)'),
    'anim_numericalsim_v_pas': ('Pas de temps', 'Time step'),
    'anim_numericalsim_pas_val': ('h = {h} ({n} pas par période) ; t = {t} périodes, pas {k}',
                                  'h = {h} ({n} steps per period); t = {t} periods, step {k}'),
    'anim_numericalsim_v_derive': ('Dérive de l’énergie |ΔE/E|', 'Energy drift |ΔE/E|'),
    'anim_numericalsim_v_ecart': ('Écart à la solution exacte', 'Distance from the exact solution'),
    'anim_numericalsim_v_stabilite': ('Stabilité d’un pas', 'Stability of one step'),
    'anim_numericalsim_stabilite': ('{s} ; |λ| > 1 : l’erreur est multipliée à chaque pas (seuils : h = 2, et 2√2 '
                                    'pour RK4 ; jamais stable pour Euler)',
                                    '{s}; |λ| > 1: the error is multiplied at every step (thresholds: h = 2, and 2√2 '
                                    'for RK4; never stable for Euler)'),
    'anim_numericalsim_stabilite_kepler': (
        'choisissez l’oscillateur : un pas y est une matrice, dont les valeurs propres λ disent tout',
        'choose the oscillator: one step there is a matrix, whose eigenvalues λ tell everything'),
    'anim_numericalsim_v_ordres': ('Ordres et coût', 'Orders and cost'),
    'anim_numericalsim_ordres': (
        'Euler : ordre 1 ; Euler symplectique : ordre 1 (ici, après une période entière, l’erreur décroît comme h²) ; '
        'saute-mouton : ordre 2 ; RK4 : ordre 4, mais 4 calculs de la force par pas au lieu de 1 ; les deux '
        'schémas symplectiques ne dérivent pas en énergie',
        'Euler: order 1; symplectic Euler: order 1 (here, after a whole period, the error falls as h²); leapfrog: '
        'order 2; RK4: order 4, but 4 force evaluations per step instead of 1; the two symplectic schemes do not '
        'drift in energy'),
    'anim_numericalsim_v_hypotheses': ('Hypothèses', 'Assumptions'),
    'anim_numericalsim_hypotheses_orbite': (
        'unités réduites, pas fixe, calcul en double précision ; un schéma « part » quand la solution diverge',
        'reduced units, fixed step, double-precision computation; a scheme is “lost” when its solution diverges'),
    # ------------------------------------------------------------ valeurs : advection
    'anim_numericalsim_v_grille': ('Grille', 'Grid'),
    'anim_numericalsim_grille': ('N = {n} cases, Δx = {dx} ; C = {c}, donc Δt = {dt}',
                                 'N = {n} cells, Δx = {dx}; C = {c}, so Δt = {dt}'),
    'anim_numericalsim_v_schema': ('Schéma', 'Scheme'),
    'anim_numericalsim_desc_amont': ('uᵢ ← uᵢ − C (uᵢ − uᵢ₋₁) : ordre 1, stable si C ≤ 1, mais il étale le profil',
                                     'uᵢ ← uᵢ − C (uᵢ − uᵢ₋₁): order 1, stable if C ≤ 1, but it smears the profile'),
    'anim_numericalsim_desc_lax_friedrichs': (
        'uᵢ ← (uᵢ₊₁ + uᵢ₋₁)/2 − C (uᵢ₊₁ − uᵢ₋₁)/2 : ordre 1, stable si C ≤ 1, très diffusif',
        'uᵢ ← (uᵢ₊₁ + uᵢ₋₁)/2 − C (uᵢ₊₁ − uᵢ₋₁)/2: order 1, stable if C ≤ 1, very diffusive'),
    'anim_numericalsim_desc_lax_wendroff': (
        'ordre 2 en temps et en espace, stable si C ≤ 1 ; des oscillations naissent aux bords raides',
        'second order in time and space, stable if C ≤ 1; oscillations appear at sharp edges'),
    'anim_numericalsim_desc_ftcs': ('uᵢ ← uᵢ − C (uᵢ₊₁ − uᵢ₋₁)/2 : |g|² = 1 + C² sin² θ > 1, instable pour tout C',
                                    'uᵢ ← uᵢ − C (uᵢ₊₁ − uᵢ₋₁)/2: |g|² = 1 + C² sin² θ > 1, unstable for any C'),
    'anim_numericalsim_v_amplification': ('Amplification maximale |g| (von Neumann)',
                                          'Maximum amplification |g| (von Neumann)'),
    'anim_numericalsim_stable': ('{g} ≤ 1 : stable', '{g} ≤ 1: stable'),
    'anim_numericalsim_instable': ('{g} > 1 : instable, les petites longueurs d’onde grossissent à chaque pas',
                                   '{g} > 1: unstable, the short wavelengths grow at every step'),
    'anim_numericalsim_v_temps': ('Temps', 'Time'),
    'anim_numericalsim_temps': ('t = {t} (un tour de la boîte en t = 1), pas {k}', 't = {t} (one turn of the box at '
                                't = 1), step {k}'),
    'anim_numericalsim_v_resultat': ('Résultat', 'Result'),
    'anim_numericalsim_explose': ('la solution a explosé au pas {k}', 'the solution blew up at step {k}'),
    'anim_numericalsim_erreur': ('écart quadratique {e}, maximum {m}, masse conservée à {q} %',
                                 'rms error {e}, maximum {m}, mass conserved to {q} %'),
    'anim_numericalsim_v_cout': ('Coût', 'Cost'),
    'anim_numericalsim_cout': ('{o} mises à jour de case pour un tour ; la même finesse en 3D : de l’ordre de {q}',
                               '{o} cell updates for one turn; the same resolution in 3D: of the order of {q}'),
    'anim_numericalsim_v_cours': ('Coût selon la résolution (cours)', 'Cost versus resolution (course)'),
    'anim_numericalsim_cours': (
        'N³ cases × Nₜ pas, Nₜ ∝ N (condition de Courant) : coût ∝ N⁴ ; 1 000 fois plus de calcul ne rend la '
        'grille que {g3} fois plus fine en 3D ({g2} en 2D, {g1} en 1D)',
        'N³ cells × Nₜ steps, Nₜ ∝ N (Courant condition): cost ∝ N⁴; 1 000 times more computing makes the grid '
        'only {g3} times finer in 3D ({g2} in 2D, {g1} in 1D)'),
    'anim_numericalsim_hypotheses_advection': (
        'vitesse c = 1, boîte périodique de longueur 1, unités réduites',
        'speed c = 1, periodic box of length 1, reduced units'),
    # ------------------------------------------------------------ dessin
    'anim_numericalsim_t_orbite': ('Trajectoires', 'Trajectories'),
    'anim_numericalsim_t_phase': ('Espace des phases (x, v)', 'Phase space (x, v)'),
    'anim_numericalsim_t_energie': ('Dérive de l’énergie', 'Energy drift'),
    'anim_numericalsim_t_convergence': ('Erreur après une période selon N', 'Error after one period versus N'),
    'anim_numericalsim_t_profil': ('Profil transporté', 'Transported profile'),
    'anim_numericalsim_t_amplification': ('Facteur d’amplification', 'Amplification factor'),
    'anim_numericalsim_t_cout': ('Coût selon la résolution', 'Cost versus resolution'),
    'anim_numericalsim_legende': ('rouge : Euler ; jaune : Euler symplectique ; bleu : saute-mouton ; violet : RK4 ; '
                                  'pointillé : solution exacte',
                                  'red: Euler; yellow: symplectic Euler; blue: leapfrog; purple: RK4; dotted: exact '
                                  'solution'),
    'anim_numericalsim_axe_t': ('temps (périodes)', 'time (periods)'),
    'anim_numericalsim_axe_de': ('|ΔE/E|', '|ΔE/E|'),
    'anim_numericalsim_axe_n': ('pas par période N', 'steps per period N'),
    'anim_numericalsim_axe_erreur': ('écart après une période', 'error after one period'),
    'anim_numericalsim_legende_pentes': ('pentes : 1 (Euler), 2, 4 (RK4)', 'slopes: 1 (Euler), 2, 4 (RK4)'),
    'anim_numericalsim_legende_profil': ('pointillé : solution exacte à t = {t}', 'dotted: exact solution at t = {t}'),
    'anim_numericalsim_axe_theta': ('θ = k Δx', 'θ = k Δx'),
    'anim_numericalsim_legende_g': ('C = {c} ; jaune : amont ; bleu : Lax-Friedrichs ; violet : Lax-Wendroff ; '
                                    'rouge : FTCS',
                                    'C = {c}; yellow: upwind; blue: Lax-Friedrichs; purple: Lax-Wendroff; red: FTCS'),
    'anim_numericalsim_axe_cases': ('cases par côté N', 'cells per side N'),
    'anim_numericalsim_axe_cout': ('coût (1 pour N = 100)', 'cost (1 for N = 100)'),
    'anim_numericalsim_legende_cout': ('jaune : 1D (N²) ; bleu : 2D (N³) ; violet : 3D (N⁴)',
                                       'yellow: 1D (N²); blue: 2D (N³); purple: 3D (N⁴)'),
    'anim_numericalsim_sep': (' ; ', '; '),
    'anim_numericalsim_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux',
                                 'Specific to Coupole (not in ClassAction): original code, figures and texts'),
    'anim_numericalsim_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

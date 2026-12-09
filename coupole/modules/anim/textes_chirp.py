"""Textes FR/EN de l'animation « Ondes gravitationnelles : le chirp ».  Fusionnés dans ``textes.TEXTES`` (et exportés
tels quels vers Coupole Web).  Valeurs et sources : ``chirp.py`` et le fichier NOTICE."""

ANIM_CHIRP = {
    # ------------------------------------------------------------ réglages
    'anim_gwchirp_systeme': ('Système', 'System'),
    'anim_gwchirp_systeme_aide': (
        'GW150914 : deux trous noirs, première onde gravitationnelle détectée (14 septembre 2015). GW170817 : deux '
        'étoiles à neutrons (17 août 2017). Libre : masses et distance réglables.',
        'GW150914: two black holes, the first gravitational wave detected (14 September 2015). GW170817: two neutron '
        'stars (17 August 2017). Free: adjustable masses and distance.'),
    'anim_gwchirp_s_gw150914': ('GW150914 (trous noirs)', 'GW150914 (black holes)'),
    'anim_gwchirp_s_gw170817': ('GW170817 (étoiles à neutrons)', 'GW170817 (neutron stars)'),
    'anim_gwchirp_s_libre': ('libre', 'free'),
    'anim_gwchirp_m1': ('Masse m₁', 'Mass m₁'),
    'anim_gwchirp_m1_aide': ('Masse du premier corps, en masses solaires (système libre).',
                             'Mass of the first body, in solar masses (free system).'),
    'anim_gwchirp_m2': ('Masse m₂', 'Mass m₂'),
    'anim_gwchirp_m2_aide': ('Masse du second corps, en masses solaires (système libre).',
                             'Mass of the second body, in solar masses (free system).'),
    'anim_gwchirp_distance': ('Distance', 'Distance'),
    'anim_gwchirp_distance_aide': ('Distance de la source, en mégaparsecs (système libre) : l’amplitude lui est '
                                   'inversement proportionnelle.',
                                   'Distance of the source, in megaparsecs (free system): the amplitude is inversely '
                                   'proportional to it.'),
    'anim_gwchirp_f0': ('Fréquence de départ f₀', 'Starting frequency f₀'),
    'anim_gwchirp_f0_aide': ('Fréquence de l’onde au début de l’animation. L’onde a deux fois la fréquence de l’orbite.',
                             'Wave frequency at the start of the animation. The wave has twice the orbital frequency.'),
    # ------------------------------------------------------------ valeurs
    'anim_gwchirp_v_systeme': ('Système', 'System'),
    'anim_gwchirp_desc_gw150914': (
        'GW150914 : trous noirs de 35,8 et 29,1 M☉ à 410 Mpc (LIGO, PRL 116, 061102 et 241102)',
        'GW150914: black holes of 35.8 and 29.1 M☉ at 410 Mpc (LIGO, PRL 116, 061102 and 241102)'),
    'anim_gwchirp_desc_gw170817': (
        'GW170817 : étoiles à neutrons, 2,74 M☉ en tout, à 40 Mpc (LIGO et Virgo, PRL 119, 161101)',
        'GW170817: neutron stars, 2.74 M☉ in total, at 40 Mpc (LIGO and Virgo, PRL 119, 161101)'),
    'anim_gwchirp_desc_libre': ('masses et distance choisies, source proche (z = 0)',
                                'chosen masses and distance, nearby source (z = 0)'),
    'anim_gwchirp_v_mc': ('Masse de chirp ℳ, avec ℳ⁵ = (m₁ m₂)³/(m₁ + m₂)',
                          'Chirp mass ℳ, with ℳ⁵ = (m₁ m₂)³/(m₁ + m₂)'),
    'anim_gwchirp_mc_libre': ('{mc} M☉ (m₁ = {m1} M☉, m₂ = {m2} M☉)', '{mc} M☉ (m₁ = {m1} M☉, m₂ = {m2} M☉)'),
    'anim_gwchirp_mc_evenement': ('{mc} M☉ vue par le détecteur, {ms} M☉ à la source (z = {z}) : publiées',
                                  '{mc} M☉ seen by the detector, {ms} M☉ at the source (z = {z}): published'),
    'anim_gwchirp_v_maintenant': ('Maintenant', 'Now'),
    'anim_gwchirp_maintenant': ('{t} s avant la dernière orbite stable ; f = {f} Hz ; ḟ = {fd} Hz·s⁻¹',
                                '{t} s before the last stable orbit; f = {f} Hz; ḟ = {fd} Hz·s⁻¹'),
    'anim_gwchirp_impossible': ('f₀ dépasse déjà la dernière orbite stable : baissez f₀ ou les masses',
                                'f₀ is already beyond the last stable orbit: lower f₀ or the masses'),
    'anim_gwchirp_v_h': ('Amplitude h, avec h³ = 64 (Gℳ/c²)⁵ (π f/c)²/D³', 'Amplitude h, with h³ = 64 (Gℳ/c²)⁵ (π f/c)²/D³'),
    'anim_gwchirp_h': ('{h} vue de face (les bras de 4 km diffèrent alors de {dl} m)',
                       '{h} seen face-on (the 4 km arms then differ by {dl} m)'),
    'anim_gwchirp_v_a': ('Séparation des deux corps', 'Separation of the two bodies'),
    'anim_gwchirp_a': ('{a} km, soit {r} rayons de Schwarzschild de la masse totale',
                       '{a} km, i.e. {r} Schwarzschild radii of the total mass'),
    'anim_gwchirp_v_cycles': ('Cycles restants', 'Cycles left'),
    'anim_gwchirp_cycles': ('{n} sur {N} depuis f₀', '{n} out of {N} since f₀'),
    'anim_gwchirp_v_isco': ('Fin du modèle : dernière orbite stable', 'End of the model: last stable orbit'),
    'anim_gwchirp_isco': ('f = {f} Hz, séparation {a} km', 'f = {f} Hz, separation {a} km'),
    'anim_gwchirp_v_bande': ('Dans la bande de LIGO et Virgo (30 Hz – 2 kHz)', 'In the LIGO and Virgo band (30 Hz – 2 kHz)'),
    'anim_gwchirp_bande': ('{d} s, {n} cycles avant la dernière orbite stable',
                           '{d} s, {n} cycles before the last stable orbit'),
    'anim_gwchirp_v_pub': ('Comparaison publiée', 'Published comparison'),
    'anim_gwchirp_pub_gw150914': (
        '35 → 250 Hz, déformation maximale 1,0 × 10⁻²¹ ; « environ 8 cycles en 0,2 s de 35 à 150 Hz » (calcul : {n} '
        'cycles en {d} s, formule prolongée au-delà de la dernière orbite stable, {f} Hz)',
        '35 → 250 Hz, peak strain 1.0 × 10⁻²¹; “about 8 cycles over 0.2 s from 35 to 150 Hz” (computed: {n} cycles in '
        '{d} s, formula extended beyond the last stable orbit, {f} Hz)'),
    'anim_gwchirp_pub_gw170817': (
        '≈ 100 s dans la bande à partir de 24 Hz, ≈ 3 000 cycles (calcul : {d} s ; {n} cycles jusqu’à la dernière '
        'orbite stable : l’ordre le plus bas en compte trop)',
        '≈ 100 s in band from 24 Hz, ≈ 3,000 cycles (computed: {d} s; {n} cycles up to the last stable orbit: the '
        'lowest order counts too many)'),
    'anim_gwchirp_pub_libre': ('choisissez GW150914 ou GW170817', 'choose GW150914 or GW170817'),
    'anim_gwchirp_v_loi': ('Lois du chirp (ordre quadrupolaire)', 'Chirp laws (quadrupole order)'),
    'anim_gwchirp_loi': ('f⁸ τ³ et h⁴ τ restent constants, τ étant le temps restant (cours)',
                         'f⁸ τ³ and h⁴ τ stay constant, τ being the time left (course)'),
    'anim_gwchirp_v_hypotheses': ('Hypothèses', 'Assumptions'),
    'anim_gwchirp_hypotheses': (
        'orbite circulaire, ordre le plus bas (ni spins ni termes post-newtoniens), arrêt à la dernière orbite stable '
        'de la masse totale : la fusion elle-même n’est pas calculée ; GW170817 : masses égales sur le dessin',
        'circular orbit, lowest order (no spins, no post-Newtonian terms), stop at the last stable orbit of the total '
        'mass: the merger itself is not computed; GW170817: equal masses in the drawing'),
    # ------------------------------------------------------------ dessin
    'anim_gwchirp_t_onde': ('L’onde h(t)', 'The wave h(t)'),
    'anim_gwchirp_t_pistes': ('Fréquence et temps restant', 'Frequency and time left'),
    'anim_gwchirp_t_orbite': ('L’orbite, à l’échelle', 'The orbit, to scale'),
    'anim_gwchirp_axe_t': ('temps avant la dernière orbite stable (s)', 'time before the last stable orbit (s)'),
    'anim_gwchirp_axe_h': ('h (unité : {u})', 'h (unit: {u})'),
    'anim_gwchirp_enveloppe': ('{n} cycles, trop serrés pour être dessinés : enveloppe ± h',
                               '{n} cycles, too close to be drawn: envelope ± h'),
    'anim_gwchirp_legende_onde': ('f = {f} Hz maintenant', 'f = {f} Hz now'),
    'anim_gwchirp_axe_tau': ('temps restant τ (s)', 'time left τ (s)'),
    'anim_gwchirp_axe_f': ('fréquence de l’onde (Hz)', 'wave frequency (Hz)'),
    'anim_gwchirp_legende_pistes': ('bleu : GW150914 ; violet : GW170817 ; rouge : libre',
                                    'blue: GW150914; purple: GW170817; red: free'),
    'anim_gwchirp_legende_bande': ('bande jaune : 30 Hz – 2 kHz (plus foncée : 100–300 Hz)',
                                   'yellow band: 30 Hz – 2 kHz (darker: 100–300 Hz)'),
    'anim_gwchirp_legende_orbite': ('séparation {a} km', 'separation {a} km'),
    'anim_gwchirp_echelle_orbite': ('disques : rayon de Schwarzschild 2GM/c²', 'discs: Schwarzschild radius 2GM/c²'),
    'anim_gwchirp_adapte': ('Propre à Coupole (pas dans ClassAction) : code, figures et textes originaux',
                            'Specific to Coupole (not in ClassAction): original code, figures and texts'),
    'anim_gwchirp_lien': ('Sources : fichier NOTICE de Coupole', 'Sources: Coupole NOTICE file'),
}

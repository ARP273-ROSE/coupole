"""Textes FR/EN du calculateur « Pluies de météores » (rubrique Calculateurs de TD)."""
from __future__ import annotations

TEXTES_METEORES = {
    'td_calc_meteores': {'fr': 'Pluies de météores', 'en': 'Meteor showers'},
    'td_calc_meteores_aide': {
        'fr': 'Calendrier des pluies (IMO), nuit d’observation à votre lieu (radiant, Lune, taux attendu, champ à '
              'viser), meilleures nuits d’une campagne et calcul du ZHR de vos comptages : le TP « Observation des '
              'météores ».',
        'en': 'Shower calendar (IMO), observing night at your place (radiant, Moon, expected rate, field to aim at), '
              'best nights of a campaign and ZHR of your counts: the “Meteor observation” practical.'},
    'mt_intro': {
        'fr': 'Pour le TP « Observation des météores » : choisissez votre lieu, puis le calendrier des pluies, une '
              'nuit (hauteur du radiant heure par heure, Lune, nombre de météores attendus, où regarder), une '
              'campagne (les meilleures nuits jusqu’à la date du rapport) ou la réduction de vos comptages '
              '(ZHR et indice de population r, comme dans le cours).',
        'en': 'For the “Meteor observation” practical: choose your place, then the shower calendar, a night (radiant '
              'altitude hour by hour, Moon, expected number of meteors, where to look), a campaign (the best nights '
              'until the report deadline) or the reduction of your counts (ZHR and population index r, as in the '
              'course).'},
    'mt_lieu': {'fr': 'Lieu d’observation', 'en': 'Observing place'},
    'mt_lm': {'fr': 'Magnitude limite', 'en': 'Limiting magnitude'},
    'mt_lm_aide': {'fr': 'Magnitude des étoiles les plus faibles visibles à l’œil nu sur votre site (6,5 : ciel '
                         'parfait ; 5 à 6 : campagne ; 4 : banlieue). Le nombre de météores vus en dépend beaucoup.',
                   'en': 'Magnitude of the faintest stars visible to the naked eye at your site (6.5: perfect sky; '
                         '5 to 6: countryside; 4: suburbs). The number of meteors seen depends strongly on it.'},
    'mt_f': {'fr': 'Ciel dégagé (F)', 'en': 'Clear sky (F)'},
    'mt_f_aide': {'fr': 'Fraction du champ de vue non masquée (arbres, nuages) : 1 = rien ne gêne.',
                  'en': 'Fraction of the field of view not obstructed (trees, clouds): 1 = nothing in the way.'},
    'mt_locale': {'fr': 'Heures locales', 'en': 'Local times'},
    'mt_locale_aide': {'fr': 'Heures dans le fuseau de cet ordinateur ; sinon en UTC (temps universel), comme dans '
                             'le calendrier de l’IMO et les rapports.',
                       'en': 'Times in this computer’s time zone; otherwise UTC, as in the IMO calendar and '
                             'reports.'},
    'mt_onglet_calendrier': {'fr': 'Calendrier', 'en': 'Calendar'},
    'mt_onglet_nuit': {'fr': 'Une nuit', 'en': 'One night'},
    'mt_onglet_campagne': {'fr': 'Campagne', 'en': 'Campaign'},
    'mt_onglet_reduction': {'fr': 'Réduction (ZHR)', 'en': 'Reduction (ZHR)'},
    'mt_onglet_calendrier_aide': {'fr': 'Les pluies de l’année : activité, maximum, ZHR, radiant.',
                                  'en': 'The showers of the year: activity, maximum, ZHR, radiant.'},
    'mt_onglet_nuit_aide': {'fr': 'Une nuit à votre lieu : radiant, Lune, météores attendus, où regarder.',
                            'en': 'One night at your place: radiant, Moon, expected meteors, where to look.'},
    'mt_onglet_campagne_aide': {'fr': 'Les meilleures nuits d’une période, avec agenda .ics.',
                                'en': 'The best nights of a period, with an .ics calendar.'},
    'mt_onglet_reduction_aide': {'fr': 'Le ZHR de vos comptages et l’indice de population r.',
                                 'en': 'The ZHR of your counts and the population index r.'},
    # calendrier
    'mt_annee': {'fr': 'Année', 'en': 'Year'},
    'mt_annee_aide': {'fr': 'Les dates sont recalculées pour l’année choisie à partir des longitudes solaires de '
                            'l’IMO.', 'en': 'Dates are recomputed for the chosen year from the IMO solar longitudes.'},
    'mt_col_pluie': {'fr': 'Pluie', 'en': 'Shower'},
    'mt_col_activite': {'fr': 'Activité', 'en': 'Activity'},
    'mt_col_max': {'fr': 'Maximum', 'en': 'Maximum'},
    'mt_col_zhr': {'fr': 'ZHR', 'en': 'ZHR'},
    'mt_col_r': {'fr': 'r', 'en': 'r'},
    'mt_col_v': {'fr': 'V∞ (km/s)', 'en': 'V∞ (km/s)'},
    'mt_col_radiant': {'fr': 'Radiant α, δ', 'en': 'Radiant α, δ'},
    'mt_col_culm': {'fr': 'Culmination', 'en': 'Culmination'},
    'mt_col_lune': {'fr': 'Lune', 'en': 'Moon'},
    'mt_calendrier_aide': {'fr': 'Liste de travail des pluies visuelles de l’IMO. Culmination : hauteur maximale du '
                                 'radiant à votre lieu. Lune : fraction éclairée au maximum. Double-clic : la nuit du '
                                 'maximum.',
                           'en': 'IMO working list of visual meteor showers. Culmination: highest altitude of the '
                                 'radiant at your place. Moon: illuminated fraction at the maximum. Double-click: '
                                 'the night of the maximum.'},
    'mt_voir_nuit': {'fr': 'Nuit du maximum', 'en': 'Night of the maximum'},
    'mt_zhr_var': {'fr': 'variable', 'en': 'variable'},
    'mt_zhr_plus': {'fr': '{z} ou plus', 'en': '{z} or more'},
    'mt_jamais': {'fr': 'jamais levé', 'en': 'never rises'},
    'mt_diurne': {'fr': ' (radiant proche du Soleil : surtout radio)', 'en': ' (radiant near the Sun: mostly radio)'},
    # une nuit
    'mt_nuit_date': {'fr': 'Nuit du', 'en': 'Night of'},
    'mt_nuit_date_aide': {'fr': 'Date du soir (AAAA-MM-JJ) : la nuit va de ce soir au lendemain matin.',
                          'en': 'Date of the evening (YYYY-MM-DD): the night runs from that evening to the next '
                                'morning.'},
    'mt_nuit_indice': {'fr': 'ex. 2026-12-13', 'en': 'e.g. 2026-12-13'},
    'mt_calculer': {'fr': 'Calculer', 'en': 'Compute'},
    'mt_graphe_aide': {'fr': 'Hauteur du radiant des pluies actives (traits pleins), de la Lune (tirets) et nombre '
                             'de météores attendus par heure pour la première pluie (aire). Gris : Soleil à moins '
                             'de 12° sous l’horizon.',
                       'en': 'Altitude of the radiants of the active showers (solid lines), of the Moon (dashes) '
                             'and expected meteors per hour for the first shower (area). Grey: Sun less than 12° '
                             'below the horizon.'},
    'mt_axe_h': {'fr': 'hauteur (°)', 'en': 'altitude (°)'},
    'mt_axe_taux': {'fr': 'météores / h', 'en': 'meteors / h'},
    'mt_leg_lune': {'fr': 'Lune', 'en': 'Moon'},
    'mt_n_titre': {'fr': 'Nuit du {date}', 'en': 'Night of {date}'},
    'mt_n_noire': {'fr': 'Nuit noire (Soleil à plus de 12° sous l’horizon) de {debut} à {fin}.',
                   'en': 'Dark night (Sun more than 12° below the horizon) from {debut} to {fin}.'},
    'mt_n_pas_nuit': {'fr': 'Le Soleil ne descend pas à 12° sous l’horizon : pas de nuit noire.',
                      'en': 'The Sun does not go 12° below the horizon: no dark night.'},
    'mt_n_lune': {'fr': 'Lune éclairée à {p} %.', 'en': 'Moon {p} % illuminated.'},
    'mt_n_lune_ok': {'fr': ' Elle gêne peu (moins de 5 jours de la nouvelle lune).',
                     'en': ' It hardly matters (within 5 days of New Moon).'},
    'mt_n_lune_ko': {'fr': ' Elle gêne : seules les heures où elle est couchée comptent.',
                     'en': ' It interferes: only the hours when it is set count.'},
    'mt_n_pluie': {'fr': '<b>{nom}</b> : {n} météores attendus en {heures} h utiles ; au mieux {taux} par heure '
                         'vers {heure} (radiant à {h}°, ZHR {z}).',
                   'en': '<b>{nom}</b>: {n} meteors expected in {heures} useful hours; at best {taux} per hour '
                         'around {heure} (radiant at {h}°, ZHR {z}).'},
    'mt_n_pluie_rien': {'fr': '<b>{nom}</b> : aucun temps utile (radiant trop bas, jour ou Lune).',
                        'en': '<b>{nom}</b>: no useful time (radiant too low, daylight or Moon).'},
    'mt_n_var': {'fr': ' ZHR variable : donnez une valeur supposée.', 'en': ' Variable ZHR: give an assumed value.'},
    'mt_n_champ': {'fr': 'Regardez vers l’azimut {az}° à {h}° de hauteur (à 20-40° du radiant, pas sur lui).',
                   'en': 'Look towards azimuth {az}° at {h}° altitude (20-40° from the radiant, not at it).'},
    'mt_n_aucune': {'fr': 'Aucune pluie active cette nuit (hors sporadiques).',
                    'en': 'No active shower tonight (apart from sporadics).'},
    'mt_n_conseil': {'fr': 'Rappels de la fiche IMO : 20 min d’adaptation à l’obscurité, lampe rouge, heure exacte, '
                           'noter la magnitude limite et le centre du champ ; observer seul, sans combiner ses '
                           'comptages avec ceux des voisins.',
                     'en': 'Reminders from the IMO sheet: 20 min of dark adaptation, red light, exact time, note the '
                           'limiting magnitude and the centre of the field; observe alone, without combining your '
                           'counts with your neighbours’.'},
    'mt_pluie_toutes': {'fr': 'Toutes les pluies actives', 'en': 'All active showers'},
    'mt_zhr_force': {'fr': 'ZHR supposée', 'en': 'Assumed ZHR'},
    'mt_zhr_force_aide': {'fr': 'Pour une pluie à ZHR « variable » (ou pour tester une prévision d’activité) ; 0 : '
                                'celle de l’IMO.',
                          'en': 'For a shower with a “variable” ZHR (or to test an activity prediction); 0: the '
                                'IMO value.'},
    'mt_nuit_pluie': {'fr': 'Pluie', 'en': 'Shower'},
    # campagne
    'mt_du': {'fr': 'Du', 'en': 'From'},
    'mt_au': {'fr': 'Au', 'en': 'To'},
    'mt_du_aide': {'fr': 'Début de la période (AAAA-MM-JJ) ; vide : aujourd’hui.',
                   'en': 'Start of the period (YYYY-MM-DD); empty: today.'},
    'mt_au_aide': {'fr': 'Fin de la période (AAAA-MM-JJ) ; vide : le 31 août suivant (date limite du rapport).',
                   'en': 'End of the period (YYYY-MM-DD); empty: the following 31 August (report deadline).'},
    'mt_min': {'fr': 'Au moins', 'en': 'At least'},
    'mt_min_aide': {'fr': 'Nombre minimal de météores attendus dans la nuit pour garder une pluie. La fiche IMO '
                          'conseille de débuter avec plus de 15-20 météores par heure.',
                    'en': 'Minimum number of meteors expected in the night to keep a shower. The IMO sheet '
                          'advises beginners to start with more than 15-20 meteors per hour.'},
    'mt_unite_met': {'fr': 'météores', 'en': 'meteors'},
    'mt_chercher': {'fr': 'Chercher les nuits', 'en': 'Find nights'},
    'mt_col_nuit': {'fr': 'Nuit du', 'en': 'Night of'},
    'mt_col_attendus': {'fr': 'Attendus', 'en': 'Expected'},
    'mt_col_heures': {'fr': 'Heures utiles', 'en': 'Useful hours'},
    'mt_col_meilleur': {'fr': 'Au mieux vers', 'en': 'Best around'},
    'mt_col_taux': {'fr': 'Taux max (/h)', 'en': 'Peak rate (/h)'},
    'mt_col_hr': {'fr': 'Radiant', 'en': 'Radiant'},
    'mt_col_note': {'fr': 'Note', 'en': 'Score'},
    'mt_campagne_aide': {'fr': 'Une ligne par nuit et par pluie. Note : 100 pour la meilleure nuit de la période. '
                               'Double-clic : le détail de la nuit.',
                         'en': 'One row per night and shower. Score: 100 for the best night of the period. '
                               'Double-click: details of the night.'},
    'mt_ics': {'fr': 'Agenda .ics', 'en': '.ics calendar'},
    'mt_csv': {'fr': 'Tableau CSV', 'en': 'CSV table'},
    'mt_c_fini': {'fr': '{n} nuits retenues du {debut} au {fin}.', 'en': '{n} nights kept from {debut} to {fin}.'},
    'mt_c_aucun': {'fr': 'Aucune nuit ne donne assez de météores : baissez le minimum ou allongez la période.',
                   'en': 'No night gives enough meteors: lower the minimum or lengthen the period.'},
    'mt_en_cours': {'fr': 'Calcul en cours…', 'en': 'Computing…'},
    'mt_exporte': {'fr': 'Enregistré : {chemin}', 'en': 'Saved: {chemin}'},
    # réduction
    'mt_r_intro': {'fr': 'ZHR = N · r^(6,5 − LM) / (F · t_eff · sin h) : le nombre de météores qu’on aurait vu en '
                         'une heure, sous un ciel parfait (LM 6,5), radiant au zénith.',
                   'en': 'ZHR = N · r^(6.5 − LM) / (F · t_eff · sin h): the number of meteors one would have seen '
                         'in one hour under a perfect sky (LM 6.5) with the radiant at the zenith.'},
    'mt_r_pluie': {'fr': 'Pluie', 'en': 'Shower'},
    'mt_r_debut': {'fr': 'Début', 'en': 'Start'},
    'mt_r_fin': {'fr': 'Fin', 'en': 'End'},
    'mt_r_heure_aide': {'fr': 'AAAA-MM-JJ HH:MM (UTC, ou heure locale si la case est cochée) ; sert au temps '
                              'effectif et à la hauteur du radiant au milieu de l’intervalle.',
                        'en': 'YYYY-MM-DD HH:MM (UTC, or local time if the box is ticked); used for the effective '
                              'time and the radiant altitude at mid-interval.'},
    'mt_r_pause': {'fr': 'Pauses', 'en': 'Breaks'},
    'mt_r_pause_aide': {'fr': 'Minutes passées à noter, à se réchauffer… à retirer du temps d’observation.',
                        'en': 'Minutes spent writing, warming up… to subtract from the observing time.'},
    'mt_unite_min': {'fr': 'min', 'en': 'min'},
    'mt_r_n': {'fr': 'Météores comptés (N)', 'en': 'Meteors counted (N)'},
    'mt_r_n_aide': {'fr': 'Météores de cette pluie seulement (pas les sporadiques).',
                    'en': 'Meteors of this shower only (not sporadics).'},
    'mt_r_r': {'fr': 'Indice de population r', 'en': 'Population index r'},
    'mt_r_r_aide': {'fr': 'Celui de l’IMO pour la pluie, ou le vôtre (calcul ci-dessous).',
                    'en': 'The IMO value for the shower, or yours (computed below).'},
    'mt_r_resultat': {'fr': '<b>ZHR = {z} ± {e}</b> (t_eff = {t} h, radiant à {h}° au milieu de l’intervalle).',
                      'en': '<b>ZHR = {z} ± {e}</b> (t_eff = {t} h, radiant at {h}° at mid-interval).'},
    'mt_r_facteurs': {'fr': 'Corrections : durée × {t}, champ × {f}, magnitude limite × {lm}, hauteur × {h}. '
                            'Incertitude : ZHR/√N (statistique de comptage).',
                      'en': 'Corrections: duration × {t}, field × {f}, limiting magnitude × {lm}, altitude × {h}. '
                            'Uncertainty: ZHR/√N (counting statistics).'},
    'mt_r_couche': {'fr': 'Le radiant est sous l’horizon au milieu de l’intervalle : pas de ZHR.',
                    'en': 'The radiant is below the horizon at mid-interval: no ZHR.'},
    'mt_alerte_h': {'fr': 'Radiant à moins de 20° : correction très forte, la fiche IMO déconseille ces mesures.',
                    'en': 'Radiant below 20°: very large correction, the IMO sheet advises against such data.'},
    'mt_alerte_f': {'fr': 'Champ très masqué : correction forte (le cours conseille d’écarter ces mesures).',
                    'en': 'Field heavily obstructed: large correction (the course advises discarding such data).'},
    'mt_err_entrees': {'fr': 'Durée et F doivent être positifs.', 'en': 'Duration and F must be positive.'},
    'mt_err_lieu': {'fr': 'Donnez d’abord le lieu d’observation.', 'en': 'Give the observing place first.'},
    'mt_err_date': {'fr': 'Date illisible : « {texte} » (AAAA-MM-JJ, ou AAAA-MM-JJ HH:MM).',
                    'en': 'Unreadable date: “{texte}” (YYYY-MM-DD, or YYYY-MM-DD HH:MM).'},
    'mt_r_mags': {'fr': 'Magnitudes notées', 'en': 'Recorded magnitudes'},
    'mt_r_mags_aide': {'fr': 'Nombre de météores par magnitude, ex. « -1:2 0:4 1:9 2:21 3:38 4:55 ».',
                       'en': 'Number of meteors per magnitude, e.g. “-1:2 0:4 1:9 2:21 3:38 4:55”.'},
    'mt_r_mags_indice': {'fr': 'ex. -1:2 0:4 1:9 2:21 3:38', 'en': 'e.g. -1:2 0:4 1:9 2:21 3:38'},
    'mt_r_indice': {'fr': 'r ≈ {r} (moyenne des rapports {liste}) : reporté plus haut.',
                    'en': 'r ≈ {r} (mean of the ratios {liste}): copied above.'},
    'mt_r_indice_aucun': {'fr': 'Pas assez de météores pour estimer r (il faut au moins 3 météores cumulés par '
                                'classe, jusqu’à LM − 1).',
                          'en': 'Not enough meteors to estimate r (at least 3 cumulated meteors per class are '
                                'needed, up to LM − 1).'},
    'mt_r_calculer': {'fr': 'Calculer le ZHR', 'en': 'Compute the ZHR'},
    'mt_r_r_calc': {'fr': 'Estimer r', 'en': 'Estimate r'},
    'mt_sources': {'fr': 'Données : calendriers 2027 et 2026 de l’IMO (J. Rendtel éd. ; mêmes paramètres pour les '
                         'Géminides) ; pentes d’activité : Jenniskens (1994) — un modèle : les maxima réels varient. '
                         'Profil indicatif quand la pente n’est pas publiée. Champs et tables de magnitude limite : '
                         'IMO ; relief : MNT Copernicus GLO-90 (Open-Meteo).',
                   'en': 'Data: IMO 2027 and 2026 calendars (J. Rendtel ed.; same parameters for the Geminids); '
                         'activity slopes: Jenniskens (1994) — a model: real maxima vary. Indicative profile when no '
                         'slope is published. Limiting-magnitude fields and tables: IMO; terrain: Copernicus GLO-90 '
                         'DEM (Open-Meteo).'},
    'mt_aide_html': {
        'fr': '<h3>Pluies de météores</h3><p>Calculateur du TP « Observation des météores » (cours 3.2 '
              'd’astrodynamique). <b>Calendrier</b> : la liste de travail des pluies visuelles de l’IMO (calendrier '
              '2027, tableau 5), dates recalculées pour l’année choisie à partir de la longitude solaire du '
              'maximum ; la position du radiant suit la dérive du tableau 6.</p><p><b>Une nuit</b> : de midi à midi, '
              'pas de 5 min : hauteur du Soleil, de la Lune, de chaque radiant ; taux attendu n = ZHR · F · sin h / '
              'r^(6,5 − LM), ZHR suivant le profil d’activité de Jenniskens (1994) : ZHR_max · 10^(−B|λ − λ_max|), '
              'deux composantes pour les Quadrantides, Perséides, Géminides et Ursides. Sans pente publiée, '
              'B est pris pour que la ZHR tombe à 1 % du maximum aux limites d’activité : profil indicatif. Temps '
              'utile : Soleil à plus de 12° sous l’horizon, radiant à 20° au moins, Lune couchée ou à moins de '
              '5 jours de la nouvelle lune (fraction éclairée ≤ 25 %), règles de la fiche IMO. Champ conseillé : '
              '60° de hauteur, à 30° du radiant, du côté opposé à la Lune.</p><p><b>Campagne</b> : chaque nuit de '
              'la période, les pluies qui donnent assez de météores ; agenda .ics. Le TP demande plusieurs '
              'séances : commencez par une grande pluie.</p><p><b>Réduction</b> : ZHR = N · r^(6,5 − LM) / (F · '
              't_eff · sin h), hauteur du radiant calculée au milieu de l’intervalle, incertitude ZHR/√N ; r '
              'estimé par les rapports des nombres cumulés Φ(m+1)/Φ(m) jusqu’à LM − 1. Envoyez vos comptages à '
              'l’IMO (imo.net) : c’est leur réduction qui fait foi.</p><p>Astronomie : Soleil et Lune par ERFA '
              '(ou JPL DE440), longitude solaire J2000 de Meeus ; vérifié avec SageMath et sur les instants de '
              'maximum publiés par l’IMO (à quelques minutes près). Précision : celle d’un planning.</p>',
        'en': '<h3>Meteor showers</h3><p>Calculator for the “Meteor observation” practical (course 3.2 of '
              'astrodynamics). <b>Calendar</b>: the IMO working list of visual meteor showers (2027 calendar, '
              'table 5), dates recomputed for the chosen year from the solar longitude of the maximum; the radiant '
              'follows the drift of table 6.</p><p><b>One night</b>: noon to noon, 5 min steps: altitude of the Sun, '
              'the Moon and each radiant; expected rate n = ZHR · F · sin h / r^(6.5 − LM), the ZHR following '
              'the activity profile of Jenniskens (1994): ZHR_max · 10^(−B|λ − λ_max|), two components for the '
              'Quadrantids, Perseids, Geminids and Ursids. Without a published slope, B is chosen so that the ZHR '
              'falls to 1 % of the maximum at the activity limits: indicative profile. Useful time: Sun more than '
              '12° below the horizon, radiant at least 20° high, Moon set or within 5 days of New Moon '
              '(illuminated fraction ≤ 25 %), rules of the IMO sheet. Suggested field: 60° altitude, 30° from the '
              'radiant, on the side away from the Moon.</p><p><b>Campaign</b>: each night of the period, the '
              'showers giving enough meteors; .ics calendar. The practical asks for several sessions: start with a '
              'major shower.</p><p><b>Reduction</b>: ZHR = N · r^(6.5 − LM) / (F · t_eff · sin h), radiant altitude '
              'computed at mid-interval, uncertainty ZHR/√N; r estimated from the ratios of cumulated counts '
              'Φ(m+1)/Φ(m) up to LM − 1. Send your counts to the IMO (imo.net): their reduction is the reference.'
              '</p><p>Astronomy: Sun and Moon from ERFA (or JPL DE440), J2000 solar longitude from Meeus; checked '
              'with SageMath and against the times of maximum published by the IMO (within a few minutes). '
              'Accuracy: that of a plan.</p>'},
    # info-bulles des boutons
    'mt_voir_nuit_aide': {'fr': 'Ouvre la nuit du maximum de la pluie choisie dans le tableau.',
                          'en': 'Opens the night of the maximum of the shower chosen in the table.'},
    'mt_calculer_aide': {'fr': 'Calcule la nuit au lieu choisi.', 'en': 'Computes the night at the chosen place.'},
    'mt_chercher_aide': {'fr': 'Calcule chaque nuit de la période (quelques secondes).',
                         'en': 'Computes every night of the period (a few seconds).'},
    'mt_ics_aide': {'fr': 'Enregistre les nuits retenues dans un agenda .ics (une heure avant et après le meilleur '
                          'moment).', 'en': 'Saves the nights kept in an .ics calendar (one hour before and after '
                                            'the best time).'},
    'mt_csv_aide': {'fr': 'Enregistre le tableau des nuits (CSV, séparateur « ; »).',
                    'en': 'Saves the table of nights (CSV, “;” separator).'},
    'mt_r_calculer_aide': {'fr': 'Calcule le ZHR de l’intervalle avec la hauteur du radiant à votre lieu.',
                           'en': 'Computes the ZHR of the interval with the radiant altitude at your place.'},
    'mt_r_r_calc_aide': {'fr': 'Estime r à partir des magnitudes notées et le reporte dans le champ r.',
                         'en': 'Estimates r from the recorded magnitudes and copies it into the r field.'},
    'mt_detail_aide': {'fr': 'Détail de la nuit : nuit noire, Lune, météores attendus par pluie, champ à viser.',
                       'en': 'Details of the night: dark night, Moon, expected meteors per shower, field to aim at.'},

    # ---------------------------------------------------------------- planificateur de nuit (12/2026)
    'mt_lueurs': {'fr': 'Lueurs à éviter', 'en': 'Light domes to avoid'},
    'mt_lueurs_aide': {'fr': 'Secteurs d’azimut à ne pas viser (lueur d’une ville), « début-fin » en degrés depuis le '
                             'nord vers l’est, ex. « 120-160 » ; plusieurs secteurs séparés par des espaces.',
                       'en': 'Azimuth sectors not to aim at (glow of a town), “start-end” in degrees from north '
                             'through east, e.g. “120-160”; several sectors separated by spaces.'},
    'mt_lueurs_indice': {'fr': 'ex. 120-160', 'en': 'e.g. 120-160'},
    'mt_err_lueurs': {'fr': 'Secteurs illisibles : « {texte} » (ex. « 120-160 300-330 »).',
                      'en': 'Unreadable sectors: “{texte}” (e.g. “120-160 300-330”).'},
    'mt_lieux': {'fr': 'Lieux gardés', 'en': 'Saved places'},
    'mt_lieux_aide': {'fr': 'Choisir un lieu gardé remplit le nom, la position, l’altitude, la magnitude limite '
                            'habituelle et les lueurs à éviter.',
                      'en': 'Choosing a saved place fills in the name, position, elevation, usual limiting '
                            'magnitude and light domes to avoid.'},
    'mt_lieux_aucun': {'fr': '(aucun lieu gardé)', 'en': '(no saved place)'},
    'mt_lieu_garder': {'fr': 'Garder ce lieu', 'en': 'Save this place'},
    'mt_lieu_garder_aide': {'fr': 'Garde le lieu (nom, position, altitude, LM, lueurs) sur cet appareil.',
                            'en': 'Saves the place (name, position, elevation, LM, light domes) on this device.'},
    'mt_lieu_oublier': {'fr': 'Oublier', 'en': 'Forget'},
    'mt_lieu_oublier_aide': {'fr': 'Retire le lieu choisi de la liste.', 'en': 'Removes the chosen place from the list.'},
    'mt_lieu_garde': {'fr': 'Lieu gardé : {nom}.', 'en': 'Place saved: {nom}.'},
    'rl_titre': {'fr': 'Relief', 'en': 'Terrain'},
    'rl_case': {'fr': 'Tenir compte du relief', 'en': 'Take the terrain into account'},
    'rl_case_aide': {'fr': 'Le radiant ne compte qu’au-dessus du relief (et de 20°), la Lune se couche derrière lui, '
                           'les champs conseillés évitent les directions où il est haut.',
                     'en': 'The radiant only counts above the terrain (and 20°), the Moon sets behind it, the '
                           'suggested fields avoid directions where it is high.'},
    'rl_mnt': {'fr': 'Profil du terrain', 'en': 'Terrain profile'},
    'rl_mnt_aide': {'fr': 'Calcule l’horizon du lieu depuis les tuiles de terrain publiques d’AWS (Terrain Tiles, '
                          'pixel ≈ 100 m) : quelques secondes, puis gardé sur cet appareil (hors ligne aussi). Repli : '
                          'MNT Copernicus 90 m d’Open-Meteo, environ 2 min.',
                    'en': 'Computes the horizon of the place from the public AWS Terrain Tiles (pixel ≈ 100 m): a few '
                          'seconds, then kept on this device (offline too). Fallback: Copernicus 90 m DEM from '
                          'Open-Meteo, about 2 min.'},
    'rl_manuel': {'fr': 'Hauteurs saisies', 'en': 'Typed heights'},
    'rl_manuel_aide': {'fr': 'Repli sans réseau : hauteur du relief par azimut, « az:h » en degrés, ex. « 0:8 90:25 '
                             '180:3 270:6 » (interpolée entre deux azimuts) ; une seule valeur : partout. Prioritaire '
                             'sur le profil du terrain quand elle est remplie.',
                       'en': 'Fallback without network: terrain height by azimuth, “az:h” in degrees, e.g. “0:8 90:25 '
                             '180:3 270:6” (interpolated between azimuths); a single value: everywhere. Used instead '
                             'of the terrain profile when filled in.'},
    'rl_manuel_indice': {'fr': 'ex. 0:8 90:25 180:3 270:6', 'en': 'e.g. 0:8 90:25 180:3 270:6'},
    'rl_en_cours': {'fr': 'Profil du relief : requête {k} sur {n}…', 'en': 'Terrain profile: request {k} of {n}…'},
    'rl_en_cours_tuiles': {'fr': 'Profil du relief : tuile {k} sur {n}…', 'en': 'Terrain profile: tile {k} of {n}…'},
    'rl_bascule': {'fr': 'Tuiles de terrain indisponibles : repli sur Open-Meteo (environ 2 min)…',
                   'en': 'Terrain tiles unavailable: falling back to Open-Meteo (about 2 min)…'},
    'rl_obtenu': {'fr': 'Relief : MNT Copernicus 90 m (Open-Meteo), {quand} ; le plus haut : {h}° à l’azimut {az}°.',
                  'en': 'Terrain: Copernicus 90 m DEM (Open-Meteo), {quand}; highest: {h}° at azimuth {az}°.'},
    'rl_obtenu_tuiles': {'fr': 'Relief : tuiles de terrain AWS (Terrarium, pixel ≈ 100 m), {quand} ; le plus haut : '
                               '{h}° à l’azimut {az}°.',
                         'en': 'Terrain: AWS Terrain Tiles (Terrarium, pixel ≈ 100 m), {quand}; highest: {h}° at '
                               'azimuth {az}°.'},
    'rl_du_cache': {'fr': 'relu sur cet appareil (obtenu le {date})', 'en': 'read from this device (obtained {date})'},
    'rl_telecharge': {'fr': 'téléchargé le {date}', 'en': 'downloaded {date}'},
    'rl_manuel_ok': {'fr': 'Relief saisi à la main ({n} azimuts) ; le plus haut : {h}° à l’azimut {az}°.',
                     'en': 'Terrain typed in ({n} azimuths); highest: {h}° at azimuth {az}°.'},
    'rl_absent': {'fr': 'Pas encore de profil pour ce lieu : bouton « Profil du terrain », ou hauteurs saisies.',
                  'en': 'No profile yet for this place: “Terrain profile” button, or typed heights.'},
    'rl_err_manuel': {'fr': 'Hauteurs illisibles (ex. « 0:8 90:25 180:3 », hauteurs de −5 à 60°).',
                      'en': 'Unreadable heights (e.g. “0:8 90:25 180:3”, heights from −5 to 60°).'},
    'rl_err_reseau': {'fr': 'Profil du relief indisponible ({detail}) : saisissez les hauteurs à la main.',
                      'en': 'Terrain profile unavailable ({detail}): type the heights in.'},
    'rl_err_incomplet': {'fr': 'Réponse incomplète du service d’altitude : réessayez plus tard ou saisissez les '
                               'hauteurs.', 'en': 'Incomplete answer from the elevation service: try again later or '
                                                  'type the heights in.'},
    'rl_err_hors_ligne': {'fr': 'Hors ligne, et aucun profil gardé pour ce lieu : saisissez les hauteurs.',
                          'en': 'Offline, and no profile kept for this place: type the heights in.'},
    'rl_err_annule': {'fr': 'Profil du relief annulé.', 'en': 'Terrain profile cancelled.'},
    'mt_leg_relief': {'fr': 'relief sous le radiant', 'en': 'terrain below the radiant'},
    'mt_n_crepuscules': {'fr': 'Soleil : coucher {c}, fin du crépuscule civil (−6°, fin de l’heure bleue) {civ}, '
                               'nautique (−12°) {nau}, début de la nuit astronomique (−18°) {ast}. Le matin : fin '
                               'de la nuit astronomique {ast2}, crépuscule nautique {nau2}, civil {civ2}, lever {l}.',
                         'en': 'Sun: sunset {c}, end of civil twilight (−6°, end of the blue hour) {civ}, nautical '
                               '(−12°) {nau}, start of astronomical night (−18°) {ast}. In the morning: end of '
                               'astronomical night {ast2}, nautical twilight {nau2}, civil {civ2}, sunrise {l}.'},
    'mt_n_lune_ev': {'fr': 'Lune (bord supérieur, réfraction comprise{rel}) : {liste}.',
                     'en': 'Moon (upper limb, refraction included{rel}): {liste}.'},
    'mt_n_lune_rel': {'fr': ', derrière le relief', 'en': ', behind the terrain'},
    'mt_lune_lever': {'fr': 'lever {h} à l’azimut {az}°', 'en': 'rises {h} at azimuth {az}°'},
    'mt_lune_coucher': {'fr': 'coucher {h} à l’azimut {az}°', 'en': 'sets {h} at azimuth {az}°'},
    'mt_n_lune_sans': {'fr': 'Lune : ni lever ni coucher de midi à midi.', 'en': 'Moon: neither rises nor sets from '
                                                                                  'noon to noon.'},
    'mt_n_sortie': {'fr': 'Le radiant des {nom} sort du relief ({rel}° à l’azimut {az}°) à {h}.',
                    'en': 'The {nom} radiant clears the terrain ({rel}° at azimuth {az}°) at {h}.'},
    'mt_n_relief_absent': {'fr': 'Relief demandé mais pas encore de profil : horizon plat.',
                           'en': 'Terrain requested but no profile yet: flat horizon.'},
    'mt_o_titre': {'fr': 'Où regarder ({nom})', 'en': 'Where to look ({nom})'},
    'mt_o_intro': {'fr': 'Champ tenu FIXE sur les étoiles (le centre dérive en azimut et en hauteur) ; à noter sur le '
                         'formulaire IMO : centre α, δ à 10° près. Changez de champ à l’heure dite.',
                   'en': 'Field kept FIXED on the stars (its centre drifts in azimuth and altitude); to note on the '
                         'IMO form: centre α, δ to within 10°. Change field at the given time.'},
    'mt_o_de': {'fr': 'De → à', 'en': 'From → to'},
    'mt_o_regarder': {'fr': 'Regarder (az, h) début → fin', 'en': 'Look (az, alt) start → end'},
    'mt_o_centre': {'fr': 'Centre (IMO)', 'en': 'Centre (IMO)'},
    'mt_o_repere': {'fr': 'Repère', 'en': 'Landmark'},
    'mt_o_rad': {'fr': 'Du radiant', 'en': 'From radiant'},
    'mt_o_aucun': {'fr': 'Pas de champ conseillé : radiant trop bas ou pas de nuit noire.',
                   'en': 'No suggested field: radiant too low or no dark night.'},
    'mt_o_hyp': {'fr': 'Méthode (hypothèses affichées) : centre à 50-70° de hauteur et 30-40° du radiant (guide IMO '
                       '20-40°, cours 45°), au plus près de 60° et 35° ; pénalités : autre radiant actif ({autres}) '
                       'presque aligné vu du champ (moins de 15°) ou à moins de 20°, lueurs à éviter (−12), relief au-'
                       'dessus de 10° sous le champ, Lune levée à moins de 90° ; champ gardé tant que son centre reste '
                       'entre 48 et 72°.',
                 'en': 'Method (assumptions shown): centre at 50-70° altitude and 30-40° from the radiant (IMO guide '
                       '20-40°, course 45°), as close as possible to 60° and 35°; penalties: another active radiant '
                       '({autres}) nearly aligned as seen from the field (less than 15°) or closer than 20°, light '
                       'domes to avoid (−12), terrain above 10° below the field, Moon up closer than 90°; field kept '
                       'while its centre stays between 48 and 72°.'},
    'mt_h_titre': {'fr': 'Heure par heure', 'en': 'Hour by hour'},
    'mt_h_heure': {'fr': 'Heure', 'en': 'Time'},
    'mt_h_hrad': {'fr': 'h rad.', 'en': 'rad. alt'},
    'mt_h_azrad': {'fr': 'az rad.', 'en': 'rad. az'},
    'mt_h_relief': {'fr': 'Relief', 'en': 'Terrain'},
    'mt_h_zhr': {'fr': 'ZHR(t)', 'en': 'ZHR(t)'},
    'mt_h_taux': {'fr': 'N/h', 'en': 'N/h'},
    'mt_h_lune': {'fr': 'Lune', 'en': 'Moon'},
    'mt_h_champs': {'fr': 'Champs LM > 40°', 'en': 'LM fields > 40°'},
    'mt_h_champ': {'fr': 'Champ', 'en': 'Field'},
    'mt_h_cache': {'fr': 'caché', 'en': 'hidden'},
    'mt_h_couchee': {'fr': 'couchée', 'en': 'set'},
    'mt_h_note': {'fr': 'N/h : taux attendu pour la LM réglée ({lm}) ; entre parenthèses, radiant sous 20°. Champs LM : '
                        'triangles de l’IMO dont le centre est à plus de 40° (sans le 14 au-delà de LM 6).',
                  'en': 'N/h: expected rate for the set LM ({lm}); in brackets, radiant below 20°. LM fields: IMO '
                        'triangles whose centre is higher than 40° (without no. 14 beyond LM 6).'},
    'mt_exporter_nuit': {'fr': 'Tableau horaire (CSV)', 'en': 'Hourly table (CSV)'},
    'mt_exporter_nuit_aide': {'fr': 'Enregistre le tableau heure par heure (radiant, ZHR, taux, Lune, champs LM, champ '
                                    'conseillé).', 'en': 'Saves the hour-by-hour table (radiant, ZHR, rate, Moon, LM '
                                                         'fields, suggested field).'},
    'mt_imprimer_nuit': {'fr': 'Page imprimable', 'en': 'Printable page'},
    'mt_imprimer_nuit_aide': {'fr': 'Enregistre la nuit en page HTML à imprimer ou à garder sur le téléphone.',
                              'en': 'Saves the night as an HTML page to print or keep on the phone.'},
    'mt_page_titre': {'fr': 'Nuit du {date} — {lieu}', 'en': 'Night of {date} — {lieu}'},
    # magnitude limite par comptage
    'mt_lm_titre': {'fr': 'Magnitude limite par comptage d’étoiles (IMO)', 'en': 'Limiting magnitude by star count '
                                                                                 '(IMO)'},
    'mt_lm_intro': {'fr': 'Comptez les étoiles visibles DANS un triangle de l’IMO, coins compris, dans deux ou trois '
                          'champs à plus de 40° de hauteur, toutes les 30-45 min. Saisie : « champ:étoiles », ex. '
                          '« 2:12 17:9 18:15 ».',
                    'en': 'Count the stars visible INSIDE an IMO triangle, corners included, in two or three fields '
                          'higher than 40°, every 30-45 min. Input: “field:stars”, e.g. “2:12 17:9 18:15”.'},
    'mt_lm_mesures': {'fr': 'Comptages', 'en': 'Counts'},
    'mt_lm_mesures_aide': {'fr': 'Numéro du champ (1 à 30, tableau 1 de l’IMO) et nombre d’étoiles comptées.',
                           'en': 'Field number (1 to 30, IMO table 1) and number of stars counted.'},
    'mt_lm_mesures_indice': {'fr': 'ex. 2:12 17:9 18:15', 'en': 'e.g. 2:12 17:9 18:15'},
    'mt_lm_calculer': {'fr': 'Convertir en LM', 'en': 'Convert to LM'},
    'mt_lm_calculer_aide': {'fr': 'Convertit les comptages par le tableau 2 de l’IMO et reporte la LM dans « Magnitude '
                                  'limite ».', 'en': 'Converts the counts with IMO table 2 and copies the LM into '
                                                     '“Limiting magnitude”.'},
    'mt_lm_resultat': {'fr': '<b>LM = {lm}</b> ({liste}) : reportée dans « Magnitude limite ».',
                       'en': '<b>LM = {lm}</b> ({liste}): copied into “Limiting magnitude”.'},
    'mt_lm_valeur': {'fr': 'champ {c} : {n} étoiles → {lm}', 'en': 'field {c}: {n} stars → {lm}'},
    'mt_lm_ecartee': {'fr': ' (écartée)', 'en': ' (discarded)'},
    'mt_lm_visibles': {'fr': 'Champs à plus de 40° à {h} : {liste}.', 'en': 'Fields higher than 40° at {h}: {liste}.'},
    'mt_lm_aucun_visible': {'fr': 'Aucun champ de l’IMO à plus de 40° à {h}.', 'en': 'No IMO field higher than 40° at '
                                                                                     '{h}.'},
    'mt_lm_err_champ': {'fr': 'Champ inconnu (1 à 30) ou nombre d’étoiles nul.', 'en': 'Unknown field (1 to 30) or no '
                                                                                       'star counted.'},
    'mt_lm_err_saisie': {'fr': 'Comptages illisibles (ex. « 2:12 17:9 18:15 »).', 'en': 'Unreadable counts (e.g. '
                                                                                         '“2:12 17:9 18:15”).'},
    'mt_lm_alerte_saut': {'fr': 'Une valeur tombe sur un saut de plus de 0,3 mag du tableau : écartée (consigne de '
                                'l’IMO).', 'en': 'A value falls on a gap of more than 0.3 mag in the table: discarded '
                                                 '(IMO rule).'},
    'mt_lm_alerte_saut_seul': {'fr': 'Saut de plus de 0,3 mag dans le tableau : valeur peu sûre, à n’employer que faute '
                                     'd’autre.', 'en': 'Gap of more than 0.3 mag in the table: uncertain value, to use '
                                                       'only if there is no other.'},
    'mt_lm_alerte_aberrant': {'fr': 'Un champ s’écarte de plus de 0,5 mag des autres : écarté (hypothèse de Coupole, '
                                    'guide IMO : rejeter la valeur aberrante).',
                              'en': 'One field differs by more than 0.5 mag from the others: discarded (Coupole '
                                    'assumption; IMO guide: reject the outlier).'},
    'mt_lm_alerte_ecart': {'fr': 'Les deux champs diffèrent de plus de 0,5 mag : comptez un troisième champ.',
                           'en': 'The two fields differ by more than 0.5 mag: count a third field.'},
    'mt_lm_alerte_au_dela': {'fr': 'Plus d’étoiles que le tableau n’en prévoit : LM au moins égale à la dernière '
                                   'ligne.', 'en': 'More stars than the table lists: LM at least the last row.'},
    'mt_lm_alerte_un_champ': {'fr': 'Un seul champ : l’IMO en demande deux ou trois.', 'en': 'A single field: the IMO '
                                                                                            'asks for two or three.'},
    # séance IMO
    'mt_onglet_seance': {'fr': 'Séance IMO', 'en': 'IMO session'},
    'mt_onglet_seance_aide': {'fr': 'Les repères dictés pendant la nuit, découpés en intervalles pour le formulaire de '
                                    'l’IMO.', 'en': 'The marks dictated during the night, split into intervals for the '
                                                    'IMO form.'},
    'mt_s_intro': {'fr': 'Un repère à chaque coupure : l’heure, puis ce qui s’est passé DEPUIS le repère précédent '
                         '(pauses, nuages en % du champ, météores par pluie, magnitudes) et la LM mesurée à cet '
                         'instant. Le premier repère marque le début. Les heures avant midi sont celles du lendemain '
                         'matin. Tout est gardé sur cet appareil.',
                   'en': 'One mark at each break: the time, then what happened SINCE the previous mark (breaks, clouds '
                         'in % of the field, meteors per shower, magnitudes) and the LM measured at that moment. The '
                         'first mark is the start. Times before noon belong to the next morning. Everything is kept '
                         'on this device.'},
    'mt_s_heure': {'fr': 'Heure', 'en': 'Time'},
    'mt_s_heure_indice': {'fr': 'HH:MM', 'en': 'HH:MM'},
    'mt_s_pause': {'fr': 'Pause (min)', 'en': 'Break (min)'},
    'mt_s_nuages': {'fr': 'Nuages (%)', 'en': 'Clouds (%)'},
    'mt_s_lm': {'fr': 'LM (vide : inchangée)', 'en': 'LM (empty: unchanged)'},
    'mt_s_comptes': {'fr': 'Météores', 'en': 'Meteors'},
    'mt_s_comptes_aide': {'fr': 'Météores par pluie depuis le repère précédent, ex. « GEM:21 SPO:4 ».',
                          'en': 'Meteors per shower since the previous mark, e.g. “GEM:21 SPO:4”.'},
    'mt_s_comptes_indice': {'fr': 'ex. GEM:21 SPO:4', 'en': 'e.g. GEM:21 SPO:4'},
    'mt_s_mags': {'fr': 'Magnitudes', 'en': 'Magnitudes'},
    'mt_s_mags_aide': {'fr': 'Par pluie, « mag:nombre » (demi-météores permis entre deux magnitudes), ex. « GEM 1:3 '
                             '2:5.5 3:7.5 ; SPO 3:4 ».',
                       'en': 'Per shower, “mag:count” (half meteors allowed between two magnitudes), e.g. “GEM 1:3 '
                             '2:5.5 3:7.5; SPO 3:4”.'},
    'mt_s_mags_indice': {'fr': 'ex. GEM 1:3 2:5.5 ; SPO 3:4', 'en': 'e.g. GEM 1:3 2:5.5; SPO 3:4'},
    'mt_s_ajouter': {'fr': 'Ajouter le repère', 'en': 'Add the mark'},
    'mt_s_ajouter_aide': {'fr': 'Ajoute le repère à la séance (gardée sur cet appareil).',
                          'en': 'Adds the mark to the session (kept on this device).'},
    'mt_s_retirer': {'fr': 'Retirer le dernier', 'en': 'Remove the last one'},
    'mt_s_retirer_aide': {'fr': 'Retire le dernier repère.', 'en': 'Removes the last mark.'},
    'mt_s_vider': {'fr': 'Nouvelle séance', 'en': 'New session'},
    'mt_s_vider_aide': {'fr': 'Efface tous les repères.', 'en': 'Clears all marks.'},
    'mt_s_observateur': {'fr': 'Code observateur IMO', 'en': 'IMO observer code'},
    'mt_s_observateur_aide': {'fr': 'Trois lettres du nom puis deux du prénom (formulaire IMO).',
                              'en': 'Three letters of the surname then two of the first name (IMO form).'},
    'mt_s_calculer': {'fr': 'Intervalles et ZHR', 'en': 'Intervals and ZHR'},
    'mt_s_calculer_aide': {'fr': 'Découpe la séance en intervalles et calcule T_eff, F, LM et le ZHR de chacun.',
                           'en': 'Splits the session into intervals and computes T_eff, F, LM and the ZHR of each.'},
    'mt_s_exporter': {'fr': 'Pour le formulaire (CSV)', 'en': 'For the form (CSV)'},
    'mt_s_exporter_aide': {'fr': 'Enregistre les intervalles dans l’ordre des champs du formulaire en ligne de l’IMO, '
                                 'avec les radiants à la date.', 'en': 'Saves the intervals in the order of the IMO '
                                                                       'online form fields, with the radiants at the '
                                                                       'date.'},
    'mt_s_col_reperes': {'fr': 'Heure;Pause;Nuages;LM;Météores;Magnitudes', 'en': 'Time;Break;Clouds;LM;Meteors;'
                                                                                 'Magnitudes'},
    'mt_s_col_intervalles': {'fr': 'TU;T_eff (h);F;LM;Centre α, δ;N;h rad.;ZHR', 'en': 'UT;T_eff (h);F;LM;Centre α, '
                                                                                         'δ;N;rad. alt;ZHR'},
    'mt_s_regle': {'fr': 'Découpage (hypothèses) : intervalles de 15 min au plus quand la ZHR modèle de la pluie '
                         'principale dépasse la moitié de son maximum (calendrier IMO 2026), 1 h sinon ; coupure si la '
                         'LM change de plus de 0,5. F = 1/(1 − k), k = part du champ masquée ; au-delà de 20 %, le guide '
                         'IMO déconseille l’intervalle.',
                   'en': 'Splitting (assumptions): intervals of 15 min at most when the model ZHR of the main shower '
                         'exceeds half its maximum (IMO 2026 calendar), 1 h otherwise; cut if the LM changes by more '
                         'than 0.5. F = 1/(1 − k), k = obstructed part of the field; beyond 20 %, the IMO guide advises '
                         'against the interval.'},
    'mt_s_err_heure': {'fr': 'Heure illisible : « {texte} » (HH:MM).', 'en': 'Unreadable time: “{texte}” (HH:MM).'},
    'mt_s_err_saisie': {'fr': 'Saisie illisible : « {texte} ».', 'en': 'Unreadable input: “{texte}”.'},
    'mt_s_peu': {'fr': 'Il faut au moins deux repères (début et une coupure).', 'en': 'At least two marks are needed '
                                                                                     '(start and one break).'},
    'mt_s_alerte_k': {'fr': 'plus de 20 % du champ masqué', 'en': 'more than 20 % of the field obstructed'},
    'mt_s_alerte_lm': {'fr': 'LM inconnue', 'en': 'LM unknown'},
    'mt_s_alerte_mags': {'fr': 'magnitudes : total ≠ N ou non entier', 'en': 'magnitudes: total ≠ N or not whole'},
}

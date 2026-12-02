"""Textes FR/EN de la météo des créneaux (Planificateur de parallaxe, Pluies de météores) : module td/meteo.py."""
from __future__ import annotations

TEXTES_METEO = {
    'pl_meteo': {'fr': 'Météo des deux lieux (Open-Meteo)', 'en': 'Weather at both places (Open-Meteo)'},
    'pl_meteo_aide': {'fr': 'Pour chaque créneau, le ciel prévu aux deux lieux à l’heure du créneau : prévision '
                            'jusqu’à 7 jours, probabilité d’un ensemble de scénarios jusqu’à ≈ 15 jours, puis une '
                            'statistique des dix dernières années (pas une prévision). Trois requêtes au plus par lieu '
                            'auprès d’Open-Meteo, gardées une heure ; sans réseau, les créneaux restent les mêmes.',
                      'en': 'For each slot, the sky forecast at both places at the time of the slot: forecast up to '
                            '7 days, probability from an ensemble of scenarios up to ≈ 15 days, then statistics of the '
                            'last ten years (not a forecast). At most three requests per place to Open-Meteo, kept for '
                            'an hour; offline, the slots stay the same.'},
    'pl_col_meteo': {'fr': 'Météo', 'en': 'Weather'},
    'wx_vert': {'fr': 'favorable', 'en': 'good'},
    'wx_orange': {'fr': 'incertaine', 'en': 'doubtful'},
    'wx_rouge': {'fr': 'défavorable', 'en': 'poor'},
    'wx_court_prevision': {'fr': '{mot}', 'en': '{mot}'},
    'wx_court_tendance': {'fr': '{mot} (tendance)', 'en': '{mot} (trend)'},
    'wx_court_ensemble': {'fr': '{mot} : dégagé {p} %', 'en': '{mot}: clear {p} %'},
    'wx_court_climatologie': {'fr': 'statistique : dégagé {p} %', 'en': 'statistics: clear {p} %'},
    'wx_court_indisponible': {'fr': 'indisponible', 'en': 'unavailable'},
    'wx_court_passe': {'fr': '—', 'en': '—'},
    'wx_r_nuages': {'fr': 'nuages bas ou moyens', 'en': 'low or mid clouds'},
    'wx_r_voile': {'fr': 'voile de nuages hauts', 'en': 'veil of high clouds'},
    'wx_r_pluie': {'fr': 'risque de pluie', 'en': 'risk of rain'},
    'wx_r_buee': {'fr': 'risque de buée', 'en': 'risk of dew'},
    'wx_r_vent': {'fr': 'vent', 'en': 'wind'},
    'wx_d_titre': {'fr': 'Météo', 'en': 'Weather'},
    'wx_d_prevision': {'fr': '<b>Prévision</b> Open-Meteo (modèle « best_match »), obtenue le {quand} ; échéance de '
                             'moins de 3 jours.',
                       'en': '<b>Forecast</b> from Open-Meteo (“best_match” model), retrieved on {quand}; lead time '
                             'under 3 days.'},
    'wx_d_tendance': {'fr': '<b>Tendance</b> : prévision Open-Meteo obtenue le {quand}, à 3 à 7 jours d’échéance ; '
                            'à revoir la veille.',
                      'en': '<b>Trend</b>: Open-Meteo forecast retrieved on {quand}, 3 to 7 days ahead; check again '
                            'the day before.'},
    'wx_d_ensemble': {'fr': '<b>Ensemble</b> ECMWF IFS (scénarios du {quand}) : ciel dégagé (nuages sous {s} %) dans '
                            '{p} % des scénarios aux deux lieux à la fois.',
                      'en': '<b>Ensemble</b> ECMWF IFS (scenarios of {quand}): clear sky (clouds under {s} %) in {p} % '
                            'of the scenarios at both places at once.'},
    'wx_d_climatologie': {'fr': '<b>Statistique, pas une prévision</b> : sur les {a} dernières années (réanalyse ERA5), '
                                'à cette date (± 7 jours) et à cette heure (± 1 h), le ciel était dégagé (nuages sous '
                                '{s} %) aux deux lieux à la fois {p} % du temps.',
                          'en': '<b>Statistics, not a forecast</b>: over the last {a} years (ERA5 reanalysis), at this '
                                'date (± 7 days) and time (± 1 h), the sky was clear (clouds under {s} %) at both '
                                'places at once {p} % of the time.'},
    'wx_d_site': {'fr': '{nom} : nuages {n} % (bas {b} %, moyens {m} %, hauts {h} %), précipitation {pl} %, humidité '
                        '{hr} %, point de rosée {td} °C pour {t} °C, vent {v} km·h⁻¹ (rafales {r} km·h⁻¹)',
                  'en': '{nom}: clouds {n} % (low {b} %, mid {m} %, high {h} %), precipitation {pl} %, humidity {hr} %, '
                        'dew point {td} °C for {t} °C, wind {v} km·h⁻¹ (gusts {r} km·h⁻¹)'},
    'wx_d_site_ensemble': {'fr': '{nom} : ciel dégagé dans {p} % des {n} scénarios ; nuages médians {c} %',
                           'en': '{nom}: clear sky in {p} % of the {n} scenarios; median clouds {c} %'},
    'wx_d_site_climatologie': {'fr': '{nom} : ciel dégagé {p} % des {n} heures comparables',
                               'en': '{nom}: clear sky {p} % of the {n} comparable hours'},
    'wx_d_site_indisponible': {'fr': '{nom} : météo indisponible', 'en': '{nom}: weather unavailable'},
    'wx_d_raisons': {'fr': 'En cause : {liste}.', 'en': 'Because of: {liste}.'},
    'wx_d_passe': {'fr': 'Créneau passé : pas de météo.', 'en': 'Past slot: no weather.'},
    'wx_d_indisponible': {'fr': 'Météo indisponible (hors ligne, service injoignable ou réponse incomplète) : le '
                                'créneau reste valable, regardez le ciel vous-même.',
                          'en': 'Weather unavailable (offline, service unreachable or incomplete answer): the slot '
                                'still holds, check the sky yourself.'},
    'wx_d_seuils': {'fr': 'Pastille (choix de Coupole, pas une norme) : rouge si nuages bas ou moyens ≥ 70 % ou pluie '
                          '≥ 50 % ; orange si nuages bas ou moyens ≥ 30 %, nuages hauts ≥ 70 %, pluie ≥ 20 %, '
                          'température à 2 °C du point de rosée ou moins, vent ≥ 30 km·h⁻¹ ou rafales ≥ 50 km·h⁻¹ ; '
                          'ensemble : vert à 60 % de scénarios dégagés, orange à 30 %. Le créneau prend la pire '
                          'pastille des deux lieux.',
                    'en': 'Dot (Coupole’s choice, not a standard): red if low or mid clouds ≥ 70 % or rain ≥ 50 %; '
                          'orange if low or mid clouds ≥ 30 %, high clouds ≥ 70 %, rain ≥ 20 %, temperature within '
                          '2 °C of the dew point, wind ≥ 30 km·h⁻¹ or gusts ≥ 50 km·h⁻¹; ensemble: green from 60 % '
                          'clear scenarios, orange from 30 %. The slot takes the worse dot of the two places.'},
    'wx_attribution': {'fr': 'Météo : <a href="https://open-meteo.com/">Open-Meteo.com</a> (CC BY 4.0 ; modèles des '
                             'services météorologiques nationaux et de l’ECMWF ; ERA5 : Copernicus Climate Change '
                             'Service).',
                       'en': 'Weather: <a href="https://open-meteo.com/">Open-Meteo.com</a> (CC BY 4.0; models from '
                             'national weather services and ECMWF; ERA5: Copernicus Climate Change Service).'},
    'wx_etat_ok': {'fr': 'Météo Open-Meteo du {quand}.', 'en': 'Open-Meteo weather of {quand}.'},
    'wx_etat_statistique': {'fr': 'Météo : statistique seulement (créneaux trop lointains pour une prévision).',
                            'en': 'Weather: statistics only (slots too far ahead for a forecast).'},
    'wx_etat_partielle': {'fr': 'Météo incomplète (une requête a échoué).', 'en': 'Weather incomplete (a request failed).'},
    'wx_etat_indisponible': {'fr': 'Météo indisponible (hors ligne ou service injoignable) : les créneaux restent '
                                   'valables.',
                             'en': 'Weather unavailable (offline or service unreachable): the slots still hold.'},
    # Pluies de météores (une nuit)
    'wx_nuit': {'fr': 'Météo du lieu (Open-Meteo)', 'en': 'Weather at the place (Open-Meteo)'},
    'wx_nuit_aide': {'fr': 'Ciel prévu heure par heure pendant la nuit choisie (prévision, ensemble ou statistique '
                            'selon l’échéance, comme le planificateur de parallaxe).',
                      'en': 'Sky forecast hour by hour during the chosen night (forecast, ensemble or statistics '
                            'depending on lead time, as in the parallax planner).'},
    'wx_d_titre_nuit': {'fr': 'Météo de la nuit noire', 'en': 'Weather during full darkness'},
    'wx_d_prevision_nuit': {'fr': '<b>Prévision</b> Open-Meteo (modèle « best_match »), obtenue le {quand}.',
                            'en': '<b>Forecast</b> from Open-Meteo (“best_match” model), retrieved on {quand}.'},
    'wx_d_tendance_nuit': {'fr': '<b>Tendance</b> (3 à 7 jours) : prévision Open-Meteo obtenue le {quand}, à revoir '
                                 'la veille.',
                           'en': '<b>Trend</b> (3 to 7 days): Open-Meteo forecast retrieved on {quand}, check again the '
                                 'day before.'},
    'wx_d_ensemble_nuit': {'fr': '<b>Ensemble</b> ECMWF IFS (scénarios du {quand}) : part des scénarios au ciel dégagé '
                                 '(nuages sous {s} %).',
                           'en': '<b>Ensemble</b> ECMWF IFS (scenarios of {quand}): share of scenarios with a clear sky '
                                 '(clouds under {s} %).'},
    'wx_d_climatologie_nuit': {'fr': '<b>Statistique, pas une prévision</b> : sur les {a} dernières années (ERA5), à '
                                     'cette date (± 7 jours) et à cette heure (± 1 h), part du temps au ciel dégagé '
                                     '(nuages sous {s} %).',
                               'en': '<b>Statistics, not a forecast</b>: over the last {a} years (ERA5), at this date '
                                     '(± 7 days) and time (± 1 h), share of the time with a clear sky (clouds under '
                                     '{s} %).'},
    'wx_h_prevision': {'fr': '{heure} : {mot} — nuages {n} % (bas {b} %, moyens {m} %, hauts {h} %), pluie {pl} %, '
                             'humidité {hr} %, vent {v} km·h⁻¹',
                       'en': '{heure}: {mot} — clouds {n} % (low {b} %, mid {m} %, high {h} %), rain {pl} %, humidity '
                             '{hr} %, wind {v} km·h⁻¹'},
    'wx_h_ensemble': {'fr': '{heure} : {mot} — ciel dégagé dans {p} % des scénarios',
                      'en': '{heure}: {mot} — clear sky in {p} % of the scenarios'},
    'wx_h_climatologie': {'fr': '{heure} : ciel dégagé {p} % du temps (statistique)',
                          'en': '{heure}: clear sky {p} % of the time (statistics)'},
    'wx_h_indisponible': {'fr': '{heure} : météo indisponible', 'en': '{heure}: weather unavailable'},
    'wx_d_seuils_lieu': {'fr': 'Pastille (choix de Coupole, pas une norme) : rouge si nuages bas ou moyens ≥ 70 % ou '
                               'pluie ≥ 50 % ; orange si nuages bas ou moyens ≥ 30 %, nuages hauts ≥ 70 %, pluie '
                               '≥ 20 %, température à 2 °C du point de rosée ou moins, vent ≥ 30 km·h⁻¹ ou rafales '
                               '≥ 50 km·h⁻¹ ; ensemble : vert à 60 % de scénarios dégagés, orange à 30 %.',
                         'en': 'Dot (Coupole’s choice, not a standard): red if low or mid clouds ≥ 70 % or rain ≥ 50 %; '
                               'orange if low or mid clouds ≥ 30 %, high clouds ≥ 70 %, rain ≥ 20 %, temperature within '
                               '2 °C of the dew point, wind ≥ 30 km·h⁻¹ or gusts ≥ 50 km·h⁻¹; ensemble: green from 60 % '
                               'clear scenarios, orange from 30 %.'},
    'wx_nuit_en_cours': {'fr': 'Météo en cours…', 'en': 'Fetching the weather…'},
    # ligne de commande
    'pl_cli_sans_meteo': {'fr': 'Ne pas demander la météo (aucune requête à Open-Meteo)',
                          'en': 'Do not fetch the weather (no request to Open-Meteo)'},
    'pl_cli_meteo': {'fr': '    météo : {texte}', 'en': '    weather: {texte}'},
}

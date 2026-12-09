# PROGRESSION — Coupole

État d'avancement, tenu à jour pendant le développement (reprise possible).

## 2026-10-08 — démarrage
- [x] Lecture complète de dossier du traitement de référence (scripts d'origine) (README, Inventaire.pdf, scripts, TEST.md, index).
- [x] Lecture du kit (`_kit_windows`), de MountMonitor (multiplateforme, i18n), de `collecte.php`.
- [x] Nom choisi : **Coupole** (PyPI : libre ; GitHub : seulement des dépôts personnels sans étoile, aucun logiciel d'astronomie connu).
- [x] Service TAP direct vérifié : `http://tap-ufe.obspm.fr/tap/sync`, `SELECT COUNT(*) FROM ivoa.obscore` = 7 989.
- [ ] Cœur, modules, GUI, CLI, tests, paquets, manuels.

## 2026-10-08 — cœur et module Banque OHP opérationnels
- Inventaire par TAP direct (une requête ADQL, 1,6 s) ; instantané livré `coupole/modules/ohp/data/inventaire.json.gz`
  (7 989 lignes). Enrichissement **identique** à `cibles.charger()` sur les 7 989 images (nuit, objet, catégorie,
  doublons, dates partagées, plein jour) — y compris avec la nuit et le plein jour recalculés d'après le site
  (midi local, hauteur du Soleil à l'OHP).
- **Essai réel** (serveur de l'Observatoire, 109 Mo) : (914) Palisana (16 lignes dont 6 doublons) + IRIS M16 OIII
  (UInt16) + IRIS NGC 5866 z (Float32, CTYPE -SIP sans coefficients), ASTAP CLI 2026.09.01 + D80 :
  12 converties, 6 doublons, 10 confirmées + 2 validées, 3 lots, 14 s.
  Comparaison au traitement de référence (`outils/comparer_reference.py`, 12 XISF relus sur la copie du NAS) :
  **pixels identiques bit à bit (12/12), mêmes en-têtes** (hors nom du programme), mêmes statuts, mêmes
  destinations, mêmes lots → « aucun écart ».

## 2026-10-08 — distribution
- `install.sh` testé dans `python:3.12-slim` (installation complète, lanceurs, entrée de menu, `coupole ohp inventaire`)
  et dans `debian:bookworm-slim` sans Python (message FR et EN, code 1) et avec Python sans `venv` (message, code 1).
- `install.ps1` : syntaxe validée par PowerShell 7 (conteneur `mcr.microsoft.com/powershell`) ; enregistré en UTF-8
  avec BOM (PowerShell 5.1) ; **non exécuté sous Windows** (raccourcis par WScript.Shell).
- Suite de tests sous Python 3.10 (`python:3.10-slim`) : 105 réussis, 7 sautés (traitement de référence absent).
- Paquet Linux autonome construit localement (`build_unix.py`, CPython 3.12.14 python-build-standalone) :
  327 Mo dépliés, archive 197 Mo, archive applicative 1,1 Mo ; `Coupole.sh --version`, catalogue, et traitement réel
  de (914) Palisana sans ASTAP (10 converties, 10 validées) depuis le paquet.
  Défaut trouvé et corrigé : le paquet s'annonçait en 0.0.0 (VERSION ignoré faute de kit.json) → détection par
  `lancer.py`/`pyproject.toml`, et test `test_version_unique`.

## 2026-10-08 — performance mesurée (`outils/mesures.py`, processeur à 6 cœurs, NVMe)
| Mesure | Résultat |
|---|---|
| `coupole --version` (ligne de commande) | 0,10 à 0,20 s |
| Fenêtre affichée | 0,36 à 0,49 s |
| Inventaire chargé (fil de fond, fenêtre déjà utilisable) | 3,1 s au tout premier lancement (hauteur du Soleil de 7 989 poses par astropy), puis 0,64 à 0,69 s (cache) |
| Mémoire de pointe d'une conversion T120 1024² float64 | 144 Mo (processus), +80 Mo par rapport aux imports |
| Mémoire de pointe d'une conversion IRIS 4096² float32 | 600 Mo avant optimisation du contrôle de précision : 855 Mo ; contrôle pixel à pixel désormais par blocs de lignes → réserve de 500 Mo par conversion dans le plan de parallélisme |
| Interface pendant 3 téléchargements simultanés (serveur local, 28 Mo/s) | minuteur de 20 ms : 123 battements, écart maximal 20,8 ms, moyen 20,0 ms → aucune saccade |
| Essai réel 18 poses (Palisana + 2 IRIS), 3 téléchargements, 5 conversions, ASTAP | 14 s de bout en bout ; débit plafonné à 8 Mo/s par défaut |

## 2026-10-08 — module « Qualité des images » (facultatif, SEP + numpy)
Validation sur images synthétiques (`tests/synthetique.py`, étoiles intégrées sur le pixel) — 14 tests :
- FWHM : ajustement d'un Moffat elliptique à β libre (Levenberg-Marquardt en numpy, départ par moments adaptatifs).
  Écart à la valeur injectée ≤ 0,4 % pour des profils gaussiens et Moffat β = 3 de 2,5 à 8 px (tolérance des tests : 2 %).
  Des moments gaussiens seuls surestimaient de 13 à 17 % la FWHM d'un Moffat β = 3 → méthode remplacée.
  Premier essai d'ajustement : ellipticité fausse (θ sans gradient au départ circulaire) → départ par les moments.
- Ellipticité injectée 0,10 / 0,25 → ± 0,02 ; fond à 0,5 % ; bruit à 5 % ; gradient linéaire et vignetage radial
  retrouvés ; carte 3 × 3 ordonnée pour une FWHM qui varie de 3 à 6 px sur le champ ; 5 étoiles saturées → 5 ;
  traînée de 300 px → 1, aucune sur une image sans traînée ; RSN absent sans gain, présent avec EGAIN.
- Retiré (non validable ici) : mag/arcsec² (pas de point zéro), « donuts » de poussière.
Images réelles : 14 images IRIS (12 nuits de 2021 à 2026 + 2 de l'essai, FWHM de 2,4 à 11,3 px, bonnes et mauvaises
nuits) comparées à la FWHM écrite par PinPoint dans l'en-tête : corrélation r = 0,974 (SageMath), rapport médian 1,046
(0,85 à 1,16) — accord d'ordre et de rang, écart attribuable à des estimateurs différents (méthode de PinPoint non
décrite dans les en-têtes). T120 (914) Palisana : FWHM 2,0 à 2,6″, cohérente avec le seeing du site.

## 2026-10-08 — documentation
- Manuels LaTeX au format maison (préambule dérivé de préambule LaTeX maison) :
  `docs/manuel/manuel_fr.pdf` (27 p.) et `manuel_en.pdf` (25 p.), captures FR et EN, tableaux des commandes
  générés depuis les vrais analyseurs (`outils/tables_cli.py`), compilés par `docs/manuel/compiler.sh` (deux passes,
  temporaires supprimés), copiés dans `coupole/docs/` (menu Aide > Manuel, `coupole manuel`).
- README bilingue, CONTRIBUTING (écrire un module, ajouter un format), CHANGELOG.md (FR) et CHANGELOG.en.md.

## 2026-10-08 — état à la fin de la session
- Paquet Linux final reconstruit (avec SEP) : `Coupole-0.1.0-linux.tar.gz` (202 Mo) et `coupole-app-0.1.0.zip`
  (4,4 Mo, manuels compris) à la racine du dépôt (ignorés par git). **Mise à jour automatique essayée en vrai** sur
  une copie du paquet annoncée en 0.0.9 : archive appliquée, l'application repart en 0.1.0.
- Suite de tests : 129 réussis, 1 sauté (essai réseau, activé par `COUPOLE_TEST_RESEAU=1`) ; sous Python 3.10 aussi.
- `collecte.php` : **non modifié** — il accepte déjà toute application dont l'en-tête X-App suit
  `nom/version` (« coupole/0.1.0 ») et range ses rapports dans `rapports/coupole/` ; les genres envoyés par Coupole
  (installation, demarrage, plantage, crash_natif, gel, manuel) sont ceux qu'il connaît.

### Reste à faire pour publier
1. Créer le dépôt **public** `ARP273-ROSE/coupole` (nom en place dans `kit.json`, `coupole/donnees/sources.json`,
   `pyproject.toml`) et pousser ; la mise à jour automatique et le fichier de sources distant en dépendent.
2. Poser le tag `v0.1.0` : le workflow `release.yml` construit Windows (Python embarqué + Inno Setup), macOS (arm64,
   x86_64) et Linux (x86_64, arm64) et publie la Release.
3. Essayer réellement sous Windows (installeur, `install.bat`/`install.ps1`, raccourcis) et sous macOS (bundle, dmg) :
   non testés ici. Carte graphique NVIDIA/CuPy : non testée (pas de carte NVIDIA sur le NAS).
4. Sites partenaires (Madagascar, Australie côte ouest « ZATCO » d'après la transcription, Yunnan) : à ajouter quand
   leurs coordonnées seront connues de source sûre.
5. Formats réels des radio-antennes de Meudon et de Pologne : ajouter un lecteur quand un fichier exemple sera
   disponible (architecture et documentation en place).

## 2026-10-08 — fiche en ligne (SIMBAD, JPL) et module Cosmologie
### Vérification du calculateur « cosmologie-redshift » (avant intégration, dépôt non modifié)
- Code relu : `cosmo_core.py` (make_cosmology, grandeurs, incertitudes avec terme croisé, SH0ES, courbes), parties
  calculatoires de la GUI et de la console.
- Comparé sur 30 valeurs de z (0, 10⁻⁸ … 1100) × Ωk ∈ {−0,05, −0,01, 0, 0,01, 0,05} à (i) astropy construit
  indépendamment et (ii) une intégration SageMath 10.10 (mpmath 18 chiffres, Fermi-Dirac exacte des neutrinos,
  constantes CODATA, sans astropy) : `outils/verif_cosmo/`.
- Résultat : **aucun écart > 1e-4, aucun bug**. Distances ≤ 2,8e-6, âges et E(z) ≤ 1,8e-5 (ajustement de Komatsu
  des neutrinos dans astropy : contre une référence Sage qui l'emploie aussi, ≤ 1e-9). Constantes en dur (t₀,
  D_H, horizons des particules et des événements, z et valeur du maximum de D_A) ≤ 4,3e-6.
- Remarques (pas des bugs) : ρ(H₀, Ωm) = −0,9763 vient de σ(ω_c) et σ(ω_b) ajoutées en quadrature ; avec la valeur
  publiée σ(Ωm h²) = 0,00087, Sage donne ρ = −0,9863 (σ(D_C) à z = 1 : 0,311 % → 0,304 %). Ωk ≠ 0 bâtit Ωm = 0,31110
  exactement alors que Planck18 a 0,3110997 : saut de ~1e-6 entre Ωk = 0 et Ωk ≠ 0, négligeable.
- Trouvé en passant : `astropy.cosmology.comoving_volume` perd tous ses chiffres à z ≲ 1e-6 en univers courbe
  (volume ×50 à ×250, voire négatif) ; le calculateur ne calcule pas de volume, Coupole emploie un développement.

### Fait
- Cœur : `core/simbad.py` (client repris du calculateur + fiche détaillée en un appel sim-script), `core/enligne.py`
  (SIMBAD, Sesame, JPL SBDB ; cache daté 30 j, politesse 1 req/s/service, repli hors ligne, réglage
  `services_en_ligne`), `reseau.lire_texte`, adresses dans `sources.json` (version 2 ; domaine caltech.edu ajouté
  pour NED), `gui/fiche.py` (widget réutilisable), `FenetrePrincipale.ouvrir_module()`.
- Banque OHP : onglet et bouton « Fiche en ligne » (requête seulement onglet affiché, 0,6 s d'attente).
- Module `cosmo` : calcul (noyau du calculateur + volume, μ, kpc/″, jeux Planck 2015/WMAP 9/manuel/perso), GUI
  (tableau, courbes `gui/trace.TraceCourbes`, exemples, SIMBAD, export CSV), CLI `coupole cosmo`, aide F1.
- Dépendance ajoutée : scipy (astropy.cosmology en a besoin pour intégrer).
- Tests : `test_cosmo.py` (valeurs Sage figées dans `tests/cosmo_reference_sage.json`, 11 jeux), `test_enligne.py`
  (réponses simulées ; essai réel M27, NGC 6888, (3) Juno, Pluton avec `COUPOLE_TEST_RESEAU=1` : réussi),
  tests d'interface (module Cosmologie, fiche → Cosmologie).
- Captures FR/EN (`fiche_*.png`, `module_cosmo_*.png`, autres régénérées), manuels FR/EN complétés et recompilés.

## 2026-10-08 — audit complet et nouvelles fonctions (rapport : `docs/AUDIT_2026-10.md`)
Huit axes audités, constats avec fichier:ligne, gravité, correction et test ; puis chaîne complète mesurée et quatre
fonctions ajoutées (tout télécharger, rangement/réorganisation, journal, nouveautés).
- **Performance** : fenêtre affichée **1,51 → 0,42 s** (astropy/scipy/sep plus jamais chargés avant l'affichage :
  Cosmologie calculait dans le fil graphique à la construction, Qualité importait sep, la carte du ciel calculait
  l'écliptique au premier paint) ; mémoire de pointe IRIS 4096² **573 → 365 Mo** (vues sur la référence float64 qui
  empêchaient sa libération, hachage sans copie, memmap, XISF sans copies intermédiaires) ; une requête HTTP par
  image au lieu de deux ; progression agrégée à 10 Hz (3 073 → 251 événements).
- **Chaîne complète** (`outils/pipeline.py`, serveur local) : 24 images de 8 Mo à 8 Mo/s en **24,5 s = durée du
  téléchargement seul** (recouvrement complet) ; sans plafond 86 Mo/s de FITS convertis sur 5 processus
  (0,13 s/image) → le débit est borné par le réseau, pas par le CPU ni une sérialisation.
- **Parallélisme** : bridage manuel borné par la mémoire ; annulation qui termine les processus et ASTAP (Popen
  scruté) ; `BrokenProcessPool` : KeyError corrigé (le pilote plantait après un plantage de processus) ; pause ;
  fermeture : `arreter_tout()` lève et attend tous les fils, pools, QThread.
- **Robustesse** : `lire_json_protege` (réglages corrompus mis de côté), `ecrire_atomique` partout, bornes FITS/XISF,
  `Tache(parent=…).quand_fini()` (rien vers un widget détruit, exception de slot jamais fatale), vigie de gel et
  faulthandler **testés** (gel simulé détecté, SIGSEGV relevé).
- 🔴 **Bug trouvé** : logique des doublons de pixels inversée (`pilote._enregistrer`).
- **Sécurité** : HTTPS obligatoire (sources distant, collecte), `verifier_archive` (zip slip robuste, symlinks,
  bombe), rapports ≤ 64 ko + nom de machine masqué, noms réservés Windows, aucun écrasement au rangement,
  `release.yml` corrigé (importait `reporting`/`updater`), pip-audit propre.
- **Multiplateforme** : console cp1252 (`reconfigure(errors='replace')`), locales Windows, rôles de menu macOS,
  chemins > 250 car. ; tests à 150 % et 200 % ; Python 3.10 et 3.12.
- **Bilinguisme** : test de fuite de langue (aucune fuite réelle) ; 165 clés ajoutées.
- **Cosmologie** : combos dimensionnés au contenu (`ajuster_combo`), courbes sous le tableau sous 1500 px.
- **Nouvelles fonctions** : `ohp tout` (estimation volume/temps/place avant confirmation, dossier proposé par OS,
  reprise, pause, rapport), `JOURNAL.txt` bilingue horodaté, `ohp reorganiser` (déplacement sans écrasement),
  `ohp nouveautes` + bandeau au démarrage (fréquence réglable, jamais de téléchargement sans accord).
- Tests : **185 → 232** (3.12, exit 0), 226 sous 3.10 ; manuels FR/EN recompilés, captures régénérées.


## 2026-10-08 — suite de l'audit : § 10 « Proposé, non appliqué » tranché
Consigne : « fais au mieux » → appliquer ce qui apporte un gain réel sans risque, laisser le reste en l'expliquant.
- **Appliqué — proposition 2** (cache de la hauteur du Soleil) : `core/temps.py::hauteurs_soleil_cachees` — cache par
  (site arrondi, minute UTC), dict ordonné borné à 4 096 entrées + verrou (un cache par processus de conversion suffit,
  le `spawn` les isole) ; les deux hauteurs du contrôle « heure locale écrite par erreur » (heure lue, heure corrigée)
  partent en **un seul** appel astropy (le coût est par appel, pas par instant). Mesure dans `python:3.12-slim`
  (`mesure_soleil.py`, 60 poses de 20 s = 3 par minute) : **13,2 → 2,5 ms de CPU par pose** (−81 %) ; image isolée
  (profil `outils/pipeline.py`, conversion seule) : `soupcon_heure_locale` **33 → 13 ms**. Chaîne complète 24 images
  sans plafond : 2,28 → 2,31 s (inchangée, bornée par le réseau/les processus, comme annoncé). Deux instants d'une même
  minute reçoivent la valeur du premier calculé (≤ 0,25° d'écart) : sans effet sur des seuils à 0° et −12°.
  Tests : `test_cache_hauteur_du_soleil_par_minute` (même minute → un seul calcul, identique au calcul direct à 1e-9 ;
  minute suivante et autre site → nouveaux calculs), `test_cache_hauteur_du_soleil_entre_fils` (8 fils simultanés).
- **Appliqué — proposition 5** (ASTAP orphelin sous Windows) : `core/processus.py::confiner_descendance()` — chaque
  processus de conversion se place lui-même (initializer du pool) dans un job object `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`
  dont il détient le seul descripteur (`ctypes`, kernel32 : `CreateJobObjectW`, `SetInformationJobObject`,
  `AssignProcessToJobObject(GetCurrentProcess())`). Ses enfants (ASTAP) héritent du job ; quand le pilote le termine
  (`TerminateProcess`), ou s'il plante, le système ferme le descripteur → le job se ferme → ASTAP est tué à l'instant.
  Aucun PID à suivre côté pilote. Linux/macOS : inchangés (SIGTERM → `astap.tuer_en_cours`). Échec de l'API : journal
  technique, comportement d'avant. Tests Windows seulement (`tests/test_processus.py`, `skipif`) : parent confiné tué →
  l'enfant `ping -n 60` meurt ; **témoin** sans confinement → l'enfant survit (le test mesure bien le défaut corrigé).
- **Appliqué — proposition 4** (place juste) : `selection.fenetre_adaptee(est, conv, dl, libre)` — fenêtre nominale
  2 × conversions + téléchargements, réduite à `(libre − sortie) // (2 × plus gros)` quand la place manque, jamais sous
  conversions + 1 ; `place_necessaire(…, libre)` suit la fenêtre réduite, donc CLI (`ohp estimer`, `ohp telecharger`,
  `ohp tout`) et GUI acceptent ce qu'ils refusaient quand seule la réserve de fenêtre manquait. Le pilote recalcule la
  fenêtre au lancement sur la place réelle (`Traitement._fenetre`), signale la réduction (événement `fenetre` → journal
  de l'interface, ligne `jrn_fenetre_reduite` dans JOURNAL.txt, message `ohp_fenetre_reduite` en CLI). Tests :
  `test_fenetre_reduite_a_la_place_libre` (bornes), `test_pilote_reduit_la_fenetre_quand_la_place_est_juste` (place
  simulée : fenêtre 3 au lieu de 6, six images traitées, journal bilingue), témoin place large.
- **Non appliqué — proposition 1** (connexions HTTP persistantes) : gain < 1 % au plafond de 8 Mo/s (une image de 8 Mo
  dure 1 s, l'établissement TCP quelques ms) contre une gestion des connexions mortes à écrire ; à revoir seulement si
  le plafond est relevé bien au-delà.
- **Non appliqué — proposition 3** (`MEMOIRE_PAR_CONVERSION_MO` 500 → 400) : 365 Mo mesurés, mais ASTAP ajoute son
  propre processus à côté de chaque conversion ; une conversion de plus sur une machine à 4 Go ne vaut pas un risque
  d'échange ou d'OOM. Gardé à 500.
- Manuels FR/EN : phrase du pipeline (fenêtre réduite si la place est juste ; arrêt d'ASTAP par signal / job object)
  et recompilés ; CHANGELOG FR/EN ; `docs/AUDIT_2026-10.md` § 10 annoté.
- Tests dans `python:3.12-slim` (copie du dépôt sans `build/`, `pip install ".[test]"`, `QT_QPA_PLATFORM=offscreen`) :
  **232 réussis, 10 sautés, code de sortie 0** (les 2 tests du job object ne tournent que sous Windows : CI).
- Première CI (6 jobs) : Windows 3.10 vert (job object validé en vrai : enfant tué avec le parent confiné, témoin qui
  survit sans confinement) ; **deux défauts attrapés** — (i) le cache calculait hors du verrou : deux fils qui ratent
  le cache en même temps calculaient chacun à son propre instant et obtenaient des valeurs différentes pour la même
  minute → calcul **sous le verrou** (un seul calcul, même valeur pour tous) ; (ii) `test_interface_reactive` : hoquet
  de 0,69 s du serveur Windows partagé contre un seuil de 0,5 s → seuil porté à 1 s (un vrai gel durerait les 1,5 s du
  travail). Deuxième CI : 5 verts, Windows 3.10 rouge sur `test_pause_suspend_puis_reprend` (délai fixe de 1,5 s
  avant de chercher l'événement « pause » : trop court pour le démarrage du pilote sur ce serveur) → attente scrutée
  de l'événement (≤ 20 s) puis contrôle qu'en pause rien n'avance. Troisième CI : 6 jobs verts.

## 2026-10-09 — version 0.1.1 : paquet .deb, Release unique, retours d'utilisateur sur la 0.1.0
- **Release v0.1.0** publiée par la CI (6 actifs : Setup Windows, 2 dmg, 2 tar.gz, zip applicatif).
- **Paquet Debian/Ubuntu** : `build_deb.py` (Python + `dpkg-deb --root-owner-group`, sans root) à partir de
  `dist/Coupole/` : `/opt/coupole/{python,app}` + `.pyc` précompilés (`unchecked-hash`, /opt n'étant pas inscriptible),
  `/usr/bin/coupole`, `.desktop` (Name[fr], Keywords, StartupWMClass), icônes hicolor 16→512 + SVG, `copyright` DEP-5
  GPL-3+, `changelog.gz`, page de manuel, postinst/postrm (update-desktop-database, gtk-update-icon-cache, sans échec),
  marqueur `app/installation_systeme.json` lu par `core/maj.py`. Dépendances établies par `ldd` sur les .so de Qt 6.11
  et de CPython (ICU embarqué, OpenSSL statique) avec alternatives `t64` (Ubuntu 24.04 / Debian 13).
- **Mise à jour** : `maj.type_installation()` → `deb` / `systeme` (dossier non inscriptible) / `paquet` / `pip` ;
  `verifier()` retient le `.deb` de l'architecture (nom stable d'abord) ; `consigne_systeme()` donne URL + commande
  apt ; `appliquer()` refuse hors paquet autonome ; GUI : bouton « Télécharger le paquet ». Tests (4).
- **Paquets allégés** : `install_only_stripped` de python-build-standalone (libpython 219 Mo + binaire 102 Mo de
  symboles !), Tcl/Tk, include, share, pip, scripts de bin/, données de test, FFmpeg, eglfs, greffons Qt orphelins
  (Qt3D, Qml, WebView…) retirés : tar.gz 229 → 137 Mo ; `.deb` 106 Mo (xz), 4 089 fichiers, 2 501 .pyc.
- **Essais réels du .deb** (`<dossier de travail>/coupole_deb_test/`) : ubuntu:22.04 et ubuntu:24.04 nus, `apt-get
  install ./coupole-linux-amd64.deb` (71 paquets tirés), `ldd` sur tous les .so (ne manquent que libgtk-3 / libcups des
  greffons facultatifs, en Recommends), `coupole --version`, `--help` FR et EN, `ohp inventaire` et `catalogue` **hors
  ligne** (`--network none`), GUI offscreen capturée, `coupole maj` (version simulée 0.0.9), `apt-get remove` : aucun
  reste hors `~/.config`. lintian (debian:bookworm) : seule erreur `dir-or-file-in-opt` (voulu), avertissements résiduels
  sur des fichiers de la bibliothèque standard (shebang sans bit x) et `hardening-no-pie` de l’interpréteur amont.
- **Thème sombre par défaut** + menu Affichage > Apparence (Ctrl+Maj+D) ; `conftest` applique le défaut ; captures
  régénérées en sombre (`outils/captures.py` suit `config.DEFAUTS`).
- **Banque OHP — possession** : `modules/ohp/possession.py` (lecture seule de `etat.sqlite`, URI `mode=ro`, jamais
  d'exception), `gui/pastilles.py` (icônes dessinées, couleurs `statut_*` du thème, contraste ≥ 4,5 testé),
  `gui/modele.py` : styles par ligne (couleur, icônes, bulles), `Progression` + `DelegueProgression` (mini-barre) ;
  filtre « À télécharger seulement », estimation des manquantes, légende, colonne « complet » des lots (clé objet /
  télescope / filtre / nuit si mobile, champs d'un objet fixe comptés ensemble) ; CLI `ohp inventaire --manquantes
  [--json]`, colonnes `possedee`/`statut_local`/`fichier_local` dans `ohp images --csv`. Tests (5 + GUI dans les 2 thèmes).
- **Cosmologie** : curseur log (0,001 → 1100, 1000 pas/décade, CURSEUR_MAX = 6041), repères dessinés sous le curseur
  (`ReperesCurseur`, géométrie du style), `calcul.courbes()` rend toutes les GRANDEURS, `calcul.interpoler()` (log-log),
  tableau mis à jour pendant le glissement, calcul exact au relâchement, synchro champ ↔ curseur, flèches = 10 pas.
  **Cause du non-redimensionnement** : sous 1500 px, le tableau réclamait toutes ses lignes (min 460 px) → panneau plus
  haut que la zone défilante → le splitter restait à sa hauteur de consigne et les courbes à leur minimum (220 px).
  Correction : `_disposer()` lit la hauteur du viewport de la QScrollArea, donne 55 % de la place visible aux courbes
  et le reste au tableau (qui défile). Tests : curseur (interpolation ≈ exact à 2e-3, exact à 1e-6 au relâchement),
  1024 → 1800 px (largeur + paint), 600 → 1000 px (hauteur).
- **Carte OSM nette** : `CarteMonde._zoom_tuiles()` → à DPR ≥ 1,5, tuiles z+1 dessinées à demi-taille (4 par tuile
  logique), `SmoothPixmapTransform`. Test : DPR simulé → clés z+1 demandées au cache, 4× plus de tuiles. Captures
  réelles 1× / 2× (`QT_SCALE_FACTOR=2`) : `<dossier de travail>/coupole_carte_dpr/carte_{1x,2x}.png`.
- **Qualité des images** — profil sur 50 XISF T120 réels (`/srv/banque/OHP_DU_ECU`, lecture seule) :
  **1,21 s/image** (lecture 0,06 s, analyse 1,15 s dont 80 % dans `_moffat`, 134 étoiles ajustées/image) ; bug trouvé :
  `OverflowError` dans `math.exp` sur une étoile réelle (pas LM aberrant) → bornes sur ln α et ln β + `try/except`
  par étoile. Optimisations : modèle vectorisé sur les 9 sous-points (`_moffat9`) → 0,44 s ; jacobien analytique
  (`_moffat9_jacobien`, vérifié contre les différences finies à 1e-5) → **0,33 s/image** ; 120 étoiles par image.
  Aucun O(n²) ni relecture du dossier par image (un seul `os.walk`). Nouveau `modules/qualite/moteur.py` :
  `ProcessPoolExecutor` spawn dimensionné par `parallele.planifier` (≤ 3 lecteurs si partage : `est_reseau` via
  /proc/mounts, `mount`, `GetDriveTypeW`), fenêtre 2×n (lecture recouverte), annulation par terminaison des processus,
  progression ≤ 10 Hz avec ETA et débit, CSV atomique après chaque image, cache `qualite.sqlite` (chemin, taille,
  mtime), `echantillon()` (première, dernière, milieu…), `planifier()` + `estimer_duree()` (3 images), GUI avec
  dialogue « gros dossier », CLI `--echantillon/--tout/--processus`. Tests sur 300 XISF synthétiques (6 lots) :
  complet, cache (0 refait), annulation < 30 s + reprise, échantillon, ETA décroissant, image illisible, CLI.
- **Ma machine** : ligne GPU reformulée (rien à installer), CuPy seulement en info-bulle + CONTRIBUTING.
- **Release unique** : job `nettoyer` de `release.yml` (vérifie les 10 actifs attendus, puis `gh release delete
  --cleanup-tag` des précédentes et suppression des artefacts) ; permissions `actions: write`. Après la 0.1.1 :
  suppression manuelle de v0.1.0 et de ses artefacts.
- Manuels FR/EN recompilés (34 p. chacun), CHANGELOG FR/EN 0.1.1, README, CONTRIBUTING.
- **v0.1.1 publiée** (run 37865797635, 8 jobs verts dont `nettoyer`) : 10 actifs, v0.1.0 et son tag supprimés par
  le job, 0 artefact restant. Essai de `coupole maj` (version simulée 0.0.9) dans ubuntu:24.04 nu : « aucune version »
  alors que la Release existe → **HTTPS impossible sans `ca-certificates`** (OpenSSL statique de CPython, autorités lues
  dans /etc/ssl/certs). → **0.1.2** : `ca-certificates` dans Depends, contrôle TLS dans l'essai du paquet de
  `release.yml`.
- **0.1.2 → 0.1.3** : le run de release v0.1.2 a échoué sur une apostrophe dans un commentaire de la chaîne bash de
  l'essai du `.deb` (`release.yml`) ; tag v0.1.2 retiré (aucune Release n'existait), correction, **v0.1.3** posé.
- 🔴 **BLOQUÉ PAR GITHUB (facturation)** : le run de release v0.1.3 (37868026954) et sa relance n'ont pas démarré :
  « The job was not started because recent account payments have failed or your spending limit needs to be
  increased » — minutes Actions du dépôt **privé** épuisées (macOS ×10, Windows ×2 ; 6 runs de tests + 3 de release
  dans la journée). **À faire par le mainteneur** : Settings > Billing & plans (relever la limite de dépense ou corriger le
  paiement), **ou rendre le dépôt public** (Actions gratuites, et de toute façon indispensable à la mise à jour
  automatique : l'API `releases/latest` répond 404 tant que le dépôt est privé — vérifié depuis l'interpréteur
  embarqué). Puis : `gh run rerun 37868026954` (ou `git push --delete origin v0.1.3 ; git push origin v0.1.3`).
  En attendant, **la Release v0.1.1 reste en ligne et complète** (10 actifs dont les deux `.deb`) ; son `.deb` ne
  déclare pas `ca-certificates` (installer `sudo apt install ca-certificates` à part sur un système minimal).
- Essais locaux du `.deb` 0.1.2 (avec `ca-certificates`) dans ubuntu:24.04 nu : installation, `coupole --version`,
  HTTPS OK (SIMBAD 200), désinstallation propre. Captures et profils : `<dossier de travail>/coupole_deb_test/`
  (`gui_ubuntu_22_04.png`, `gui_ubuntu_24_04.png`) et `<dossier de travail>/coupole_carte_dpr/`.

## 2026-10-09 — version 0.1.4 : second audit, usage réel à pleine échelle (rapport : `docs/AUDIT2_2026-10.md`)
Demande d'un utilisateur : le premier audit avait raté le module Qualité (image par image sur la banque entière) ; trouver
**tous** les défauts de ce genre. Méthode : chaque fonction qui peut durer chronométrée sur la banque réelle
(`/srv/banque/OHP_DU_ECU`, 7 625 XISF, lecture seule ; `_traitement` et index copiés dans
`<dossier de travail>/coupole_audit2/`), sur un **partage réseau simulé** (FUSE, 2 ms par opération,
`outils/audit2/partage_simule.py`, conteneur avec `/dev/fuse`), et pour l'interface à **10 × la banque** (79 890
lignes) ; avant/après avec le code de 0.1.3 (`git archive 794092c`) dans le même conteneur.
- **33 constats, tous corrigés** (13 🔴, 13 🟠, 7 🟡). Les 5 plus coûteux :
  1. rangement final (à chaque session, même pour une image) sur partage : **60,7 s → 1,5 s** (un `stat` par
     fichier, parcours complet, 682 LOT.txt réécrits ; désormais seulement ce qui a changé) ;
  2. Qualité, relancer sur la banque déjà mesurée par un partage : **72 s → 2 s** (2–3 parcours, un `stat` + une
     requête par image et par passe ; QUALITE.csv réécrit après chaque image = O(n²)) ;
  3. tri / re-remplissage des tables : `lessThan` Python n·log n — 80 000 images **4,2 s → 0,16 s**, re-remplir trié
     **6,9 s → 0,3 s** ; table des images paresseuse ; en-tête Qt qui parcourait toutes les lignes à chaque dessin
     après « tout sélectionner » (0,77 s → 0,02 s, trouvé avec gdb, rendu identique au pixel) ;
  4. Réorganiser : O(n²) (61 M comparaisons) + séquentiel, sans progression ni arrêt : **243 s → 57 s** (borné par les
     disques), progression et Arrêter ajoutés ;
  5. base d'état : 3 validations SQLite par image (77 ms chacune sur partage) → groupées (1 s) ; chaîne de 48 images
     vers le partage **20,3 → 4,9 s** ; doublons de début de session 12,5 → 0,06 s.
- Autres : thème (1 s → 0,02 s ; 7,4 s à ×10), lots / estimation / possession / ciel en fond, carte du ciel (survol
  14 → 0,1 ms), tuiles (budget 30 ms, LRU), tracé (survol 30 → 1 ms), médoïdes et groupement des champs en numpy
  (résultats identiques), nouveautés en lecture seule, **bug** de tri textuel de la table Qualité.
- Tests : `tests/test_echelle.py` (21 tests : budgets tolérants à 80 000 lignes, compteurs exacts d'écritures, de
  validations, de lectures) ; tests d'interface adaptés (anti-rebond, calculs en fond). Validation locale (copie du
  dépôt sans `build/` ni `dist/`, `pip install ".[test]"`, offscreen) : **python:3.12-slim 278 réussis, 11 sautés,
  code 0 ; python:3.10-slim 278 réussis, 11 sautés, code 0** ; `test_adaptatif` + `test_gui_robustesse` +
  `test_echelle` à `QT_SCALE_FACTOR=1.5` et `2` : 36 réussis, code 0 (sous 3.12 et 3.10). CI GitHub non utilisée
  pour cette version (minutes du dépôt privé épuisées) ; *correction 0.1.7 : depuis le passage du dépôt en
  public, la CI `tests.yml` (Linux, Windows, macOS × 3.10, 3.12) tourne à chaque poussée sur `main` (6/6 depuis le
  commit `94b34be`).*
- Manuels FR/EN : traitement sur partage, réorganiser (progression, Arrêter), Qualité (cache, CSV toutes les 5 s),
  tableau des mesures du second audit ; recompilés. Aide : info-bulles Arrêter / Réorganiser.
- Reste proposé (§ 5 du rapport) : gel de 0,8 s au chargement à ×10 (0,17 s à l'échelle réelle), tri sur colonnes
  sans clé rapide à ×10, Windows non vérifiable ici (§ 6).
- **Aucun tag posé** (CI de publication bloquée par la facturation GitHub du dépôt privé : à décider par le mainteneur).

## 2026-10-09 — version 0.1.5 : les deux lenteurs restantes du second audit (rapport : `docs/AUDIT2_2026-10.md` § 8)
Mesures à 10 × la banque (79 890 lignes) et sur la banque réelle, destination copiée de la banque (possession,
lots, anomalies réels), avant (0.1.4) / après dans le même conteneur `python:3.12-slim` ; copies et scripts de travail
dans `<dossier de travail>/coupole_audit3/`.
- **Gel au chargement** : le gel de 0,55–0,8 s n'était dans aucun créneau Python (tous < 40 ms) mais dans la
  concurrence pour le GIL : anomalies, possession et carte du ciel calculées par trois fils pendant le premier dessin
  des tables (chaque rappel Qt → Python attend le GIL), puis le fil de chargement pendant la mise en place de la
  fenêtre. Corrigé : tout est calculé en série par le fil de chargement avant la remise de l'inventaire
  (`precharger`), affiché par étapes d'un tour de boucle, et le chargement part 200 ms après le premier dessin.
  Plus long gel ×10 **549–572 → 54–66 ms** ; n réel 155 → 40–52 ms ; catalogue complet ~0,2–0,3 s plus tard.
- **Tri heure du site / drapeaux** : clés entières précalculées en fond, `numpy.argsort` stable ; toutes les colonnes
  ont une clé rapide (rangs) ; le double tri de `sortByColumn` n'est plus refait. ×10 : **757–775 → 52–53 ms**
  (heure du site), ~0,6 s → 49–56 ms (drapeaux), autres colonnes 35–65 ms.
- **Rien d'affiché ne change** : 41 empreintes par échelle (cellules, objets, anomalies, ciel, lots, ordre après 36
  tris) identiques 0.1.4 / 0.1.5 sur la banque réelle et à ×10 (`outils/audit2/mesure_ordre_tri.py`).
- Tests : `test_echelle.py` 21 → 25 (chargement sans silence > 0,3 s, tris < 0,45 s, clés = ordre des cellules,
  `permutation_triee` = `sorted`) ; échouent sur le code 0.1.4 (0,64 s ; 0,81 s) sauf l'équivalence des clés.
  Validation locale (copie sans `build/` ni `dist/`, `pip install ".[test]"`, offscreen) : **python:3.12-slim 282
  réussis, 11 sautés, code 0 ; python:3.10-slim 282 réussis, 11 sautés, code 0** ; `test_adaptatif` + `test_echelle`
  à `QT_SCALE_FACTOR=1.5` et `2` : 33 réussis, code 0 (3.12 et 3.10).
- CI `tests.yml` du commit `c193ab5` : **6/6** (Linux, Windows, macOS × 3.10, 3.12), étape « Liens du guide ASTAP » comprise. Premiers passages rouges : tests sous Windows (police large : colonnes au contenu plus larges que la vue → défilement admis ; hauteur du tableau empilé qui oubliait l’ascenseur horizontal : corrigé dans le code) et SourceForge en 403 pour les machines de CI (repli sur le flux RSS du dossier).
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-09 — version 0.1.6 : réglages conservés d'une fermeture à l'autre
Demande d'un utilisateur : tous les réglages de personnalisation et tous les chemins saisis retrouvés au lancement suivant.
- Mécanisme unique : `coupole/core/etat_interface.py` (fichier `interface.json` versionné, lecture tolérante, écriture
  atomique seulement si quelque chose a changé, existence des chemins vérifiée dans un fil démon) et
  `coupole/gui/memoire.py` (éléments « suivis » : valeur rétablie à la construction, LUE au moment d'écrire ;
  minuteur unique : au plus une écriture toutes les 2 s, plus une à la fermeture ; `Reglages.differer` pour les
  réglages de `reglages.json` tapés au clavier). Les choix de traitement restent dans `reglages.json` (nouvelles clés
  `ohp_garder_doublons`, `ohp_garder_fits`, `ohp_mode_astap`, `ohp_verifier_qualite`), la disposition dans
  `interface.json`.
- Conservé : fenêtre (taille, position, écran, maximisée ; garde-fous écran disparu / hors écran → recentrée, trop
  grande → ramenée sur l'écran), taille des dialogues (+ onglet des Préférences), module, onglet OHP, séparateurs
  (catalogue, Qualité, Sites, Spectres), colonnes de tous les tableaux triables (largeur une fois choisie à la souris,
  ordre, tri), filtres et recherche du catalogue, nuit/filtre/objets choisis (appliqués quand les listes se
  remplissent), filtres anomalies et ciel, onglet Traitement (dossier dès la frappe, format, langue des noms, doublons,
  FITS, mode ASTAP, qualité), Qualité (dossier, échantillon, N), Spectres (dossier d'ouverture, 10 récents, axe),
  Cosmologie (modèle, H0/Ωm perso gardés même en repassant par Planck, Ωk, z, SH0ES, nouvelle échelle log/lin des
  courbes), Sites (site, zoom/centre de la carte, carte en ligne), dossiers de tous les dialogues de fichiers.
- Non conservé volontairement : traitement en cours (jamais relancé seul), sélection d'images à traiter, tableau de
  la Cosmologie (disposition automatique), séparateur de la Cosmologie (orientation automatique selon la largeur).
- Réinitialisation : Préférences > « Réinitialiser la disposition » (reconstruit l'interface tout de suite ; si un
  traitement tourne : effacé, plus rien d'écrit, origine au prochain lancement) ; `coupole --reinitialiser-interface`.
- Tests : `tests/test_reglages_conserves.py` (11) ; `conftest.py` efface la disposition avant chaque test.
  Validation (copie sans `build/` ni `dist/`, `pip install ".[test]"`, offscreen) : **python:3.12-slim 294 réussis,
  11 sautés, code 0 ; python:3.10-slim 294 réussis, 11 sautés, code 0** ; `test_adaptatif` + `test_reglages_conserves`
  + `test_gui_robustesse` + `test_echelle` à `QT_SCALE_FACTOR=1.5` et `2` : 51 réussis, code 0 (3.12 et 3.10).
  Un plantage natif isolé (1 suite complète sur ~10, sous 3.12, non reproduit ensuite) : à surveiller. *→ Cause
  trouvée et corrigée en 0.1.7 (ramasse-miettes cyclique dans un fil de calcul, voir plus bas).*
- Manuels FR/EN : section « Réglages conservés » (3.2), option `--reinitialiser-interface` dans les tableaux générés,
  captures Préférences / Spectres / Cosmologie refaites ; recompilés. CHANGELOG FR puis EN.
- CI `tests.yml` du commit `f2cf35c` : **6/6** (Linux, Windows, macOS × 3.10, 3.12) ; sous Windows, le test UNC réel (`\\localhost\C$\…`) passe. Premier passage rouge sous Windows : tests seulement (possession simulée avec un dossier non absolu, ignorée comme périmée ; « : » interdit dans un nom de dossier).
- **Aucun tag posé** (publication par le mainteneur).

## 2026-10-09 — version 0.1.7 : cause du plantage natif intermittent trouvée et corrigée
Le plantage « isolé » de la 0.1.6 n'était pas isolé : **reproduit 8 fois**, toujours à la même place.
- Reproduction : image `python:3.12-slim` + `gdb` (`<dossier de travail>/coupole-crash/`, `boucle.sh`), copie
  sans `build/`/`dist/`, `pip install`, offscreen, `PYTHONFAULTHANDLER=1`, chaque suite sous
  `gdb -batch -ex run -ex 'thread apply all bt'`, 6 à 9 suites en parallèle (charge 8–10 sur 12 fils). Avant
  correction : suite complète **1 plantage sur 49** ; série `test_reglages_conserves` + `test_gui_robustesse` +
  `test_interface` **7 plantages sur 36 (≈ 20 %)**. Les 8 plantages tombent au même endroit ; les 7 relevés
  avec `-s` (sans quoi pytest avale la trace Python) ont la même signature : SIGABRT par `qFatal` de PyQt6 (`pyqt6_err_print` dans `PyQtSlotProxy::unislot`, slot d'un
  `QTimer`) après `RuntimeError: wrapped C/C++ object of type QLineEdit has been deleted` dans
  `Panneau._etape_suivante → _charger_possession → _possession_prete → _filtrer_objets` (`self.recherche.text()`),
  pendant `_ouvrir()` de `test_aucune_ecriture_disque_pendant_la_frappe`.
- **Cause** : le panneau en cause est celui de la fenêtre du test PRÉCÉDENT. Fermée (`close()`, pas détruite), elle
  reste retenue par des fermetures (`memoire.suivre(..., lambda: …self…)`) ; la fixture `propre` remet la mémoire à
  zéro → la fenêtre n'est plus qu'un **cycle de références**, que seul le ramasse-miettes cyclique libère. Celui-ci
  se déclenche dans le fil qui alloue quand le seuil est franchi : ici le fil `Tache` qui charge l'inventaire de la
  NOUVELLE fenêtre (piles natives : fils « Dummy »/`Tache` en plein `gc`). Le destructeur C++ de l'ancienne fenêtre
  (fenêtre sans parent : possédée par Python) tourne alors **dans ce fil de calcul**, widget après widget, pendant
  que le fil graphique sert encore le minuteur d'étapes (enfant du panneau, pas encore détruit) → champ déjà
  détruit → exception dans un slot → qFatal. Démontré à part (`exp2.py`) : `gc.collect()` dans un fil ordinaire
  détruit la fenêtre fermée. Dans l'application, même risque pour tout dialogue ou panneau devenu cycle (langue
  changée, Préférences fermées) ; l'application, elle, pose un `sys.excepthook` (exception journalisée), mais une
  destruction concurrente peut aussi écrire en mémoire libérée (SIGSEGV).
- Exclu : signaux de `Tache` vers des widgets détruits (protégés depuis l'audit), pools de processus, `QThread`
  détruit en marche (Qt 6 attend `isInFinish`), concurrence `json.dumps` / réglages (clés existantes seulement).
- **Correction (application)** : `coupole/gui/fil_graphique.py` — `installer_ramasse_miettes()` coupe le
  ramassage automatique et le refait toutes les 100 ms par un `QTimer` du fil graphique (`app.py` ; procédé de
  pyqtgraph) : un objet Qt meurt toujours dans le fil graphique. Ramassage complet borné (≥ 10 s d'écart, ≤ 2 % du
  temps) pour ne pas geler à 80 000 lignes. En plus : `Panneau.arreter()` (OHP) vide les étapes en attente et arrête
  ses minuteries ; `Memoire` écrit par un slot protégé (`_ecrire_protege`).
- **Garde permanente en mode test** (`installer_garde()`, posée par `conftest.py`, ou `COUPOLE_GARDE_FIL=1`) :
  méthodes d'affichage non virtuelles courantes (`setText`, `update`, `showMessage`, `setValue`…) → `RuntimeError`
  hors du fil graphique ; avertissements Qt « another thread / different thread / Destroyed while thread is still
  running » relevés ; ramassage cyclique hors du fil graphique relevé (`gc.callbacks`) ; fixture autouse qui fait
  échouer le test et ramasse les fenêtres laissées, dans le fil graphique, avant le suivant.
- Tests `tests/test_fil_graphique.py` (+6) : widget en cycle + fil qui alloue → détruit dans `MainThread` ; **ordre
  exact du plantage** (vraie fenêtre fermée avec une étape en attente, mémoire remise à zéro, fil de calcul qui
  alloue pendant que le fil graphique tourne) ; cycles toujours libérés ; les trois volets de la garde. Sur le code
  0.1.6 (ramassage automatique), 3 échouent (fenêtre détruite dans `fil-de-calcul` / `Dummy-1`).
- `test_chargement_a_dix_fois_la_banque_sans_gel` : budget 1,2 s sur la CI (variable `CI` ; ×3 la mesure CI la plus
  lente, 0,39 s sur macOS 3.10, comme le test du filtre), 0,3 s en local (garde la détection de la régression 0.1.4).
- Ordre aléatoire (`pytest-randomly`, graine notée) : aucun plantage, mais deux dépendances d'ordre des TESTS
  corrigées — un test de la CLI (`--lang en`) laissait l'anglais au suivant (`conftest.py` remet le français avant
  chaque test) ; `test_fenetre_fermee_…` attend que plus aucune `Tache` ne tourne (des tests remplacent
  `Tache.start` : leurs tâches jamais lancées restent dans `_actives`).
- Validation après correction (code final, mêmes conteneurs sous `gdb`, 8 à 10 suites en parallèle, charge ≈ 14) :
  **python:3.12-slim 42 suites complètes consécutives sans plantage (301 réussis, 11 sautés chacune)** ;
  **python:3.10-slim 10/10** ; ordre aléatoire 3.12 : 6/6 (graines notées dans `out_v1`/`out`), plus 12 passages
  aléatoires sans plantage avant les deux corrections de tests ; série la plus exposée (celle à 20 % de plantages)
  **45/45** ; `test_adaptatif` + `test_reglages_conserves` + `test_gui_robustesse` + `test_echelle` +
  `test_fil_graphique` à `QT_SCALE_FACTOR=1.5` et `2` : 57 réussis, code 0 (3.12 et 3.10). CI `tests.yml` du
  commit `95145bd` : **6/6** (Linux, Windows, macOS × 3.10, 3.12).
- **Aucun tag posé** (publication v0.1.6 en cours, non touchée).

## 2026-10-09 — 0.1.8 : explorateur du système, possession visible, lanceur par lien
Retours d'usage d'un utilisateur (Manjaro, KDE Plasma, paquet autonome 0.1.7, dossier de sortie `/mnt/partage/OHP_DU_ECU`).
- **Dialogue de fichiers générique, en anglais, sans le NAS** : cause = le Qt du paquet ne peut pas charger le greffon
  `kde` de plasma-integration (compilé pour le Qt du système) ; Qt prend alors son thème KDE intégré, sans dialogue
  natif ; le portail n'est choisi d'office que dans Flatpak/Snap. `gui/plateforme.py` : avant `QApplication`, si
  `QT_QPA_PLATFORMTHEME` n'est pas posé, sonde sans Qt (fichier de service D-Bus ou unité systemd du portail, fichiers
  `*.portal` avec `FileChooser`, sinon `NameHasOwner` par `dbus-send`/`gdbus` borné à 1 s) → `xdgdesktopportal` ;
  sinon bureau GTK + `libqgtk3` + GTK 3 → `gtk3` ; sinon dialogue Qt traduit, barre latérale complétée
  (`core/chemins.emplacements_systeme` : gvfs et ses partages, cifs/nfs/sshfs de `/proc/mounts`, `/run/media/$USER`,
  `/media`, `/mnt`). Tous les choix de fichiers par `gui/fichiers.py` (parent transmis, `DontUseNativeDialog`
  seulement si Préférences > « Boîtes de dialogue de fichiers » = Qt). Windows/macOS : rien à choisir, natifs.
- **Essai réel** (conteneur ubuntu:24.04, Xvfb, `dbus-run-session`, `xdg-desktop-portal` 1.18) : décision
  `portail` ; `dbus-monitor` voit `org.freedesktop.portal.FileChooser.OpenFile` avec la fenêtre parente
  `x11:…`, le titre, l'option `directory` et des filtres en français ; `xwininfo` montre « Dossier de sortie — Portal »
  dans **xdg-desktop-portal-kde** (XDG_CURRENT_DESKTOP=KDE) et « Dossier de sortie » dans xdg-desktop-portal-gtk
  (GNOME) ; `QT_QPA_PLATFORMTHEME=gtk3` : dialogue GTK dans le processus ; préférence Qt : dialogue Qt.
- **Traductions de Qt** : `qtbase_fr.qm` par `QTranslator` (dossier `QLibraryInfo.TranslationsPath`), rechargé au
  changement de langue. Constat dans le dialogue de repli : Qt 6 ne traduit pas « &Look in: » ni « Files of &type: »
  (absents du catalogue) → `QTranslator` complémentaire (retour `None` = chaîne nulle ; une chaîne vide masquait
  TOUTES les autres traductions). Paquets : `controler_qt` dans `build_unix.py` (greffons portail/GTK, `qtbase_fr`,
  `qt_fr`) et `build_package.py` (`qwindows.dll`, traductions) — la construction échoue s'il en manque ; `.deb`
  vérifié dans le conteneur nu de `release.yml` ; le paquet Windows charge les traductions à l'essai.
- **Chemins réseau** : URI SQLite d'un UNC (`file://serveur/…` refusée par SQLite → `file:////serveur/…`),
  `chemin_os` UNC long (`\\?\UNC\…`, l'ancien préfixe donnait `\\?\\\serveur…`), gvfs/kio-fuse reconnus comme
  partages. Test UNC réel sous Windows (`\\localhost\C$\…`, sauté si inaccessible).
- **Possession visible** (Banque OHP) : pastille d'état agrégé (`Possession.etat_agrege` : echec > complet > partiel >
  absente) sur la première colonne affichée, nom coloré (`statut_partiel` ajouté : contraste ≥ 4,5 vérifié avec
  `texte_doux`), info-bulle ; colonne « possédé » déplacée après « objet » (ordre logique inchangé →
  largeurs/tri gardés ; `memoire.entete(version=2)` migre l'ordre d'origine non modifié), largeurs auto de type/nom
  bornées pour qu'elle reste visible, tri par état (`ProgressionEtat`) ; légende sous les deux listes avec « en
  partie » ; résumé de possession ; messages centrés dans les tables vides (`VueTableau.message_vide`, dessiné
  dans la zone) ; premier objet choisi au premier lancement ; changement de dossier → relecture, résultat périmé
  ignoré, message dans la barre d'état.
- **Lanceur** : `Coupole.sh` suit les liens (boucle `readlink`, sans `-f`) ; `installer.sh` généré par
  `build_unix.py` (plus dans `release.yml`), pose `~/.local/bin/coupole`, signale le PATH ; `maj.reparer_lanceur()`
  réécrit au démarrage le lanceur d'un paquet ≤ 0.1.7 (la mise à jour ne touche que `app/`). `install.sh` posait déjà
  ses liens (venv) : inchangé. `release.yml` : essai par lien et lien de lien (Linux, .app macOS), installeur dans un
  HOME vide.
- Tests : `test_dialogues_systeme.py` (27, certains propres à Linux/Unix ou à Windows), `test_catalogue_possession.py` (16) ; tests existants
  adaptés (pastille en tête de ligne, `fichiers.choisir_*` simulés au lieu de `QFileDialog.get*`).
- Validation locale : **python:3.12-slim 345 réussis, 12 sautés, code 0 ; python:3.10-slim 345 / 12, code 0**.
  Manuels FR/EN (38 p.) recompilés (section « Choisir un fichier ou un dossier, dossier sur un NAS », possession,
  dépannage, installeur), captures Catalogue et Préférences refaites.
- CI `tests.yml` du commit `f2cf35c` : **6/6** (Linux, Windows, macOS × 3.10, 3.12) ; sous Windows, le test UNC réel (`\\localhost\C$\…`) passe. Premier passage rouge sous Windows : tests seulement (possession simulée avec un dossier non absolu, ignorée comme périmée ; « : » interdit dans un nom de dossier).
- **Aucun tag posé** (publication par le mainteneur).

## 2026-10-09 — version 0.1.9 : Qualité sur un vrai partage SMB, compatibilité vérifiée, métadonnées PixInsight
Retours d'utilisateur (Manjaro, 0.1.8, `/mnt/partage/OHP_DU_ECU/09_Galaxies` sur un partage SMB). Détail et
mesures : `docs/AUDIT2_2026-10.md` § 9.
- **Inventaire Qualité** : vrai Samba en conteneur, client cifs du noyau, `tc netem` ; arborescence réelle de la
  banque en fichiers vides. Cause : SQLite n'écrit pas à travers les verrous SMB (« database is locked », fichier de
  0 octet — le même que sur le NAS, créé par l'utilisateur à 13 h 33) ; trois ouvertures du cache × 30 s = **90,4 s** avant
  la première mesure (92,7 s à 10 ms). Cache local pour un partage, repli en 3 s ; inventaire producteur/consommateur
  (`moteur.inventorier`, `parcours.parcourir`) ; dossiers des lots d'après INDEX_LOTS.csv / la base d'état ; dates
  tirées de `scandir` ; 32 fils sur un partage ; échantillon mesuré d'abord, question non modale. **Après : inventaire
  0,13–0,22 s (0 ms), 0,24–0,56 s (10 ms), 0,57–1,05 s (20 ms) ; premier résultat 0,2–0,6 s.** `strace` : 0 ouverture,
  ≈ 1 `stat` par image (déjà en 0.1.8). Outil : `outils/audit2/mesure_inventaire_qualite.py`.
- **Non corrigé, à décider** : la base d'état du pilote (`etat.sqlite`) sur un partage cifs par défaut a le même
  défaut (« database is locked ») ; `vfs=unix-dotfile` fonctionne (essai) mais un verrou orphelin bloquerait.
- **En-têtes de tableaux** : `EnTete` garde chaque section au moins à la largeur de son titre, info-bulle du titre ;
  `equiper_entete` pour les QTableWidget ; info-bulles des QTabWidget sur la barre d'onglets. Tests génériques
  (tous les tableaux visibles, 1 366 / 2 000 px, échelles 1,5 et 2 ; aucun conteneur avec info-bulle propre).
- **Cosmologie** : colonnes au contenu, disposition auto (hystérésis 1 550 / 1 450) / côte à côte / empilée (menu
  Affichage + liste), séparateur gardé par disposition ; unités km s⁻¹ Mpc⁻¹ (CSV et cp1252 en ASCII ; test anti
  « x/y/z »). Captures des deux dispositions.
- **ASTAP** : D80 en zip inexistant (404) ; extraction du .deb vérifiée sur le vrai paquet (md5 1d0683cb…, 1 476
  tuiles) ; paquets Arch examinés (GTK2 non résolu, gtk3 dans extra, astap_cli statique) ; astap_cli préféré partout ;
  test des 30 liens en CI (`COUPOLE_TEST_LIENS=1`, étape dédiée de `tests.yml`).
- **Compatibilité** (`core/logiciels.py`, sources citées) : Siril AppImage 1.2.0/1.2.6 sans XISF, 1.4.0/1.4.4 bit à
  bit mais flottants hors [0, 1] ; paquets Debian 13 / Ubuntu 24.04 sans XISF ; N.I.N.A. 3.2 (code) sans zstd,
  flottants supposés [0, 1] ; ASTAP XISF non compressé seulement ; PCL inchangé ; spécification XISF 1.0 rév. 1
  (sept. 2026), XSD identique. Écart noté : `Observation:Center` = centre de la solution (rév. 1 : pointage).
- **XISF compatible** (`xisf16`) : UInt16 + piédestal 1 000 ADU, zlib+sh ; perte mesurée sur 66 poses de la banque
  (`outils/audit2/mesure_perte_uint16.py`). Sans piédestal : 99,75 % de pixels perdus sur une pose de 10 s.
- **Ouvrir** : double-clic / menu contextuel (Banque OHP images, objets, lots ; Qualité) ; « Ouvrir avec » selon la
  table ; emplacement par D-Bus/Finder/Explorateur. Colonne « lots » et répartition (possédé ≠ empilable).
- **PixInsight / N.I.N.A.** : FOCALLEN accordé à l'échelle, propriétés Instrument:* (spéc. rév. 1) ; encadré de
  l'onglet Lots, colonnes, LOT.txt ; `coupole ohp metadonnees --reecrire` (bloc recopié, relu ; base d'état mise à
  jour). Fichiers d'essai `tests/donnees/`.
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 371 réussis,
  13 sautés, code 0 ; python:3.10-slim 371 / 13, code 0** ; `test_adaptatif`, `test_echelle`, `test_gui_robustesse`
  à `QT_SCALE_FACTOR` 1,5 et 2 : 47 réussis, code 0 (les deux versions). Tests de référence (`COUPOLE_REFERENCE`)
  passés à part. Manuels FR/EN (41 p.) recompilés, temporaires supprimés ; captures refaites (Lots avec l'encadré,
  Cosmologie côte à côte et empilée, Traitement avec « qui lit quoi »).
- CI `tests.yml` du commit `c193ab5` : **6/6** (Linux, Windows, macOS × 3.10, 3.12), étape « Liens du guide ASTAP » comprise. Premiers passages rouges : tests sous Windows (police large : colonnes au contenu plus larges que la vue → défilement admis ; hauteur du tableau empilé qui oubliait l’ascenseur horizontal : corrigé dans le code) et SourceForge en 403 pour les machines de CI (repli sur le flux RSS du dossier).
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-09 — version 0.1.10 : base d'état sur un partage réseau (le « à décider » de la 0.1.9)
Le dossier de sortie d'un utilisateur est sur le partage (`/mnt/partage/OHP_DU_ECU`, base `_traitement/etat.sqlite`
partagée avec le NAS) : sous Linux, télécharger, *Tout télécharger* ou réorganiser vers lui échouait. Détail :
`docs/AUDIT2_2026-10.md` § 10.
- **Reproduit** (vrai Samba, cifs par défaut, banc `outils/audit2/samba/`) : `Etat()` → « database is locked » en
  60,1 s, `etat.sqlite` de 0 octet ; lecture seule (possession, nouveautés, anomalies) : fonctionne.
- **Décision** : pas de VFS `unix-dotfile` (verrou orphelin) ; **base de travail locale** (`core/base_partagee.py`) :
  `<cache>/bases/<clé du chemin>/etat.sqlite` + `.sync.json` ; partage détecté (`est_reseau`, déplacée dans
  `core/chemins.py`) ou essai d'écriture en échec (3 s, fichier de 0 octet retiré) ; recopie atomique (instantané
  par l'API de sauvegarde, `integrity_check`, temporaire sur le partage relu et comparé SHA-256, `os.replace`) toutes
  les 30 s (fil), en fin de session, à l'arrêt/annulation ; compteur `meta.version_partage`.
- **Démarrage** : partage plus récent → repris (réuni si une recopie a été remplacée par un autre écrivain) ;
  écritures non recopiées (plantage) → recopiées ; les deux → `Divergence`, rien d'écrasé, **fusion** (ok > doublon
  > echec > en_cours, puis le plus récent ; essais max ; empreintes réunies ; deux bases d'origine gardées) :
  question dans l'interface, `coupole ohp fusionner` en ligne de commande (code 5 sinon). Divergence pendant la
  session : plus de recopie, message, fusion au lancement suivant. `-journal` présent sur le partage : recopie
  remise.
- Lecteurs (possession, nouveautés, anomalies, inventaire Qualité) : base de travail si à jour. `metadonnees.maj_etat`
  passe par la même base. Qualité (`qualite.sqlite`) : cache local depuis 0.1.9, sans recopie ; JOURNAL.txt, CSV,
  LOT.txt écrits directement. Messages journal + barre d'état (« Dossier sur un partage réseau : base de travail
  locale, recopiée sur le partage toutes les 30 s »).
- **macOS/Windows** (raisonné, § 10.4) : smbfs et UNC/lecteur réseau passent par la même base de travail ; Windows
  vérifié par la CI (`\\localhost\C$`).
- Mesuré (vrai Samba) : ouverture 0,02 s (contre 60,1 s puis erreur), recopie 0,02–0,04 s (base de 1,3 Mo).
  **Essai réel** : 3 images de (914) Palisana depuis `tap-ufe.obspm.fr` vers `/mnt/partage/OHP_DU_ECU_essai` (Samba de
  test) : 3 converties, base du partage 3 `ok`, `integrity_check` ok, aucun temporaire ; relance : rien à refaire.
  Rien écrit dans `/srv/banque`.
- Tests : `tests/test_base_partagee.py` (20 + vrai cifs si `COUPOLE_TEST_SMB` + UNC Windows). Manuels FR/EN :
  section « Dossier de sortie sur un partage réseau », dépannage (3 lignes), `nobrl` plus nécessaire ; aide de la
  Banque OHP ; CHANGELOG FR/EN ; `\texttt` cassé (tabulation) corrigé dans le manuel FR.
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 389 réussis,
  15 sautés, code 0 ; python:3.10-slim 389 / 15, code 0**. Banc Samba (`outils/audit2/samba/essai.sh`, conteneurs
  retirés ensuite) : tests avec `COUPOLE_TEST_SMB` réussis, essai réel refait (3 converties, base du partage intègre).
- CI `tests.yml` du commit `09f8ae8` : **6/6** (Linux, Windows, macOS × 3.10, 3.12) ; sous Windows, `test_chemin_unc_reel` de la base de travail (`\\localhost\C$`) passe.
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-09 — version 0.1.11 : copie d'un ancien traitement, menus, dialogues, Qualité sur les poses d'un utilisateur
Retours d'utilisateur (Linux/KDE, 0.1.10, `/mnt/partage/OHP_DU_ECU` = copie produite par `ohp_xisf.py` avant Coupole).
- **Rien à ouvrir sur des objets possédés** : la base de cette copie note `final` = « /srv/ancien/OHP_DU_ECU/… »
  (conteneur d'alors) ; `possession` le rendait tel quel (chemin absolu étranger) → `chemin_image` inexistant,
  `dossier_objet` vide. Nouveau `modules/ohp/emplacements.py` : `info.chemin` relatif → `final` dans la sortie →
  `journal.csv` (url, puis fichier_source non ambigu ; cache par mtime/taille) → ancienne racine (`staging` avant
  `_traitement`) ou dossier de type → nom attendu dans le dossier du lot (numérotation « _2 » du rangement, à la
  demande). `Possession.lire_avec_infos` résout en fond (infos : `final` local en mémoire pour la complétude des lots),
  `a_migrer` → `emplacements.migrer` en fond (BasePartagee, PRAGMA journal_mode=DELETE, jamais pendant un traitement).
  `dossier_objet` : repli `dossier_attendu(<sortie>/<type>/<objet>)`. `metadonnees --reecrire` note les chemins
  (fichiers trouvés, puis journal). Pilote : `final` étranger rapporté avant le rangement (sinon `os.replace` d'un
  staging absent et `journal.csv` réécrit avec « ../.. ») ; `lots.ranger` note `chemin`, saute un staging absent ;
  `ecrire_journal` : `chemin`, sinon `final` dans la sortie, sinon la ligne précédente.
- **Vraie copie (lecture seule, base et journal copiés dans un dossier de travail ; rien écrit dans /srv/banque)** :
  7 625 images résolues par le journal en 0,34 s ; 300 tirées au sort présentes sur le disque ; ancienne racine =
  journal 7 625/7 625 ; nom attendu = journal 100/100 (0,2 s) ; migration d'une copie de la base sur « partage »
  simulé : 7 625 en 0,78 s, relue ensuite sans journal (origine « base »).
- **Défauts trouvés en passant** : la base d'`ohp_xisf.py` est en WAL → écritures dans le `-wal`, base principale
  inchangée, la recopie vers le partage ne voyait « rien de neuf » (aussi `metadonnees.maj_etat` en 0.1.10) → DELETE
  avant d'écrire ; `_copier_base` reprend un `-wal` ; recopie refusée si `-wal` non vide, `-wal` vide et `-shm`
  périmés retirés après remplacement.
- **Menus** : sur la capture d'un utilisateur, l'info-bulle « Rien n'est encore téléchargé… » d'une entrée GRISÉE couvrait le
  menu (cause principale : entrées désactivées, faute de chemin). `QMenu.setToolTipsVisible` retiré partout
  (`gui/ouvrir.action` : motif court dans le libellé, motif complet en `statusTip`), `ouvrir.montrer_menu` = `popup` +
  WA_DeleteOnClose (plus d'`exec` imbriqué) pour tous les menus contextuels (images, objets, lots, colonnes, Qualité).
- **Spectres et séries, « Ouvrir un fichier » sans effet** : filtre « (*.fits …) » sans nom → xdg-desktop-portal
  « invalid filter: name is empty ». **Reproduit en vrai** (ubuntu:24.04, Xvfb, dbus-run-session, xdg-desktop-portal
  1.18 + xdg-desktop-portal-kde, XDG_CURRENT_DESKTOP=KDE, `dbus-monitor`) : ancien filtre → `InvalidArgument`, aucune
  fenêtre ; nouveau → fenêtre « Ouvrir un fichier (nouveau filtre) — Portal » de xdg-desktop-portal-kde.
  `gui/fichiers` : `normaliser_filtre` (nom, motifs dédoublonnés, « Tous les fichiers (*) » à l'ouverture),
  `_parent_visible`, `_depart_existant`, journal de chaque ouverture/résultat/exception. Bouton « Ouvrir » sans le
  booléen `checked`. `tests/test_dialogues_fichiers.py` : les 13 appels de dialogue (garde-fou de comptage).
- **Qualité, 70 poses N.I.N.A. « mesurées » sans valeur** : `xisf.lire` strict (« incomplete FITSKeyword », N.I.N.A.
  écrit `CD1_1` sans commentaire). `xisf.lire(strict=False)` par défaut (tolérant), `strict=True`/`xisf.verifier`
  pour nos fichiers (formats.py, tests XSD). Vrais fichiers (copies dans `<dossier de travail>/qtest/`) : pose N.I.N.A.
  9576×6388 (strict : refus ; tolérant : lu), flat ASIAIR sans Metadata (copié de
  `…/Nuit_4/Flat/`, lecture seule), masterLight WBPP PixInsight 1.8.8 (strict ok). Mesure de la
  pose N.I.N.A. : 4,2 s, pic RSS 1 170 Mo (float32, fond soustrait en place), 14 455 sources, 400 étoiles, FWHM
  2,08 px = 3,53″ à 1,695″/px (matrice CD), RSN 108. Estimation mémoire 18 o/px + 150 Mo → processus limités
  (`limiter_par_memoire`). Erreurs : colonne `etat`, `rapport.motif_erreur`, `bilan_texte`, pile dans coupole.log,
  code 1 en CLI si rien n'est mesuré. Reorganisation/Ouvrir avec/metadonnees vérifiés sur ces formats.
- **Qualité, poses de ciel seulement** : `modules/qualite/calibration.py` (dossiers, noms — famille de
  `_DEFAULT_EXCLUDE_RE` d'astrosolver —, en-tête à la mesure) ; case, `--avec-calibration`, liste *Fichiers exclus…*.
  Le flat ASIAIR réel est exclu par son en-tête (`entete:flat`), le masterLight par le sien (`entete:master light`).
- Tests : `test_copie_ancienne.py` (20 lignes réelles de base + journal + INDEX_LOTS, XISF factices ; toutes les
  actions de l'interface sur la copie, local et partage simulé, popup + déclenchement des slots), 
  `test_dialogues_fichiers.py`, `test_qualite_calibration.py` (XISF « à la N.I.N.A. » et « à l'ASIAIR » construits
  octet par octet, arborescence N.I.N.A. + WBPP + ASIAIR). Manuels FR/EN (42 p.) complétés et recompilés.
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 480 réussis,
  15 sautés, code 0 ; python:3.10-slim 480 / 15, code 0**.
- CI `tests.yml` : commit `0f261ca` 4/6 (Windows : test du dossier de départ qui supposait « / » comme racine) ;
  commit `b459b98` **6/6** (Linux, Windows, macOS × 3.10, 3.12).
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-09 — version 0.1.12 : lancements journalisés, PixInsight, dépôt sans données personnelles
Retour d'utilisateur (Manjaro/KDE, 0.1.11) : « Ouvrir avec → PixInsight » ne faisait rien de visible et `coupole.log`
n'en gardait aucune trace. Diagnostic sur le poste : `PixInsight.sh` (eval, guillemets seulement autour des arguments
à espace), `.desktop` utilisateur sans `%F` ni MimeType, type MIME `application/x-kdeuser1`, instance ouverte qui
« cède la main » (code 0) sans rien ouvrir ; `PixInsight.sh -n fichier` ouvre l'image.
- **`core/lancement.py`** (nouveau) : `demarrer()` — liste d'arguments, détaché, stdout+stderr dans un fichier anonyme
  (pas de tube : le programme survit à Coupole), journal (programme, arguments, pid ; code et sortie si arrêt dans les
  3 s, `os.pread` pour ne pas déplacer la position partagée) ; `Lancement.verifier()` non bloquant, `attendre()`,
  `message()` → clé de texte FR/EN ; `ouvrir_systeme()` (startfile / open / xdg-open) ; `application_par_defaut()`
  (`xdg-mime query filetype|default`, .desktop dans XDG_DATA_HOME/DIRS, codes `%f %F %u %U`) ;
  `environnement_enfant()` retire le `QT_QPA_PLATFORMTHEME` posé par Coupole (`COUPOLE_QPA_THEME_POSE`).
- **`core/logiciels.py`** : `preparer_commande()` par logiciel et par système, sources citées en tête du module
  (forum PixInsight, fils 15197 / 14614 / 15888 ; `open(1)` ; manifeste Flathub de Siril ; `CommandLineOptions.cs`
  de N.I.N.A.). PixInsight Linux : script préféré au binaire, `/bin/sh` si le script n'est pas exécutable, lien
  symbolique temporaire (`lien_temporaire`, dossier privé 0700, liens de plus de 2 jours retirés, jamais leurs cibles)
  si `chemin_sur_pour_eval` refuse le chemin. `pixinsight_ouvert()` : `/proc/*/comm` (le cœur s'appelle
  « PixInsight », le script « PixInsight.sh »), `pgrep -x`, `tasklist` — pas `-e`, qui lancerait le cœur à chaque
  menu. Réglage `pixinsight_instance` (défaut `nouvelle`). Siril flatpak : `--file-forwarding @@ … @@`,
  `flatpak_voit()` lit `flatpak info --show-permissions` (host sans /tmp, /run sauf /run/media…, home, chemins,
  `!…`). N.I.N.A. : `SANS_FICHIER` (grisé avec la raison). `ouvrir_defaut()` : .desktop sans code de fichier →
  logiciel reconnu lancé directement, sinon message. `montrer_dans_dossier()` journalisé (explorer.exe : code ignoré).
- **Interface** : `gui/ouvrir.suivre()` (message immédiat puis état final par un QTimer de 250 ms),
  `statut()`, `montrer_emplacement()` ; `dialogues.ouvrir_fichier` passe par le même chemin ; menu « PixInsight
  (nouvelle fenêtre) » / « PixInsight (fenêtre ouverte, essai) » quand une instance tourne, celle du réglage d'abord ;
  Préférences > « PixInsight déjà ouvert » ; aide F1 `aide_ouvrir_avec` (correction du .desktop).
- **Tests** `tests/test_lancement.py` (26 cas) : faux PixInsight.sh qui reproduit l'`eval` + faux binaire qui note ses
  arguments ; **témoin** (le script appelé directement abîme un chemin à `$`) ; 14 noms difficiles (espace, `$`,
  `'`, `(`, accents, `` ` ``, `"`, `\`, `*`) dans un dossier lui-même difficile et dans un dossier sûr, `-n` ou non ;
  instance ouverte simulée (« Yielded execution ») ; Siril/ASTAP/Aladin directs ; programme direct sous tous les
  systèmes (CI Windows comprise) ; flatpak et permissions ; N.I.N.A. ; introuvable, code de retour + stderr ;
  .desktop sans `%F` (PixInsight lancé, application inconnue refusée), avec `%F` (xdg-open) ; menu selon instance
  et réglage ; barre d'état ; aucun `shell=True` ni `os.system` dans le code (analyse de l'AST).
- **Dépôt public, aucune donnée personnelle** (demande du mainteneur) : prénoms, chemins d'infrastructure, noms de
  machines, matériel personnel retirés des manuels (.tex et PDF), CHANGELOG (entrées passées comprises), PROGRESSION,
  audits, code, commentaires, tests, données de test (`/srv/ancien/OHP_DU_ECU` dans la copie d'exemple), outils
  (banc Samba : utilisateur `astro`) ; captures : `outils/captures.py` impose un dossier personnel neutre
  (`/tmp/utilisateur`) et une machine générique (`machine_neutre()`), captures refaites : Préférences, À propos,
  Ma machine, Spectres, Traitement (FR/EN) ; les autres vérifiées par OCR. `tests/test_confidentialite.py` : tous les
  fichiers suivis par git (texte, `pdftotext` + `pdfinfo`, PNG tEXt/zTXt/iTXt, .gz décompressés, chaînes des
  binaires), motifs et liste blanche explicites ; `poppler-utils` ajouté à la CI Linux. Historique git non réécrit
  (décision du mainteneur). `COUPOLE_REFERENCE` sans valeur par défaut.
- README : badges shields.io (Python 3.10+, GPL-3.0, Windows | Linux | macOS, dernière Release, statut de
  `tests.yml`, FR | EN).
- Manuels FR/EN : § « Ouvrir une image » (lancement de chaque logiciel, PixInsight déjà ouvert, double-clic et
  .desktop sans `%F`), Préférences ; recompilés (42 p.), temporaires supprimés.
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 509 réussis,
  15 sautés, code 0 ; python:3.10-slim 509 / 15, code 0**.
- CI `tests.yml` : commit `ce9bed1` 4/6 (macOS : test flatpak, `/tmp` résolu en `/private/tmp` — flatpak n'existe
  que sous Linux, test limité à Linux) ; commit `307efe4` **6/6** (Linux, Windows, macOS × 3.10, 3.12), garde-fou de
  confidentialité compris (PDF lus par pdftotext sous Linux).
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**
- Non vérifiable ici : PixInsight réel (logiciel commercial, absent du serveur de développement) — le comportement
  du script et de `-n` vient de l'essai sur le poste de l'utilisateur ; macOS et Windows : commandes d'après les
  sources citées, non essayées avec PixInsight.

## 2026-10-09 — version 0.2.0 : module « Archives des observatoires »
Demande : lister, rechercher, télécharger et préparer les images publiques des grands observatoires, actuelles et
passées, comme la Banque OHP ; méthode tirée des pratiques publiées (fils et tutoriels JWST/Hubble), sources citées.
- **Méthode et sources** : `docs/archives_methode.md`. Le fil Cloudy Nights « Working with JWST data from STScI /
  MAST » n'a pas pu être lu (403 aux lectures automatiques, aucun instantané sur web.archive.org) ; synthèse faite
  à partir de Galactic Hunter, Astronomy, Sky at Night Magazine, d'un tutoriel JWST, de l'aide du Hubble Legacy
  Archive et du HST Data Handbook, des documentations de Siril et de reproject, de Rector et al. 2007.
- **Services vérifiés sur place** (9 octobre 2026) : MAST TAP `ivoa.obscore` sans filtre ni date de publication →
  vue `dbo.obspointing` ; `CONTAINS(POINT, CIRCLE)` → 504 après 60 s, boîte `s_ra`/`s_dec` + `ORDER BY` distance
  → 1–2 s ; API Mashup `Mast.Caom.Cone` 74 s sur M 42 (écartée). ESO `tap_obs` : Phase 3 seulement,
  `INTERSECTS` 0,4–5 s, `access_estsize` en ko, fichier sans requêtes partielles (416). IRSA : TAP → DataLink (une
  requête par image) ; SIA 2 donne l'adresse et la taille → retenu. NOIRLab `adv_search` ; KOA TAP (poses brutes
  seulement) ; SkyServer DR18 ; **Gemini : « Login Required » (compte exigé)** ; **SMOKA : formulaire web** ; OPUS
  (`data.json`, `files/<id>.json`) ; PDS Imaging Atlas (Solr) pour JunoCam.
- **Module** `coupole/modules/archives/` : `services/` (base : requête, observation, VOTable/CSV, géométrie,
  politesse ; mast, eso, irsa, sol (noirlab, koa, sdss, gemini, smoka), planetes (opus, pds)), `recherche.py`
  (résolution du nom, archives en parallèle, filtres communs, tri, réponse tronquée signalée), `telechargement.py`
  (estimation, seuil, pilote, état `Archives/_etat/etat.sqlite` avec `BasePartagee`, journal bilingue,
  possession), `extraction.py` (SCI, détecteurs multiples, WCS, BUNIT, NaN + masque, crédit, XISF/FITS),
  `pds.py` (PDS3, VICAR, PDS4 maison), `alignement.py` (reproject facultatif ou scipy, unités par pixel, plus
  grand rectangle commun, ordre chromatique, PNG, PixelMath), `gui.py`, `cli.py`, `textes.py`.
- **Cœur** : `reseau.telecharger` recommence sans en-tête Range quand le serveur répond 416 dès l'octet 0 (ESO) ;
  `sources.json` version 3 (26 adresses d'archives, domaines ajoutés à la liste blanche) ; réglages
  `archives_dossier`, `archives_seuil_go`, `archives_debit_mo_s`, `archives_format`.
- **Défauts trouvés et corrigés pendant les essais réels** : label PDS3 des `CALIB` de Cassini qui place l'image
  une ligne trop tôt (valeurs de 1e38 : données lues d'après l'en-tête VICAR) ; poses brutes Keck avec BZERO
  (projection mémoire refusée → relecture sans) ; recadrage commun réduit à une bande par les colonnes mortes des
  mosaïques MIRI (rectangle calculé sur des blocs couverts à 90 %) ; identifiants PixelMath invalides (« - ») ;
  limite de lignes de MAST appliquée avant le tri (tri par distance côté serveur) ; mots-clés XISF relus avec un
  « / » final (lecture des valeurs réécrite) ; `reproject_exact` imprécis sous 0,05″ (méthode adaptative à la
  place).
- **Essais réels** (dossier temporaire du conteneur, effacé) : JWST MIRI `i2d` F770W + F1130W des Piliers (2 × 153
  Mo), WFC3/IR `drz` F160W + F110W (36,7 et 12,6 Mo) → 355,8 Mo en 12 s ; ESO APEX/LABOCA (14 Mo) et HAWK-I J (69 Mo,
  4 détecteurs) ; Spitzer MIPS 24 µm, AllWISE W1–W4 (274 Mo, IRSA à ~1 Mo/s), 2MASS J ; NOIRLab (0,3 Mo) ; SDSS g r i
  de M 51 (composition couleur réussie) ; Keck NIRC2 (4,2 Mo) ; Voyager 1 Io `GEOMED` (2 Mo), Cassini Encelade
  `CALIB` (4,2 Mo), JunoCam RDR (16,9 Mo). Alignements : MIRI seul (grille optimale, 2 346 × 2 548, 33 s en
  « exacte »), MIRI + WFC3/IR (grille de F160W), SDSS gri (2 044 × 1 476). Contrôle d'alignement sur les étoiles
  détectées (sommaire) : écart médian ≈ 1 px WFC3/IR entre F110W et F160W, ≈ 2,6 px (0,34″) avec MIRI : documenté
  (précision = celle des astrométries des archives).
- **Tests** : `tests/test_archives.py` (36), `tests/test_archives_reseau.py` (2, `COUPOLE_TEST_RESEAU=1` : réussi),
  `test_dialogues_fichiers.py` (dialogues du module). Budgets : 50 000 observations filtrées et triées < 2 s,
  possession de 50 000 lignes < 2 s, tableau de l'interface rempli et trié sur chaque colonne < 2 s.
  Mise à l'échelle 1,5 et 2 (`QT_SCALE_FACTOR`) : test_adaptatif, test_interface, test_archives,
  test_gui_robustesse, test_echelle verts fichier par fichier. Constat ancien (présent avant 0.2.0, vérifié sur
  `HEAD`) : `test_interface.py::test_fiche_en_ligne_vers_cosmologie` échoue si `test_adaptatif.py` tourne juste
  avant dans le même processus (ordre de la suite complète : vert).
- Manuels FR/EN : nouveau chapitre « Archives des observatoires » (tableau des archives, chercher, télécharger et
  préparer, formats planétaires, aligner et colorer, ligne de commande, crédits), tableaux des commandes
  régénérés, captures refaites (FR/EN), 50 et 49 pages. README (module, exemples, crédits), CHANGELOG FR puis EN,
  CONTRIBUTING (ajouter une archive), `pyproject` (extra `alignement` = reproject, ajouté à `test`).
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 548 réussis,
  17 sautés, code 0 (reproject 0.21.0) ; python:3.10-slim 548 / 17, code 0 (reproject 0.14.1)**.
- CI `tests.yml` : commit `9d21622` **6/6** du premier coup (Linux, Windows, macOS × 3.10, 3.12), garde-fou de
  confidentialité compris.
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-09 — version 0.2.1 : possession sous Windows (lecteur réseau), bibliothèques embarquées
- **Retour d'utilisateur** : copie complète de la banque sur un partage SMB, vue sous Windows par une lettre de
  lecteur réseau (dossier pré-rempli par le réglage `dossier_sortie`, le bon dossier, `_traitement/` dedans), base
  d'état en journal DELETE depuis l'après-midi : « tout à télécharger » sous Windows, tout possédé sous Linux.
- **Cause trouvée** : `chemins.uri_sqlite_lecture_seule` faisait `Path(chemin).resolve().as_uri()`. Sous Windows,
  `resolve()` (realpath → `GetFinalPathNameByHandle`) rend le chemin UNC d'un fichier sur une lettre de lecteur
  réseau ; `as_uri()` en fait `file://serveur/partage/…`, que SQLite refuse (« invalid uri authority », vérifié) ;
  l'exception était avalée par `Possession.lire_avec_infos` → statuts vides → « tout à télécharger ». Le chemin
  UNC tapé directement passait (branche `est_unc`). Pistes vérifiées et écartées pour ce cas : base WAL (DELETE au
  moment de l'essai ; gérée quand même), identifiant d'image (SHA-1 de l'URL, indépendant du système), lecture de
  `journal.csv` (BOM, « ; » : n'intervient pas dans les statuts), séparateurs d'`emplacements` (idem), dossier
  pré-rempli (le champ affiché est celui qui est lu ; `_dest_courante` = `abspath` du champ), clé de la base de
  travail (lettre et UNC = deux clés, deux bases de travail qui suivent chacune le partage : sans perte, divergence
  signalée au pire), sens de synchronisation (une base de travail n'est lue que si l'état du partage noté à la
  dernière synchronisation est identique ; sinon c'est la base du partage qui est lue), « Rafraîchir l'inventaire »
  (relit bien la possession : test ajouté). Base réelle relue en lecture seule (copie temporaire, 18 Mo, DELETE,
  7 625 ok + 364 doublons) : lisible, aucune anomalie.
- **Corrections** : URI construite sans résolution (`file:///O:/…`, `file:////serveur/…`, échappements) ;
  `base_partagee.lire_base` (base de travail à jour, sinon copie locale si partage ou WAL, sinon lecture directe ;
  chaque échec mène à l'autre voie ; `BaseIllisible` sinon) utilisée par la possession et les anomalies ;
  `Possession.erreur`, `base_absente`, `fichiers_sans_base` ; bandeau d'erreur et « Reconnaître les fichiers
  existants » (module `ohp/reconnaissance.py`, CLI `coupole ohp reconnaitre`) ; ligne « Dossier de suivi : … — N
  images possédées lues » (résumé + barre d'état) ; journal `coupole.log` : chaque lecture (provenance, nombre) et
  chaque synchronisation (sens). La réorganisation préfère l'adresse complète de l'en-tête (`OHP:Source:URL`).
- **Bibliothèques embarquées** : `requirements.txt` des paquets + `reproject` (et ses dépendances) + `psutil`
  (`sep`, `lxml` y étaient déjà) ; `kit.json` : `verification_import` étendu et `essai_embarquees`
  (`coupole.core.bibliotheques.essai_embarquees` : petit `reproject_interp` + extraction SEP), exécuté par
  `build_unix.py` après l'élagage, par `release.yml` (Windows, étape dédiée Linux/macOS, conteneur Debian) : sans
  elles, échec de la publication. « Ma machine » et « À propos » listent les bibliothèques facultatives.
  Roues vérifiées pour cp312 win_amd64, macOS arm64 et x86_64, manylinux x86_64 et aarch64 (aucune compilation).
- **Tailles mesurées** (paquet Linux x86_64 construit ici, `build_unix.py`, avant = 0.2.0 / après) : élagué
  525 → 562 Mo dépliés ; archive tar.gz 101 → 121 Mo ; .deb 109,3 → 120,9 Mo. Windows (estimation par les roues
  cp312 win_amd64 ajoutées, non construit ici) : + 13 Mo compressés, + 36 Mo dépliés avant élagage.
- **Tests** : `tests/test_partage_windows.py` (URI lettre/UNC/caractères spéciaux, la cause reproduite, lecture
  WAL/DELETE × local/partage, copie refaite seulement si la base change, secours si lecture directe refusée, base
  abîmée dite et journalisée, reconnaissance avec URL ou HISTORY, bandeau et reconnaissance dans l'interface,
  « Rafraîchir » relit la possession ; Windows : partage `C$` sous le nom de la machine (pas « localhost », que SQLite accepte comme autorité) en UNC et lettre posée par `net use` dans
  `tests.yml`, WAL et DELETE, premier lancement, base de travail ancienne d'un essai antérieur, `resolve()` → UNC
  et ancienne URI refusée sur le vrai lecteur) ; `test_machine_parallele.py` (bibliothèques).
- Manuels FR/EN (Installation : bibliothèques embarquées ; partage réseau : Windows, dossier de suivi,
  reconnaissance ; Dépannage), tableaux des commandes régénérés, aide F1, README, CHANGELOG FR puis EN.
- Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 573 réussis,
  21 sautés, code 0 (reproject 0.21.0) ; python:3.10-slim 573 / 21, code 0 (reproject 0.14.1)**.
- CI `tests.yml` : commit `b7e04db` **6/6**. Sous Windows (3.10 et 3.12), `net use X:` sur le partage `C$` de la
  machine : `GetDriveTypeW(X:) = 4` (lecteur distant) ; les 4 tests Windows de `test_partage_windows.py` ont tourné
  (aucun sauté) et passent — dont **la cause reproduite sur le vrai lecteur mappé** (`Path.resolve()` rend le chemin
  UNC, l'URI de la 0.2.0 est refusée par SQLite) et la possession complète (WAL et DELETE, UNC et lettre, premier
  lancement, base de travail ancienne).
- **Aucun tag posé** (publication et vérification du paquet par le mainteneur).

## 2026-10-12 — version 0.2.2 : rendre les Archives compréhensibles
Objectif : un astrophotographe amateur doit comprendre ce qu'il télécharge par rapport à ce qu'il prend avec son
télescope.  Retour d'utilisateur sous Windows (0.2.1), téléchargements réels relus en lecture seule (copie
temporaire, jamais modifiés en place).
### Diagnostic
- **M 16** : produit HAP « skycell » MVM `hst_skycell-p1033x08y12_acs_wfc_f775w_all_drc` de 19 806 × 15 741 px
  (≈ 2,49 Go chez MAST) dont seules les colonnes 19 044–19 805 et les lignes 5 427–10 643 contiennent des données
  (ACS/WFC F775W, 2 000 s, programme 10533, 2006-04-12) : image « noire sauf un bout à droite ».  La cellule du
  ciel est rognée au plus petit rectangle qui contient *toutes* les poses de la cellule, tous filtres confondus
  (documentation DrizzlePac, « Multi-visit Mosaic Processing ») : le F775W n'en occupe qu'un coin.
- Le « FITS de 300 Mo » est le masque NaN pleine taille non compressé (`…_masque.fits`, 311 771 520 octets).
- **Arp 273** (programme 12326) : 17 fichiers pour 3 filtres.  Pour chaque filtre WFC3/UVIS : `drz` du pipeline
  standard par visite (`ibkx21020`, `ibkx22020`), `drc` HAP d'une visite (`hst_12326_21_…`, `hst_12326_22_…`),
  `drc` HAP multi-visites (`hst_skycell-p2092x10y17_…_all`, 9 600 s = les deux visites), plus deux images de
  détection `…_total_…` (somme de tous les filtres, pas un filtre).  Vérifié dans `dbo.obspointing` :
  `provenance_name` = CALWF3 / HAP-SVM / HAP-MVM et `t_exptime` = 4 800 s par visite, 9 600 s pour la MVM.
- **Aperçus absents** : MAST donne en `jpegurl` un JPEG pleine résolution (3,7 à 4,2 Mo pour Arp 273 et M 16) ;
  la vignette était lue jusqu'à 3 Mo seulement → JPEG tronqué (« premature end of data segment »), et une image de
  300 Mpx dépasse de toute façon la limite d'allocation de Qt (256 Mo).
- **« jupiter », « saturne »** : l'interface résolvait le nom par SIMBAD dès qu'une archive « céleste » était
  cochée (MAST, ESO, IRSA par défaut) → `LookupError` → recherche entière abandonnée, OPUS et PDS jamais
  interrogés ; MAST n'était interrogé que par position (inutile pour un corps mobile).  Vérifié : MAST répond par
  `target_name LIKE 'JUPITER%' AND mtflag = 1` en 1 s.
- **Catalogue sans critère** : `GROUP BY target_name` mesuré — HST entier : 504 après 65 s ; HST limité aux
  produits HAP-MVM : 12 à 17 s ; JWST (`_i2d`) : 34 s ; ESO : 1,7 s ; OPUS `meta/mults/target.json` et facettes
  Solr du PDS : < 1 s.
### Plan (cases cochées au fil de l'eau)
- [x] Recadrage sur la zone utile (WCS mise à jour), tailles avant/après ; masque facultatif (uint8 compressé)
  (`extraction.zone_utile` lit par blocs de 512 lignes ; `CROPX0/CROPY0/ORIGNAX1/ORIGNAX2` ; sans masque, les 0
  exacts redeviennent « sans donnée » pour l'alignement ; original non gardé par défaut, rien d'autre ne reste)
- [x] Un produit logique par filtre (MVM / SVM / pipeline / détection), variantes en option, nature et temps total
  (`produits.py` ; colonnes `t_exptime`, `provenance_name`, `target_classification` ajoutées à la requête MAST)
- [x] Recherche tolérante (corps du Système solaire FR/EN, alias SIMBAD), suggestions pendant la frappe
  (`corps.py`, `celebres.py`, `recherche.interpreter/variantes_nom/suggestions`, `QCompleter`)
- [x] Noms lisibles et réorganisation des téléchargements existants (`rangement.py`, bouton et `coupole archives reorganiser`)
  Essai sur une copie des vrais téléchargements (18 fichiers, base écrite sous Windows) : 18 déplacés, 11 recadrés
  (M 16 : 19 806 × 15 741 → 762 × 5 217 px), 16 masques pleine taille supprimés, 1 641 → 910 Mo, 23 s ; les
  15 variantes et images de détection d'Arp 273 rangées dans `arp273/_variantes/`, les 3 MVM restent.
- [x] Taille affichée d'emblée, total de la sélection ; progression (débit, ETA, deux phases), état final
- [x] Aperçus (vignette réduite, générée après téléchargement, raison sinon)
- [x] Catalogue des cibles par archive (cache daté), programmes célèbres, guide Hubble Ultra Deep Field
- [x] Topo instruments et filtres (onglet, info-bulles ; manuel : à faire avec la doc)
- [x] Interface : onglets Catalogue, Hubble Ultra Deep Field, Instruments et filtres ; colonnes nature et pose totale ;
  CLI `catalogue`, `reorganiser`, `instruments`, `hudf`, `--variantes`, `--programme`, `--garder-original`, `--masque`
  (tests simulés : 66 dans `test_archives.py`)
- [x] Aide F1, manuels FR/EN (chapitre Archives refait : nature des produits, drz/drc/SVM/MVM, recherche, taille,
  aperçus, téléchargement en deux phases, réorganisation, catalogue, HUDF, instruments et filtres ; 55 et 54 pages),
  captures FR/EN (`COUPOLE_CAPTURES=archives` dans `outils/captures.py`), tableaux des commandes régénérés, README,
  CHANGELOG FR puis EN, VERSION 0.2.2
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 604 réussis,
  22 sautés, code 0 (reproject 0.21.0) ; python:3.10-slim 604 / 22, code 0 (reproject 0.14.1)**.
- [x] CI `tests.yml` : commit `5d827ac` **6/6** (Linux, Windows, macOS × 3.10, 3.12), garde-fou de confidentialité compris.
- Téléchargements d'essai et copie temporaire des vrais téléchargements effacés ; dossier d'origine jamais modifié.
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**
### Défauts trouvés en route
- **« saturne » : rien pour Cassini** (cause distincte de SIMBAD) : OPUS rend Voyager puis Cassini, et la limite de
  lignes coupait la fin de la liste → `recherche.tronquer_equitable` (limite partagée entre missions).
- Durée de pose Cassini : le label donne `EXPOSURE_DURATION` en millisecondes sans unité (10000 pour 10 s) → durée
  d'OPUS (secondes) écrite dans `EXPTIME`.
- Cache des vignettes : les `.img` de la 0.2.1 sont tronqués à 3 Mo → nouveau nom (`.brut`), les anciens ignorés.
- Catalogue : « Star; Exoplanets » classé Système solaire (mot « planet ») → exoplanète = étoile.
- Libellé « produit final combiné » sur une pose Cassini isolée → badge « Pose calibrée », niveau 2 pour OPUS/PDS.
### Essais réels (conteneur, dossier temporaire effacé ensuite)
- `jupiter` : 188 produits HST retenus (target_name JUPITER…, mtflag) ; le plus léger, WFC3/UVIS F275W 13,6 Mo →
  `Jupiter/Jupiter_WFC3-UVIS_F275W_2025-10-16_pose-v02_1x30s.xisf` (2,8 Mo).
- `saturne` : Voyager et Cassini ; Cassini MT1 4,2 Mo → `Saturne_CASSINI-ISS_MT1_2001-07-13_pose_1x10s.xisf`.
- Arp 273 : 17 produits → 3 MVM retenus ; le plus léger (drz `ibkx21020`, 218 Mo) téléchargé, préparé en 12 s →
  `Arp273_WFC3-UVIS_F390W_2010-12-17_drz-v21_4x1200s.xisf`.
- HUDF09 F160W (40 Mo) → `HUDF_WFC3-IR_F160W_2009-11-03_HLSP_26x1361s.xisf`, recadré de 3 186 × 3 148 à
  3 174 × 3 100.
- Interface réelle (hors écran) : « saturne » → 21 694 produits (MAST 1 821, OPUS 20 000 tronqué et signalé) ;
  « M16 » → 396 produits retenus, 81 variantes cachées ; catalogue JWST 2 792 cibles, Hubble 2 960.
- `tests/test_archives_reseau.py` (`COUPOLE_TEST_RESEAU=1`) : 3 réussis (dont le nouvel essai 0.2.2).

## 2026-10-12 — 0.2.3 : plus de limite de débit par défaut
Demande d'utilisateur : « enlever la limite de vitesse de téléchargement ».
- [x] `core/reseau.LimiteurDebit` : 0, négatif ou None = aucun plafond ; le seau compte les octets dans tous les cas
  (`mesure()`), `memoriser_debit()` garde le débit obtenu (`debit_mesure_mo_s`) à la fin d'un traitement OHP ou
  Archives s'il dit quelque chose du réseau (sans plafond, ou < 90 % du plafond) ; `debit_estime()` choisit
  plafond / mesure / inconnu ; `plafond_reglage()` normalise un réglage en Mo/s.
- [x] Défauts `debit_max_mo_s` et `archives_debit_mo_s` à 0 ; migration unique (marqueur `debit_sans_plafond_023`) :
  8 exactement → 0, toute autre valeur conservée.
- [x] Préférences et onglet Traitement : `gui.outils.ChampDebit` (case « Limiter le débit » + valeur 0,1 à
  1 000 Mo/s, info-bulles) ; Archives : `telechargement.plafond_octets_s()` (option, réglage propre, sinon plafond
  des Préférences) ; CLI `--debit 0` = illimité, défaut = réglage.
- [x] Estimation « Tout télécharger » (interface et `coupole ohp tout`) : `pilote.phrase_duree` (plafond, débit
  mesuré, ou « selon la connexion »).
- [x] Courtoisie inchangée : User-Agent, téléchargements simultanés bornés, une recherche par seconde et par service.
- [x] Textes FR/EN, aide F1 et des commandes, manuels FR/EN recompilés, captures Préférences et Traitement, README,
  `docs/archives_methode.md`, CHANGELOG FR puis EN, VERSION 0.2.3 ; tests `tests/test_debit_libre.py`.
- [x] Validation locale (copie sans build/dist, `pip install ".[test]"`, offscreen) : **python:3.12-slim 619 réussis,
  22 sautés, code 0 ; python:3.10-slim 619 / 22, code 0**.
- **Aucun tag posé.**

## 2026-10-14 — 0.3.0 : module « Animations », lot 1 (animations ClassAction)
Demande : refaire en Python moderne et multiplateforme les animations pédagogiques ClassAction de l'université du
Nebraska-Lincoln (Flash/ActionScript, Apache 2.0) ; lot 1 = 21 animations (repères, mouvements, Lune, orbites,
  distances).
- [x] Sources lues : catalogue `animations.xml` (92 animations), code ActionScript des dépôts `flash-animations` et
  `interactives-air-app` ; pour les animations sans source (sunsrays, altazimuth, latsim, shadowsim, retrograde,
  stellarmag, lunarapplet…), `.swf` décompilés avec JPEXS FFDec 26.3.0 (`-export script`) : réglages, bornes,
  défauts, formules repris de là (ex. Ptolémée : déférent 60, excentricité 6, épicycle 39,5, apogée 106,67° ; bornes
  du module de distance selon le verrou ; tolérances des noms de phase ±12° / ±5°).
- [x] Socle `coupole/modules/anim/` : `astro.py` (calculs sans Qt), `dessin.py` (projection orthographique d'une
  sphère, tracés en deux passes sous/sur l'horizon, pointillés derrière la sphère, palettes des deux thèmes),
  `scenes.py` (sphère locale, points cardinaux, observateur), `base.py` (classe `Animation` : toile QPainter, lecture /
  pause / vitesse 0,1–10 × / réinitialiser, `Reglage` curseur + champ à valeur exacte, cases, listes, mémoire de
  l'interface, valeurs en tableau, rendu hors écran `image()`), `catalogue.py` (92 entrées, classe de chaque animation
  faite, `LOT1`), `textes.py` + `textes_catalogue.py` (FR/EN, descriptions anglaises d'origine), `gui.py` (catalogue
  par thème, recherche sans accents, filtres, description, animation créée à la demande, une seule animée), `cli.py`
  (`coupole anim liste|info`), données `donnees/cotes.json.gz` (côtes si100 de ClassAction, 10 ko).
- [x] **21 animations** (`animations/*.py`) : longlat, sunmotions, eclipticsimulator, lunar_applet, sunsrays,
  altazimuth, radecdemo, celhorcomp, siderealTimeAndHourAngleDemo, seasonsim, obliquity, zodiac, siderealSolarTime,
  latsim, shadowsim, marsorbit, pathtracer, retrograde, kepler, parallaxdiag, stellarmag.
- [x] Calculs exacts : jour julien, TSMG IAU 1982, obliquité IAU 2006, Soleil et équation du temps (Meeus, 0,01°),
  repères (trigonométrie sphérique, matrices), lever/coucher (h₀ = −0,833°), Kepler + vis-viva, parsec et
  année-lumière UAI, cônes d'ombre et éclipse de Lune (2,65 rayons lunaires, totalité 1 h 41 min), rétrogradation de
  Mars (73 j, 15,9°), équant de Ptolémée, limites des 13 constellations zodiacales (astropy, équinoxe 2026,0 :
  `outils/verif_anim/limites_zodiaque.py`).
- [x] Vérification SageMath (conteneur `sagemath`, 10.10, 100 bits) : `outils/verif_anim/verif_anim.sage` recalcule
  tout par d'autres voies → `tests/anim_reference_sage.json` ; `tests/test_anim_calculs.py` (20 tests : Sage ≤ 1e-9,
  exemples 12.a, 12.b, 25.a de Meeus, Soleil contre astropy TETE < 0,01°, limites contre astropy ± 0,05°, équinoxe et
  solstice 2026, 2e loi de Kepler par intégration).
- [x] `tests/test_anim_gui.py` (33 tests) : catalogue (92, 21 faites, textes FR/EN), chaque animation créée hors écran,
  10 pas, rendu non vide, info-bulles de tous les réglages, réinitialisation, lecture/pause ; deux langues ;
  contraste des couleurs du dessin (≥ 3 dans les deux thèmes) ; réglages gardés ; valeur exacte du `Reglage` ;
  souris (glisser l'étoile) ; panneau dans la fenêtre principale ; CLI.  Rendu mesuré ≈ 5 ms par image (profil).
- [x] Licence : `NOTICE` (d'après ClassAction, University of Nebraska-Lincoln Astronomy Education, Apache License 2.0,
  ce qui est repris, ce qui est modifié), `LICENCES/Apache-2.0.txt`, livrés (MANIFEST.in, kit.json), paragraphe
  Apache-2.0 dans le `copyright` du `.deb`.
- [x] Aide F1, info-bulles, manuels FR/EN (chapitre « Animations » : catalogue, manipulation, tableau des 21, calculs
  et vérification ; captures `outils/captures_anim.py`), tableaux des commandes régénérés, README, CHANGELOG FR puis
  EN, VERSION 0.3.0.
- [x] Validation locale (python:3.12-slim, offscreen) : **674 réussis, 22 sautés, code 0** (619 avant).
- [x] Commit `6ec5f2f` poussé : CI `tests.yml` **6/6** (Linux, Windows, macOS × 3.10, 3.12).

### 2026-10-14 — lot 1 bis : les autres animations « Coordonnées et mouvements » (même version 0.3.0)
- [x] `.swf` décompilés (daylightsimulator, celestialhorizon, daylighthoursexplorer, meridaltdiagram, sunpaths,
  horizon, bigdipper, antipodesexplorer, sunmotionsoverview) : réglages, défauts (latitude 41°), formules (durée du
  jour géométrique cos H₀ = −tan φ tan δ ; hauteur méridienne 90° − φ + δ, ou 180° − h au nord), distances des étoiles
  de la Grande Ourse (années-lumière, Hipparcos) reprises.
- [x] 9 animations : `duree_jour.py` (courbe annuelle, arcs de jour et de nuit du parallèle, moyenne, réfraction en
  option), `hauteur_meridienne.py` (coupe du méridien, plages du Soleil et de la Lune), `trajectoires_soleil.py`
  (trajectoires des solstices et équinoxes ; vue d'ensemble en 4 étapes), `lever_horizon.py` (point de lever ou de
  coucher sur l'horizon), `jour_nuit.py` (carte plane, terminateur, point subsolaire avec l'équation du temps,
  crépuscules), `antipodes.py` (globe + carte, déplacement contraint, multiples de 5°), `grande_ourse.py` (étoiles à
  leur distance, projection sur le ciel), `repere_celeste_horizon.py` (rotation de 90° − φ entre les deux repères).
  `dessin.hemisphere_nuit` (moitié nuit d'une sphère vue sous n'importe quel angle).
- [x] Tests ajoutés : hauteur méridienne, antipode, terminateur et courbe de −6° (Soleil à 0° et −6° le long des
  courbes), courbe de la durée du jour (12 h à l'équateur, 8 h et 16 h à 48,85° N, jour et nuit polaires à 70°),
  azimut du lever ; les tests génériques couvrent les 9 nouvelles animations.  **30 animations disponibles.**
- [x] Validation locale (python:3.12-slim, offscreen) : **688 réussis, 22 sautés, code 0**.
- [x] CI `tests.yml` : `a2cf90c` rouge sous macOS (test de rendu des animations trop lâche : l'horizon n'avait que 3
  couleurs sur la grille d'échantillonnage) → échantillon dense (`9852115`) ; puis **6/6** au commit
  « Tests des animations » après relance d'un test existant sensible au temps sous macOS 3.10
  (`test_qualite_inventaire::test_annulation_pendant_l_inventaire`, sans rapport avec le module).
- Reste dans ce thème : `transitmovie` (film accéléré de l'ombre d'un bâtiment de l'université : à remplacer par une
  simulation d'ombre portée).
- **Aucun tag ni Release.**

### Reste à faire après le lot 1 bis — 62 animations « à venir » (état périmé : voir la section 0.3.1 ci-dessous)
Pour ajouter une animation : écrire `coupole/modules/anim/animations/<nom>.py` (classe héritant de `base.Animation`,
`ID` = identifiant ClassAction), renseigner sa classe dans `catalogue.ANIMATIONS`, ses textes dans `textes.py` ; les
tests génériques de `test_anim_gui.py` la prennent d'office.
- Coordonnées et mouvements (1) : transitmovie (film : à remplacer par une simulation de l'ombre d'un bâtiment).
- La Lune (12) : basketball, eclipsetable, fullmoondec, lunar_phaser, mooninc, moonphases, phaseDemonstrator,
  positionsdemonstrator, synodiclag, tidesim, lunarphasequizzer, moonbisector.
- Renaissance et orbites (9) : gravalgebra, venusphases, ptolemaic, keplers_third, synodiccalculator,
  configurationssimulator, ellipsedemo, gravcalc, earthorbitplot.
- Propriétés stellaires (5) : stellarvel, spectroparallax, stellarlum, lightdetector, hrexplorer.
- Lumière et spectres (8) : meltednail, spectrum010, emspectrum, bbexplorer, dopplershift, filters, hydrogenatom,
  threeviewsspectra.
- Exoplanètes (7) : hammerthrower, ca_extrasolarplanets_graph, ca_extrasolarplanets_starwobble, pulsarPeriodSim,
  radialvelocitydemo, transitsimulator, radialvelocitysimulator.
- Étoiles doubles et variables (4) : eclipsingbinarysim, lightcurve, centerofmass, wagonwheel.
- Astronomie antique (3) : smallangledemo, dipperclock, heliacalrisingsim.
- Divers (13) : solarsystemproperties, formationtemps (Système solaire) ; drivingthroughsnow ; fusion01, fusion02 ;
  milkywayrotationalvelocity, trafficdensity ; balloon, galacticredshift ; telescope10, buckets, snellslaw ;
  lookbacktimesim.

## 2026-10-14 — 0.3.1 : module « Animations », lot 2 (Lune, Renaissance, antique, stellaire)
Demande : toutes les animations restantes des thèmes Lune (12), Renaissance (9), astronomie antique (3), `transitmovie`
(simulation d'ombre au lieu du film), puis les 5 « propriétés stellaires » : **30 animations ajoutées, 60 disponibles**.
- [x] `.swf` décompilés avec JPEXS FFDec (30 animations) : réglages, défauts, bornes et données repris (ex. table des
  133 éclipses 2015-2044 ; listes d'étoiles proches et brillantes du diagramme HR ; étalonnages type spectral →
  température, corrections bolométriques, séquences des classes de luminosité, intensités des raies ; Vénus de
  Ptolémée : déférent 150, épicycle 108, Soleil 290 ; configurations : événements à `acos(a_int/a_ext)/ω` ; petits
  angles 20–60 et 1–3 ; flux : ampoules 20 à 500 W, 1 à 5 m ; vitesse stellaire : λ 655–657 nm, μ 0–10″/an, d 1–10 pc).
- [x] Calculs ajoutés à `astro.py` : angle de phase et fraction éclairée, périodes synodique/sidérale, 3e loi inversée,
  gravitation (G CODATA 2018), orbites terrestres (GM⊕ IERS), diamètre angulaire exact, phases moyennes de la Lune et
  argument de latitude (Meeus 49, 54), nœud lunaire (Meeus 47) et passages du Soleil aux nœuds, marée d'équilibre,
  précession IAU 1976, hauteur à l'aube et lever héliaque.  Nouveau `hr.py` : Stefan-Boltzmann, constantes solaires
  UAI 2015 (T☉ = 5 772 K), Pogson 2,5 et M_bol☉ = 4,74 (l'original : 2,51189 et 4,75), Doppler, 4,740 47 km/s ; et les
  étalonnages empiriques de l'original tels quels.  Données : `donnees_eclipses.py` (zones traduites, coquilles
  corrigées), `donnees_etoiles.py` (119 proches, 144 brillantes, 5 communes), étoiles de SIMBAD (J2000, précessées).
- [x] 30 fichiers dans `animations/` (vocabulaire_phases, ballon_phases, trois_vues, positions_phases, lune_horizon,
  questionnaire_phases, plans_bissecteurs, pleine_lune_declinaison, retard_synodique, marees, inclinaison_lune,
  table_eclipses, phases_venus (2 classes), configurations, periode_synodique, kepler3, excentricite,
  algebre_gravitation, gravitation, orbites_terre, petits_angles, horloge_grande_ourse, lever_heliaque, ombre_batiment,
  luminosite_etoile, flux_lumineux, vitesse_etoile, parallaxe_spectro, diagramme_hr) ; textes FR/EN dans
  `textes_lot2.py` ; `catalogue.LOT2`, `LOT2_BIS` ; `dessin.disque_phase`.  Rendu ≤ 5 ms par image (lever héliaque :
  fond de l'année mis en cache dans une image, 3 ms).
- [x] Corrigé en route : jour sidéral par rapport aux étoiles = `jour_sideral_s(ANNEE_SIDERALE_J)` (86 164,099 s).
- [x] SageMath (`verif_anim.sage`, conteneur `sagemath` 10.10) : nouvelles sections (synodiques par racine,
  3e loi par racine, gravitation, satellites et géostationnaire par racine, petits angles, marées, Vénus par la loi
  des cosinus, élongation maximale par la dérivée, instants des quadratures/élongations par racine, phases moyennes et
  F, Soleil aux nœuds 2026 par racine, précession par matrices de rotation, lever héliaque jour par jour, déclinaison
  écliptique, Stefan-Boltzmann/T☉, Doppler, flux, distances) → `tests/anim_reference_sage.json` (valeurs du lot 1
  inchangées).
- [x] Tests : `test_anim_calculs.py` (+21 : écarts à Sage ≤ 1e-9…1e-6, table des éclipses complète, zones traduites,
  précession contre astropy 1e-4°, Meeus 49.a, Sirius 11 août à 40,8° N), `test_anim_gui.py` (+5 : lot complet, clés
  de texte FR/EN des sources, souris, arrêt aux configurations, un jour solaire exact).
- [x] Aide F1, manifeste, manuels FR/EN (tableaux des 60 animations en quatre tableaux, 8 captures nouvelles
  via `outils/captures_anim.py`, calculs et résultats du lot 2), NOTICE (données reprises, SIMBAD), README, CHANGELOG
  FR puis EN, VERSION 0.3.1.
- [x] Validation locale (image coupole-test, Python 3.12, offscreen) : **747 réussis, 22 sautés, code 0** (688 avant) ;
  tests des animations sous Python 3.10 : 126 réussis.
- [x] Commit `1df3eea` poussé : CI `tests.yml` **6/6** (Linux, Windows, macOS × 3.10, 3.12).
- **Aucun tag ni Release.**

### Reste à faire après le lot 2 — 32 animations « à venir » (faites en 0.4.0 : voir ci-dessous)
- Lumière et spectres (8) : meltednail, spectrum010, emspectrum, bbexplorer, dopplershift, filters, hydrogenatom,
  threeviewsspectra.
- Exoplanètes (7) : hammerthrower, ca_extrasolarplanets_graph, ca_extrasolarplanets_starwobble, pulsarPeriodSim,
  radialvelocitydemo, transitsimulator, radialvelocitysimulator.
- Étoiles doubles et variables (4) : eclipsingbinarysim, lightcurve, centerofmass, wagonwheel.
- Divers (13) : solarsystemproperties, formationtemps ; drivingthroughsnow ; fusion01, fusion02 ;
  milkywayrotationalvelocity, trafficdensity ; balloon, galacticredshift ; telescope10, buckets, snellslaw ;
  lookbacktimesim.

## 2026-10-14 — 0.4.0 : module « Animations », lot 3 (les 32 dernières) : catalogue complet, 92 sur 92
Demande : les 32 animations restantes (lumière et spectres 8, exoplanètes 7, étoiles doubles et variables 4, divers 13) ;
films de l'original refaits en simulations ; données réelles reprises de l'original, origine vérifiée et citée, mises
à jour quand elles étaient périmées.
- [x] `.swf` décompilés avec JPEXS FFDec (scripts, textes, et sprites en SVG pour eclipsingbinarysim) ; sources
  ActionScript du dépôt flash-animations quand elles existent (galacticRedshift : spectre de M32 et sa provenance,
  filtres de Landolt 1992).
- [x] Nouveaux modules sans Qt : `lumiere.py` (Planck, Wien par la racine de x = 5(1 − e⁻ˣ), σ, photons, hydrogène
  avec masse réduite, Snell, Fresnel, Brewster, temps retardé, couleur CIE → sRGB, magnitudes U B V R),
  `deux_corps.py` (Kepler en SI, K et v_r, aire de recouvrement, transits, Soleil autour du barycentre par Standish +
  DE440), `donnees_lot3.py` (planètes NASA Fact Sheet, GM DE440, éléments de Standish, exoplanètes de la NASA Exoplanet
  Archive, 46 binaires CALEB, AME 2020…), `graphe.py` (axes lin/log, courbes, bandes de spectre en un dégradé) ;
  données `donnees/spectres.json.gz` (17 ko) et `donnees/binaires.json.gz` (70 ko), reproductibles par
  `outils/verif_anim/donnees_lot3.py` (courbes des binaires numérisées depuis les PNG de l'original).
- [x] 30 fichiers dans `animations/` (32 classes : clou_fondu, corps_noir, explorateur_spectres, spectre_em,
  effet_doppler, filtres, atome_hydrogene, kirchhoff, lanceur_marteau, vitesse_radiale (2 classes), barycentre_solaire,
  pulsar, transits, vitesses_radiales, binaire_eclipses, courbe_lumiere, centre_masse, repliement, proprietes_planetes,
  temperatures_formation, neige, fusion (2 classes), rotation_galaxie, ondes_densite, ballon_univers, decalage_galaxie,
  telescope, ccd, snell, regard_passe) ; textes FR/EN dans `textes_lot3.py` ; `catalogue.LOT3`.
- [x] Corrections de l'original : constantes SI exactes (σ 5,669 → 5,670 374 ; b 2,897 768 → 2,897 772 mm K ;
  h 6,6 → 6,626 ; c 3 × 10⁸ → 299 792 458), hydrogène 13,6 → 13,598 eV et 1 240 → 1 239,84 eV nm, sRGB normalisé,
  P = 0,1155 → 0,1158 j pour a = 1 R☉, binaires : brillance V par Planck et filtre V, exoplanètes 2007 → archive 2026
  (HD 209458 b 1,32 → 1,39 R♃ et e 0,07 → 0 ; a tiré de la période publiée), satellites 2006 → 2026 (Saturne 30 → 274),
  courbe de rotation de la Galaxie au-delà de 5 kpc par Eilers et al. 2019 (l'original montait à 292 km/s à 39 kpc).
  Binaires « à compléter » de l'original (RT CrB, V478 Cyg, V477 Cyg, DI Her, AG Phe, RZ Cas, AF Gem : paramètre
  volontairement faux) gardées comme exercices, signalées.
- [x] SageMath (`verif_anim.sage`, conteneur `sagemath`) : section lot 3 (racine de Wien, σ, Planck, σT⁴ par intégration
  numérique, raies de l'hydrogène par Rydberg, Snell par racine, Fresnel par les lois des sinus et des tangentes,
  Brewster par racine de r_p, temps retardé et dτ/dt par racines, v_r par dérivée numérique de la position, périodes,
  recouvrement par intégration des cordes, durée de transit de Seager et Mallén-Ornelas, conjonction, barycentre par
  matrices de rotation, bilans de fusion AME 2020, G en kpc, repliement par recherche exhaustive, ondes de densité par
  `solve`, loi de formation) → `tests/anim_reference_sage.json` (valeurs des lots 1 et 2 inchangées).
- [x] Tests : `test_anim_calculs.py` (+17 : écarts à Sage ≤ 1e-12…2e-4, barycentre à < 5 × 10⁻⁵ ua d'ERFA epv00,
  binaires complètes à < 0,07 de leurs mesures, régime établi des ondes de densité, années sans zéro, fiche NASA),
  `test_anim_gui.py` (+6 : catalogue complet 92/92, souris de 5 animations, atome qui absorbe puis réémet et s'ionise,
  lecture complète du CCD, courbe de lumière, préréglages réels).  Rendu ≈ 1 à 5 ms par image (spectres : dégradés
  uniques, courbes denses en trait fin).
- [x] Aide F1, manifeste, manuels FR/EN (deux tableaux de plus pour les 32, 10 captures nouvelles, calculs et résultats
  du lot 3, sources), NOTICE (sources des données, mises à jour), README, CHANGELOG FR puis EN, VERSION 0.4.0.
- [x] Validation locale (image coupole-test, Python 3.12, offscreen) : **803 réussis, 22 sautés, code 0** (747 avant) ;
  tests des animations sous Python 3.10 : 182 réussis.
- [x] Commit `12147d4` poussé : CI `tests.yml` **6/6** (Linux, Windows, macOS × 3.10, 3.12).
- **Aucun tag ni Release.**
- Le module Animations est complet : plus rien « à venir ».

## 2026-10-14 — 0.4.1 : retours d'utilisateur sur le module Animations (graphismes, formules, étiquettes, cartes)
Demande (retours sur la 0.4.0 sous Windows, 11 points) : rendu « sphère 3D » des astres, vraie typographie
mathématique, étiquetage anti-collision générique et test, côtes précises et projection réfléchie, sens du glisser,
rayons des saisons, étiquettes de la Grande Ourse et du lanceur de marteau, Soleil tronqué et éclipses de la table
rejouées, infobulle générique géante, ordre des thèmes, audit visuel des 92 animations.  Ajouts demandés en cours de
route : bouton « Version web », projections polaires et globe 3D du simulateur jour-nuit, garde-fous du glisser.

### Choix graphiques (alignés sur Coupole Web, dont la section « Choix graphiques » de PROGRESSION.md fait référence)
- Palette inchangée (`dessin.PALETTES`, identique au web).
- Astres (`dessin.astre`, appelée par `disque` et `Peintre3D.point` pour `soleil`, `lune`, `terre`, `mars` dès
  3,5 px) : dégradé radial au foyer décalé de 0,42 r vers la lumière (122 % → base à 0,55 → 70 % ; 132 % et 62 % quand
  un Soleil éclaire), lumière vers le dernier Soleil du panneau (oubliée à chaque `cadre()` et à chaque image), sinon
  d'en haut à gauche ; voile de nuit linéaire (0 jusqu'à 0,47, 62 % à 0,56, 80 % au limbe) ; Soleil : limbe assombri
  (118 % → base à 0,65 → 78 %) et halo 28 % → 0 jusqu'à r + min(0,9 r ; 26 px) ; phases de la Lune : même volume.
  Brosses en coordonnées relatives (ObjectBoundingMode) mises en cache : indépendantes de la position et du rayon.
  Les symboles (icônes de la table des éclipses, repères) sont passés en couleur explicite : plats.
- Étiquettes (`dessin.texte(..., fond=True)`, `dessin.etiquette`) : placeur commun par image (`debut_image`), 24
  positions candidates, coût recouvrement d'étiquettes × 4, d'objets × 1, hors toile × 8, + 0,02 × déplacement ; trait
  de rappel 0,9 px à 55 % ; cartouche fond 78 %, coins 4 px ; textes sans cartouche = obstacles, ramenés dans la toile,
  réduits s'ils sont plus larges qu'elle.  `× 10ⁿ` en vrai exposant dans les textes de la toile et des valeurs.
- Formules (`formule.py`) : même analyseur que le web (`formule.ts`, mêmes arbres testés), mise en page QPainter
  (fractions 0,82, exposants 0,68 à −0,42 t, indices à +0,2 t, radical, parenthèses étirées), italique mathématique
  Unicode de STIX Two Math (sous-ensemble OTF de 139 ko : Qt ne lit pas le woff2 du web), cache des mises en page ;
  textes riches de Qt (descriptions, libellés, valeurs) : formules en images PNG en ligne (data URL, rendu × 2,
  centrées sur l'axe mathématique).
- Glisser : le point saisi suit la souris (1 radian par rayon, compensé 1 / cos h en azimut, borné).
- Aide : propre à l'animation (texte « souris » s'il existe, sinon selon sphère et/ou objets), en petit sous la scène ;
  plus d'info-bulle sur la toile.  (Écart assumé : les deux textes « souris » qui étaient dessinés sur la toile —
  longitude/latitude, ombres d'éclipse — n'y sont plus, ils sont sous la scène.)
- Cartes : Natural Earth 1:50m (mêmes lignes que le web, `outils/verif_anim/cotes_natural_earth.py`, vérifié
  identique) ; tracé numpy → QPolygonF par copie mémoire (`dessin.polygone`), chemins en cache pour les cartes planes et
  polaires.
- Simulateur jour-nuit, quatre projections (comme le web) : équirectangulaire ; pôle Nord / pôle Sud (azimutale
  équidistante, bord à l'équateur ou 30° au-delà, méridiens tous les 15° — 30° marqués —, parallèles 15°, équateur
  plein, tropiques et cercles polaires (23,44°) en pointillé, longitudes 0°, 90°, 180° au bord, Terre tournant sous un
  terminateur fixe ou « Terminateur tournant », nuit et crépuscules méridien par méridien, boucle pair-impair) ; globe
  3D (orthographique, matrice de rotation réorthonormalisée, boule de commande, inertie ×0,9 par image jusqu'à 0,3 px,
  double-clic : point subsolaire, clic droit : observateur, vue de départ 25° N, 50° à l'ouest du point subsolaire,
  atmosphère `ciel` 55 % de 0,98 r à 1,06 r, sphère 135 % → base → 60 % centrée vers le point subsolaire, voile de nuit
  jusqu'à 30 %, lignes coupées au limbe au point exact, calottes de nuit exactes, axe des pôles, flèche « vers le
  Soleil », étiquettes au point visible le plus à droite).  Bureau en plus : molette = zoom du globe ; jour ou nuit
  polaire aux deux pôles dans les valeurs ; pas de découpe par le disque (coûteuse en QPainter) : inutile puisque tout
  est coupé au limbe.
- Garde-fous : orientation du globe toujours finie et orthonormée (sinon l'ancienne est gardée), `Vue3D` ignore les
  valeurs non finies ; test « fuzz » de 1 000 glissers pendant la lecture.
- Courbe de rotation de la Voie lactée (mêmes données que le web, `donnees/voie_lactee.json.gz`, copie compressée
  de son `voie_lactee.json` ; `outils/verif_anim/voie_lactee.py` et `voie_lactee_verif.sage`) : modèle de McMillan
  (2017) par galpy de 0,05 à 25 kpc (total `accent1` 2,6 px ; bulbe `accent3`, disques `equateur`, halo `arc1` en
  tirets), R0 = 8,21 kpc, v0 = 233,1 km/s ; mesures avec barres d'erreur : Eilers et al. 2019 (table 1, `texte`) et
  galkin (Pato & Iocco 2017, 2 à 5,25 kpc par intervalles de 0,25 kpc, `accent2`) ; képlérienne depuis M(<R) du
  modèle (galpy) ; masse dynamique v²R/G et masse du modèle dans les valeurs ; Galaxie vue du pôle Nord galactique à
  l'échelle (lueur exponentielle, anneaux de 5 kpc, barre de Wegg et al. 2015 à 30,5°, bras de Reid et al. 2019
  mesurés puis prolongés estompés, Soleil en haut avec le sens de rotation, cercle du rayon choisi).  Bureau : le fond
  de la Galaxie (disque, barre, bras) est rendu une fois par taille dans une image (les bras larges et transparents
  coûtaient 20 ms par image) ; points de mesure tracés sans réservation pour le placeur.  SageMath (conteneur
  `sagemath`) : vitesse du halo NFW à 1,2–1,3 × 10⁻⁴, masse du bulbe à 2,8 × 10⁻⁵ et 5,0 × 10⁻⁵ de galpy.
- Ombres d'éclipse : Soleil entier (centre à r + 8 px) ; « Rejouer une éclipse » : 133 éclipses, y = D sin 5,145° sin F
  ramené dans le domaine du type, curseur « instant ».
- Ordre des thèmes : Introduction, Coordonnées et mouvements, Lune, Astronomie antique, Renaissance, Système solaire,
  Petits corps, Soleil, Lumière et spectres, Télescopes, Propriétés stellaires, Étoiles doubles et variables,
  Exoplanètes, Voie lactée, Cosmologie.

### Fait
- [x] Socle : `dessin.py` (astres, placeur, `polygone`, `formule`, `formule_texte`, `debut_image`), `formule.py`
  (nouveau), `base.py` (aide sous la scène, formules dans les libellés et valeurs, molette, double-clic,
  `adresse_web`, rendu hors écran en ARGB32 prémultiplié comme l'écran), `gui.py` (bouton « Version web ↗ » vers
  `https://arp273-rose.github.io/coupole-web/#/a/<id>?réglages modifiés`, description avec formules), `catalogue.py`
  (ordre des thèmes).
- [x] Bogues des retours : sens du glisser ; rayons des saisons (découpe par panneau, du bord au limbe) ; Grande Ourse
  (étoiles réservées puis noms placés ; cadrage de toute la scène, la Terre ne sort plus à 2560 px) ; lanceur de
  marteau (tailles proportionnées au panneau, étiquettes placées) ; Soleil tronqué + mode « Rejouer » ; côtes et
  projections ; infobulle ; ordre des thèmes.
- [x] Audit visuel des 92 animations à 420 × 560, 1280 × 800 et 2560 × 1440 (planches avant/après) : corrigés
  `bbexplorer` (légende sous l'étiquette du maximum), `keplers_third` et `formationtemps` (noms des planètes placés),
  `hydrogenatom` (niveaux nommés seulement s'il y a la place), `obliquity` (libellé du plan), `siderealSolarTime`
  (horloges), `lunar_applet` (disque et textes de la phase), `stellarlum` (Soleil coupé ; formules), `sunsrays`
  (libellés des parallèles dans le globe en petite fenêtre), `transitmovie` (sol découpé au panneau), `emspectrum`
  (libellés des domaines en rangées), `earthorbitplot` (étiquettes en dernier), `ellipsedemo` (e = c / a en formule),
  `lightdetector` (formule du flux), `stellarvel` (v_r, v_t en formule), `phaseDemonstrator` (aide sortie de la
  toile), `eclipsetable` (icônes plates).
- [x] Tests : `tests/test_anim_rendu.py` (141 cas : chevauchement des étiquettes des 92 animations × 4 tailles × 3
  instants et des trois projections du jour-nuit, placeur, glisser, formules (mêmes arbres que le web), police, mise en
  page, textes riches, astres, côtes, terminateur exact, Soleil entier, 133 éclipses rejouées, aide, thèmes, lien web,
  projections polaires directe/inverse et tangence au cercle polaire, nuit du globe contre p·s, tronçons au limbe,
  souris du globe, fuzz 1 000 glissers × 5 animations, rendu rapide).
- [x] Performances (`QImage` prémultipliée, comme l'écran ; NAS chargé, charge 9 à 30) : médiane des 92 animations à
  720 × 470 ≈ 1,5 ms par image, avant ≈ 1,4–1,5 ms (mêmes conditions) ; les plus lentes 5–7 ms avant comme après
  (zodiaque, Grande Ourse, longitude/latitude ; Voie lactée ≈ 7 ms, au lieu de 25 ms avant le cache du fond) ; jour-nuit : équirectangulaire 1,4 ms, polaire 3,8 ms, globe 4,7 ms
  (minimum de 20 rendus).
- [x] Aide F1, manuels FR (80 p.) et EN (77 p.) : section « Rendu, formules et cartes (0.4.1) », captures nouvelles
  (jour-nuit pôle Nord et globe, éclipse rejouée, calculateur de Newton, lanceur de marteau, Grande Ourse) et toutes
  les captures d'animations régénérées ; CHANGELOG FR puis EN, NOTICE (Natural Earth, STIX Two Math), README,
  `LICENCES/OFL-STIX-Two.txt`, paquet (`*.otf` dans les données, copyright du .deb), VERSION 0.4.1.
- [x] Validation locale (image coupole-test, Python 3.12, offscreen) : **944 réussis**,
  22 sautés, code 0 ; tests des animations sous Python 3.10 : réussis.
- **Aucun tag ni Release.**
- [x] Commits `890de27` (rendu, formules, étiquettes, cartes, éclipses, aide, thèmes, version web) puis le suivant
  (jour-nuit aligné sur le web, garde-fous, Voie lactée) poussés : CI `tests.yml` **6/6** (Linux, Windows, macOS ×
  3.10, 3.12) ; au premier, macOS 3.12 rouge sur `test_qualite_inventaire::test_annulation_pendant_l_inventaire`
  (sensible au temps, sans rapport), vert à la relance.

## 2026-10-14 — 0.4.2 : machine d'Anticythère (93ᵉ animation), titres de panneaux, Kirchhoff, jour-nuit
Demandes : titres de panneaux qui se chevauchaient en fenêtre étroite (Phases de Vénus, Copernic et Ptolémée) ;
trois vues d'un spectre (ampoule devant le nuage annoncée « absorption ») ; globe 3D par défaut dans le jour-nuit ;
nouvelle animation « machine d'Anticythère » en 3D, adaptée d'Anticythere3D (même auteur), sans OpenGL.  Fait dans
Coupole Web d'abord (0.2.0), puis ici, avec le même rendu (section « Choix graphiques » du PROGRESSION.md de Coupole
Web, sous-sections « Titres de panneaux », « Trois vues d'un spectre » et « Machine d'Anticythère »).

### Fait
- [x] Kirchhoff (`animations/kirchhoff.py`) : `vue()` calcule les distances d'entrée dans le nuage et dans l'ampoule
  le long de la visée ; absorption seulement si le gaz est traversé avant l'ampoule ; visée arrêtée sur l'ampoule ;
  télescope sur un cercle de rayon 5,6 (tube hors du halo), étiquette hors du halo (`dessin.reserver(...,
  toujours=True)`).  `tests/test_anim_kirchhoff.py` (0° continu, 180° absorption, ampoule hors nuage, nuage seul,
  balayage contre une marche le long du rayon, étiquette hors du halo à 4 tailles).  Références inchangées.
- [x] Titres (`dessin.cadre`) : une ligne, deux lignes (panneau ≥ 150 px), forme courte (`titre_court`) ou « … » ;
  `titres_poses()` ; la toile suit la souris (info-bulle du titre complet sur un titre abrégé seulement, crochet
  `Animation.survoler`) et a un nom accessible avec les titres complets.  Test des 92 (93) animations à 420 et 300 px
  et aux autres formats, FR et EN.
- [x] Jour-nuit : projection par défaut « globe ».
- [x] Anticythère : `anticythere_meca.py` (sans Qt, identique à `src/calc/anticythere.ts`), `animations/anticythere.py`
  (QPainter : `QTransform` affine par plan, tri du peintre, cache `QImage` des cadrans 256–2048 px, couronne pour les
  faces cachées, spirales précalculées), `textes_anticythere.py`, catalogue (`LOT4`, `HORS_CLASSACTION`), lien croisé
  dans la description (`setOpenExternalLinks`).  SageMath : `outils/verif_anim/anticythere_verif.sage` →
  `tests/anticythere_reference_sage.json` (conteneur `sagemath`).  `tests/test_anim_anticythere.py` : tests du
  mécanisme d'Anticythere3D, références Sage, caméra (1 000 glissers aberrants), rendu des 6 vues × 2 éclatements × 3
  tailles, survol, toucher, manivelle, lecture, rendu rapide.
- [x] Mesures (`image()`, NAS chargé, charge 20–40, médiane de 20) : fermée 0,9–4,0 ms, ouverte 7,2–9,3 ms (420 et
  720 px) ; avant les couronnes et spirales précalculées, 13–18 ms.
- [x] Aide F1, manifeste (93 animations), manuels FR (84 p.) et EN (81 p.) : section « La machine d'Anticythère
  (0.4.2) », captures nouvelles et régénérées (`outils/captures_anim.py`), NOTICE, README, CHANGELOG FR puis EN,
  VERSION 0.4.2.
- [x] Validation locale (image coupole-test, Python 3.12, offscreen) : **1086 réussis, 22 sautés, code 0**.
- **Aucun tag ni Release.**

## 2026-10-14 — 0.5.0 : spectres physiques, Orion en 3D (94ᵉ animation), fiches au survol, couleur vraie, typographie
Fait dans Coupole Web d'abord (0.3.0), puis ici, avec le même rendu et les mêmes nombres (section « Choix graphiques »
du PROGRESSION.md de Coupole Web, sous-sections « Spectres sur bases physiques », « Orion en 3D », « Fiche au
survol », « Couleur vraie des étoiles », « Règle typographique »).  Données préparées et vérifiées hors dépôt (modèle
« spectres physiques » 1.0.0 ; jeu « Orion 3D » avec ses décisions du 14/10/2026), intégrées par
`outils/donnees_etoiles_reelles.py DOSSIER_SPECTRES DOSSIER_ORION` (lancé dans l'image coupole-test : la matrice
ICRS → galactique y est calculée par astropy).

### Fait
- [x] Données (`coupole/modules/anim/donnees/`) : `modele_spectres.json.gz`, `spectres_atmosphere.json.gz`,
  `couleurs_etoiles.json.gz`, `orion3d.json.gz`, `fiches.json.gz` (321 fiches compactées, alternatives du Trapèze
  complétées par la moyenne Gaia DR3 402 ± 4 pc), `etoiles_reelles.json.gz`, `orion/*.webp` (4 images CC BY 4.0) ;
  `MANIFEST.in` et `pyproject.toml` : `*.webp`.  Références communes dans `tests/` : `spectres_physiques_reference.json.gz`,
  `couleurs_reference.json`, `orion3d_reference.json` (`outils/verif_anim/references_etoiles.py`),
  `typographie_cas.json`, `typographie_reference.json`, `etoiles_reelles_sage.json`.
- [x] Moteur `spectres_physiques.py` copié tel quel ; `spectre_physique.py` (bande de spectre en `QImage` n × 1 mise
  en cache, remarques) ; Explorateur de spectres et Parallaxe spectroscopique refaits (mêmes valeurs que le web).
- [x] `orion3d_geo.py` (géométrie, identique à `src/calc/orion3d.ts`) et `animations/orion3d.py` (QPainter :
  `QRadialGradient` pour les lueurs, tubes en polylignes, images par `QTransform` affine) ; catalogue (`LOT5`,
  `HORS_CLASSACTION`, thème `ismstarformation`), textes `textes_orion.py`.
- [x] Fiche au survol : `Animation.survolable / objet_sous / objets_ordonnes`, `Toile` (survol, clic ou toucher sans
  glisser, Tab par `focusNextPrevChild`, flèches, Échap ; `StrongFocus`), `fiche_flottante.py` (`QFrame` transparent
  à la souris, `placer_fiche` identique au web, compacte sous 560 × 480, description accessible de la toile),
  `fiche_texte.py` (identique au web) ; crédits des images sous la scène (`l_credits`, liens actifs).
- [x] Couleur vraie (`couleur_etoile.py`, `etoiles_reelles.py`) : Grande Ourse 3D (distances SIMBAD), horloge,
  lever héliaque, comparaison des repères, diagramme HR (case « Couleur = température »), parallaxe.
- [x] Règle typographique : `typographie.py` (formateur commun, copié), `typo.py` (règle des animations) appliqués
  dans `dessin.texte/etiquette` et aux valeurs ; `nombre()` écrit « − » ; unités des sources en exposants ; champs
  numériques à la virgule en français (`QLocale`) ; textes : milliers en espace fine (normaliser), indices hors
  formule récrits ; `formule.py` : indice d'un mot entier en romain (λ_max, a_int).
- [x] SageMath : `outils/verif_anim/etoiles_reelles_verif.sage` → `tests/etoiles_reelles_sage.json` (1 pc =
  3,261563777 al ; 302 distances, écart relatif ≤ 5 × 10⁻⁴ ; Trapèze 401,98 −3,95/+4,03 pc ; matrice galactique à
  10⁻⁷ de sa définition).
- [x] Tests : `tests/test_anim_etoiles_reelles.py` (23 : moteur des spectres, contrôles physiques, ancien étalonnage,
  couleurs, géométrie et fiches identiques au web, placement, objets à fiche des six animations, survol / toucher /
  clavier, 300 glissers aberrants et transitions, crédits et images, durée de rendu, formateur commun, textes, valeurs
  et toile des 94 animations selon la règle, délimiteurs extensibles, valeurs Sage) ; tests du catalogue à 94.
- [x] Aide F1, manifeste (94), manuels FR (88 p.) et EN (86 p.) : section « Spectres physiques, Orion en 3D, fiches au
  survol (0.5.0) », tableau des animations, sources ; captures nouvelles ; CHANGELOG FR puis EN, README, NOTICE
  (sources des spectres, crédits exacts des images, CC0 Zucker, CC BY-SA Stellarium et CIE), VERSION 0.5.0.
- **Aucun tag ni Release.**

## 2026-10-14 — 0.6.0 : navigation par modules, questions, ressources, sauvegarde ; Orion en 3D refaite ; spectres lissés
Fait dans Coupole Web d'abord (0.4.0), puis ici, avec les mêmes données et le même rendu (section « Choix graphiques »
du PROGRESSION.md de Coupole Web, sous-sections « Modules, questions et ressources », « Sauvegarde », « Orion en 3D
(0.4.0, refaite) », « Spectres (0.4.0) »).

### Fait
- [x] Contenus importés par `outils/importer_contenu.py DOSSIER` dans `coupole/modules/anim/classe/donnees/` (24
  modules, 517 questions, 110 fiches, 14 tables, 109 schémas, 58 + 3 images, index de recherche, ressources liées) ;
  moteur des questions (`classe/moteur_questions.py`) et sauvegarde (`classe/sauvegarde.py`) recopiés tels quels ;
  références : `tests/classe_banque_empreintes.json` (8 370 instances, identiques au web), `tests/sauvegarde_cas.json`
  (34 cas). Ajouter des questions = relancer le script.
- [x] `classe/contenu.py` (données, recherche FR/EN pondérée comme le web), `classe/stockage.py` (JSON atomique dans le
  dossier de configuration, copie `.prec`, écriture différée de 400 ms et à la fermeture, version future jamais
  écrasée, reprise des réglages d'interface.json), `classe/schema_qt.py` (port de schema_svg.ts : QFontMetricsF, cadre
  de vue, contrôle de recouvrement), `classe/figure_qt.py` (figures des questions), `classe/ressources_qt.py` (fiches,
  tables, images avec crédit, fenêtres de ressources, aperçu), `classe/gui.py` (accueil, module, question, recherche,
  Mes modules, progression, fil d'Ariane, export / import / réinitialisation avec copie et annulation).
- [x] Panneau « Animations » : boutons Modules / Animations / Mes modules / Ma progression ; une animation ouverte
  depuis un module bascule sur le catalogue ; réglages des animations repris de la sauvegarde et gardés à chaque
  changement (`appliquer_reglages`).
- [x] Orion en 3D refaite (`animations/orion3d.py`, `nebuleuses_orion.py` + `tests/nebuleuses_orion_reference.json`) ;
  photographies retirées (`donnees/orion/`) ; `dessin.forcer_theme` (ciel nocturne) ; fiches : traduction des notes et
  sources françaises en anglais (`fiche_texte.traduire_en`, même chose au web).
- [x] Spectres : `outils/verif_anim/intensites_fines.py` (physique du modèle, 2 765 états, étalonnage PCHIP ; écart aux
  types entiers 0,010 sur 100) → `donnees/intensites_fines.json.gz` ; `spectres_physiques.pchip` ; références
  régénérées (`outils/verif_anim/references_spectres.py`) ; contraste pédagogique.
- [x] Tests : `tests/test_classe.py` (données, moteur, sauvegarde, typographie, schémas, rendu des 517 questions, pages,
  Mes modules, stockage, réglages), Orion et spectres dans `test_anim_etoiles_reelles.py`.
- [x] Aide F1, manuels FR (92 p.) et EN, captures (`outils/captures_anim.py`), NOTICE (licences et crédits exacts),
  CHANGELOG FR puis EN, README, VERSION 0.6.0.
- **Aucun tag ni Release.**

## 2026-10-14 — 0.7.0 : passe finale avant publication (présentation, audit automatisé, paquets)
Consigne : « tout joliment moderne, mais léger et fonctionnel, tu testes tout ».  Captures hors écran avant/après de
toutes les vues (modules OHP, archives, qualité, données, cosmologie, sites, machine, animations, accueil des modules,
module, question, recherche, Mes modules, Ma progression, fiche, table, image, préférences, aide F1) à 1024 × 600 et
1600 × 1000 dans les deux thèmes, puis à 1920 × 1080 × 2 (4K à 200 %) et 1280 × 720 × 1,5 ; regardées une à une.

### Défauts trouvés et corrigés
- Accueil : cartes de largeurs inégales, « 1 tables », « 0 images », texte coupé à droite → grille à colonnes égales
  (`GrilleCartes`), carte dessinée d'un seul tenant (`Carte`, un widget au lieu de cinq), zéros omis, singulier.
- Bouton de la vue courante non distingué (états cochés invisibles) ; onglets vides cliquables ; en-tête de module
  sur trois rangées ; « Ma progression » à double ascenseur ; pourcentage sans espace fine.
- Question : panneau « Ressources liées » de 25 % de large même vide, texte coupé avec ascenseur horizontal → panneau
  (≥ 980 px), menu « ★ n » sinon, rien s'il n'y en a pas ; figure de 420 px qui cachait les choix en 1024 × 600 →
  45 % de la hauteur ; icône plein écran sombre sur sombre ; choix sélectionné en bleu plein (texte peu lisible dans
  le thème clair) → encadré.
- Figures : 100 questions avec un texte noir sur un fond dessiné sombre dans le thème clair (« (B) Voie lactée »
  illisible) → couleur lisible choisie selon la surface peinte dessous (contraste ≥ 3, mêmes candidats que
  `figure_svg.ts` du web, liseré pour l'orange de la réponse).
- Schémas : recouvrements avec la police réelle (fragilité Windows) → texte resserré au dessin s'il dépasse la chasse
  estimée (`mesure_affichee`) : zéro recouvrement quelle que soit la police (test ×1,4).
- Animations à 1024 × 600 : la scène (250 px minimum) passait sous les réglages (rangées en flux non comptées dans la
  hauteur minimale) → `Animation._hauteur_minimale`, la page défile.
- Nombres : « 3.0 arcmin », « 8.0 Mo/s », « 30.4 Go » en français → `QLocale.setDefault` selon la langue de Coupole,
  `i18n.decimal` ; « −0,300 » en Cosmologie.
- Fenêtres de ressources sans titre visible, table étirée sur la dernière colonne → en-tête, taille au contenu.
- Plantages trouvés par l'audit : configurations planétaires à orbites égales (ZeroDivisionError dans un slot) ;
  molette énorme sur le globe (OverflowError) ; module dont le panneau échoue en construction (le panneau à moitié
  construit recevait showEvent : arrêt de l'application) ; fenêtre de ressource fermée puis rouverte aussitôt (le
  `destroyed` de l'ancienne retirait la nouvelle du registre).
- Thème : `setStyle(Fusion)` refait à chaque changement (ligne des plantages natifs de la 0.6.0 sous Windows/macOS) →
  posé une fois ; feuille de style seulement si elle change.  Coût restant d'un changement de thème : le repolissage
  de ~1 200 widgets par Qt (0,6–0,8 s de processeur sur le NAS très chargé) ; c'est la seule opération qui dépasse
  100 ms, documentée.
- Explorateur de spectres / parallaxe : `spectre()` 67 → 16 ms (raies voisines par dichotomie, constantes de profil
  précalculées ; résultat identique au bit sur 18 000 valeurs).

### Tests
- `tests/test_passe_finale.py` : 517 questions notées (bonne/mauvaise, réponse vue), lisibilité des textes de figures,
  94 animations × chaque réglage/bouton (aucune exception ; temps processeur du fil graphique ≤ 100 ms, 300 ms en CI,
  deux passages), glissers aléatoires sur les 94, export → effacement → import identique, import d'un export web,
  langue/thème à chaud, ressources rouvertes, effacement puis thème (plantage 0.6.0), fermeture/réouverture, module
  défectueux.
- Fragilités d'ordre : `test_fiche_en_ligne_vers_cosmologie` (sélection perdue quand la liste des objets OHP est
  reconstruite par un chargement en fond : l'application garde désormais la sélection, le test attend la fin des
  chargements et resélectionne) ; `test_schemas_sans_recouvrement` (police du système : voir plus haut).  Suite
  complète en ordre aléatoire (pytest-randomly, plusieurs graines).
- `coupole/essai_fumee.py` (`python -m coupole.essai_fumee`) : fenêtre, modules, 94 animations, questions, ressources,
  WebP, police mathématique, thème, langue ; appelé dans release.yml pour Windows, macOS et Linux ;
  `QT_ATTENDUS` : greffons WebP et SVG.  release.yml : entrée `essai` du workflow_dispatch (rien publié).

### Données
- Banque de questions : corrections de la contre-expertise recopiées (commit séparé), empreintes recalculées.

### Mesures (NAS peu chargé, charge 3, temps processeur du fil graphique, `time.thread_time`)
| Opération | Avant | Après |
|---|---|---|
| Changement de thème, fenêtre neuve | 0,63–0,74 s (NAS chargé) | 0,20–0,26 s |
| Changement de thème, animation et 3 fenêtres ouvertes | 2,7 s (NAS chargé) | 0,29–0,33 s |
| Changement de langue (tout reconstruit) | 0,52 s (NAS chargé) | 0,24–0,25 s |
| Pages des modules (accueil, module, question, progression, Mes modules) | — | 3–56 ms |
| Fiche, table, image (fenêtre) | — | 6–43 ms |
| Explorateur de spectres : changement de classe | 87–99 ms | 21–62 ms (bande 67 → 16 ms) |
| Première ouverture des animations (avec import et lecture des données, sans cache de bytecode) | jusqu'à 205 ms | ≤ 160 ms (spectrum010), médiane ~60 ms |
| Réglages, boutons, pas des 94 animations | — | tous ≤ 100 ms (test, deux passages) |
- Le changement de thème et de langue reste au-dessus de 100 ms : Qt repolit ~930 widgets avec la feuille de style ;
  opérations volontaires et rares, mesurées et bornées par le test `test_langue_et_theme_a_chaud_partout`.
- Fausse fuite repérée en mesurant : sans boucle d'événements, `deleteLater` ne détruit rien (les panneaux remplacés
  par un changement de langue semblaient s'accumuler) ; l'application (boucle `exec`) n'est pas touchée, les tests
  appellent désormais `sendPostedEvents(DeferredDelete)`.
- Ordre aléatoire : suite complète verte avec pytest-randomly, graines 11, 22, 33 (et 2 pour test_interface +
  test_adaptatif) ; deux fragilités de plus trouvées et corrigées à la racine : une fenêtre de test laissée visible
  recevait les déplacements de souris du test suivant (`test_dialogue_dossier_natif_ou_qt_selon_le_reglage`), et une
  minuterie anonyme survivait à sa page (voir CHANGELOG).

## 2026-10-15 — 0.7.0 (suite) : passage au standard du kit commun des applications de bureau
Demande confirmée par l'utilisateur : standard de `_kit_windows` (modèle Anticythere3D 1.4.0), posé par
`poser_le_kit.py Coupole --multiplateforme --confidentialite`.
- **Gabarits enrichis de ce que Coupole avait de plus** (commit du dépôt local `_kit_windows`, options génériques) :
  entrée `essai` du workflow (rien publié), `qt_attendus`, `essai_embarquees`, `paquet_deb` (script du dépôt + essai
  dans un Ubuntu nu), `--check` sous Windows, installeur bilingue, lien `~/.local/bin/<tech>` + avis PATH ;
  `updater.verifier_archive` (liens, bombes de décompression, sans plafond fixe), `page`/`actifs` ; `reporting` :
  identifiant aléatoire au lieu du nom de la machine (que le gabarit envoyait !), masquage hôte/utilisateur, champs
  bornés.  Tests du kit : 298 réussis.
- **Coupole** : `updater.py`, `reporting.py`, `interface_kit.py` à la racine (identiques au gabarit ; `py-modules`
  pour pip) ; `core/maj.py` et `core/rapports.py` réduits à l'adaptation (paquet `.deb`, pip, lanceur ; dossier de
  données, accord et identifiant repris des réglages ≤ 0.6, borne de 64 ko, crochets, faulthandler armé avant le relevé
  de la trace précédente mise de côté, point de collecte factice pendant les essais) ; `coupole --check`
  (`essai_fumee` + kit, style, logo, manuels) ; boîte de fichiers Qt complète par défaut sous Linux (migration une
  fois) ; logo dans « À propos », `generer_icones.py` recopie la source unique ; `kit.json` complet.
- **Essais réels** : paquet Linux construit localement (`build_unix.py` du kit : 186 Mo, archive de MAJ 24 Mo sans
  aucune donnée utilisateur) ; mise à jour réelle dans un Ubuntu nu : paquet 0.4.1 PUBLIÉ installé par son
  installer.sh → 0.7.0 par l'ancien `maj.py` de la 0.4.1 → `--check` OK avec le python/ de la 0.4.1 → 0.7.1 par le
  nouveau module commun, interpréteur toujours exécutable ; `.deb` 0.7.0 installé par apt, `--version`, `--check`,
  désinstallation propre.  `tests/test_kit.py` (10).
- Aucun rapport n'est parti vers le vrai serveur pendant les essais (COUPOLE_SANS_RESEAU → point de collecte
  factice ; accord jamais donné dans les essais).

## 2026-10-15 — 0.7.1 : recherche bilingue, favoris, bibliothèque, « Maintenant », ombres d'éclipse, fusion
Fait dans Coupole Web d'abord (0.6.0), puis ici, avec les mêmes moteurs et les mêmes cas de référence (section « Choix
graphiques » du PROGRESSION.md de Coupole Web, sous-sections « Recherche, favoris, bibliothèque, installation »,
« Simulateur des ombres d'éclipse », « Chaîne proton-proton, cycle CNO »).

### Fait
- [x] **Recherche bilingue** : `classe/recherche.py` (= `src/contenu/recherche.ts`) ; `classe/contenu.documents()` et
  `index()` ; cas `tests/recherche_cas.json` produits par `outils/cas_recherche.py CHEMIN_WEB` (unitaires, petit
  corpus, 97 recherches sur les 817 documents réels : mêmes 8 premiers résultats et mêmes points qu'au web) ;
  page de recherche en `QTextBrowser` (groupes dans l'ordre du meilleur résultat, mots en gras surlignés, titre de
  l'autre langue, lien ☆/★, « favoris seulement ») ; catalogue des animations par le même moteur.
- [x] **Sauvegarde version 2** (favoris) : `classe/sauvegarde.py` et le dossier de référence
  (`_sources_externes/contenu_coupole/questions/progression` : `sauvegarde.py`, `generer_cas.py`, schéma,
  `SAUVEGARDE.md`) ; 39 cas recopiés ici et au web.
- [x] **Favoris** : `classe/favoris_qt.py` (bouton étoile accessible, action de menu Ctrl+D, icône) ; abonnements
  faibles à la sauvegarde (`Stockage.abonner_faible`, `weakref.WeakMethod` : un widget détruit est oublié — un
  rappel branché sur `destroyed` faisait planter la suite de tests dans un autre fichier) ; accueil, page « Mes
  favoris », collections au second plan, réinitialisation partielle, import qui compte les favoris.
- [x] **Bibliothèque** : `PageBibliotheque` (onglets, arbres par module, grilles d'icônes, vignettes aux moments
  creux : photos, schémas peints par `schema_qt.peindre`, animations par `Animation.image`).
- [x] **Maintenant** : `anim/maintenant.py` (= `src/calc/maintenant.ts`, 165 cas zoneinfo par
  `outils/cas_maintenant.py`) ; `Animation.maintenant(m)` dans les 19 animations datées ; boutons de la barre,
  « Ma position » = menu des sites connus (`core/sites.py`), « En direct » (QTimer, arrêté si l'on touche la date ou
  relance la lecture).
- [x] **Ombres d'éclipse** : `anim/eclipses_geo.py` (= `eclipses_geo.ts`, cas `tests/eclipses_geo_cas.json` par
  `outils/cas_eclipses_geo.py`) ; `animations/ombres.py` refait (vue de côté à deux échelles, agrandissement × 6
  indiqué, vue 3D, rejeu DE440) ; données `donnees/eclipses_geometrie.json.gz` par
  `outils/verif_anim/geometrie_eclipses.py` (python-lab, skyfield 1.54, de440s.bsp ; positions astrométriques pour le
  Soleil, apparentes pour la Lune, comme les tables de la NASA : gamma retrouvés à 10⁻⁴ près) ; 133 / 133 types.
- [x] **Fusion** : νₑ, particules agrandies (≥ 10 px), étiquettes par le placeur, légende.
- [x] **Glisser** : saisie retentée au mouvement si rien n'a été saisi à l'appui ; focus pris à l'appui.
- [x] Aide F1, manuels FR et EN (section « Recherche, favoris, bibliothèque, Maintenant (0.7.1) », captures nouvelles
  par `outils/captures_anim.py`), CHANGELOG FR puis EN, README, VERSION 0.7.1.
- **Aucun tag ni Release.**

## 2026-10-15 — version 0.7.2 : Banque OHP, télécharger sans manuel
Retour d'un étudiant (0.4.1, Windows) : clic droit sur une image → seulement « Ouvrir (rien de téléchargé) » ; le
chemin réel (objets → « Traiter cette sélection → » → onglet Traitement → Lancer) introuvable. Cause aggravante
mesurée : en 1366 × 768, le bouton « Traiter cette sélection → » était SOUS le bord de la fenêtre (la page du module
défilait : l'onglet Traitement imposait sa hauteur minimale à tout le QTabWidget, et la zone défilante prenait la
hauteur « souhaitée » des tableaux comme minimum).
- Bouton principal « Télécharger (N images · X Go → ≈ Y Go en XISF) » (style `QPushButton#principal`) sous la liste
  des images ; dossier demandé la première fois ; progression + Arrêter sous le bouton. « Traiter » → « Télécharger »
  partout (onglet *Téléchargement*, réglages sous *Options*) ; noms internes et CLI inchangés.
- Menus contextuels (images, cibles) qui commencent par « Télécharger … » ; double-clic qui propose de télécharger.
- Guide en trois étapes au premier lancement (Aide > Guide de démarrage), plus d'objet choisi d'office, listes vides
  explicites, info-bulle par en-tête de colonne (`ModeleTableau.bulles_entetes`), colonnes clés d'abord
  (`memoire.entete(..., defauts_anterieurs=)` migre l'ancien ordre par défaut), onglets dans l'ordre de l'usage.
- Mise en page : onglets Téléchargement et Lots dans leur propre zone défilante, séparateur du catalogue en hauteur
  « Ignored » (8 lignes au moins) → bouton visible en 1366 × 768 à 100 % et 125 % (test).
- Archives : bouton « Télécharger la sélection (N · taille) » principal sous le tableau, menu multi-sélection qui
  commence par « Télécharger … », double-clic qui propose.
- Tests : `tests/test_parcours_debutant.py` (9, serveur local seulement). Captures avant/après : scratchpad
  `captures/ergonomie_ohp_*` ; manuel : `ohp_guide_*.png`, `ohp_menu_*.png`, catalogue et Téléchargement refaites.
- Travail fait dans un worktree séparé (`Coupole-ergo`) : une autre tâche modifiait le module Animations dans le
  dossier principal.

## 2026-10-15 — 0.7.2 : « Gravité et orbites » (95ᵉ animation, d'après PhET)
Demande : une animation inspirée de la simulation PhET « Gravity and Orbits » (University of Colorado Boulder), montrée
en cours, d'abord dans Coupole Web (0.6.1) puis ici, avec le même rendu et les mêmes nombres (section « Choix
graphiques » du PROGRESSION.md de Coupole Web, sous-section « Gravité et orbites (0.6.1) »).

### Licence
- Vérifiée en ligne le 15/10/2026 (pages « Licensing » et « Historical Software Agreement » de phet.colorado.edu,
  rendues par Playwright) : simulations CC BY-NC 4.0 depuis le 29/03/2026, CC BY 4.0 avant ; code MIT ou GPL (anciens
  dépôts phetsims ; le dépôt actuel n'est pas public) ; « PhET » marque des Regents of the University of Colorado.
- Rien n'est repris (ni code, ni image, ni texte, ni logo) : idée et liste des fonctions seulement ; crédit « D'après
  la simulation PhET « Gravity and Orbits » (University of Colorado Boulder) » dans la fiche, l'aide F1, les manuels,
  le README et `NOTICE` (licences citées, sans s'appliquer).

### Fait
- [x] `anim/gravite_meca.py` (sans Qt, jumeau de `src/calc/gravite.ts` : Yoshida 4, pas adaptatif, collisions,
  périodes par passages, traces, courbure de la Lune vue du Soleil) ; cas communs `tests/gravite_cas.json` par
  `outils/cas_gravite.py CHEMIN_WEB` (nombres identiques au bit près dans les deux langages : seulement + − × ÷ √).
- [x] État réel du 1/01/2026 (DE440) : `outils/verif_anim/etat_initial_gravite.py` (python-lab, skyfield 1.54,
  de440s.bsp) ; orbites ramenées dans l'écliptique par rotation autour de la ligne des nœuds (la projection z = 0
  donnait une Lune à 26,99 j ; un cercle de Kepler, 27,05 à 27,81 j selon la phase).
- [x] SageMath : `outils/verif_anim/gravite_orbites_verif.sage` (120 bits pour les conditions initiales, DOP853 à
  10⁻¹³) → `tests/gravite_orbites_sage.json` : Terre 365,2563 / 365,2571 j, Lune 27,3382 j (S–T–L) et 27,2846 j (T–L),
  ISS 92,867 min, comète 670,97 j ; rapport des accélérations de la Lune Soleil / Terre 2,198.
- [x] `animations/gravite_orbites.py` (QPainter ; même mise en page, mêmes couleurs, mêmes valeurs que le web :
  références `tests/references/animations.json` de Coupole Web régénérées et rejouées), `textes_gravite.py` (textes
  FR/EN, exportés vers le web), catalogue (`LOT6`, `HORS_CLASSACTION`, thème `renaissance`), module Renaissance
  (`ANIMATIONS_AJOUTEES` de `outils/importer_contenu.py`), recherche (cas régénérés, 101 recherches).
- [x] Rendu : traces en traits de 1 px (600 points au plus, encart 240) — un trait de 1,2 px faisait remplir par Qt le
  contour de la trace qui se recoupe (Lune en vue « Modèle ») : 73 → 8 ms pour l'image la plus chargée (NAS à charge
  40) ; même choix au web.
- [x] Tests `tests/test_anim_gravite.py` (20) ; aide F1 ; manuels FR (101 p.) et EN (100 p.) : section « Gravité et
  orbites (0.7.2) », 8 captures (`CAPTURES_SEULEMENT=gravite outils/captures_anim.py`) ; CHANGELOG FR puis EN, README,
  NOTICE, manifeste, VERSION 0.7.2.
- **Aucun tag ni Release.**

## 2026-10-19 — 0.8.0 : Partages du DU, astrométrie en ligne, Calculateurs de TD (branche `partages-du-du`, fusionnée)

- [x] **Partages du DU** (`coupole/modules/partages/`) : client WebDAV réduit à PROPFIND/GET/PUT conditionnel/MKCOL,
  structure devinée, tableaux contrôlés (date ambiguë tranchée par le nom du fichier, ajout), outil Parallaxe (Lune :
  directions astrométriques ramenées aux directions géométriques avant la triangulation — le temps de lumière diffère
  entre observateurs, ≈ 20 km d'erreur sinon ; Lune saturée signalée), dépôt conditionnel, menu *Aide > Guide des
  partages*, ligne de commande. Corrections : imports relatifs du panneau Parallaxe (`.....core`), « 50s » lu comme
  le Sud, rapport sans QGuiApplication (ligne de commande), format de date du dépôt (le plus fréquent du tableau),
  rangement des téléchargements d'après l'en-tête ou le tableau.
- [x] **Astrométrie** : `core/astrometrie.py` (chaîne en-tête → ASTAP → astrometry.net local → nova) et `core/nova.py`
  (API officielle, clé dans `nova.json` 600, accord avant chaque lot, image allégée, WCS ramenée, une soumission à
  la fois, cache par empreinte, reprise). Banque OHP : case « Sans ASTAP : résoudre les images sans solution ».
  Archives : pas d'étape astrométrique (les produits ont leur WCS).
- [x] **Calculateurs de TD** (`coupole/modules/td/`) : Parallaxe (TP du cours), lecteur de coordonnées tolérant (cas
  communs avec Coupole Web : `tests/td_coordonnees_cas.json`), corde (astropy), surface (Vincenty), flèche,
  profondeurs, calcul exact, DE440/Meeus, TLE CelesTrak en cache, incertitudes, dessin avec loupe, export CSV.
- [x] **Temps sidéral** : arc de H par défaut, encadré « Dans l'hémisphère Sud » (desktop : description de
  l'animation ; web : fiche « Ce qu'il faut voir »), vérifié par SageMath.
- [x] Références : `outils/verif_parallaxe/references_skyfield.py` (skyfield + DE440 + IERS du jour),
  `verif_parallaxe.sage`, `outils/verif_td/verif_td.sage` et `references_td.py`, `outils/verif_anim/
  temps_sideral_sud_verif.sage`.
- [x] Dépendances `jplephem` et `sgp4` (MIT) : requirements, extras `parallaxe` et `test`, `kit.json`,
  `bibliotheques.EMBARQUEES` (essai réel SGP4 dans les paquets).
- [x] Manuels FR/EN (sections Partages du DU, astrométrie en ligne, Calculateurs de TD, hémisphère Sud ; captures
  `outils/captures_partages_td.py`), CHANGELOG FR puis EN, README, VERSION 0.8.0.
- [x] **Animation « L'atmosphère terrestre »** (96ᵉ, `earthatmosphere`, thème Télescopes) : `anim/atmosphere_calc.py`
  (masse d'air, extinction, réfraction, Ciddor, aplatissement, avance du lever), `animations/atmosphere.py` (quatre
  vues), données `anim/donnees/atmosphere_eso.json` (ESO SkyCalc, `outils/verif_atmosphere/donnees_atmosphere.py`),
  vérification `outils/verif_atmosphere/atmosphere_verif.sage` → `tests/atmosphere_sage.json`.
- **Aucun tag** : publication sur accord.

## 2026-10-20 — 0.8.2 : navigation et atmosphère

- [x] Atmosphère, vue Réfraction : le Soleil suit la hauteur (bureau et web).
- [x] Navigation : Modules · Animations · Bibliothèque · Favoris · Progression ; onglet « Animations » retiré de la
  Bibliothèque (doublon). Textes, aide et manuels FR/EN mis à jour.
- [x] Captures refaites (`outils/captures_anim.py fr|en docs/manuel/img`, la barre
  a changé) puis recompiler les manuels (`docs/manuel/compiler.sh`, date à mettre à jour).


## 2026-10-21 — 0.8.3 : atmosphère

- [x] Réglages montrés selon la vue ; épaisseur optique le long de la visée (τ × X) ; courbe de réfraction 0–90° ;
  rayon dessiné avec une compression horizontale fixe (× 4). Captures de l'atmosphère et manuels refaits.

## 07/12/2026 (suite) — fiche « Parallaxe et distance » et Proxima en Gaia DR4 (non publié)
- [x] Contenu externe (`_sources_externes/contenu_coupole/ressources`, privé) : fiche `stellarprops2_parallax` (FR/EN,
  `source/fiches/11_stellarprops2.yaml`) : DR4 publiée le 2/12/2026, 66 mois, ≈ 2,8 milliards de sources, données d'époque ;
  biblio `gaiadr4` (`source/sources.yaml`) = Gaia Collaboration, Brown et al., « Gaia Data Release 4. Content and
  Properties », arXiv:2612.06191 (accepté dans A&A ; titre, auteurs, résumé vérifiés sur l'API arXiv le 7/12).
  `construire.py --apercu` puis `outils/importer_contenu.py …/contenu_coupole` : seuls `fiches.json.gz` et
  `sources.json.gz` changent (web : `public/contenu/fiches/stellarprops2_parallax.json`, `public/contenu/sources.json`).
  Aucune autre mention « DR4 annoncée / à venir » dans le contenu ni les deux applis (grep FR/EN). NOTICE (bureau et
  web) : même référence précisée.
- [x] Animation « parallaxe » (parallaxdiag) : Proxima 768,0665 mas (DR3) → **768,0851 mas** (DR4, brute 768,0238 ±
  0,0102, biais −61,3 µas). Requête dédiée ajoutée à `outils/gaia_dr4/requete_gaia_dr4.py` (étape 7, réponse brute
  `brut/proxima_parallaxe.csv`, 11:31 TU, DR3 et DR4 sur la même ligne). SageMath `outils/gaia_dr4/proxima_parallaxe.sage`
  → `.txt/.json` : 1,301939004 ± 0,0000173 pc = 4,246357 al ; DR4 − DR3 = +18,6 µas (0,37 σ), 6,5 ua plus près.
  Affichage à trois chiffres inchangé (0,768″, 1,30 pc, 4,25 al). Bulle d'aide FR/EN, `parallaxe.ts` (web) à
  l'identique, textes web réexportés (`exporter_coupole.py`). Test `test_distances_stellaires` : 1,301939 à 10⁻⁶ et
  valeur du bouton. (Les références `calculs.json`/`canon_cas.json` ne contiennent pas Proxima : rien à régénérer.)
- **Vérifié** : pytest complet 1 918 réussis, 24 sautés, 0 échec (passe finale comprise) ; Coupole Web : vitest 1 407,
  build, Playwright `modules.spec.ts` (chromium-bureau, 6/6).

## 06/11/2026 — Calculateur de parallaxe : zoom du schéma pour la Lune (non publié, non commité)
- Défaut : pour la Lune, ×1 ne cadrait que la base (l'objet « lointain » restait hors cadre), donc ×1 et ×60 donnaient le même cadre et le curseur de zoom ne faisait rien.
- Correctif : `cadrage()` commun (bureau `coupole/modules/td/gui.py`, web `src/app/page_td.ts`). ×1 = tout l'exercice, Lune comprise ; ×60 = la base ; étendue en progression géométrique et centre qui suit la même fraction. Les visées vont jusqu'à l'objet, étiquettes locales masquées quand la base fait moins de 40 px, « objet à … km → » si l'objet sort du cadre.
- Tests : `test_cadrage_zoom_lune` (bureau), `tests/unit/td_cadrage.test.ts` + e2e td (27/27) côté web.
- 0.8.5 (06/11/2026) : ASTAP Windows ARM → versions x64 (zip win11_aarch64 retiré de SourceForge), note `astap_note_win_arm`. Le test Archives Windows 3.12 a échoué une fois puis réussi à la relance (instable).

## 10/11/2026 — 0.8.6 : XISF révision 2 (PixInsight 1.9.6)
- [x] `core/xisf.py` : attribut `subblocks`, sous-blocs non compressés (c == u, § 10.6.1), longueur exacte de chaque
  sous-bloc vérifiée, unshuffle après réassemblage ; checksums SHA3-256/512.
- [x] `tests/test_xisf_sous_blocs.py` (18 cas, encodeur indépendant ; 16 échouaient avec l'ancien lecteur ; relu aussi
  par PyPI `xisf` 1.0.1). Extras `validation`/`test` : `xisf>=1.0.1`.
- Pas de tag : publication sur accord.

## 11/11/2026 — Le canon de Newton (97ᵉ animation ; branche `canon-newton`, version 0.9.0, publiée le 11/11)
Demande : une animation « canon de Newton » au bureau et au web, ergonomie avant tout (l'idée vient des *Principia* /
du *Traité du système du monde*, domaine public ; rien n'est repris d'aucun simulateur existant).
- [x] `anim/canon_meca.py` (sans Qt, jumeau de `src/calc/canon.ts`) : astre immobile + boulet de masse nulle dans
  `gravite_meca.Systeme` (Yoshida 4, pas adaptatif) ; crochet `Systeme.acc_sup` ajouté au moteur (frottement de l'air,
  sans effet sur « Gravité et orbites » : ses cas au bit près passent toujours) ; pas borné par le temps de freinage
  (2 %) et par la hauteur d'échelle (2 %) ; impact : dernier pas refait en 32 morceaux puis intersection avec la
  sphère ; 2 000 pas au plus par appel (jamais de gel) ; éléments de Kepler analytiques, conique prévue, préréglages,
  contextes et verdicts des défis (`juger`), communs au web.
- [x] Astres : Terre et Lune (constantes de `gravite_meca`), Mars (GM DE440, R 3 389,5 km), Cérès (Park et al. 2019 :
  GM 62,629 05 km³·s⁻², sphère de 434,13 × 10⁶ km³ → 469,725 km), Dimorphos (Daly et al. 2023 : 4,3 × 10⁹ kg, 151 m).
  Air : Terre par tranches exponentielles 0–1 000 km (CIRA-72, Vallado tableau 8-4, table relue sur
  SatelliteToolboxAtmosphericModels.jl) — une seule hauteur d'échelle donnerait 10⁻⁹ fois trop peu d'air à 400 km ;
  Mars ρ₀ 0,020, H 11,1 km. Projectiles : B = 1 300 (boulet), 350 (capsule), 50 (satellite) kg·m⁻².
- [x] `animations/canon_newton.py`, `textes_canon.py`, catalogue `LOT8` (thème Renaissance), module Renaissance
  (`ANIMATIONS_AJOUTEES`), manifeste. Base : `Reglage.poser_reperes` (repères sous un curseur, décrits dans
  l'info-bulle et le nom accessible) et `Animation.touche` (clavier quand la toile a le focus).
- Ergonomie : « Feu ! » (bouton principal, Espace/Entrée), Pause, Recommencer, Effacer, Recadrer, Temps ×1…×1 000 (le
  curseur de vitesse commun est masqué) ; flèche verte à tirer (angle + vitesse d'un geste, aimantée à 0° à ±1,5°,
  vue figée pendant le geste) ; cercles v₁/v₂ autour du canon et repères sous le curseur ; trajectoire prévue en
  pointillés ; cadrage automatique (planète + prévue + tir en cours, bande du haut laissée à la légende), molette =
  zoom manuel puis glisser = déplacer, double-clic ou Recadrer = auto ; un curseur d'altitude et de vitesse par astre
  (unités naturelles : km·s⁻¹, m·s⁻¹ pour Cérès, cm·s⁻¹ et m pour Dimorphos ; adresse partageable et mémoire sans
  conversion) ; 8 tirs gardés, couleurs distinctes, légende ; temps conseillé par astre (×1 000 sur Cérès et
  Dimorphos).
- [x] SageMath : `outils/verif_anim/canon_newton_verif.sage` (120 bits, conteneur `sagemath`) →
  `tests/canon_newton_sage.json` : constantes, v₁ et v₂ (surface et altitudes des réglages), éléments de tous les
  préréglages, impacts par l'équation de Kepler (temps et angle), tirs inclinés, antipodes (v pour 179°, plage
  7 916–7 952 m·s⁻¹ à 10° pour 180° ± 3°), tirs avec air par DOP853 (rtol 10⁻¹²).
  Résultats : sans air, impact à 2 × 10⁻⁵ près (pied de la montagne : 151,743 s contre 151,7425 s) ; ISS
  92,867 min mesurée = Kepler à 10⁻⁷ ; avec air (frottement en schéma d'ordre 1) : rentrée de la capsule 2 376 s
  contre 2 380 s, orbite à 180 km qui retombe après 7 tours 38 271 s contre 38 331 s (≤ 0,4 %).
- [x] Cas communs `tests/canon_cas.json` (`outils/cas_canon.py CHEMIN_WEB`) : sans air, état identique au bit près au
  web ; avec air (exp) et angle balayé (atan2), écart ≤ 10⁻⁹.
- [x] Contenus (dossier `_sources_externes/contenu_coupole`, réimporté par `outils/importer_contenu.py`) : fiche
  `renaissance_canon_newton` (définition, 4 formules, ordres de grandeur, piège, « pour aller plus loin » : trois
  niveaux), schéma `canon_newton`, valeurs `canon_*` ajoutées à `ressources/verif/verif.sage` (les 462 autres
  valeurs inchangées), 4 sources (Newton 1728, Daly 2023, Park 2019, Vallado 2013) ; 5 questions propres
  `co_renaissance_canon_*` (G24 à G28) : l'assembleur accepte désormais des questions propres à Coupole (champ de
  travail `propre`, identifiant `co_…`, ajoutées en fin de module ; les 517 questions d'origine sont identiques).
- [x] Tests : `tests/test_anim_canon.py` (53) ; comptes 96 → 97 ; recherche (cas régénérés, « canon de newton »,
  « newton's cannon », « satellisation », « vitesse de libération »).
- Captures de contrôle : hors dépôt (dossier de travail local).
- Reste : manuels LaTeX FR/EN pas encore complétés (section et captures) ; publication (tag, Release) sur accord.

## 2026-11-11/12 — 0.9.0 puis 0.9.1 publiées (canon de Newton)
- 0.9.0 publiée (tag v0.9.0, Release), puis 0.9.1 ; Release unique en ligne : v0.9.1 (les précédentes supprimées).
- Corrections 0.9.0 → 0.9.1 :
  - curseur à v₁/v₂ : la glissière (1000 pas) s'arrêtait juste sous la vitesse visée → `Reglage.aimanter` (AIMANT = 4
    positions), sauf pas au clavier ;
  - aperçu de l'ellipse : `canon_meca.limite_apercu(el)` = max(4 r₀, min(1,05·ra, 30 r₀)) → ellipse entière jusqu'à 30 r₀,
    elle se referme sur le canon ; au-delà, coupure par None (point de sortie, puis retour) ;
  - bouton Lecture/Pause : icônes Qt standard (SP_MediaPlay/SP_MediaPause) au lieu des glyphes ▶/⏸ ;
  - cas communs `canon_cas.json` : au bit près sous Linux seulement, rel_tol 1e-9 sous Windows/macOS (libm différente).
- Vérifié : CI verte sur les 3 systèmes ; tests locaux par l'image docker `coupole-test:3.12-p` (~13 min).

### NOTE DE REPRISE (15/11/2026)
- main = 47dba46 (0.9.1), publié. Rien en cours.
- Restes facultatifs, non validés : manuels LaTeX FR/EN du canon (section + captures, aide F1) ; animation
  « parallaxe d'un astéroïde → valeur de l'ua » (idée née d'une question de cours, à proposer).

## 25/11/2026 — 0.10.0 : quatre animations de cours (101 animations ; branche `animations-cours`, fusionnée)
Demande : porter dans Coupole et Coupole Web les animations montrées ou citées dans un premier cours d'astronomie qui
n'étaient pas déjà là (ClassAction, PhET, canon). Inventaire tenu hors dépôt. Quatre animations propres à Coupole,
choisies par intérêt pour l'examen, chacune avec un noyau sans Qt jumeau du web, une vérification SageMath et des tests :
- [x] **Diffraction et pouvoir de résolution** (`resolution`, Télescopes) : `anim/diffraction.py` (Airy avec obstruction,
  J₁/I₀ de Numerical Recipes, premier zéro, pose longue = convolution radiale exacte par la gaussienne du seeing, ou
  gaussienne quadratique si seeing > 3 × premier anneau), `animations/resolution.py` (image 72 × 72 étirée en log, coupe).
  Sage : `outils/verif_anim/resolution_verif.sage` (v₁, 1,219 67, FWHM 1,029, creux 73,5 %, anneau 1,75 %, zéros
  ε = 0,14/0,33/0,34, J₁ et I₀e, pose longue par mpmath à 3 × 10⁻³ près).
- [x] **Les éléments d'une orbite** (`orbitalelements`, Renaissance) : `anim/elements_orbitaux.py` (Kepler, Rz(Ω) Rx(i)
  Rz(ω), vis-viva, trace au sol, orbites types), `animations/elements_orbite.py` (3D : équateur, γ, nœuds, apsides,
  angles ; orbite cachée par la Terre et pointillée au sud ; trace au sol avec côtes ; orbite dans son plan). Sage :
  périodes, a de la GEO et de la Molniya par le jour sidéral, positions et vitesses de 4 jeux d'éléments.
- [x] **Le transfert de Hohmann** (`hohmann`, Renaissance) : `anim/hohmann_meca.py`, `animations/hohmann.py` (six
  scénarios, départ à la fenêtre ou tout de suite, cible fantôme à l'arrivée, barres des vitesses). Sage : Δv, durées,
  angles de phase, périodes synodiques, positions sur l'ellipse (Mars : 2,945 + 2,649 km·s⁻¹, 258,9 j, 44,3°, 779,9 j).
- [x] **Étoiles filantes et radiant** (`meteorradiant`, Petits corps) : `anim/meteores.py` (7 essaims IMO, radiant,
  ZHR × sin h ÷ r^(6,5 − m_lim), culmination, Park-Miller identique au web, traînées sur grands cercles),
  `animations/radiant.py` (ciel vu de dessous, prolongement jusqu'au radiant, courbes de la nuit). Sage : 96 cas.
- [x] Modules (`outils/importer_contenu.py` : ANIMATIONS_AJOUTEES), recherche (`outils/cas_recherche.py`), comptes 101,
  manifeste, NOTICE, CHANGELOG FR/EN, README ; manuels FR/EN (canon de Newton enfin décrit + les quatre, captures
  `docs/manuel/img/anim_*`), compilés par `docs/manuel/compiler.sh` (pdflatex dans le PATH).
- Tests locaux (venv du kit, offscreen) : `tests/test_anim_cours.py` (15), test_anim_gui, test_classe,
  test_favoris_bibliotheque, test_recherche, test_confidentialite, test_anim_etoiles_reelles, test_passe_finale,
  test_anim_rendu : 551 réussis.
- Captures de contrôle : script hors dépôt (`rendre.py ID cle=valeur @methode:arg --pas N --en --sortie F`).

### NOTE DE REPRISE (25/11/2026)
- main = 0.10.0 (poussé). Publication : tag `v0.10.0` (release.yml : paquets signés), puis ne garder que la dernière
  Release (`gh release delete v0.9.3 --cleanup-tag`).
- Reste (plan ordonné dans l'inventaire privé) : interférences et interférométrie ; occultation stellaire par un
  astéroïde ; Kozai-Lidov ; points de Lagrange ; diagramme a–e ; libration ; précession des équinoxes ; résonances.

## 25/11/2026 (suite) — 0.11.0 : quatre animations de cours de plus (105 animations ; branche `animations-cours-2`)
Même méthode que la 0.10.0 (noyau sans Qt jumeau du web, vérification SageMath, tests, textes FR/EN, manuels) :
- [x] **Interférences et interférométrie** (`interferometry`, Télescopes) : `anim/interferometrie.py` (interfrange λ/B,
  1,22 λ/d, visibilité complexe point/disque/couple, base du premier zéro, coupe des franges dans l'Airy d'une
  ouverture), `animations/interferometrie.py` (schéma des fronts et du retard B sin α, franges, V(B)). Sage :
  instruments, 2 J₁(x)/x, Bételgeuse 47 mas → 3,08 m à 575 nm, couples, intensités.
- [x] **Occultation d'une étoile par un astéroïde** (`occultation`, Petits corps) : `anim/occultation.py` (vitesse de
  l'ombre à l'opposition, Fresnel, étoile projetée, ellipse tournée et cordes, disque de l'étoile échantillonné,
  bruit de chronométrage Park-Miller, ellipse ajustée par moindres carrés), `animations/occultation.py`. Sage : cordes
  par les racines exactes, ajustements recalculés.
- [x] **Le mécanisme de Kozai-Lidov** (`kozai`, Renaissance) : `anim/kozai.py` (forme vectorielle de Tremaine, Touma et
  Kazandjian, RK4 à pas égaux, second membre sans trigonométrie → mêmes nombres au web), `animations/kozai.py` (3D,
  e(t)/i(t), portrait de phase, période mesurée). Sage : équations redérivées du hamiltonien, forme vectorielle
  = forme en éléments, intégration mpmath.odefun, maxima de e.
- [x] **Les points de Lagrange** (`lagrange`, Renaissance) : `anim/lagrange.py` (problème restreint circulaire plan,
  L1–L3 par bissection, Jacobi, Hill, Routh, RK4 avec Coriolis, régions), `animations/lagrange.py` (carte du
  repère tournant avec zones interdites, zoom de Hill, potentiel sur l'axe). Sage : racines à 45 chiffres,
  stabilité de L4 par les valeurs propres, têtard et fer à cheval par mpmath.odefun.
- [x] Modules (ANIMATIONS_AJOUTEES), recherche, comptes 105, manifeste, NOTICE, CHANGELOG FR/EN, README, manuels FR/EN
  (section « Quatre animations de cours de plus », captures `docs/manuel/img/anim_{interferometry,occultation,kozai,
  lagrange}_*.png`, tableau) ; degrés en mode maths corrigés (`^\circ`, le « ° » donnait « ř »).
- Pièges : un attribut `touche` masquait la méthode clavier `Animation.touche` (renommé `collision`) ; règle
  typographique : pas de « _ » ni de « ^ » hors formule (eₘₐₓ, tₖ, ∛).

### NOTE DE REPRISE (25/11/2026, soir)
- Restent (plan ordonné hors dépôt) : diagramme a–e (+ assistance gravitationnelle, cratère), libration, précession
  des équinoxes, résonances et chaos, limite de Roche.

## 25/11/2026 — Planificateur de parallaxe (0.12.0 en préparation, non publiée)
Demande après le message de l'enseignant sur le forum (25/11) : calculs faux quand l'ISS ne passe pas entre
les observateurs, TP long, TP Lune difficile, un script pour optimiser les dates serait utile → « écris le script
toi-même avec une interface graphique ».
- [x] `coupole/modules/td/planif.py` : ISS (TLE + SGP4 vectorisé, pas 5 s, 14 j au plus ; ombre cylindrique ; magnitude
  −1,8 à 1000 km) et Lune (DE440 ou ERFA moon98, pas 5 min, 400 j au plus ; étoile de repère V ≤ 4,5 à moins de 5°,
  hors du disque, aux deux lieux) ; repère terrestre R3(ERA)·C2I(milieu). Note /100 : hauteur min, écart au plan
  vertical commun, parallaxe, erreur de la formule du sujet (ISS) ; Δφ / (R/D) et phase (Lune). Exports CSV et .ics.
- [x] `gui_planif.py` (2ᵉ calculateur de la rubrique TD) : tableau, ciel des deux lieux, détail ; `cli.py`
  `coupole td planifier|plan`.
- [x] `tle.py` : repli sur ARISS (`tle.iss_secours`, live.ariss.org/iss.txt) — CelesTrak répondait 503 le 25/11.
- [x] Étoiles : `outils/donnees_etoiles_td/etoiles_td.py` → `td/donnees/etoiles_v55.json.gz` (BSC5, 2887 étoiles).
- [x] Vérif : `outils/verif_planif/references_skyfield.py` (ISS ≤ 0,083°, Lune ≤ 0,003°, phase ≤ 0,005 ; skyfield
  installé à part : `pip install --target <dossier> skyfield` puis PYTHONPATH) → `tests/td_planif_reference.json` ;
  `verif_planif_sage.py` (corde, formule du sujet, magnitude, Δφ idéal, phase : identiques). `tests/test_td_planif.py`.
- [x] Manuels FR/EN § « Planificateur de parallaxe » (+ captures `outils/captures_planif.py`), README, NOTICE, CHANGELOG.
- [ ] **Coupole Web** : porter le planificateur (page TD) — même données d'étoiles, références JSON communes.
- [ ] Publier 0.12.0 (VERSION, date du CHANGELOG, recompiler les manuels) avec la version web, sur accord.

## 25/11/2026 (suite) — animations de cours P6 à P10 (112 animations ; dans l'entrée 0.12.0, non publiée)
Même méthode que les 0.10.0 et 0.11.0 (noyau sans Qt jumeau du web, vérification SageMath, tests, textes FR/EN dans
`anim/textes_cours2.py`, manuels FR/EN § « Animations de cours de la 0.12.0 ») :
- [x] **Le diagramme a–e** (`aediagram`, Petits corps) : `anim/diagramme_ae.py` (q, Q, P, familles CNEOS/SBDB,
  Tisserand, résonances, 27 petits corps SBDB arrondis), diagramme cliquable, orbite vue de dessus.
- [x] **L'assistance gravitationnelle** (`gravityassist`, Renaissance) : `anim/assistance.py` (coniques raccordées,
  hyperbole, triangle des vitesses, orbites avant/après).
- [x] **Le cratère d'impact** (`impactcrater`, Petits corps) : `anim/cratere.py` (Collins, Melosh et Marcus 2005, éq. 3,
  21–28, 48, relues dans l'article ; cas du cours 22,4 km). Sage commun : `survols_impacts_verif.sage` (dont un survol
  intégré numériquement : déviation et sens de sortie à 10⁻¹⁰).
- [x] **Rotation synchrone et libration** (`libration`, Cycles de la Lune) : `anim/libration.py` (l = ν − M, b, part vue
  par azimuts ; Sage : grille fine de la sphère, écart < 10⁻³).
- [x] **La précession des équinoxes** (`precession`, Coordonnées) : `anim/precession.py` (UAI 2006, écliptique fixe,
  étoiles BSC5 arrondies, constellations zodiacales de l'UAI ; Sage : matrices de rotation, minima).
- [x] **Résonances et chaos** (`resonances`, Renaissance) : `anim/resonances.py` (problème restreint de `lagrange.py`,
  jumeaux ; Sage : DOP853, positions à 10⁻⁹).
- [x] **La limite de Roche** (`roche`, Renaissance) : `anim/roche.py` (2,44 et ∛3, grains en orbites de Kepler ; Sage :
  résolution symbolique de la limite rigide, orbites intégrées).
- [x] Modules (ANIMATIONS_AJOUTEES), recherche, comptes 112, manifeste, NOTICE, CHANGELOG FR/EN, README, manuels.
- Pièges : un attribut `_cle` masque la méthode `Animation._cle` (renommé `_cle_depart`) ; pas de « _ » dans les
  textes (ρₚ/ρₛ) ; milliers en espace fine insécable dans les textes FR (test typographie du web) ; étiquettes qui se
  chevauchent au format téléphone (test web) : légende masquée sur un petit panneau ; captures : `COUPOLE_HOME`
  temporaire, sinon les réglages mémorisés faussent l'image.
- Reste (inventaire privé) : précession séculaire d'une orbite (#51), phénomènes mutuels, traînées de météoroïdes,
  NAAP des cours à venir.

## 25/11/2026 (soir) — animations de cours P11 à P13 (115 animations ; dans l'entrée 0.12.0, non publiée)
Même méthode (noyau sans Qt jumeau du web, vérification SageMath, tests, textes FR/EN dans `anim/textes_cours3.py`,
manuels FR/EN § « Animations de cours de la 0.12.0 ») :
- [x] **Précession séculaire d'une orbite** (`secularprecession`, Petits corps) : `anim/seculaire.py` (Laplace-Lagrange,
  particule test, planètes géantes circulaires coplanaires : ϖ̇ = A, Ω̇ = −A ; coefficients de Laplace par trapèzes
  N = 256 ; nœuds, croisements, MOID par 360 points + section dorée). Sage : `seculaire_verif.sage` (série
  hypergéométrique, MOID par minimisation à deux variables, intégration directe Soleil-Jupiter : pentes de ϖ et Ω à
  0,06 % et 0,13 % de A).
- [x] **Phénomènes mutuels des satellites galiléens** (`mutualevents`, Système solaire) : `anim/mutuels.py` (aire commune
  de deux disques ; éclipse = intégrale radiale en s, arcs de cercle, Simpson en θ avec s = u + (v − u)(1 − cos θ)/2,
  N = 32, sinon les racines carrées aux bornes ne convergent qu'en h^1,5). Sage : `mutuels_verif.sage` (dblquad,
  contacts par find_root). Notation « 2 O 1 » avec espaces fines insécables : « 2E1 » enfreint la règle typographique
  (chiffre-E-chiffre lu comme une puissance de dix).
- [x] **Traînées de météoroïdes** (`meteoroidtrails`, Petits corps) : `anim/trainees.py` (grains de Park et Miller,
  β de Burns, Lamy et Soter, Kepler 3D, Terre képlérienne de Standish, diagramme (Δt, Δr), activité par année, filet
  0,01 ua × 10 j). Sage : `trainees_verif.sage` (DOP853 sur plusieurs révolutions, nœuds par événements).
- [x] Modules (ANIMATIONS_AJOUTEES : solarsystemdebris, solar), recherche, comptes 115, manifeste, README, NOTICE,
  CHANGELOG FR/EN, manuels (sections, captures, PDF recompilés).
- [x] **P14 — orbites de halo** dans `lagrange` (cas `halo_l1`, `halo_l2` ; δ = Az en a, borné à 0,4 γ) : classe
  `lagrange.Halo` (Richardson 1980, 3ᵉ ordre ; repère X = x_L + γx vérifié : seule cette orientation converge par
  correction différentielle), intégrateur 3D (`pas_rk4_3`, `jacobi_etat`), panneau « vue du grand astre » (y–z),
  valeurs Ax, Ay, Az, période, écart à l'orbite de Richardson. Sage : `halo_verif.sage` (correction différentielle,
  Newton sur x0 et vy0). Piège : sans correction, l'état de Richardson intégré sur une période s'écarte de plusieurs
  Az (monodromie ≈ 10³) : on ne vérifie pas par « retour au départ ».
- [x] **P15 — anneaux de Newton** dans `interferometry` (choix « montage » ; réglages R, n, réflexion/transmission,
  lumière blanche ; réglages des anneaux masqués pour l'interféromètre, ceux de l'interféromètre grisés pour les anneaux : masquer douze réglages coûtait > 100 ms dans un panneau déjà bien utilisé, passe finale) : `interferometrie.newton`, `rayon_sombre`,
  `couleur_blanche`. Sage : `newton_verif.sage`.
- [x] NOTICE, CHANGELOG, descriptions du catalogue, manuels (captures `anim_lagrange_halo_*`, `anim_newton_*`).


## 25/11/2026 (soir) — publication
- Version publiée sur demande (« publie ») : Coupole 0.12.0, Release v0.12.0 (commit 9c67d97). Reste : simulateurs NAAP des cours à venir, inventaire #86.

## 26/11/2026 — 0.12.1
- Cartes : molette autour du curseur, pas cumulés au pavé tactile, pincement ; Release v0.12.1 (seule en ligne).

## 27/11/2026 — Pluies de météores (0.13.0, non publiée)
Demande : « un module avec les pluies de météores, ZHR, fonction de la position… ce qu'il y a dans le cours »
(cours 3.2 de J. Vaubaillon, TP Météores, fiche IMO « Observation visuelle des météores »).
- [x] Données : `td/donnees/meteores_imo.json` = calendrier IMO **2027** (Rendtel, IMO INFO(3-26)) tableaux 5 (39 pluies)
  et 6 (dérive du radiant), transcrits à la main depuis le PDF (`cal2027.pdf`, pdftotext) ; pentes B de Jenniskens 1994
  (DMS Datalist, 18 pluies, deux composantes pour QUA, PER, GEM, URS). Sans pente publiée : B = 2/|Δλ| (1 % aux limites).
- [x] Noyau `td/meteores.py` : longitude solaire J2000 (Meeus − précession, jumelle du web), calendrier d'une année
  (dates du tableau 5 retrouvées exactement pour 2027 ; limites arrondies au jour), radiant interpolé, ZHR(λ), nuit
  (Soleil < −12°, radiant ≥ 20°, Lune couchée ou fraction ≤ 0,25 ; champ 60° de haut à 30° du radiant), campagne,
  ICS/CSV, réduction ZHR ± ZHR/√N, indice r par Φ(m+1)/Φ(m) cumulés jusqu'à LM − 1.
- [x] SageMath `outils/verif_meteores/meteores_verif_sage.py` → `tests/meteores_sage.json` : exemple du cours (10,67 et
  23,48), tableau 1 de la fiche IMO, réduction, profils, λ⊙ contre 8 instants publiés par l'IMO (≤ 0,017°), hauteur
  (précession 1976) contre ERFA (< 0,02°), champ, r.
- [x] Trouvé : l'IMO 2027 écrit « η-Aquariids May 6, 09h UT » = l'heure de 2026 ; λ 45,5° → 15 h 12 en 2027.
- [x] Interface `td/gui_meteores.py` (4 onglets, graphique de nuit), 3ᵉ calculateur de TD ; tests
  `tests/test_td_meteores.py` (31) + `test_dialogues_fichiers` (27 ouvertures, ICS/CSV).
- [x] Jumeau web (Coupole Web 0.11.0) : références `outils/verif_meteores/reference_web.py`.
- [ ] Reste : manuels FR/EN (section + captures), publication sur « publie ».

## 01/12/2026 — Synthèse d'ouverture (116ᵉ animation ; dans l'entrée 0.13.0, non publiée)
Demande : une animation de cours d'après le simulateur de synthèse d'ouverture montré en cours de radioastronomie
(transcription privée, 3:01 à 3:11), avec des explications à trois niveaux. Logiciel montré : APSYNSIM, vérifié sur
launchpad.net/apsynsim (I. Martí-Vidal, GPL v3) et arXiv:1706.00936 : cité comme inspiration (NOTICE), rien n'en est repris.
- [x] Noyau `anim/synthese.py` (numpy) : bases ENU → (X, Y, Z) → (u, v) (Thompson, Moran et Swenson 2017), source
  levée, instants au pas de 0,1 h, grille 128 × 128 (case la plus proche, arrondi floor(x + ½) identique au web),
  pondérations naturelle / uniforme / robuste de Briggs, dirty beam et dirty image par FFT, lobe principal (moitié haute
  reliée au centre → borné ou franges ; colline jusqu'aux premiers minima → lobe secondaire), CLEAN de Högbom (faisceau
  périodique : décalage circulaire exact), lobe primaire (Airy), 6 modèles synthétiques (1 Jy), optique de Fourier
  (masque centre / extérieur, Parseval, franges d'une composante). Réseaux : 2 et 3 antennes du cours, ligne, anneau,
  12 au hasard (Park-Miller), Y façon VLA D/C/B/A (Bₘₐₓ du NRAO, stylisé).
- [x] `animations/synthese.py` : 6 panneaux (réseau, plan (u, v), dirty beam, ciel, dirty image, CLEAN ou ciel lissé),
  lecture = la Terre tourne (1,5 h par seconde, pause de 1,5 s à H₁), antennes à la souris (glisser, double-clic),
  boutons ajouter / retirer ; second montage « optique de Fourier » (4 panneaux, clic dans le plan → fu, fv). Textes
  FR/EN `anim/textes_synthese.py` ; catalogue (LOT9, HORS_CLASSACTION, thème telescopes), manifeste, comptes 116.
- [x] SageMath `outils/verif_anim/synthese_verif.sage` → `tests/synthese_sage.json` : (u, v), hauteur et ellipse par
  identité symbolique, 7 cas numériques, nombres du cours, FWHM d'Airy par racine, réseaux en Y, dirty beam par somme
  de Fourier directe (instantané et 8 h, 10⁻¹²), Briggs et ses limites, franges. Tests `tests/test_anim_cours.py`
  (9 tests synthese).
- [x] Fiche de cours à trois niveaux `telescopes_synthese_ouverture` (contenu externe, source YAML ; `construire.py`
  accepte désormais plusieurs paragraphes de définition et de « plus ») ; 13 valeurs `syn_*` dans `verif.sage` ;
  5 sources (TMS 2017, Högbom 1974, Briggs 1995, Martí-Vidal 2017, NRAO) ; réimport (`importer_contenu.py`) : seuls la
  fiche, le module Télescopes, la recherche et les sources changent. Recherche : 4 requêtes de plus.
- [x] Manuels FR/EN (§ « Synthèse d'ouverture (0.13.0) », captures `anim_aperturesynthesis_*`, `anim_fourier_*`),
  README, NOTICE, CHANGELOG FR/EN, essai fumée.
- Pièges : un plateau de mesures dans la case centrale (bases plus courtes qu'une case) rend le dirty beam positif
  partout : « borné » se juge sur la moitié haute du lobe, pas sur les pixels positifs. Orientation des franges
  affichée avec l'est à gauche (−fu). Les clés `anim_<id>_adapte` et `_lien` manquent pour les autres animations de
  cours (le panneau de description affiche la clé brute) : non corrigé ici, signalé.
- Tests : suite complète 1 378 + 735 réussis (deux lancements) ; `test_passe_finale` échoue seulement au budget de
  100 ms sous forte charge de la machine partagée (load ≈ 10 à 25 : spectrum010, kepler… dépassent aussi) ; la
  synthèse y passait d'abord par « montage » et « Réinitialiser » → `reinitialiser()` sans recalcul intermédiaire
  (19 ms au calme, 23 ms pour le montage). Avec le budget des machines partagées (CI=1, 300 ms) : 125 réussis.

## 2026-12-02 — provenance des animations propres à Coupole (c7cfcfe)
- [x] Clés brutes du panneau de description corrigées : `anim_<id>_adapte` / `anim_<id>_lien` ajoutés (FR/EN, `setdefault` en
  fin de `modules/anim/textes.py`) pour les 18 animations du LOT9 qui n'en avaient pas ; `test_provenance_des_animations_hors_classaction`.
- Rien de publié (0.13.0 « en préparation »). Reprise : publication seulement sur demande.

## 02/12/2026 — météo des créneaux (dans l'entrée 0.13.0, non publiée)
Demande : une météo adaptée au planificateur du TP de parallaxe (deux observateurs : un créneau ne vaut que si les deux
lieux sont dégagés), au bureau et dans Coupole Web, et à la nuit des pluies de météores avec le même module.
- [x] Documentation officielle d'Open-Meteo relue (forecast, ensemble, historical, licence, conditions) et vérifiée par
  de vraies requêtes : forecast `best_match` jusqu'à 16 jours (on en demande 9) ; ensemble `ecmwf_ifs025` = contrôle
  `cloud_cover` + `cloud_cover_member01…50`, valeurs horaires jusqu'à ≈ 15 jours + 2 h (run 00 UTC du 02/12 : dernière
  valeur le 17/12 02 h), `forecast_days` jusqu'à 35 mais coût ×2,3 ; archive ERA5 `era5`, 2016-2025 = 87 672 heures,
  1,2 Mo ; coûts mesurés (`X-RateLimit-Cost`) ≈ 1 / 5,5 / 26 appels ; gratuit < 10 000 appels par jour, non
  commercial ; CORS `Access-Control-Allow-Origin: *` sur les trois API ; licence CC BY 4.0 (lien à côté des données),
  ERA5 « Generated using Copernicus Climate Change Service information ».
- [x] `td/meteo.py` (sans Qt) : échéances (J0-J2 prévision, J3-J7 tendance, puis ensemble, puis statistique ± 7 j,
  ± 1 h, 10 ans), interpolation linéaire à l'instant du créneau (précipitation : heure pleine suivante), pastilles
  (SEUILS, des choix), probabilité « les deux lieux » membre par membre / heure par heure, requêtes regroupées
  (une par lieu et par type, seulement les utiles), cache disque `cache/meteo` (1 h, 30 j), repli « indisponible »,
  colonnes CSV, ligne d'agenda, textes (`textes_meteo.py`, préfixe `wx_` : `mt_` est déjà pris par les météores).
  Sources : `meteo.prevision`, `meteo.ensemble`, `meteo.archive` (sources.json version 6).
- [x] Planificateur : `Criteres.meteo`, `chercher_avec_tle` → `meteo.completer` ; panneau (case cochée si les services
  en ligne sont permis, colonne « Météo » avec pastilles dessinées, bulle, détail), CLI (`--sans-meteo`), CSV, ICS.
  Pluies de météores, onglet « Une nuit » : case « Météo du lieu », `meteo.nuit` (une requête).
- [x] SageMath `outils/verif_meteo/rosee_sage.py` : T − Td = 2 °C ↔ HR 86,4 à 88,3 % de 0 à 20 °C (Magnus).
- [x] Tests `tests/test_td_meteo.py` (14) sur réponses réelles enregistrées (`tests/donnees/meteo`, Paris et Lyon,
  `outils/verif_meteo/enregistrer_reponses.py`) ; références web `outils/verif_meteo/reference_web.py`.
- [x] Manuels FR/EN § « Météo des créneaux » (seuils justifiés, horizons constatés), recompilés ; NOTICE, CHANGELOG,
  README. Captures non refaites. Suite complète : 1 919 réussis, 23 sautés.
- Limites : pas de capture d'écran nouvelle ; la statistique ERA5 (maille 0,25°) ne voit pas le relief local ; les
  seuils ne sont pas validés sur des nuits réelles d'observation.

## 02/12/2026 — publication 0.13.0
- Version publiée sur demande (« publie ») : Coupole 0.13.0 (pluies de météores, synthèse d’ouverture, météo des créneaux), Release v0.13.0 (17 fichiers, seule en ligne). Web 0.11.0 en même temps.

### NOTE DE REPRISE (02/12/2026)
- **En production** : Coupole **0.13.0** (tag v0.13.0, seule Release en ligne, 17 fichiers ; commit 0afa2a9) ; Coupole Web **0.11.0**.
- **Contenu** : pluies de météores ; synthèse d'ouverture (116e animation) ; provenance des 18 animations propres à Coupole ;
  **météo des créneaux** : `coupole/modules/td/meteo.py`, `textes_meteo.py` ; Open-Meteo : prévision J0-J2, tendance J3-J7,
  ensemble ECMWF IFS 0,25° (~15 j, 51 scénarios), statistique ERA5 2016-2025 au-delà ; pastille par lieu, créneau = pire des deux ;
  CLI `--sans-meteo`, CSV (+28 colonnes), ICS ; nuit des météores.
- **Vérifié** : 1 919 tests réussis / 23 sautés ; CI verte ; point de rosée vérifié par SageMath (`outils/verif_meteo/`).
- **Non vérifié** : seuils météo sur de vraies nuits ; captures d'écran météo absentes des manuels ; pas de section « pluies de
  météores » dans le manuel.
- **Prochaines étapes** : ajuster les seuils si besoin (constantes en tête de `meteo.py`) ; animations des cours à venir ;
  section météores du manuel.

## 03/12/2026 — Gaia DR4 (préparation, données inchangées)
- ESA a publié Gaia DR4 le 02/12/2026. Outil ajouté : `outils/gaia_dr4/requete_gaia_dr4.py` (requêtes TAP à l'archive
  ESA, réponses brutes gardées dans `outils/gaia_dr4/brut/` avec date et ADQL, attente et reprise si l'archive est
  saturée), `entrees.json` (positions des cônes Orion et identifiants Gaia DR3 utilisés),
  `comparer_dr3_dr4.sage` (écarts DR3 → DR4 en SageMath, écarts > 3σ signalés).
- Schéma réel vérifié (VOSI, `brut/schema_tables.csv`) : `gaiadr4.gaia_source` (colonne `tentative_parallax_bias`,
  en mas, à soustraire de `parallax` : correction recommandée pour DR4), `gaiadr4.dr3_neighbourhood` (correspondance
  DR3 → DR4), `gaiadr4.bright_source_astrometry` (étoiles les plus brillantes), `gaiadr4.ap_xp` (FLAME).
- Non fait : les requêtes de données n'ont pas abouti le 03/12 (HTTP 429 pendant plus de 2 h, file des utilisateurs
  anonymes pleine le lendemain de la publication). Aucune valeur DR4 n'est donc encore dans les données ; les étoiles
  réelles restent en Gaia DR3. Reprise : relancer le script quand l'archive répond, puis régénérer les données
  (pipeline des étoiles réelles), la vérification SageMath et les références de tests.

## 07/12/2026 — Gaia DR4 appliqué (non publié)
- Requêtes DR4 abouties le 07/12 (`outils/gaia_dr4/brut/`, réponses brutes avec date et ADQL ; adresse TAP lue dans
  `coupole/donnees/sources.json`, clé `gaia.tap`). Comparaison SageMath `comparer_dr3_dr4.sage` →
  `outils/gaia_dr4/comparaison_dr3_dr4.{txt,json}` : 171 sources appariées par `dr3_neighbourhood`, σ de parallaxe
  ÷ 2,75 en médiane, 25 parallaxes à plus de 3σ (Wolf 424 A/B, 70 Oph A, ρ Ori, θ² Ori A…), biais
  `tentative_parallax_bias` médian −57 µas. L'écart de 51σ sur le mouvement propre de l'étoile de Barnard est
  l'accélération de perspective entre J2016,0 et J2017,5 (1,9 mas/an attendus et mesurés).
- Pipeline des étoiles réelles : DR4 retenu seulement si solution AGIS à 5/6 paramètres, origine
  `all_source_astrometry`, non marquée peu fiable, RUWE < 1,4, biais publié, ϖ/σ > 10 et G > 3 ; parallaxe corrigée
  `parallax − tentative_parallax_bias` (Lindegren et al. 2026). Résultat : 23 des 60 étoiles d'Orion passent en DR4
  (dont 17 venant d'Hipparcos), 117 fiches des animations ; FLAME DR4.
- Trapèze : 388 ± 5 pc (VLBA) reste la valeur par défaut ; la comparaison passe de DR3 (402 ± 4 pc) à DR4 :
  399,7 ± 2,7 pc, moyenne pondérée de θ¹ Ori A, C, D (θ¹ Ori B exclue : solution d'environnement sans biais publié).
  Vérification SageMath `outils/verif_anim/etoiles_reelles_verif.sage` et `tests/etoiles_reelles_sage.json` régénérés.
- Mis à jour : références des tests (`orion3d_reference.json`, Tabit 8,03 mas), NOTICE (crédits Gaia Collaboration 2016,
  « Gaia Data Release 4: content and properties » 2026, Lindegren et al. 2026, phrase DPAC), manuels FR/EN recompilés,
  `docs/archives_methode.md` § 6, CHANGELOG « Non publié » / « Unreleased ». Mêmes données dans Coupole Web.
- **Vérifié** : pytest complet 1 909 réussis, 2 échecs : `test_adresses_dans_les_sources` (domaine `esac.esa.int`
  absent de la liste des domaines autorisés de `coupole/core/sources.py` → ajouté, test vert) et
  `test_animations_sans_gel_ni_exception` (budget de temps dépassé sur des animations non touchées — occultation,
  resolution — machine très chargée ; à relancer machine calme). SageMath ; Coupole Web vitest + build verts.
- **Reste** : ~~fiche « Parallaxe et distance », biblio `gaiadr4`, Proxima de l'animation « parallaxe »~~ faits (section
  suivante). Pas de version publiée.

## 09/12/2026 — « Les miroirs du JWST » (`jwstmirrors`, 117 animations, non publié)
- Cours DU ECU « Ondes et instruments » (S06-S07, transparents III.9-III.10) et demande d'une étudiante : « bricoler »
  les miroirs du JWST. Nouveaux fichiers : `coupole/modules/anim/pupille.py` (pupilles échantillonnées à 5 cm, bords
  adoucis, segments sommés morceau par morceau ; FFT élaguée 512 × 512 ; Strehl, Maréchal, profils ; Park-Miller +
  Box-Muller), `jwst_optique.py` (chaîne paraxiale du tableau 2 de McElwain et al. 2023), `animations/jwst.py`,
  `textes_jwst.py`.
- Deux montages : trajet de la lumière (vue d'ensemble + cœur × 8, clic → rôle) ; pupille à bricoler (clic = segment,
  double-clic = retirer, piston/tip/tilt en nm de surface, hasard, secondaire et bras retirés/décalés/tournés/élargis),
  tache image log 5 décades sur ± 8/16/32 λ/D, profils moyens, comparaison parfait / disque même surface / Hubble.
- Sources : McElwain et al. 2023 (PASP 135, 058001), JDox « JWST Telescope », NASA « Webb's Diffraction Spikes », Rigby
  et al. 2023 (PASP 135, 048001), Tiny Tim (pupille de Hubble). **Non publié → déduit** : largeur des bras 0,125 m
  (0,9 m² cachés ; Sage : 0,1264 m), numérotation 1-18. Écarts affichés : surface du modèle 26,28 m² (publiée 25,4 ;
  bords non polis non retirés), focales paraxiales 59,5 / 132,8 m (publiées 59,4 / 131,4).
- SageMath `outils/verif_anim/jwst_verif.sage` → `tests/jwst_sage.json` ; 6 tests dans `tests/test_anim_cours.py`.
- Performance : pupille 4 ms, tache ± 32 λ/D 1-4 ms, rendu complet de la page 14-22 ms (1100 × 720) ; passage au
  montage « pupille » 35 ms dans le conteneur de test. Les réglages inutiles au montage sont **grisés**, pas masqués :
  réafficher 17 réglages coûtait 30-50 ms de mise en page (468 ms dans la suite complète, machine chargée).
- **Vérifié** : pytest complet (conteneur coupole-test 3.12) 1 920 réussis, 31 sautés, 1 échec =
  `test_animations_sans_gel_ni_exception` (budget 100 ms) ; après le grisage, `jwstmirrors` n'y figure plus, seul reste
  un dépassement fluctuant d'une animation non touchée (meteoroidtrails, Réinitialiser, 102 ms). Garde-fou de
  confidentialité vert. SageMath 10.10.
- Fiches `telescopes_resolution` et `telescopes_telescopes` liées ; manuels FR/EN (section, 2 captures, PDF recompilés).
- **Reste** (chantier S06-S07) : foyers et trains de miroirs, seeing contre diffraction (Kolmogorov).

## 09/12/2026 — « Seeing contre diffraction » (`seeing`, 118 animations, non publié)
- `coupole/modules/anim/turbulence.py` (noyau), `animations/seeing.py`, `textes_seeing.py`. Écran de phase de
  Kolmogorov par FFT 512² (McGlamery 1976) + 5 × 8 sous-harmoniques (Lane, Glindemann et Dainty 1992 ; Johansson et
  Gavel 1994), base « réduite » tirée une fois par graine (Park-Miller + Box-Muller, mêmes nombres que le web) puis
  mise à l'échelle par r₀ et le pas ; vent (une couche figée, Taylor), temps ralenti 50 fois. Pas de la pupille
  max(min(r₀/4, D/32), D/256), image par FFT élaguée de `pupille.py`. Pose courte, pose longue cumulée, profils
  simulé / théorique (FTM du télescope × exp(−3,44 (λf/r₀)^(5/3)), Hankel 600 points) / Airy.
- SageMath `outils/verif_anim/seeing_verif.sage` → `tests/seeing_sage.json` : C = 0,022 896, 6,883 88 ; fonction de
  structure moyenne exacte de l'écran échantillonné (89-94 % de 6,88 (r/r₀)^(5/3) jusqu'à 4 r₀, 81 % à L/4 : 3 niveaux
  de sous-harmoniques n'en donnaient que 71 %, d'où 5) ; FWHM pose longue 0,975 86 λ/r₀ ; poses longues pour D/r₀ de
  0,001 à 68 ; limite Airy (D ≪ r₀) ; tirages. 5 tests dans `tests/test_anim_cours.py` (dont 60 écrans à 8,2 m : FWHM
  à 8 % de la théorie). Pour D < r₀, la simulation reste ~10 % plus étroite (basculement sous-représenté) : écrit
  dans NOTICE et le manuel.
- Performance (budget 100 ms) : premier essai 110-150 ms → base réduite en cache par graine, Airy analytique, anneaux
  du profil en cache, théorie sur ≤ 120 rayons, phase gardée pour l'instant affiché, images (QImage) gardées tant que
  rien ne change (un réglage fait peindre deux fois), et surtout produit de matrices des sous-harmoniques **par blocs
  de 32 lignes** : d'un seul tenant, OpenBLAS réveillait tous ses fils (10-30 ms sur machine chargée au lieu de
  0,2 ms). Pire opération isolée : 108 → 64-72 ms (réglage D à 8,2 m).
- Fiche `telescopes_resolution` liée ; manuels FR/EN (section + 2 captures, PDF recompilés) ; NOTICE, CHANGELOG FR/EN,
  README (118, « vingt et une animations tirées des cours »).
- **Vérifié** : pytest complet (conteneur coupole-test 3.12, machine chargée, charge ~9) 1 929 réussis, 31 sautés,
  1 échec = `test_animations_sans_gel_ni_exception` : dépassements d'animations non touchées (aperturesynthesis
  montage 163 ms, occultation 100-135, spectrum010 103-110, resolution et meteoroidtrails Réinitialiser 109) ;
  `seeing` n'y figure plus (avant l'optimisation : 104-108 ms sur D et r₀). Lancé seul, le test a vu en plus des
  ouvertures lentes (seeing 246 ms, spectrum010 211, drivingthroughsnow 202 ; budget 200) : tirage de l'écran
  (~35 ms à chaud) + premiers tableaux à froid, sur machine chargée. Garde-fou de confidentialité vert.
- **Reste** : foyers et trains de miroirs (P16) ; ouverture de `seeing` à alléger si le budget se resserre.

## 09/12/2026 — « Foyers et trains de miroirs » (`telescopefoci`, 119 animations, non publié)
- `coupole/modules/anim/trains_miroirs.py` (noyau sans Qt), `animations/foyers.py`, `textes_foyers.py`. Trois montages :
  VLT à l'échelle (VLT Report 58 : R1, K1, R2, K2, distances, M3, M2 avancé de 28,2 mm au Cassegrain ; train coudé
  M4-M8 aux coordonnées du Report 61) et ses quatre foyers, focales recalculées (120,01 m pour 120 ; 108,78 m pour
  108,827), f/D, échelles, champs, obstruction, transmission Rⁿ (Al 0,85 vieilli, > 0,90 neuf, Ag protégé 0,939
  déduit, 10 µm Boccas 2004) ; Newton / Cassegrain / RC par tracé exact de rayons méridiens (racines stables de la
  conique, éventail, meilleur plan par moindres carrés ; à 10′ : 34,9″, 0,50″, 0,008″) ; rotation de champ alt-az
  (Report 63 : Cassegrain −p, Nasmyth p + a, coudé −p − a + A ; ω IERS 2010), courbes déroulées sur ± 6 h.
- SageMath `outils/verif_anim/foyers_verif.sage` → `tests/foyers_sage.json` : chaîne en rationnels exacts, distances
  du coudé à 1 mm, tracé exact en 100 bits, coniques exactes du RC (−1,004 67 ; −1,669 00 pour −1,004 69 ; −1,669 26),
  formules de rotation dérivées symboliquement (écart 6e-30), tableau 1 du Report 63 refait (26,04′/s pour 26,03 ;
  −23,21 et −23,27″/s). 5 tests dans `tests/test_anim_cours.py` ; dessin < 16 ms par montage.
- Fiche `telescopes_telescopes` liée ; manuels FR/EN (section + 3 captures via `captures_anim.py`, variantes
  `telescopefoci*`, PDF recompilés) ; NOTICE (sources, déduit, choix de dessin), CHANGELOG FR/EN, README (119,
  « vingt-deux animations tirées des cours »).
- Chantier S06-S07 terminé (jwstmirrors, seeing, telescopefoci).

## 09/12/2026 — « Optique adaptative et étoile laser » (`adaptiveoptics`, 120 animations, non publié)
- `coupole/modules/anim/optique_adaptative.py` (noyau sans Qt), `animations/optique_adaptative.py`,
  `textes_optique_adaptative.py` (dont `anim_adaptiveoptics_adapte` et `_lien`). Écran de Kolmogorov de `turbulence.py`
  (mêmes tirages) ; partie « basse » = ifft2(fft2(H) · disque |k| ≤ kc), kc = N dx n/(2D), en cache par (graine, ⌊kc²⌋) ;
  sous-harmoniques toutes corrigées ; échantillonnage bilinéaire en points quelconques (cône du laser). Pas de la
  pupille max(min(r₀/4, D/128), D/256). Boucle : front d'onde de l'étoile guide + taches du Shack-Hartmann (plan par
  sous-pupille) → miroir n × n (2-40) → résidu ; retard τ = 1/f ; étoile naturelle à θ (couche décalée de θh) ou laser
  90 km (échelle 1 − h/H, tip-tilt retiré, repris d'une étoile naturelle ou non). Images sans / avec OA (FFT de
  `pupille.py`), bilan classique (Hardy 0,28, Fried 1982/1990, Roddier 1999, Maréchal), Strehl selon λ, schéma
  géométrique (hauteurs en racine carrée). Hypothèses affichées (ligne de valeurs) et dans NOTICE.
- SageMath `outils/verif_anim/optique_adaptative_verif.sage` → `tests/optique_adaptative_sage.json` : filtre idéal
  0,274 03 (carré 0,231 3) ; variance de fitting exacte de la grille filtrée (8,2 m, 1 µm : 1,665 / 0,511 / 0,147 rad²
  pour 10 / 20 / 40, simulé sur 6 écrans 1,689 / 0,505 / 0,147) ; Maréchal (défocalisation : 0,913 2 exact contre
  0,913 9 pour σ = 0,3) ; 0,314 27 = 6,88^(−3/5) ; τ₀ 3,77 / 22,3 ms, θ₀ 2,59 / 15,3″ (500 nm / 2,2 µm, h = 3 km) ;
  recouvrement des empreintes ; 6,52 × 10¹⁹ photons/s pour 22 W à 589 nm. 4 tests dans `tests/test_anim_cours.py`.
- Valeurs ESO citées seulement si sourcées : 1 170 actionneurs (page ESO du secondaire déformable), 22 W par laser
  (eso1613). Fiche `telescopes_resolution` liée (YAML privé + `ANIMS` de `construire.py`, réimport) ; manuels FR/EN
  (section + 2 captures `adaptiveoptics*` via `captures_anim.py`, PDF recompilés) ; NOTICE, CHANGELOG FR/EN, README
  (« vingt-trois animations tirées des cours »), comptes 120.
- Performance (mesurée hors suite, conteneur coupole-test) : pire opération 70 ms (40 actionneurs : nouveau filtre
  FFT 512² ≈ 12 ms + images) ; points de taches et d'actionneurs dessinés sans `dessin.disque` (qui réservait 5 000
  emplacements d'étiquettes : 110 → 60 ms).

## 09/12/2026 — « Lentilles, chromatisme et rapport f/D » (`lenses`) et « Spectrographe et résolution spectrale » (`spectrograph`), 122 animations, non publié
- `coupole/modules/anim/lentilles.py` et `spectrographe.py` (noyaux sans Qt), `animations/lentilles.py` et
  `animations/spectrographe.py`, `textes_lentilles.py` et `textes_spectrographe.py` (dont `_adapte` et `_lien`).
- `lenses` : Sellmeier N-BK7 et F2 (SCHOTT 2017), lentilles minces ; doublet résolu pour f(F) = f(C) et f(d) voulu ;
  zoom du foyer (rayons du bord g, F, d, C), schéma à l'échelle, f(λ) − f(d) des trois lentilles. Montage f/D : grille
  9 × 9 (étoile gaussienne, nébuleuse), échantillonnage selon f/D (bande 2-3 px, FWHM, λ/(2D)), signal relatif.
  Départ = exemple du cours (250 mm, f/8, 3,76 µm → 103,13″/mm, 0,388″/px). Miroirs : renvoi à `telescopefoci`.
- `spectrograph` : schéma aux angles vrais (fente, collimateur, réseau, caméra, détecteur ; éventail 400-700 nm),
  R = mN, image de la fente, profil fente ⊗ sinc² fermé (Si : série + fraction continue de Lentz), creux entre deux
  raies (Rayleigh 8/π²), courbe R(s) en cache ; sources NIST (Na D, Hg, Hα + [N II] rapport 2,963, [O II], deux raies
  du cours II.54) ; ordre impossible signalé ; largeur thermique indiquée ; MUSE (IFU).
- SageMath `lentilles_verif.sage` / `spectrographe_verif.sage` → `tests/*_sage.json` (écarts Python ≤ 1e-12 sauf creux
  2e-8) ; 8 tests dans `tests/test_anim_cours.py`. Pire opération mesurée (conteneur, 3 passages) : `lenses` 21 ms,
  `spectrograph` 66 ms (L = 200 mm, 495 appels du profil).
- Fiches liées : `telescopes_aberration_chromatic` et `telescopes_light_gathering_power` (lenses), `light_slide2`
  (spectrograph) ; manuels FR/EN (sections + 4 captures, PDF recompilés), NOTICE, CHANGELOG FR/EN, README (122,
  « vingt-cinq animations tirées des cours »), comptes 122, `recherche_cas.json`.
- Anonymat : le nom de clé de SOPHIE déclenchait le garde-fou (prénom) → clé `spectro_ohp` (libellé « SOPHIE » gardé).

## 09/12/2026 — « Microlentille gravitationnelle » (`microlensing`) et « Ondes gravitationnelles : le chirp » (`gwchirp`), 124 animations, non publié
- `coupole/modules/anim/microlentille.py` et `chirp.py` (noyaux sans Qt), `animations/microlentille.py` et
  `animations/chirp.py`, `textes_microlentille.py` et `textes_chirp.py` (dont `_adapte` et `_lien`).
- `microlensing` : ciel en θE (anneau, trajectoire, images de la source finie), courbe de lumière (courbes du cours
  u₀ = 0,15 / 0,3 / 0,6), géométrie à l'échelle des distances. Planète : polynôme de degré 5 (Witt & Mao 1995), racines
  par Aberth-Ehrlich partie des racines voisines (valeurs propres de la compagne en secours) + 2 pas de Newton, courbes critiques / caustiques (degré 4), source finie par
  Green le long des contours (40 points du bord, redécoupés ×8 sur 2 niveaux près des naissances d'images, des
  caustiques et des morceaux > max(4ρ, 3 × la longueur moyenne)), aire rapportée au polygone du bord ; zoom sur l'écart
  planétaire. Préréglage OGLE-2005-BLG-390 (Beaulieu et al. 2006, tableau 1).
- `gwchirp` : h(t) (enveloppe au-delà de 80 cycles), pistes f(τ) log-log de GW150914 / GW170817 / libre sur la bande
  30 Hz-2 kHz (100-300 Hz plus sensible), orbite à l'échelle (disques = rayon de Schwarzschild), arrêt à la dernière
  orbite stable. Valeurs publiées : PRL 116, 061102 et 241102 ; PRL 119, 161101.
- SageMath `microlentille_verif.sage` (Paczyński, quintique, caustiques, source finie contre contours de 2 000 points,
  courbe OGLE) et `chirp_verif.sage` (loi intégrée symboliquement, exposants −3/8 et −1/4, événements) →
  `tests/*_sage.json` ; 8 tests dans `tests/test_anim_cours.py`. Précision source finie : ≤ 0,3 % sur OGLE, ~1 % sur
  une pointe de grande caustique, jusqu'à ~15 % pour une très petite source tout contre une pointe (NOTICE).
- Performance (kit, OPENBLAS 1 fil) : courbe complète ≤ 40 ms (OGLE 15-20, grande caustique q = 10⁻², ρ = 0,05 :
  20-40) ; pire opération du scénario de `test_passe_finale` (temps de processeur, conteneur) : 53 ms (`microlensing`,
  changement d'événement), 12 ms (`gwchirp`). Ce test avait relevé 370 puis 112 ms (u₀ sur OGLE) : critère de
  longueur relatif (`ALLONGE`), 200 points de courbe au lieu de 300, puis Aberth au lieu de 5 000 valeurs propres.
- Fiches liées : `extrasolarplanets_planet_hunting`, `cosmology_dark_matter_energy` (microlensing),
  `stellarevolution_pulsars`, `stellarevolution_schwarzschild` (gwchirp) ; modules Planètes extrasolaires, Évolution
  stellaire, Étoiles doubles ; manuels FR/EN (sections + 4 captures, PDF recompilés), NOTICE, CHANGELOG FR/EN, README
  (124, « vingt-sept animations tirées des cours »), comptes 124, `recherche_cas.json`.

## 09/12/2026 — « Télescopes X : l'incidence rasante » (`xraymirrors`) et « Simulation numérique : pas de temps et stabilité » (`numericalsim`), 126 animations, non publié
- `coupole/modules/anim/rayons_x.py` et `simulation_num.py` (noyaux sans Qt), `animations/rayons_x.py` et
  `animations/simulation_num.py`, `textes_rayons_x.py` et `textes_simulation_num.py` (dont `_adapte` et `_lien`),
  `donnees/henke_au_ir.json` (facteurs f₁, f₂ de Henke, tables au.nff / ir.nff du CXRO, 30 eV – 30 keV).
- `xraymirrors` : trois montages. Réflexion : δ, β, Fresnel exact (polarisation s), θc ≈ √(2δ), schéma d sin θ ;
  contrôle contre le calculateur en ligne du CXRO (δ 6 × 10⁻⁷, β 4 × 10⁻⁴ en relatif, R 7 × 10⁻⁵). Wolter I à angles
  égaux tracé exactement (racines stables) : XMM-Newton (ESA : 58 coquilles, F 7 500 mm, r 153-350 mm, épaisseurs
  0,47-1,07 mm ; jeu constant 0,352 mm trouvé par la sécante ; angles 17,4-39,7′ ; surface géométrique 2 171 cm² ;
  modèle 2 090 / 1 721 / 1 014 / 412 cm² contre 1 900 / 1 500 / 900 / 350 publiés) et Chandra (POG tab. 4.1 :
  1 154 cm² contre 1 145 ; 909 / 478 / 120 contre 800 / 400 / 100 ; cônes de sortie à 0,06° près). Masque codé MURA 53
  (Goldwurm et al. 2003), M ⋆ G = 26 δ, bruit Park-Miller, résolution 12,0′.
- `numericalsim` : Euler, Euler symplectique, saute-mouton, RK4 sur Kepler (solution exacte par `resoudre_kepler`) ou
  oscillateur ; dérive d'énergie, erreur après une période (pentes Sage 0,79 / 2,00 / 2,00 / 4,12 pour e = 0,3),
  rayons spectraux (seuils 2 et 2√2) ; advection amont / Lax-Friedrichs / Lax-Wendroff / FTCS, |g| de von Neumann,
  CFL ; coût N⁴ = encadré « comprendre » après M13 (la consigne citait M28, qui traite de l'énergie et de l'eau).
  Les schémas ne sont pas nommés dans le chapitre : signalé dans NOTICE.
- Légendes empilées (une ligne par courbe, couleur de la courbe) pour tenir dans un panneau de téléphone ; libellés
  sans couleur dépendant du thème (« plein : tungstène »).
- SageMath `rayons_x_verif.sage` et `simulation_num_verif.sage` → `tests/*_sage.json` ; 8 tests dans
  `tests/test_anim_cours.py`.
- Performance (conteneur, scénario de `test_passe_finale`, temps de processeur) : ouverture 44 / 48 ms, pire opération
  26 ms (`xraymirrors`, changement de montage) et 35 ms (`numericalsim`, Réinitialiser) ; surface efficace vectorisée
  (courbe de 120 énergies : 11 ms) ; advection la plus longue (4 000 pas × 400 cases) 47-56 ms, atteinte seulement
  pas à pas pendant la lecture.
- Fiches liées : `telescopes_reflection`, `light_slide1` (xraymirrors), `renaissance_canon_newton`,
  `renaissance_ellipse` (numericalsim) ; modules Télescopes et Renaissance ; manuels FR/EN (sections + 5 captures,
  PDF recompilés), NOTICE, CHANGELOG FR/EN, README (126, « vingt-neuf animations tirées des cours »), comptes 126,
  `recherche_cas.json`.


## 09/12/2026 — publication 0.14.0
- Publiée sur demande (« publie ») : **Coupole 0.14.0** (tag v0.14.0, Release construite par la CI, « Latest ») et **Coupole Web 0.14.0** (Pages).
- Contenu : dix animations des cours « Ondes et instruments » (séances 6-7) — jwstmirrors, seeing, telescopefoci,
  adaptiveoptics, lenses, spectrograph, microlensing, gwchirp, xraymirrors, numericalsim (126 animations) ; Gaia DR4
  (étoiles réelles d'Orion, fiche « Parallaxe et distance », Proxima).
- Vérifié avant publication : pytest complet 1 995 réussis / 31 sautés (bureau) ; vitest 1 560, tsc, build (web).
- Reste proposé : aberrations de Seidel / anastigmat (partiellement couvert par telescopefoci). Test de durée
  `test_animations_sans_gel_ni_exception` instable sur machine chargée (anciennes animations : aperturesynthesis,
  occultation, spectrum010, resolution, meteoroidtrails).

## 09/12/2026 — « Les aberrations optiques (Seidel) » (`aberrations`), 127 animations, non publié
- `coupole/modules/anim/seidel.py` (noyau sans Qt, jumeau de `src/calc/seidel.ts`), `animations/seidel.py`,
  `textes_seidel.py` (dont `_adapte` et `_lien`). Cours S06, transparents II.38-II.45 (proposé en reste à la
  publication 0.14.0).
- Trois montages. Image d'un point : front d'onde W₀₄₀ … W₃₁₁ (+ W₀₂₀) en λ à f/8 au bord du champ, (8/N)^l en
  diaphragmant ; tache par FFT (`pupille.champ_focal`, pupille de 128 cases, 4 cases par λ/D, champ e^{−2iπW} pour
  que l'image tombe où vont les rayons ε = −2∇W), rayons superposés, Strehl selon W₀₂₀, bouton « Meilleur foyer ».
  Champ : grille 7 × 7, taches, distorsion agrandie, surfaces sagittale / tangentielle / Petzval. Combinaisons :
  Newton, Cassegrain, Ritchey-Chrétien, anastigmat à trois miroirs (JWST), coma 3θ/(16 N²) de `trains_miroirs`.
- Conventions et signes de Wyant et Creath (1992), relus sur le PDF : x méridien, ε = −(R/h)∇W, barillet si
  W₃₁₁ > 0, tableau VI des σ ; Welford et Born & Wolf cités comme références générales (autres conventions).
- Strehl affiché : intégrale sur la pupille du front d'onde recentré (basculement des moindres carrés ôté), et non le
  maximum de l'image FFT, qui sous-estime la coma (pic entre deux cases : 0,928 contre 0,948 pour W₁₃₁ = 0,3 λ).
- SageMath `seidel_verif.sage` → `tests/seidel_sage.json` : formes, variances exactes (4/45, 1/180, 1/8, 1/72, 1/16,
  1/24, 1/12, 1/4 ; moindre diffusion 19/720), formule par Zernike, meilleur foyer −(a + s/2 + k), Strehl exact
  (11 cas, écart à la pupille discrète < 1,4 × 10⁻⁴), taches publiées ; 6 tests dans `tests/test_anim_cours.py`.
- Performance (conteneur, temps de processeur, 1 400 × 1 050) : ouverture 85 ms (premier calcul de la grille de la
  pupille), pire opération 22 ms (champ, réglage d'un coefficient).
- Fiches liées : `telescopes_aberration_spherical`, `telescopes_telescopes` ; module Télescopes ; manuels FR/EN
  (section + 3 captures, PDF recompilés), NOTICE, CHANGELOG « Non publié » FR/EN, README (127, « trente animations
  tirées des cours »), comptes 127, `recherche_cas.json`.

## 09/12/2026 — Pluies de météores : planificateur d'une nuit d'observation (non publié)
- Pour la campagne Géminides 2026 (audit `_docs`, priorités P1 et P2) : `td/relief.py` (MNT Copernicus 90 m via
  Open-Meteo, 72 azimuts × 21 distances, rafale de 5 puis 10 s, 429 → 30 puis 60 s, nombre de valeurs vérifié, cache
  `relief/<lat>_<lon>.json`, saisie manuelle), `meteores.py` (crépuscules −0,83/−6/−12/−18°, Lune au bord supérieur
  avec réfraction et relief, radiant utile au-dessus du relief, `champs_nuit` blocs fixes en α/δ, `tableau_horaire`,
  `csv_horaire`, LM par comptage d'après `donnees/lm_imo.json` (tableaux 1 et 2 de l'IMO en entier), `seance_imo`,
  `texte_imo`), calendrier IMO 2026 et note Géminides dans `meteores_imo.json`.
- Interface : relief (case, profil en tâche de fond avec progression, hauteurs saisies), lueurs à éviter, lieux
  gardés, crépuscules et Lune, « Où regarder », heure par heure (CSV, page HTML imprimable), relief sur le graphique,
  LM par comptage (onglet Réduction), onglet « Séance IMO » (repères gardés, intervalles, CSV pour le formulaire).
- Vérification indépendante `outils/verif_meteores/planificateur_verif_sage.py` (`sage -python`, Skyfield, DE440s) →
  `tests/meteores_planif_sage.json` : crépuscules à ~2 s, Lune à ~1 s, blocs identiques (α/δ à 0,01°), attendu à
  0,4 %. Tests `tests/test_td_meteores_planif.py` (27, dont le panneau entier) ; durées : nuit ~16 ms, champs ~6 ms,
  tableau horaire ~1 ms (< 100 ms vérifié par test).
- Manuels FR/EN : sous-section « Planificateur d'une nuit de météores », 3 captures par langue
  (`outils/captures_meteores.py`, Chamonix, relief enregistré), PDF recompilés ; NOTICE, CHANGELOG, README.
- Piège : le garde-fou de confidentialité a reconnu une empreinte dans un nom de variable de test (`c4[1`), renommé.

## 09/12/2026 — Synthèse d'ouverture : montage « bricoler » (optique de Fourier à bricoler, non publié)
- Cœur sans Qt `coupole/modules/anim/bricolage.py` (jumeau de `coupole-web/src/calc/bricolage.ts`) : grille 256²,
  image et spectre gardés avec une FFT paresseuse (traits posés tout de suite, une FFT à la lecture, compteur `n_fft`),
  pinceau dans l'image (valeur = max au début du trait, 1 si vide) ou dans le module (max |V| au début du trait, n²/4
  si vide ; phase de la case gardée, symétrique conjugué, cases auto-conjuguées réelles), formes (point, fente de
  longueur n/4, double fente, réseau, disque, anneau, JWST de `pupille`, sinusoïde, radiogalaxie et nébuleuse en
  racine carrée), image chargée (luminance Rec. 601, proportions gardées), échange module/phase et corrélation,
  attendu (n/a, n/d, n/p, Airy V₁, J₀ au rayon moyen a − 1).
- Idée du site « 2D FFT » de monman53 (lien R63 de P. Zarka) : l'idée seulement, ni code ni image ; cité dans `_adapte`
  et NOTICE.
- SageMath `outils/verif_anim/bricolage_verif.sage` → `tests/bricolage_sage.json` : exact sur 8 × 8 (Parseval,
  hermitien, aller-retour, règle du pinceau) ; sommes directes n = 256 : fente, double fente, réseau, disque (zéro
  7,762 contre Airy 7,806 à surface égale), anneau (5,147 contre J₀ 5,157), sinusoïde.
- Tests : 5 dans `tests/test_anim_cours.py` (dont durées < 100 ms : image ~19 ms avec 1 FFT). Le bouton « Charger une
  image » passe par `gui.fichiers.choisir_fichier` et porte la propriété `dialogue` : la passe de fluidité ne clique
  pas les boutons qui ouvrent un dialogue modal (sinon le test attend une fenêtre).
- Fluidité : passer au montage « bricoler » coûtait ~210 ms dans la fenêtre complète (Qt réactive la disposition du
  parent à chaque widget montré, ~20 ms chacun) ; disposition suspendue pendant les bascules → ~15 ms (et l'optique
  de Fourier 125 → 13 ms).
- Manuels FR/EN : paragraphe « Optique de Fourier à bricoler », 2 captures par langue, PDF recompilés.

## 09/12/2026 — 0.15.0 préparée : relief par tuiles de terrain, journal, versions
- `td/relief.py` aligné sur le web (coupole-web 7a25f6b) : « Terrain Tiles » d'AWS (Terrarium, z10, source
  `relief.tuiles`, hôte ajouté aux domaines admis, sources.json v8) ; `pixel_monde`, `altitude_terrarium`,
  `tuiles_necessaires`, `altitudes_tuiles` (mêmes opérations, même ordre que le TS), `decoder_png` par QImage
  (RGB888, sans conversion de couleur), `telecharger_tuiles` (4 fils, `threading.Event` d'annulation, lectures en vol
  abandonnées), `obtenir` (cache → tuiles → repli Open-Meteo avec `bascule()`, jamais de repli après annulation) ;
  fournisseur dans `meta` du cache (même fichier, même version ; ancien profil = Open-Meteo).
- Panneau : bouton « Annuler » pendant le téléchargement, « tuile k sur n », texte de bascule, source affichée
  (`rl_obtenu_tuiles`). Textes `rl_mnt_aide` (quelques secondes), `rl_en_cours_tuiles`, `rl_bascule`,
  `rl_obtenu_tuiles` exportés vers le web (les clés `web_rl_*` du web supprimées).
- Mesures réelles : Chamonix en 1,5 s (9 tuiles) ; écart à l'horizon Open-Meteo 0,54° en moyenne, 2,57° au plus.
  Tuile 10/531/364 décodée : SHA-256 des octets RVB identique par Qt, Pillow, Chromium, Firefox et WebKit
  (af08621f…).
- Tests `tests/test_td_relief_tuiles.py` (9) + panneau (annulation) ; parité Python ↔ TS sur une tuile synthétique en
  entiers (`outils/verif_meteores/relief_tuiles_parite.py` → `tests/relief_tuiles_parite.json`, copié par
  l'exporteur du web) : écart 6e-10 m sur les altitudes, 8e-11° sur l'horizon (dernier bit de sin/log).
- NOTICE (attribution joerd mot pour mot), manuels FR/EN (paragraphe Relief, « (non publié) » → 0.14.0/0.15.0, PDF),
  CHANGELOG FR/EN 0.15.0, VERSION, README.
- Pytest complet : 2 047 réussis, 31 sautés, 1 échec : `test_animations_sans_gel_ni_exception` (charge, voir
  ci-dessous).
- Test de fluidité relancé seul (charge 2,0 après 30 min d'attente, godot d'une autre session en fond) : réussi en
  301 s ; même test sur le commit 0.14.0 (worktree, charge 2,7) : réussi en 296 s → pas de régression. Dans la suite
  complète (charge 4 à 27), il dépassait sur d'anciennes animations : seeing « ouvrir » 252 ms (budget 200),
  meteoroidtrails 137, resolution 129, occultation 123, libration 113, seeing r0 110, secularprecession 100 ms
  (budget 100).
- Reste avant le tag : rien côté code ; tag v0.15.0 et Release à poser.

## 09/12/2026 — Foyers et trains de miroirs : retour d'usage (iPad), correctifs et M2 réglable (non publié)
- Retour : « les rayons ne vont pas au foyer, des réglages non modifiables pas clairs, on ne peut pas bouger les
  miroirs ». Constaté et corrigé (jumeau web identique) :
  - montage « combinaisons » : le point « foyer » était dessiné sur l'axe (x = 0) alors que les rayons à θ = 10′
    convergent à x = 349 mm (f θ). Nouveau `image_etoile()` : meilleur plan de l'éventail (mise au point comptée vers
    la lumière qui arrive), abscisse moyenne des rayons sur ce plan ; point plein « image de l'étoile à θ », cercle
    creux « foyer sur l'axe », tirets « détecteur » (plan nominal) ; Newton : image repliée par le plan diagonal ;
  - réglages sans effet : masqués (setVisible, disposition suspendue pendant la bascule) au lieu de grisés ;
  - « foyer Nasmyth » débordait du cadre du VLT sur le graphe des transmissions : `etiquette_cadre()` garde
    l'étiquette dans son cadre (à gauche, ou dessous, si besoin) ;
  - noms des barres de transmission qui se chevauchaient sous ~1000 px : deux rangs (titre d'axe ôté) ;
  - valeurs « 2 189,1 µm = 3,762″ » prises pour une formule (µm non reconnu comme unité dans `est_formule`) :
    corrigé dans `formule.py` (et `texte_riche.ts`).
- Nouveaux réglages (Cassegrain et RC ; masqués pour le Newton, dont le plan ne fait que déplacer le foyer) :
  « Écartement de M2 » ± 30 mm (pas 0,1) et « Décentrement de M2 » ± 10 mm (pas 0,1), défaut 0. Tracé exact
  (`tracer(..., ecart, decentre)`, conique décalée), détecteur fixe au plan nominal, focale `chaine(ecart)`,
  `foyer_deplace()` (paraxial exact), `image_paraxiale()` ; éventail : résidus agrandis × 10ⁿ (dit en légende) quand
  la défocalisation écrase tout ; valeur « M2 déplacé ». Chiffres (RC) : +1 mm → foyer +70,2 mm (1 + m² = 70,46 au
  1ᵉʳ ordre), étalement au plan nominal 7,8″ sur l'axe, 0,11″ de sphérique au meilleur plan ; +28,2 mm → le foyer
  arrive au Cassegrain du VLT à 3,7 mm près ; décentrement 1 mm → image déplacée de −7,33 mm ((m − 1) δ), coma 0,79″
  sur l'axe.
- SageMath `foyers_verif.sage` § 6 (rationnels exacts, tracé en 100 bits) → `tests/foyers_sage.json` (« m2 ») ;
  tests `test_foyers_m2_deplace_contre_sage`, `test_foyers_image_de_l_etoile`, `test_foyers_etiquettes_dans_leur_cadre`
  et interface (réglages masqués). Pytest ciblé : 37 + 365 réussis.
- Captures avant/après (bureau et web) gardées hors dépôt.
- Manuel : captures `telescopefoci*` non refaites (à refaire avec `captures_anim.py` à la prochaine publication).

## 09/12/2026 — réglages sans effet : masqués, ou signalés quand ils restent pertinents (non publié)
- Règle appliquée partout : un réglage sans effet dans le montage courant est **masqué** (`Animation.montrer()`,
  disposition suspendue pendant la bascule), comme dans le JWST ; un réglage bloqué mais pertinent reste visible et
  son libellé dit pourquoi (`Reglage.setLibelle()`, formules enrichies comme à la construction).
- Grisés → masqués : chirp (masses, distance hors « libre »), filtres, explorateur de spectres, interférométrie (et
  taille sans objet ponctuel, Δm seulement pour un couple), rayons X, microlentille, JWST, optique adaptative
  (tip-tilt), lentilles, Seidel (« Combinaison » seulement en « télescopes » : ses coefficients d'illustration à 1 λ
  ne sont pas des W à reporter ; rayons et échelle log seulement en « image d'un point »), simulation numérique,
  synthèse d'ouverture (R robuste seulement en pondération robuste, itérations seulement avec CLEAN, image B
  seulement avec l'échange module/phase).
- Signalés : module de distance « … (verrouillée) » ; Seidel « … (sans effet à H = 0) » pour les quatre termes en H ;
  ω « (sans effet si e = 0) » (binaires à éclipses, transits, vitesses radiales).
- Masqués selon une case : heure du lever héliaque (si l'on suit l'aube), durée d'un secteur de Kepler (sans
  balayage), intervalle de la courbe de lumière (sans mesures automatiques), durée de la pause des configurations
  (action ≠ pause).
- Vue d'ensemble du Soleil (« seulement le sol et la sphère, l'heure ne fait rien ») : pas une panne, les quatre
  étapes sont décochées au départ ; indication sur la toile (`dessin.indice`, coupée en deux lignes si étroit) et
  heure masquée tant que ni l'étape 3 ni la 4 n'est cochée.
- Anticythère : l'éclatement écarte les étages en profondeur, invisible de face ou de dos → bascule en vue de trois
  quarts dès qu'on éclate depuis une vue non tournée.
- Légitimes, laissés : bruit de la courbe de lumière et σ du JWST (agissent sur les prochaines mesures / le prochain
  tirage), période de la lunaison et vitesse du regard dans le passé (lecture seulement), échelle verticale du corps
  noir (sensible à plusieurs courbes), pinceau de la synthèse (souris), boutons ajouter/retirer du corps noir.
- Tests : `test_vue_ensemble_soleil_etapes_et_heure`, `test_reglages_sans_effet_masques_ou_signales`, tests
  d'interface passés de `isEnabled` à `isHidden`.
- Réinitialiser : valeurs recalculées une seule fois, à la fin (`_en_reinit`) ; la simulation numérique
  réintégrait ses orbites pour chaque défaut reposé (78 ms → 3 ms ; le test de fluidité dépassait le budget sur
  machine chargée).

## 09/12/2026 — audit physique des animations propres à Coupole (non publié)
- 35 animations auditées (formules, constantes, recalcul indépendant sous SageMath, textes) : 108 constats,
  2 FAUX, 12 approximatifs, 6 non sourcés, 88 OK. Rapport et scripts Sage hors dépôt (dossier `_docs` local,
  `Coupole-audit-physique-2026-12`).
- FAUX corrigés (`4cb539b`) : précession, « Recul du point vernal » sur une valeur négative → « Décalage … (négatif :
  recul) » ; libration sans rotation, libellé « l = ν − M » sur la valeur ν → libellé propre à ce mode.
- Test : `tests/test_audit_physique.py` (jumeau web `tests/unit/audit_physique.test.ts`).
- À décider (non modifiés) : voir le rapport (chirp au-delà de l'ISCO, exemples de cratères sans valeur réelle,
  Laplace-Lagrange aux fortes e, Maréchal au-delà de σ² = 1, sources d'Alnitak, R argent, 2,09 m…).

## 10/12/2026 — audit physique : suite donnée aux 12 approximatifs et 6 non sourcés (non publié)
- Approximations dites là où la valeur s'affiche (FR et EN, jumeau web à l'identique) : foyers « meilleur plan …
  (rayons méridiens) » ; JWST « segments hexagonaux parfaits » (26,28 m² contre 25,4 publiés, ~3 %) ; optique
  adaptative « (approximation : σ² > 1 rad², hors du domaine de Maréchal) » sur le bilan et le Strehl du résidu ;
  chirp « formule prolongée au-delà de la dernière orbite stable, 62,3 Hz » ; Roche « 2,44 arrondi ; 2,455 »
  (ellipsoïdes de Roche, μ max = 0,0901 recalculé sous Sage) ; rayons X : λ comparable aux distances entre atomes
  entre 4 et 12 keV ; résolution « rayon d'Airy 1,22 λ/D = seeing (largeur à mi-hauteur) » ; cratère : 1 Mt pris à
  4,18 × 10¹⁵ J (définition 4,184), ligne « Cratère réel » quand l'exemple est réglé tel quel (Meteor Crater 1,18 km,
  Chicxulub 150 à 180 km : Earth Impact Database, Hildebrand et al. 1991) ; précession séculaire « ordre de grandeur
  aux fortes excentricités » au-delà de e = 0,3 (seuil choisi, dit dans l'aide) ; phénomènes mutuels : angle de phase
  12° au plus (11,8° recalculé), curseur porté de 11 à 12°.
- Sources trouvées et citées : VLT-SPE-ESO-10000-2723 tab. 3 p. 10 (surface image du Nasmyth 2 089,6 mm, concave
  vers M2 ; surface médiane du 3ᵉ ordre, 2,07 m recalculé) et § 3.3.6 p. 16 (dérotation à 0,1″ en une heure) ; Gemini
  Newsletter 29 p. 12 (argent protégé neuf 90–93 % à 470 nm, cité à côté du 0,94 déduit, gardé) ; Hummel et al. 2013,
  A&A 554, A52 § 3 (Alnitak 387 ± 54 pc). Sans source : largeur des bras du JWST et seuil de 200 m du cratère,
  présentés comme estimations du modèle.
- Calculs inchangés (seul le curseur d'angle de phase s'élargit). NOTICE complété. Tests : `test_audit_physique.py`
  (+11), libellés mis à jour dans `test_anim_cours.py` ; `recherche_cas.json` régénéré ; pytest ciblé 299 réussis.
- Scripts Sage de la suite : `08_suite_donnee.sage`, `09_roche_ellipsoide.sage` (dossier de l'audit, hors dépôt).

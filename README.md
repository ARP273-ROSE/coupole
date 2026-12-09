<p align="center"><img src="logo/coupole_256.png" width="128" alt="Coupole"></p>

# Coupole

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/ARP273-ROSE/coupole/releases/latest)
[![Version](https://img.shields.io/github/v/release/ARP273-ROSE/coupole?label=version)](https://github.com/ARP273-ROSE/coupole/releases/latest)
[![Tests](https://github.com/ARP273-ROSE/coupole/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ARP273-ROSE/coupole/actions/workflows/tests.yml)
[![Langue / Language](https://img.shields.io/badge/langue-FR%20%7C%20EN-informational.svg)](#english)

**Français** · [English](#english)

Boîte à outils **libre** (GPL-3.0) pour les étudiants du DU « Explorer et Comprendre l'Univers » (DU ECU) de
l'Observatoire de Paris. Python 3.10+, interface graphique PyQt6 **et** ligne de commande complète, en français et en
anglais, sur Windows, macOS et Linux. Architecture **modulaire** : d'autres modules viendront au fil de l'année
(simulateurs, exercices, radioastronomie...).

| Module | Ce qu'il fait |
|---|---|
| **Banque OHP** | Récupère la banque d'images « OHP student observations » (T120 et IRIS, 7 989 images, 78 Go) par le service TAP public de l'Observatoire ; catalogue des 166 objets ; téléchargement avec reprise ; doublons écartés (et expliqués) ; solution astrométrique contrôlée (ASTAP facultatif) ; en-têtes corrigés avec traçabilité ; conversion **XISF** (PixInsight), **FITS compressé sans perte** (`.fits.fz` : Siril, astropy) ou FITS float32 ; tri en **lots empilables** avec fiche `LOT.txt` ; carte du ciel ; rapport d'anomalies ; **fiche en ligne** facultative (SIMBAD, JPL, liens Aladin et NED). |
| **Partages du DU** (0.8.0) | Dossiers collaboratifs des défis et TP (partages Nextcloud de l'Observatoire ; le lien est le vôtre, gardé sur votre ordinateur seulement) : plusieurs partages mémorisés, **structure devinée** (dossiers datés, observateurs, séries, tableaux), aperçus, nouveautés, téléchargement (XISF ou FITS, astrométrie), **tableaux de mesures contrôlés** (inversions latitude/longitude, heure locale, dates ambiguës… prouvées par l'en-tête ou la Lune ; l'original n'est jamais modifié), outil **Parallaxe (Lune, ISS)** (paires simultanées, centre de la Lune, triangulation, DE440, TLE, rapport HTML/PDF) et **dépôt de sa mesure sans rien écraser** (dépôts conditionnels, aucune suppression possible). |
| **Archives des observatoires** (0.2.0, 0.2.2) | Images publiques des grands observatoires et des sondes, actuelles et passées : **Hubble, JWST, GALEX** (MAST), **ESO** (produits Phase 3), **Spitzer, WISE, 2MASS** (IRSA), **NOIRLab** (DECam…), **Keck** (KOA, poses brutes), **SDSS**, **Voyager et Cassini** (OPUS, PDS), **Juno** (JunoCam, PDS). Recherche par nom ou coordonnées (ou par corps pour les sondes), produits finaux et données publiques par défaut, **volume estimé avant téléchargement** et confirmation au-delà d'un seuil, débit libre (plafond réglable) et reprise ; extraction de l'image scientifique (WCS, unités, NaN masqués, crédit dans l'en-tête), XISF ou FITS ; conversion PDS3/VICAR/PDS4 ; **alignement** par l'astrométrie sur une grille commune et **composition couleur** dans l'ordre des longueurs d'onde (aperçu, PixelMath). Depuis 0.2.2 : **un produit par filtre** (variantes en option), nature et temps de pose en clair, **recadrage sur la zone utile**, noms lisibles rangés par champ et réorganisation des anciens téléchargements, corps du Système solaire en français ou en anglais, **catalogue des cibles** sans critère, guide du **Hubble Ultra Deep Field**, topo des instruments et des filtres avec leur équivalent amateur. Gemini (compte exigé) et SMOKA (formulaire web) signalés. Méthode et sources : [docs/archives_methode.md](docs/archives_methode.md). |
| **Qualité des images** | Facultatif : FWHM, ellipticité (carte 3 × 3), fond, bruit, gradient, saturation, traînées, échantillonnage — mesures validées sur images synthétiques. |
| **Spectres et séries** | Lecture et tracé de données 1D (spectres H I à 21 cm avec axe fréquence ↔ vitesse radio, courbes de lumière, tables FITS ou CSV). |
| **Cosmologie** | Du redshift aux distances (comobile, luminosité, angulaire, trajet de la lumière), âges, volume comobile, module de distance, échelle en kpc/″ ; Planck 2018 avec incertitudes, SH0ES, Planck 2015, WMAP 9, jeu personnalisé ; redshift d'un objet demandé à SIMBAD ; courbes, export CSV. Noyau repris du calculateur [cosmologie-redshift](https://github.com/ARP273-ROSE/cosmologie-redshift), vérifié sous SageMath. |
| **Animations** | Animations pédagogiques d'après ClassAction (University of Nebraska-Lincoln, Apache 2.0), refaites en Python : sphère céleste et repères, mouvements du Soleil, saisons, phases de la Lune, éclipses et table des éclipses, marées, temps sidéral, zodiaque, Ptolémée, épicycles, phases de Vénus, configurations planétaires, lois de Kepler et de Newton, lever héliaque, luminosité, parallaxe, diagramme HR, corps noir et spectres, atome d'hydrogène, effet Doppler, exoplanètes (vitesses radiales, transits), binaires à éclipses et courbes de lumière réelles, fusion dans le Soleil, rotation de la Voie lactée, univers en expansion, télescope et CCD. Le catalogue est complet : les 92 animations d'origine (les films sont devenus des simulations), plus la **machine d'Anticythère en 3D** (manivelle à la souris, cadrans gravés en grec, machine ouverte ou éclatée, rapports exacts), adaptée d'[Anticythere3D](https://github.com/ARP273-ROSE/Anticythere3D), du même auteur, **Orion en 3D** (comme la Grande Ourse 3D : étoiles principales à leurs vraies distances, M42 et la Tête de Cheval en volume) et **Gravité et orbites** (d'après la simulation PhET « Gravity and Orbits », University of Colorado Boulder, code propre : Soleil, Terre, Lune, station spatiale et comète en gravitation, vue « modèle » ou à l'échelle, forces et vitesses à tirer, périodes mesurées comparées aux vraies, trajectoire de la Lune vue du Soleil) et **L'atmosphère terrestre** (0.8.0, propre à Coupole : masse d'air, extinction et rougissement, fenêtres atmosphériques des rayons γ à la radio d'après le modèle de ciel de l'ESO, réfraction, Soleil aplati, dispersion) et **le canon de Newton** (0.9.0, propre à Coupole : boulet tiré d'une montagne sur la Terre, la Lune, Mars, Cérès ou Dimorphos, vitesses de satellisation et de libération, flèche à tirer, préréglages, défis, atmosphère réelle), et trente animations tirées des cours (0.10.0 à 0.15.0, propres à Coupole) : **diffraction et pouvoir de résolution** (tache d'Airy, critère de Rayleigh, obstruction centrale, turbulence, de l'œil à l'ELT), **les éléments d'une orbite** (a, e, i, Ω, ω en 3D, trace au sol, orbites types), **le transfert de Hohmann** (Δv, durée, angle de phase, fenêtres de tir, de l'orbite basse à Jupiter) et **étoiles filantes et radiant** (ciel vu de dessous, traînées vers le radiant, taux horaire au fil de la nuit), **interférences et interférométrie** (franges λ/B, visibilité d'un disque et d'un couple, des fentes d'Young au VLTI ; anneaux de Newton), **occultation d'une étoile par un astéroïde** (ombre, cordes, forme reconstituée), **le mécanisme de Kozai-Lidov** (échange e–i, inclinaison critique) **les points de Lagrange** (repère tournant, têtards, fers à cheval, rayon de Hill, orbites de halo en 3D), **le diagramme a–e** (familles de géocroiseurs, lacunes de Kirkwood, petits corps réels), **l'assistance gravitationnelle** (hyperbole du survol, v = V + v∞), **le cratère d'impact** (lois d'échelle de Collins et al.), **la libration de la Lune**, **la précession des équinoxes** (étoiles polaires, point vernal), **résonances et chaos** (Hilda, troyens, deux jumeaux qui divergent), **la limite de Roche** (satellite disloqué en anneau), **la précession séculaire d'une orbite** (nœuds d'un géocroiseur qui passent sur l'orbite terrestre au fil des millénaires, théorie de Laplace-Lagrange), **les phénomènes mutuels des satellites galiléens** (occultations et éclipses, courbe de lumière) **les traînées de météoroïdes** (grains lâchés à chaque passage d'une comète, averses) **la synthèse d'ouverture** (interférométrie radio : réseau d'antennes à déplacer, plan (u, v) qui se remplit quand la Terre tourne, dirty beam, dirty image, CLEAN ; optique de Fourier), **les miroirs du JWST** (trajet de la lumière du primaire aux instruments ; pupille à bricoler, segments retirés ou déphasés, secondaire et bras déplacés, tache image par FFT avec ses aigrettes, rapport de Strehl, comparaison avec Hubble), **seeing contre diffraction** (écran de turbulence de Kolmogorov qui passe devant le télescope, tavelures qui dansent en pose courte, pose longue qui s'élargit jusqu'à 0,98 λ/r₀ ; régimes D < r₀ et D > r₀), **foyers et trains de miroirs** (un télescope du VLT à l'échelle et ses foyers primaire, Cassegrain, Nasmyth et coudé, focales recalculées, transmission selon le nombre de miroirs et le revêtement ; Newton, Cassegrain et Ritchey-Chrétien comparés par tracé exact de rayons ; rotation de champ d'une monture alt-azimutale) et **optique adaptative et étoile laser** (analyseur de Shack-Hartmann, miroir déformable, image sans et avec correction et rapport de Strehl selon les actionneurs, la fréquence de la boucle et la longueur d'onde ; bilan d'erreur classique, anisoplanétisme, étoile laser sodium : effet de cône et tip-tilt), **lentilles, chromatisme et rapport f/D** (indices de Sellmeier N-BK7 et F2, doublet achromatique et spectre secondaire, échantillonnage 206 265 p/f face au seeing et à λ/D, objet étendu en (D/f)² et étoile en D²), **spectrographe et résolution spectrale** (fente, collimateur, réseau et caméra, R = m N et limite de la fente, doublet du sodium et Hα–[N II] résolus ou non, intégrale de champ), **microlentille gravitationnelle** (anneau d'Einstein, deux images, courbe de Paczyński, planète et caustiques : OGLE-2005-BLG-390), **ondes gravitationnelles : le chirp** (forme de l'onde, masse de chirp, f(τ) de GW150914 et GW170817 dans la bande de LIGO et Virgo), **télescopes X : l'incidence rasante** (indice des rayons X d'après les facteurs de Henke du CXRO, réflectivité de l'or et de l'iridium, angle critique √(2δ) ; optiques de Wolter de XMM-Newton et de Chandra tracées exactement, surface efficace selon l'énergie ; masque codé des rayons γ comme IBIS) et **simulation numérique : pas de temps et stabilité** (orbite et oscillateur intégrés par Euler, Euler symplectique, saute-mouton et RK4 : dérive de l'énergie, erreur selon le pas, instabilité ; advection sur une grille et condition de Courant, coût en N⁴) et **les aberrations optiques (Seidel)** (sphérique, coma, astigmatisme, courbure de champ et distorsion selon l'ouverture et le champ ; tache de diffraction par FFT et rayons, rapport de Strehl et meilleur foyer ; grille vue à travers l'instrument ; ce que corrigent le Cassegrain, le Ritchey-Chrétien et l'anastigmat à trois miroirs du JWST) ; **navigation par les 22 modules de ClassAction** : 517 questions à discuter (variantes, réponse qui clignote, indice, explication, ressources liées), 112 fiches, 14 tables, images libres, **bibliothèque** (tout le contenu d'un type rangé par module, comme dans ClassAction), **recherche bilingue** (en français ou en anglais, accents, pluriels et petites fautes tolérés, mots trouvés en gras), **favoris** (étoile sur tout ; collections au second plan) et **Ma progression** (sauvegarde commune avec Coupole Web) ; boutons **Maintenant** et **En direct** dans les animations datées (instant de l'ordinateur, sans erreur de fuseau ni d'heure d'été) ; simulateur des ombres d'éclipse en vraie géométrie (cônes de la Lune, vue 3D de l'orbite, éclipses rejouées avec JPL DE440) ; spectres stellaires calculés (Saha–Boltzmann, raies NIST) ; couleur vraie des étoiles et **fiche au survol** de chaque étoile ou nébuleuse (valeurs et sources) ; unités SI et typographie soignée ; calculs vérifiés sous SageMath, avec astropy et ERFA ; astres en sphères ombrées, formules mises en forme (police STIX Two Math), côtes Natural Earth, globe 3D ; bouton « Version web » vers [Coupole Web](https://arp273-rose.github.io/coupole-web/) ; depuis 0.7.0, présentation sobre et moderne (cartes de modules, thèmes clair et sombre) qui s'adapte de 1024 × 600 à la 4K et de 100 à 200 % de mise à l'échelle, tout essayé automatiquement (522 questions, 127 animations, sauvegarde). |
| **Calculateurs de TD** (0.8.0) | La démarche des TD et TP pas à pas avec vos nombres, puis le calcul exact. **Parallaxe (TP du cours)** : élévations relevées dans Stellarium, 2α = h₁ − h₂, distance entre les lieux (surface comme Google Earth, ou corde comme EarthLocation d'astropy), D = R/2α ; puis la courbure (les horizons ne sont pas parallèles), la flèche de la corde, la triangulation, l'éphéméride (DE440, TLE), les incertitudes ; positions écrites de n'importe quelle façon ; dessin de tout l'exercice ; export pour la feuille « Calculs ». **Planificateur de parallaxe** (0.12.0) : pour deux lieux, les passages de l'ISS et les soirées de Lune visibles des deux à la fois, classés (hauteur, plan vertical commun où la formule du sujet est juste, erreur de cette formule, précision d'horloge, étoile de repère pour la Lune) ; ciel des deux lieux, export CSV et agenda .ics pour le binôme. Météo des deux lieux à l'heure de chaque créneau (0.13.0, Open-Meteo) : prévision, puis probabilité d'ensemble, puis statistique de dix ans. **Pluies de météores** (0.13.0) : calendrier des pluies de l'IMO, nuit d'observation au lieu choisi (radiant, Lune, taux attendu, champ à viser), meilleures nuits d'une campagne (agenda .ics), ZHR et indice r de ses comptages ; planificateur de nuit (0.15.0) : relief de l'horizon (tuiles de terrain d'AWS en quelques secondes, gardé hors ligne), crépuscules, Lune derrière le relief, où regarder bloc par bloc en α/δ, heure par heure (CSV, page imprimable), magnitude limite par comptage d'étoiles (tables de l'IMO), séance IMO découpée pour le formulaire, lieux gardés. |
| **Sites et heures** | Sites d'observation (MPC), carte OpenStreetMap, heure UTC et heure locale du site. |
| **Ma machine** | Diagnostic matériel et parallélisme retenu (exemple minimal de module). |

<p align="center"><img src="docs/manuel/img/catalogue_fr.png" width="820" alt="Catalogue de la banque OHP"></p>
<p align="center"><img src="docs/manuel/img/module_archives_fr.png" width="820" alt="Archives des observatoires"></p>

### Installer

**Paquets tout compris** (rien d'autre à installer, mise à jour automatique) — page *Releases* du dépôt ; lien
permanent vers le dernier installeur Windows :
[Coupole-Setup.exe](https://github.com/ARP273-ROSE/coupole/releases/latest/download/Coupole-Setup.exe).

| Système | Fichier | Installation |
|---|---|---|
| Windows 10/11 64 bits | `Coupole-Setup-x.y.z.exe` | double-clic ; « Informations complémentaires » puis « Exécuter quand même » au premier lancement (installeur non signé) ; aucun mot de passe administrateur |
| macOS Apple Silicon / Intel | `Coupole-x.y.z-macos-arm64.dmg` / `-x86_64.dmg` | glisser dans Applications ; premier lancement : clic droit, « Ouvrir » |
| **Ubuntu / Debian** x86_64 / ARM64 | `coupole_x.y.z_amd64.deb` / `_arm64.deb` | `sudo apt install ./coupole_x.y.z_amd64.deb` (apt installe les bibliothèques Qt nécessaires) ; commande `coupole`, entrée de menu ; désinstaller : `sudo apt remove coupole`. Ubuntu 22.04 ou plus récent, Debian 12 ou plus récent |
| Autre Linux x86_64 / ARM64 | `Coupole-x.y.z-linux-x86_64.tar.gz` | décompresser, lancer `installer.sh` (dans `~/.local/share`, entrée de menu) |

**Avec le Python de l'ordinateur** (≥ 3.10) — depuis le dossier des sources :

```bash
sh install.sh          # Linux, macOS : environnement virtuel, dépendances, lanceurs ; Entrée pour confirmer
install.bat            # Windows (double-clic) : idem, raccourcis Bureau et menu Démarrer
```

**Pour les habitués de Python** :

```bash
pipx install git+https://github.com/ARP273-ROSE/coupole        # ou : pip install .
pip install ".[qualite]"                                        # + module Qualité (SEP)
pip install ".[alignement]"                                     # + reproject (alignement adaptatif et exact)
python -m coupole            # interface ;   coupole --help : ligne de commande
```

Les paquets autonomes (installeur Windows, .dmg, .deb, tar.gz) embarquent déjà SEP, reproject, psutil et lxml
(0.2.1) ; « Ma machine » et « À propos » listent les bibliothèques facultatives présentes.

### En deux minutes

```bash
coupole ohp catalogue --type neb                       # les nébuleuses de la banque
coupole ohp estimer "NGC 6888" --nuit 2025-07-16      # 800 images, 6,72 Go → 2,44 Go en XISF
coupole ohp traiter "(914) Palisana" --dest ~/OHP      # télécharge, vérifie, corrige, convertit, range
coupole ohp tout --dest ~/OHP --oui                    # toute la banque (≈ 78 Go → ≈ 30 Go), reprenable
coupole ohp nouveautes --dest ~/OHP                    # ce qui est apparu dans la banque depuis votre copie
coupole ohp reorganiser ~/Vrac --dest ~/OHP            # range des fichiers déjà convertis (déplacement, jamais d'écrasement)
coupole ohp anomalies --csv anomalies.csv              # ce qui est écarté, et pourquoi
coupole qualite ~/OHP --ecrire                         # QUALITE.csv et QUALITE.txt par lot
coupole archives chercher "M 16" --mission JWST        # produits finaux publics de JWST autour des Piliers
coupole archives telecharger "M 16" --mission JWST --instrument MIRI --dest ~/Ciel   # estimation, confirmation
coupole archives aligner ~/Ciel/Archives/M16/M16_MIRI_*.xisf --dest ~/Ciel/Piliers --optimale
coupole archives chercher saturne                     # MAST, Voyager, Cassini par nom de cible
coupole archives catalogue jwst --type nebuleuse      # cibles sans critère
coupole archives hudf --telecharger --dest ~/Ciel     # HUDF en 3 filtres déjà empilés (3 × 110 Mo)
coupole archives reorganiser --dest ~/Ciel --simuler  # noms lisibles, recadrage des anciens téléchargements
coupole archives chercher --archive opus --corps Io --debut 1979-03-01 --fin 1979-03-10   # Voyager 1
coupole --lang en ohp catalog                           # tout existe aussi en anglais
```

Tout ce que fait l'interface se fait en ligne de commande (`--json` pour les scripts). Le traitement est
**reprenable** : relancer la même commande reprend là où il s'était arrêté ; il peut être mis en **pause** ; un
**journal lisible et bilingue** (`_traitement/JOURNAL.txt`) garde la trace de chaque session et de chaque image.
« Tout télécharger » affiche volume, durée estimée et place libre **avant** de demander confirmation ; au démarrage,
Coupole peut signaler (sans jamais télécharger seul) les **nouveautés** de la banque absentes de votre copie.

### Pourquoi XISF par défaut (et quand préférer autre chose)

| Format | Pour | Détail |
|---|---|---|
| **XISF** (défaut) | PixInsight | Float32 en ADU avec `bounds="-1000:65535"` (rien à régler à l'ouverture, même échelle pour toutes les poses), UInt16 pour les FITS IRIS entiers ; compression zstd+sh niveau 9 : 36 % du FITS d'origine pour le T120. |
| **XISF compatible** (0.1.9) | N.I.N.A., Siril ≥ 1.4, PixInsight | Entiers 16 bits + piédestal de 1 000 ADU (`PEDESTAL`), zlib+sh comme N.I.N.A. : N.I.N.A. ramène tout flottant à [0, 1] (image blanche) et la 3.2 ne lit pas zstd ; Siril garde les flottants XISF hors de sa plage (vérifié sur le code et par essai réel : tableau « qui lit quoi » du manuel). |
| **FITS compressé `.fits.fz`** | Siril, astropy, DS9 | Compression par tuiles du standard FITS, **sans perte** : GZIP_2 sans quantification pour les flottants (RICE_1 et HCOMPRESS quantifient : vérifié, écart d'un ADU), RICE_1 pour les entiers. |
| **FITS float32** | tout logiciel | Non compressé ; dans PixInsight, régler la plage FITS sur 0–65535 (Truncate). |

Chaque fichier écrit est relu et comparé pixel à pixel ; l'écart au FITS d'origine (float64 du T120) reste sous le
demi-ULP du float32 (≤ 0,016 ADU).

### ASTAP (facultatif)

Sans ASTAP, Coupole fait **tout** : contrôles de cohérence de la solution astrométrique existante (échelle, angle,
centre), en-têtes, lots, conversion. ASTAP ajoute la **vérification indépendante** de chaque solution (et la
réfection d'une solution fausse). L'assistant (menu *Outils*, ou `coupole astap --guide`) indique le bon paquet pour
le système et l'architecture détectés (Windows x64/ARM64, macOS Intel/Apple Silicon, Linux deb/rpm/Arch/archive,
x86_64/arm64), le catalogue conseillé — **D80** (≈ 1,2 Go) : les champs de la banque (10,7′ à 31′) sont sous le seuil
de 0,6° du site officiel, qui indique que les catalogues denses conviennent aux petits champs ; D50 convient aussi pour
IRIS — avec les liens officiels (www.hnsky.org/astap.htm), puis détecte ASTAP et son catalogue (emplacements par
défaut, PATH, variables `COUPOLE_ASTAP` et `COUPOLE_ASTAP_CATALOGUE`, choix manuel) et vérifie version et complétude
(1 476 tuiles).

### La carte graphique

Elle est détectée et affichée (NVIDIA, AMD, Intel, Apple), mais **le module Banque OHP ne l'utilise pas** : son
travail est limité par le réseau, le disque et la compression Zstandard (processeur). L'API `coupole.core.calcul`
permet aux modules futurs d'utiliser CuPy (facultatif) quand c'est utile. Le parallélisme, lui, s'adapte à la
machine : téléchargements 3 (4 au plus, serveur public ; débit libre, plafond réglable), conversions = cœurs physiques − 1
bornées par la mémoire disponible (≈ 500 Mo par conversion d'image IRIS 4096²), mode économe automatique sous 4 Go
ou 2 cœurs, bridage manuel possible.

### Rapports d'incident et mises à jour

Au premier lancement, Coupole demande s'il peut envoyer des rapports **anonymes** en cas de plantage (version,
système, processeur, mémoire, trace d'erreur aux chemins tronqués, 64 ko au plus ; jamais de nom de machine,
d'utilisateur ni d'image). Sans accord, rien ne part. Audit complet (performance, parallélisme, robustesse,
sécurité, multiplateforme, bilinguisme) : [docs/AUDIT_2026-10.md](docs/AUDIT_2026-10.md). Les paquets se mettent à jour d'eux-mêmes depuis les Releases GitHub (archive
du code seulement, aucun exécutable téléchargé) ; une installation par pip/pipx indique la commande à lancer ; une
installation par le paquet `.deb` (fichiers sous `/opt/coupole`, gérés par dpkg) signale la nouvelle version et
pointe vers le `.deb` à installer. Depuis 0.7.0, la mise à jour et les rapports sont ceux du kit commun des
applications de l'auteur (`updater.py`, `reporting.py`, identiques d'une application à l'autre, réglés par
`kit.json`) ; réglages, rapports et données vivent hors du dossier d'installation ; `coupole --check` vérifie une
installation sans écran.

### Évolutif

Adresses des services dans `coupole/donnees/sources.json` (modifiables dans les Préférences ou `coupole sources`,
mises à jour par le fichier publié dans le dépôt, contrôle de forme et liste blanche de domaines) ; table de
classement des cibles en JSON, corrections mémorisées, nouveaux noms classés par règles, résolution en ligne
facultative (JPL SBDB, CDS Sesame) et regroupement par position ; nouveautés de la base signalées à chaque
rafraîchissement ; colonnes ObsCore, instruments et filtres nouveaux tolérés.

### Documentation

- Manuel de référence : `coupole/docs/manuel_fr.pdf` (menu *Aide* > *Manuel*, ou `coupole manuel`).
- Écrire un module, ajouter un format : [CONTRIBUTING.md](CONTRIBUTING.md). Historique : [CHANGELOG.md](CHANGELOG.md).

### Sources et crédits

Données : banque « OHP student observations », Observatoire de Paris / PADC (Paris Astronomical Data Centre),
service TAP public, licence Etalab 2.0. Méthode de traitement : guide officiel de la base (PADC-BDD-DU-ECU) et
inventaire de la banque de l'auteur. Format XISF : spécification de Pleiades Astrophoto. ASTAP : Han Kleijn
(www.hnsky.org), non inclus. SEP : Source Extractor en Python (LGPL). Cartes : © OpenStreetMap contributors.
Fiche en ligne : SIMBAD et Sesame (CDS, Strasbourg), Aladin Lite (CDS), NED (NASA/IPAC), JPL Small-Body Database.
Archives : MAST (STScI ; NASA/ESA, NASA/ESA/CSA), ESO Science Archive Facility, IRSA (NASA/IPAC), Astro Data Archive
de NOIRLab, Keck Observatory Archive (NExScI), SDSS, Planetary Data System (nœud Anneaux et Lunes : OPUS ; Imaging
Node) ; chaque image téléchargée porte le crédit de son archive (`CREDIT`), à reprendre sous toute image publiée ;
reproject (Astropy, BSD, facultatif).
Cosmologie : noyau de calcul repris du calculateur « cosmologie-redshift » du même auteur (publié sans licence
formelle, intégré ici par son auteur sous GPL-3), astropy.cosmology, paramètres Planck 2018 / 2015, WMAP 9, SH0ES.
Animations : d'après ClassAction, University of Nebraska-Lincoln Astronomy Education (Apache License 2.0 ; fichiers
`NOTICE` et `LICENCES/Apache-2.0.txt`) ; formules de J. Meeus (*Astronomical Algorithms*), IAU 1982 et IAU 2006 ;
limites des constellations de l'UAI (astropy) ; NASA Exoplanet Archive, NASA Planetary Fact Sheet, éphéméride JPL
DE440 et éléments de Standish, AME 2020, filtres de Landolt, spectre de M32 (Santos et al. 2002), Catalog and Atlas of
Eclipsing Binaries, courbe de rotation d'Eilers et al. (2019) ; machine d'Anticythère adaptée d'Anticythere3D (même auteur), d'après Freeth et al. (Nature 2006, 2008 ; Scientific Reports 2021) ; Gravité et orbites d'après la simulation PhET « Gravity and Orbits » (PhET Interactive Simulations, University of Colorado Boulder), sans rien en reprendre ; détail dans `NOTICE`.
Auteur : ARP273-ROSE. Licence : GNU GPL version 3 ou ultérieure.

---

<a id="english"></a>
## English

**Free** (GPL-3.0) toolbox for students of the « Explorer et Comprendre l'Univers » university diploma (DU ECU) of
the Observatoire de Paris. Python 3.10+, PyQt6 graphical interface **and** a complete command line, in French and
English, on Windows, macOS and Linux. **Modular** architecture: more modules will come during the year.

| Module | What it does |
|---|---|
| **OHP image bank** | Fetches the « OHP student observations » bank (T120 and IRIS, 7,989 images, 78 GB) through the Observatory's public TAP service; catalogue of 166 objects; resumable downloads; duplicates left out (and explained); astrometric solution checked (ASTAP optional); headers fixed with traceability; **XISF** (PixInsight), **lossless compressed FITS** (`.fits.fz`: Siril, astropy) or float32 FITS output; sorting into **stackable sets** with a `LOT.txt` sheet; sky map; anomaly report; optional **online record** (SIMBAD, JPL, Aladin and NED links). |
| **DU shared folders** (0.8.0) | Collaborative folders of the challenges and practicals (the Observatory's Nextcloud shares; the link is yours, kept on your computer only): several remembered shares, **guessed structure** (dated folders, observers, series, tables), previews, what's new, download (XISF or FITS, astrometry), **checked measurement tables** (swapped latitude/longitude, local time, ambiguous dates… proven by the header or the Moon; the original is never modified), **Parallax (Moon, ISS)** tool (simultaneous pairs, Moon centre, triangulation, DE440, TLE, HTML/PDF report) and **upload of one's measurement without overwriting anything** (conditional uploads, no deletion possible). |
| **Observatory archives** (0.2.0, 0.2.2) | Public images from major observatories and space probes, current and past: **Hubble, JWST, GALEX** (MAST), **ESO** (Phase 3 products), **Spitzer, WISE, 2MASS** (IRSA), **NOIRLab** (DECam…), **Keck** (KOA, raw frames), **SDSS**, **Voyager and Cassini** (OPUS, PDS), **Juno** (JunoCam, PDS). Search by name or coordinates (or by body for probes), final products and public data by default, **volume estimated before downloading** and confirmation beyond a threshold, full rate (optional cap) and resume; science image extraction (WCS, units, masked NaN, credit in the header), XISF or FITS; PDS3/VICAR/PDS4 conversion; **alignment** by astrometry onto a common grid and **colour composition** in wavelength order (preview, PixelMath). Since 0.2.2: **one product per filter** (variants optional), nature and exposure time spelt out, **cropping to the useful area**, readable names filed by field and reorganisation of older downloads, Solar System bodies in French or English, criteria-free **target catalogue**, **Hubble Ultra Deep Field** guide, instruments and filters guide with amateur equivalents. Gemini (account required) and SMOKA (web form) reported. Method and sources: [docs/archives_methode.md](docs/archives_methode.md) (French, English summary). |
| **Image quality** | Optional: FWHM, ellipticity (3 × 3 map), background, noise, gradient, saturation, trails, sampling — measurements validated on synthetic images. |
| **Spectra and series** | Reading and plotting 1D data (21 cm H I spectra with frequency ↔ radio velocity axis, light curves, FITS or CSV tables). |
| **Cosmology** | From redshift to distances (comoving, luminosity, angular, light travel), ages, comoving volume, distance modulus, scale in kpc/″; Planck 2018 with uncertainties, SH0ES, Planck 2015, WMAP 9, custom set; an object's redshift requested from SIMBAD; curves, CSV export. Core taken from the [cosmologie-redshift](https://github.com/ARP273-ROSE/cosmologie-redshift) calculator, checked with SageMath. |
| **Animations** | Teaching animations after ClassAction (University of Nebraska-Lincoln, Apache 2.0), remade in Python: celestial sphere and coordinates, Sun motions, seasons, lunar phases, eclipses and eclipse table, tides, sidereal time, zodiac, Ptolemy, epicycles, phases of Venus, planetary configurations, Kepler's and Newton's laws, heliacal rising, luminosity, parallax, HR diagram, blackbody and spectra, hydrogen atom, Doppler effect, extrasolar planets (radial velocities, transits), eclipsing binaries with real light curves, fusion in the Sun, rotation of the Milky Way, expanding universe, telescope and CCD. The catalogue is complete: all 92 original animations (the movies have become simulations), plus the **Antikythera Mechanism in 3D** (crank turned with the mouse, dials engraved in Greek, open or exploded machine, exact ratios), adapted from [Anticythere3D](https://github.com/ARP273-ROSE/Anticythere3D), by the same author, **Orion in 3D** (like the Big Dipper 3D: main stars at their true distances, M42 and the Horsehead in volume) and **Gravity and Orbits** (after the PhET simulation “Gravity and Orbits”, University of Colorado Boulder, our own code: Sun, Earth, Moon, space station and comet under gravity, model or to-scale view, forces and velocities to pull, measured periods compared with the true ones, the Moon's path seen from the Sun) and **Earth's atmosphere** (0.8.0, Coupole's own: airmass, extinction and reddening, atmospheric windows from γ rays to radio after the ESO sky model, refraction, flattened Sun, dispersion); **navigation through the 22 ClassAction modules**: 517 questions to discuss (variants, flashing answer, hint, explanation, related resources), 112 outlines, 14 tables, free images, a **library** (all the content of a type grouped by module, as in ClassAction), **bilingual search** (in English or in French, accents, plurals and small typos tolerated, matches in bold), **favourites** (a star on everything; collections in the background) and **My progress** (backup shared with Coupole Web); **Now** and **Live** buttons in date-dependent animations (the computer's instant, no time zone or daylight-saving error); Eclipse Shadow Simulator in true geometry (Moon's cones, 3D orbit view, eclipses replayed with JPL DE440); computed stellar spectra (Saha–Boltzmann, NIST lines); true star colours and a **hover data sheet** for each star or nebula (values and sources); SI units and careful typography; computations checked with SageMath, astropy and ERFA; bodies as shaded spheres, typeset formulas (STIX Two Math font), Natural Earth coastlines, 3D globe; “Web version” button to [Coupole Web](https://arp273-rose.github.io/coupole-web/); since 0.7.0, a clean modern look (module cards, light and dark themes) that adapts from 1024 × 600 to 4K and from 100 to 200 % scaling, everything tested automatically (517 questions, 96 animations, backup). |
| **Course calculators** (0.8.0) | The course exercises and practicals step by step with your numbers, then the exact calculation. **Parallax (course practical)**: elevations read in Stellarium, 2α = h₁ − h₂, distance between the places (surface like Google Earth, or chord like astropy's EarthLocation), D = R/2α; then curvature (the horizons are not parallel), the chord's sagitta, triangulation, ephemeris (DE440, TLE), uncertainties; positions written in any way; drawing of the whole exercise; export for the “Calculs” sheet. **Parallax planner** (0.12.0): for two places, the ISS passes and Moon evenings visible from both at once, ranked (elevation, common vertical plane where the practical's formula holds, that formula's error, clock accuracy, reference star for the Moon); both places' skies, CSV export and .ics calendar for one's partner. Weather at both places at each slot's time (0.13.0, Open-Meteo): forecast, then ensemble probability, then ten-year statistics. **Meteor showers** (0.13.0): IMO shower calendar, observing night at the chosen place (radiant, Moon, expected rate, field to aim at), best nights of a campaign (.ics calendar), ZHR and r index of one's counts; night planner (0.15.0): terrain horizon (AWS Terrain Tiles in a few seconds, kept offline), twilights, Moon behind the terrain, where to look block by block in α/δ, hour by hour (CSV, printable page), limiting magnitude by star count (IMO tables), IMO session split for the form, saved places. |
| **Sites and times** | Observing sites (MPC), OpenStreetMap map, UTC and site local time. |
| **My computer** | Hardware diagnosis and chosen parallelism (minimal example module). |

### Installing

**All-inclusive packages** (nothing else to install, automatic updates) — repository *Releases* page; permanent link
to the latest Windows installer:
[Coupole-Setup.exe](https://github.com/ARP273-ROSE/coupole/releases/latest/download/Coupole-Setup.exe).
`Coupole-Setup-x.y.z.exe` (Windows 10/11 64-bit; « More info » then « Run anyway » on first launch; no
administrator password), `Coupole-x.y.z-macos-arm64.dmg` / `-x86_64.dmg` (first launch: right click, « Open »),
`coupole_x.y.z_amd64.deb` / `_arm64.deb` (Ubuntu 22.04+, Debian 12+: `sudo apt install ./coupole_x.y.z_amd64.deb`,
which pulls the Qt system libraries; `coupole` command and menu entry; `sudo apt remove coupole` to uninstall),
`Coupole-x.y.z-linux-x86_64.tar.gz` / `-arm64` for other Linux systems (unpack, run `installer.sh`).

**With the computer's Python** (≥ 3.10), from the source folder: `sh install.sh` (Linux, macOS) or `install.bat`
(Windows) — virtual environment, dependencies, launchers; press Enter to confirm.

**For Python users**: `pipx install git+https://github.com/ARP273-ROSE/coupole` (or `pip install .`);
`pip install ".[qualite]"` adds the Quality module, `pip install ".[alignement]"` adds reproject (adaptive and
exact alignment); `python -m coupole` starts the interface, `coupole --help`
the command line. The standalone packages (Windows installer, .dmg, .deb, tar.gz) already bundle SEP, reproject,
psutil and lxml (0.2.1); « My computer » and « About » list the optional libraries present.

### In two minutes

```bash
coupole --lang en ohp catalog --type neb
coupole --lang en ohp estimate "NGC 6888" --night 2025-07-16
coupole --lang en ohp process "(914) Palisana" --dest ~/OHP
coupole --lang en ohp anomalies --csv anomalies.csv
coupole --lang en qualite ~/OHP --write
coupole --lang en archives search "M 16" --mission JWST
coupole --lang en archives download "M 16" --mission JWST --instrument MIRI --dest ~/Sky
coupole --lang en archives align ~/Sky/Archives/M16/M16_MIRI_*.xisf --dest ~/Sky/Pillars --optimal
coupole --lang en archives search saturn
coupole --lang en archives catalog jwst --type nebuleuse
coupole --lang en archives hudf --download --dest ~/Sky
coupole --lang en archives reorganise --dest ~/Sky --dry-run
```

Everything the interface does is available on the command line (`--json` for scripts); processing is
**resumable**.

### Output formats

**XISF** (default, PixInsight): Float32 in ADU with `bounds="-1000:65535"` (nothing to set when opening, same scale
for every exposure), UInt16 for integer IRIS FITS; zstd+sh level 9 compression (36 % of the original T120 FITS).
**Compatible XISF** (0.1.9; N.I.N.A., Siril ≥ 1.4, PixInsight): 16-bit integers + 1,000 ADU pedestal (`PEDESTAL`),
zlib+sh like N.I.N.A. — N.I.N.A. maps any float to [0, 1] (white image) and 3.2 cannot read zstd; Siril keeps XISF
floats outside its range (checked in the code and by real tests: « who reads what » table in the manual).
**`.fits.fz`** (Siril, astropy, DS9): FITS tile compression, **lossless** — GZIP_2 without quantization for floats
(RICE_1 and HCOMPRESS quantize: checked, one-ADU error), RICE_1 for integers. **float32 FITS**: universal,
uncompressed. Every file written is read back and compared pixel by pixel.

### ASTAP (optional)

Without ASTAP, Coupole does **everything**: consistency checks of the existing astrometric solution, headers, stacks,
conversion. ASTAP adds an **independent check** of each solution. The assistant (*Tools* menu, or
`coupole astap --guide`) gives the right package for the detected system and architecture, the recommended catalogue
(**D80**, ≈ 1.2 GB; D50 also suits IRIS) with the official links (www.hnsky.org/astap.htm), then detects ASTAP and its
catalogue (default locations, PATH, `COUPOLE_ASTAP` / `COUPOLE_ASTAP_CATALOGUE`, manual choice) and checks version and
completeness.

### Graphics card

Detected and shown, but **not used by the OHP bank module** (its work is bound by network, disk and Zstandard
compression on the processor). The `coupole.core.calcul` API lets future modules use CuPy (optional). Parallelism
adapts to the computer (downloads: 3, at most 4; full rate, optional cap; conversions: physical cores − 1, bounded by
available memory; automatic economy mode below 4 GB or 2 cores; manual limits).

### Incident reports and updates

At first launch Coupole asks whether it may send **anonymous** crash reports (64 kB at most, never a computer or user
name); without consent nothing is sent. Full audit (performance, parallelism, robustness, security, cross-platform,
bilingualism): [docs/AUDIT_2026-10.md](docs/AUDIT_2026-10.md) (French).
Packages update themselves from GitHub Releases (code archive only, no executable downloaded); a pip/pipx installation
shows the command to run; a `.deb` installation (files under `/opt/coupole`, managed by dpkg) announces the new
version and points to the `.deb` to install. Since 0.7.0, updates and reports come from the author's common
application kit (`updater.py`, `reporting.py`, identical across applications, configured by `kit.json`); settings,
reports and data live outside the installation folder; `coupole --check` checks an installation without a screen.

### Documentation, sources, credits

Reference manual: `coupole/docs/manuel_en.pdf` (*Help* > *Manual*, or `coupole manual`). Writing a module, adding a
format: [CONTRIBUTING.md](CONTRIBUTING.md). History: [CHANGELOG.en.md](CHANGELOG.en.md).
Data: « OHP student observations », Observatoire de Paris / PADC, public TAP service, Etalab 2.0 licence. XISF:
Pleiades Astrophoto specification. ASTAP: Han Kleijn (www.hnsky.org), not included. SEP (LGPL). Maps: ©
OpenStreetMap contributors. Online record: SIMBAD and Sesame (CDS, Strasbourg), Aladin Lite (CDS), NED (NASA/IPAC),
JPL Small-Body Database. Archives: MAST (STScI; NASA/ESA, NASA/ESA/CSA), ESO Science Archive Facility, IRSA
(NASA/IPAC), NOIRLab Astro Data Archive, Keck Observatory Archive (NExScI), SDSS, Planetary Data System (Ring-Moon
Systems Node: OPUS; Imaging Node); every downloaded image carries its archive's credit (`CREDIT`), to repeat under any
published image; reproject (Astropy, BSD, optional). Cosmology: computation core taken from the same author's « cosmologie-redshift » calculator
(published without a formal licence, included here by its author under GPL-3), astropy.cosmology, Planck 2018 / 2015,
WMAP 9, SH0ES parameters. Animations: after ClassAction, University of Nebraska-Lincoln Astronomy Education (Apache
License 2.0; `NOTICE` and `LICENCES/Apache-2.0.txt` files); formulas from J. Meeus (*Astronomical Algorithms*), IAU 1982
and IAU 2006; IAU constellation boundaries (astropy); NASA Exoplanet Archive, NASA Planetary Fact Sheet, JPL DE440
ephemeris and Standish elements, AME 2020, Landolt filters, spectrum of M32 (Santos et al. 2002), Catalog and Atlas of
Eclipsing Binaries, rotation curve of Eilers et al. (2019); Antikythera Mechanism adapted from Anticythere3D (same author), after Freeth et al. (Nature 2006, 2008; Scientific Reports 2021); Gravity and Orbits after the PhET simulation “Gravity and Orbits” (PhET Interactive Simulations, University of Colorado Boulder), reusing none of it; details in `NOTICE`. Author: ARP273-ROSE. Licence: GNU GPL version 3 or later.

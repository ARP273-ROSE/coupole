# Changelog

French version (reference): [CHANGELOG.md](CHANGELOG.md).

## 0.15.1 — 28 December 2026 — Updates blocked on some Windows PCs

- Updates blocked on some Windows PCs: an old expired certificate in the Windows store made the check fail, and the application reported it was “up to date”. Expired certificates are now set aside, backup roots ship with the application (verification always stays on), and a failure says “Could not check”, with a button to the download page. If your old version offers nothing, install this one once by hand.
- More accurate incident reports: a real crash is no longer left out, the computer going to sleep is no longer taken for a freeze, and reports left waiting are sent instead of being erased.

## 0.15.0 — 9 December 2026 — Meteor night planner, optical aberrations (127 animations), Fourier optics to tinker with

- **Optical Aberrations (Seidel)** (new animation `aberrations`, telescopes; “Waves and instruments” course, session 6,
  slides II.38-II.45): spherical W₀₄₀ ρ⁴, coma W₁₃₁ H ρ³ cos θ, astigmatism W₂₂₂ H² ρ² cos² θ, field curvature
  W₂₂₀ H² ρ² and distortion W₃₁₁ H³ ρ cos θ, set in λ at f/8 at the edge of the field; image of a point (wavefront,
  diffraction spot by FFT, rays ε = −2∇W), Strehl ratio versus defocus and best focus; grid seen through the
  instrument, sagittal, tangential and Petzval focal surfaces; what the paraboloid, the Cassegrain, the
  Ritchey-Chrétien and the three-mirror anastigmat (JWST) correct. Wyant and Creath (1992) conventions.
- SageMath: `outils/verif_anim/seidel_verif.sage` → `tests/seidel_sage.json` (wavefronts and rays, exact variances and
  Zernike polynomials, best focus, exact Strehl against exp(−(2πσ)²), published spot sizes); tests in
  `tests/test_anim_cours.py`.
- **Meteor showers: the observing-night planner** (TD calculators). Terrain horizon of the place (`td/relief.py`,
  72 azimuths × 21 distances up to 25 km): the radiant only counts above it, the Moon rises and sets behind it;
  profile read in a few seconds from the public AWS Terrain Tiles (Mapzen/Tilezen, about ten PNG tiles decoded by Qt,
  four at a time, cancellable), falling back to Open-Meteo's Copernicus 90 m DEM (about 2 min), source shown, kept on
  the device, or heights typed in. At Chamonix the tiles differ from Open-Meteo's horizon by 0.5° on average, 2.6° at
  most. Civil, nautical and astronomical twilights; “Where to look” block by block (field fixed in α, δ and in az/alt,
  30-40° from the radiant, away from given light domes); hour-by-hour table (ZHR, rate, Moon, IMO limiting-magnitude
  fields) as CSV and printable page; limiting magnitude by star count (the IMO's 30 fields and tables); “IMO
  session” tab (marks of the night, intervals, T_eff, F, ZHR, export for the form); saved places; IMO 2026 calendar.
  Every assumption is shown. Terrain Tiles attribution in `NOTICE`.
- SageMath: `outils/verif_meteores/planificateur_verif_sage.py` (Skyfield, DE440s) → `tests/meteores_planif_sage.json`
  (terrain, twilights, Moon, blocks, hourly table, LM, sessions); tests in `tests/test_td_meteores_planif.py` and
  `tests/test_td_relief_tuiles.py` (byte-exact PNG decoding, exact flat terrain, fallback, cancellation, parity with
  the web on a synthetic tile: `outils/verif_meteores/relief_tuiles_parite.py`).
- **Aperture synthesis: third “tinker” set-up** (Fourier optics, after the idea of the “2D FFT” site by monman53 cited
  in class): draw with a brush in the image or in the modulus of its transform and the other panel is rebuilt live
  (Hermitian symmetry kept: the image stays real); phase shown; ready-made shapes (slit, double slit, grating, disc,
  ring, JWST hexagons, sinusoid, radio galaxy…), loaded PNG or JPEG image, modulus/phase swap with an image B;
  theoretical values and Parseval. 256 × 256 grid, under 100 ms per operation.
- SageMath: `outils/verif_anim/bricolage_verif.sage` → `tests/bricolage_sage.json` (Parseval, Hermitian symmetry,
  brush rule in exact arithmetic, shapes by direct Fourier sums); tests in `tests/test_anim_cours.py`.
- FR/EN manuals: sections on the planner, the aberrations and the “tinker” set-up, screenshots, PDF.
- Also in Coupole Web, where the dates of the night and of the campaign are picked from a calendar.

## 0.14.0 — 9 December 2026 — Ten animations from the optics and instruments lectures (126 animations), Gaia DR4

- **X-ray Telescopes: Grazing Incidence** (new animation `xraymirrors`, telescopes; “Waves and instruments” course,
  session 7, slides III.37-III.43): index n = 1 − δ − iβ of gold and iridium from the Henke factors (CXRO), Fresnel
  reflectivity versus grazing angle and energy, critical angle θc ≈ √(2δ), the course's d sin θ sketch; Wolter I
  optics of XMM-Newton (58 gold shells, ESA) and Chandra (4 iridium pairs, Proposers' Guide) traced exactly,
  effective area versus energy compared with the published values, shell angles against θc; gamma-ray coded mask
  (MURA pattern of order 53 as on IBIS): shadow, sky rebuilt by correlation, 12′ resolution.
- **Numerical Simulation: Time Step and Stability** (new animation `numericalsim`, Renaissance; session 7 course):
  Kepler orbit or oscillator integrated by explicit Euler, symplectic Euler, leapfrog and RK4: energy drift, error
  versus step (slopes 1, 2, 4), stability thresholds h = 2 and 2√2; advection on a grid (upwind, Lax-Friedrichs,
  Lax-Wendroff, centred), Courant condition, von Neumann amplification factor, N⁴ cost (course box).
- SageMath: `outils/verif_anim/rayons_x_verif.sage` → `tests/rayons_x_sage.json` (indices and reflectivities against
  the CXRO calculator, Wolter foci, XMM-Newton, Chandra, MURA pattern) and `outils/verif_anim/simulation_num_verif.sage`
  → `tests/simulation_num_sage.json` (one-step matrices, thresholds, 100-bit integrations, von Neumann); tests in
  `tests/test_anim_cours.py`.
- **Gravitational Microlensing** (new animation `microlensing`, extrasolar planets; “Waves and instruments” course,
  session 7, slides III.1-III.19): on the sky, in Einstein radii, the source passes behind the lens star, crosses the
  Einstein ring and splits into two images drawn with their shape; Paczyński light curve versus u₀ and tE, with the
  three curves of the course (A = 6.7, 3.4, 1.9); Einstein radius θE from the mass and distances, μ = θE/tE; a planet
  adds its caustics and a secondary peak (Witt and Mao binary lens, finite source from the contours of its images):
  OGLE-2005-BLG-390 with its published parameters (5.5 M⊕ planet, 15% deviation ten days after the peak); Roman
  (Penny et al. 2019).
- **Gravitational Waves: the Chirp** (new animation `gwchirp`, binary stars; session 7 course): the waveform h(t) up to
  the last stable orbit, the chirp mass, f(τ) at quadrupole order compared for GW150914 and GW170817 (values published
  by LIGO and Virgo) with the 30 Hz – 2 kHz band, the orbit to scale with the Schwarzschild radii; time and cycles in
  band, comparison with the published values.
- SageMath: `outils/verif_anim/microlentille_verif.sage` → `tests/microlentille_sage.json` (symbolic images, degree-5
  polynomial derived by computer algebra, critical curves, finite source against 2,000-point contours and a fine grid,
  OGLE-2005-BLG-390 light curve) and `outils/verif_anim/chirp_verif.sage` → `tests/chirp_sage.json` (chirp law
  integrated symbolically, values of both events); tests in `tests/test_anim_cours.py`.
- **Lenses, Chromatism and Focal Ratio** (new animation `lenses`, telescopes; “Waves and instruments” course, slides
  II.37-II.57): a single N-BK7 or F2 lens (Sellmeier indices from the SCHOTT catalogue) or an achromatic doublet;
  edge rays line by line (g, F, d, C) near the focus, focus versus λ, f(C) − f(F) ≈ f/ν, the doublet's f/2,000
  secondary spectrum, colour spot compared with the Airy disc. Second setup, the focal ratio: scale 206,265″/f,
  sampling 206,265 p/f (103″/mm and 0.39″ per pixel for 250 mm at f/8 and 3.76 µm) against the star width and
  λ/(2D), pixel grid of a star and a nebula, extended-object signal ∝ (D/f)², star flux ∝ D². Mirrors point to
  “Telescope foci and mirror trains”.
- **Spectrograph and Spectral Resolution** (new animation `spectrograph`, telescopes; courses S05-S07, slides
  II.54-II.69): slit, collimator, grating (m λ ρ = sin α + sin β, orders, N grooves), camera and detector at true
  angles; R = m N and the slit limit; closed-form slit ⊗ sinc² profile; two close lines resolved or not (Rayleigh dip
  8/π²): sodium doublet, mercury, Hα and [N II], [O II], the course's lines (NIST); R versus slit width with SOPHIE,
  NARVAL and FLAMES-GIRAFFE; slit on the sky; thermal width stated; integral field spectroscopy (MUSE).
- SageMath: `outils/verif_anim/lentilles_verif.sage` → `tests/lentilles_sage.json` (indices as exact rationals,
  foci and secondary spectrum, Airy width 1.029 λ/D, central-pixel share) and
  `outils/verif_anim/spectrographe_verif.sage` → `tests/spectrographe_sage.json` (Si, profile against the numerical
  integral, sinc² width 0.886, grating angles, dips); tests in `tests/test_anim_cours.py`.
- **Adaptive Optics and Laser Guide Star** (new animation `adaptiveoptics`, telescopes; “Waves and instruments”
  course, slides III.20-III.36): the loop on the Kolmogorov screen of `seeing`: guide-star wavefront and
  Shack-Hartmann spots, deformable mirror with n × n actuators (ideal filter of the frequencies |f| ≤ 1/(2d)),
  corrected wavefront; image of a star without and with adaptive optics and Strehl ratio depending on the actuators,
  the loop frequency (delay 1/f against τ₀) and λ (better correction in the infrared, Strehl-versus-λ curve);
  classical budget fitting 0.28 (d/r₀)^(5/3) (Hardy 1998), delay (τ/τ₀)^(5/3), anisoplanatism (θ/θ₀)^(5/3) (Fried
  1982), Maréchal law, compared with the simulated residual; sodium laser star at 90 km: cone effect (footprint
  reduced by 1 − h/H) and unmeasurable tip-tilt (natural star, or a dancing image). Assumptions shown on screen and in
  NOTICE.
- SageMath: `outils/verif_anim/optique_adaptative_verif.sage` → `tests/optique_adaptative_sage.json` (ideal-filter
  coefficient 0.274, exact fitting variance of the filtered grid, Maréchal law on a defocus, τ₀ and θ₀, laser
  geometry); tests in `tests/test_anim_cours.py`; `telescopes_resolution` outline linked.
- **Telescope Foci and Mirror Trains** (new animation `telescopefoci`, telescopes; DU ECU “Waves and instruments”
  course, themes II.36-II.43): three set-ups. (1) A VLT unit telescope to scale (VLT Report 58) and its four foci,
  prime, Cassegrain, Nasmyth and coudé (M4–M8 train of Report 61): ray paths, recomputed focal lengths (120.01 m for
  120 at Nasmyth, 108.78 m for 108.827 at Cassegrain), f-ratios, plate scales, fields, obstruction; transmission Rⁿ by
  number of mirrors and coating (aged or fresh aluminium, protected silver, at 10 µm). (2) Newtonian, classical
  Cassegrain and Ritchey-Chrétien compared by exact meridional ray tracing through the conics: transverse ray fan,
  refocusing on the curved focal surface, spread (at 10′: 35″, 0.50″, 0.008″), coma 3θ/(16 N²), third-order RC conics
  (Schroeder) against the published ones. (3) Field rotation of an alt-azimuth mount at the Cassegrain, Nasmyth and
  coudé foci as a function of hour angle and declination (formulas of VLT Report 63, including cos φ cos A / cos a):
  orientation and rate over the night, rotation during the exposure.
- SageMath: `outils/verif_anim/foyers_verif.sage` → `tests/foyers_sage.json` (paraxial chain in exact rationals, coudé
  train distances, exact ray trace at 100 bits and exact RC conics, rotation formulas derived symbolically, Table 1 of
  Report 63 recomputed); tests in `tests/test_anim_cours.py`.
- **Seeing versus Diffraction** (new `seeing` animation, telescopes; “Waves and instruments” course, slides
  II.43-II.49): a Kolmogorov phase screen (512 × 512 FFT and 5 × 8 subharmonics, the method of McGlamery 1976 and Lane
  et al. 1992) is blown across the telescope (Taylor frozen turbulence); short exposure (an Airy spot that dances when
  D < r₀, speckles when D > r₀), a long exposure that adds them up, simulated and theoretical profiles (MTF
  exp(−3.44 (λf/r₀)^(5/3)), Fried 1966) and the Airy spot; λ/D versus λ/r₀, seeing 0.98 λ/r₀, instantaneous Strehl
  ratio, number of speckles, coherence time. D from 5 cm to 8.2 m, r₀ from 3 to 40 cm at 500 nm, λ from 0.4 to
  2.2 µm, wind.
- SageMath: `outils/verif_anim/seeing_verif.sage` → `tests/seeing_sage.json` (spectrum constant and 6.88, exact mean
  structure function of the screen, 0.976 λ/r₀, long exposure of a telescope, Airy limit); tests in
  `tests/test_anim_cours.py`.
- **JWST's Mirrors** (new animation `jwstmirrors`, telescopes; DU ECU “Waves and instruments” course, slides
  III.9-III.10): light path, segmented primary → secondary → tertiary → fine steering mirror → instruments, to scale
  (prescription of Table 2 of McElwain et al. 2023), a click on a mirror gives its role; paraxial focal lengths
  compared with the published ones (59.5 m for 59.4; 132.8 m for 131.4). A pupil to tinker with: 18 hexagonal
  segments (1.32 m flat to flat, 7 mm gaps) to remove (double-click) or misalign in piston and tip-tilt, random
  errors, secondary and three struts to remove, shift, rotate, widen; image by pruned FFT (512 × 512, 5 cm per cell,
  1 to 4 ms), log scale, diffraction spikes; Strehl ratio, Maréchal exp(−σ²), comparison with the same pupil phased,
  a filled disc of the same area or Hubble (2.4 m, ε = 0.33, after Tiny Tim). Strut width not published: deduced from
  the 0.9 m² they hide (JDox), 0.125 m, adjustable.
- SageMath: `outils/verif_anim/jwst_verif.sage` → `tests/jwst_sage.json` (Airy, annulus, exact pattern of the 18
  hexagons, piston Strehl, paraxial chain, strut width); tests in `tests/test_anim_cours.py`.
- **Gaia DR4** (released by ESA on 2 December 2026) for the real stars of Orion in 3D and of the hover data sheets
  (queries of 7 December 2026, raw answers kept in `outils/gaia_dr4/brut/`). Parallax corrected for the
  bias published with DR4 (`parallax − tentative_parallax_bias`, Lindegren et al. 2026), for main solutions only
  (RUWE < 1.4, astrometry not flagged as unreliable); DR3 → DR4 source match from the archive. 23 of the 60 stars of
  the Orion data set move to Gaia DR4, 17 of them from Hipparcos 2007 (Tabit: 8.03 pc instead of 8.07; Meissa: 357 pc
  instead of 337); 117 data sheets of the animations too (Merak: 24.2 pc instead of 25.9); DR4 FLAME radii and
  luminosities.
- **Trapezium**: 388 ± 5 pc (VLBA) remains the displayed distance; the sheet shows for comparison the Gaia DR4 mean of
  θ¹ Ori A, C and D, 399.7 ± 2.7 pc (instead of the Gaia DR3 mean, 402 ± 4 pc); θ¹ Ori B, whose DR4 solution has no
  published bias, is left out. Checked by SageMath.
- DR3 → DR4 differences computed by SageMath (`outils/gaia_dr4/comparaison_dr3_dr4.txt`): 171 matched sources, parallax uncertainty divided by 2.8
  (median), 25 parallax differences above 3σ, mostly binaries (Wolf 424 A and B, 70 Oph A) and stars whose matched DR4
  source is no longer the same (ρ Ori, θ² Ori A).
- Credit: Gaia Collaboration 2016 (the mission) and Gaia Collaboration 2026, “Gaia Data Release 4: content and
  properties”; ESA/DPAC acknowledgement in `NOTICE`.
- Also in Coupole Web, same data.
- **Parallax of Proxima Centauri** (“parallax” animation): Gaia DR4 corrected for the published bias, 768.0851 mas
  (raw 768.0238 ± 0.0102 mas, bias −61.3 µas), i.e. 1.301939 pc, instead of Gaia DR3 (768.0665 mas); dedicated query
  kept (`outils/gaia_dr4/brut/proxima_parallaxe.csv`), SageMath computation `outils/gaia_dr4/proxima_parallaxe.sage`.
  The displayed values (three digits: 0.768″, 1.30 pc, 4.25 ly) do not change.
- **“Parallax and distance” sheet**: Gaia DR4 released on 2 December 2026 (66 months, about 2.8 billion sources, epoch
  data) instead of “announced”; reference “Gaia Data Release 4. Content and Properties” (Gaia Collaboration, Brown et
  al., arXiv:2612.06191, accepted in A&A).

## 0.13.0 — 2 December 2026 — Meteor showers, aperture synthesis, sky forecast for time slots

- **Meteor showers** (Course calculators), for the “Meteor observation” practical of course 3.2 of
  astrodynamics. **Calendar**: the 39 showers of the IMO working list (2027 calendar, J. Rendtel ed.), dates recomputed
  for the chosen year from the solar longitude of the maximum, radiant following the drift of table 6, culmination
  altitude at the chosen place, Moon at the maximum. **One night**: altitude of the Sun, the Moon and each radiant hour
  by hour, expected rate n = ZHR · F · sin h / r^(6.5 − LM) with Jenniskens' (1994) activity profile, useful time per
  the IMO sheet (Sun below −12°, radiant at least 20° high, Moon set or within 5 days of New Moon), field to aim at
  (60° high, 30° from the radiant, away from the Moon). **Campaign**: the best nights until 31 August (report
  deadline), .ics calendar and CSV. **Reduction**: ZHR = N · r^(6.5 − LM) / (F · t_eff · sin h) with the computed
  radiant altitude, uncertainty ZHR/√N, population index r from the recorded magnitudes.
- Checked with SageMath (`outils/verif_meteores/meteores_verif_sage.py`): the course example (N ≈ 10 and 23), table 1 of the IMO sheet, solar longitude
  against the times of maximum published by the IMO (within 0.02°), radiant altitude, profiles. The IMO 2027 calendar
  gives “May 6, 09h UT” for the η-Aquariids, the 2026 time: λ = 45.5° falls around 15h in 2027.
- Also in Coupole Web 0.11.0 (`#/td/meteores`), same results.

- **Weather for the slots** (Parallax planner): the practical is done by two, a slot only counts if BOTH places are
  clear. For each slot and each place, at the slot time: total, low, mid and high clouds, precipitation probability,
  humidity and dew point (risk of dew), wind and gusts; a green, orange or red dot per place, and for the slot the
  worse of the two. Reliability by lead time: Open-Meteo forecast (“best_match”) from D0 to D2, the same marked
  “trend” from D3 to D7, then clear-sky probability from the 51 scenarios of the ECMWF IFS ensemble (≈ 15 days; also
  the probability that both places are clear together), then beyond that **statistics** (not a forecast): share of
  clear hours at this date (± 7 days) and time (± 1 h) over ten years of ERA5 reanalysis, useful for the Moon.
  Thresholds explained in the manual (choices, not standards). “Weather” column (dots, details on hover), paragraph
  in the details, CSV columns, dated line in the .ics calendar, command line (`--no-weather` to request nothing). At
  most three requests per place, one-hour cache (thirty days for the statistics); offline, the slots stay the same,
  “weather unavailable”. Data by Open-Meteo.com (CC BY 4.0).
- **Meteor showers**: the “One night” tab also shows the weather at the place for each hour of full darkness (same
  module, one request).

- **Aperture synthesis (radio interferometry)**, 116th animation (Telescopes), after the aperture synthesis
  simulators shown in radio astronomy lectures (including APSYNSIM, I. Martí-Vidal, GPL v3; own code). Six panels:
  the array (antennas dragged with the mouse, double-click to add or remove one), the (u, v) plane in kλ (each
  baseline gives two points; press play, the Earth turns and the points stretch into arcs of ellipses), the dirty
  beam (response to a point), the sky (synthetic models: point source, pair, disc, Gaussian, radio galaxy with two
  lobes and jets à la Cygnus A, nebula), the dirty image and the image cleaned by CLEAN (Högbom) or the sky smoothed
  to λ / Bₘₐₓ. Arrays of 2 or 3 antennas (those of the lecture), east–west line, ring, 12 random antennas, VLA-like Y
  in D, C, B and A configurations; latitude, declination, hour angles H₀ and H₁, λ, field, antenna diameter (primary
  beam), natural, uniform and Briggs robust weighting. Values shown: number of baselines N(N − 1)/2, Bₘᵢₙ and Bₘₐₓ,
  resolution λ / Bₘₐₓ, largest scale λ / Bₘᵢₙ, field 1.03 λ / D, measured points, fraction of the plane covered,
  main lobe width, strongest sidelobe. Second set-up, **Fourier optics**: an image, the modulus of its transform, a
  mask (keep the centre: large structures; the outside: details), the rebuilt image, and the fringes of a clicked
  point of the plane.
- **Outline "Aperture synthesis"** (Telescopes module): a three-level course text (the idea; the calculation; real
  imaging: weighting, CLEAN, self-calibration, VLBI), numbers checked with SageMath.
- Checked with SageMath (`outils/verif_anim/synthese_verif.sage`): (u, v) re-derived from geometry, ellipse, dirty
  beam by direct Fourier sum, Briggs weighting, lecture numbers.
- **Fix**: the description panel of the 18 Coupole-specific animations added since 0.10.0 (diffraction, orbital
  elements, Hohmann, interferometry, Lagrange…) showed raw keys (`anim_…_adapte`, `anim_…_lien`) instead of their
  origin; test: every non-ClassAction animation has both texts in FR and EN.

## 0.12.1 — 26 November 2026

- **Maps** (Sites and time, Choose a place): the mouse wheel zooms around the point under the cursor instead of the
  centre; on a touchpad, small scrolls add up (one level per notch) instead of jumping ten levels in one gesture; a
  touchpad pinch zooms too (macOS, Wayland).

## 0.12.0 — 25 November 2026 — Parallax planner

- **Parallax planner** (Course calculators): for two places, the ISS passes (14 days at most) and Moon evenings (400
  days at most) visible from both at once, dark sky, ISS lit, Moon not too full with a nearby reference star; ranked
  by a score that favours the object high for both and close to the common vertical plane (where the practical's
  formula D = R/2α holds). For each slot: the practical's formula error, the clock offset that spoils the parallax
  by 1 %, ISS magnitude, nearby stars, the Moon's Δφ and its maximum R/D; both places' skies; CSV export and .ics
  calendar; command line `coupole td plan`. Checked against skyfield (`outils/verif_planif/references_skyfield.py`)
  and SageMath (`verif_planif_sage.py`).
- **90-day outlook** (ISS): with today's TLE, the evenings with passes stay right for weeks; times given within ± a
  margin (measured drift ≈ 3.8 s per day of TLE age, margin = twice that), sorted by date, `--outlook` on the
  command line.
- **Choosing a place on a map or by its address** (Parallax and Planner): clickable OpenStreetMap map, address looked
  up with Nominatim, ground elevation from Open-Meteo (Copernicus DEM); nothing is sent before a click.
- ISS TLE: when CelesTrak does not answer (frequent 503 error), the one from ARISS.
- Reference stars: Yale Bright Star Catalogue (V ≤ 5.5), in `coupole/modules/td/donnees/`.

### Course animations (115 animations)

New animations of Coupole's own, on the desktop as in Coupole Web; formulas and values checked with SageMath, same
numbers to the character in both applications.

- **The a–e diagram** (Solar System debris): each point (a, e) is an orbit; Atira, Aten, Apollo, Amor near-Earth
  objects along curves of constant q = a(1 − e) and Q = a(1 + e), Mars-crossers, main belt and Kirkwood gaps
  (resonances with Jupiter), Hildas, Trojans, Centaurs, trans-Neptunian objects; 27 real small bodies (JPL SBDB),
  click in the diagram, orbit seen from above among the planets, Tisserand parameter (asteroid or comet).
- **Gravity assist** (Renaissance): flyby hyperbola seen from the planet, deflection δ = 2 arcsin(1/(1 + rₚv∞²/GM)),
  velocity triangle v = V + v∞, gain or loss depending on the side of the pass, orbits around the Sun before and
  after; checked against an independent integration of the flyby (`outils/verif_anim/survols_impacts_verif.sage`).
- **Impact craters** (Solar System debris): scaling laws of Collins, Melosh and Marcus (2005); transient cavity,
  simple or complex crater, depth, energy in megatons, frequency of such impacts; animated cross-section to scale; the
  course example (1.5 km at 20 km·s⁻¹) gives 22.4 km.
- **Synchronous rotation and libration** (Lunar cycles): the Moon spins uniformly but travels its orbit at a varying
  speed (l = ν − M ≈ 2e sin M) and its equator is tilted by 6.68° (b); the Moon seen from the Earth with landmark
  features, orbit seen from above with the reference meridian, libration curve; share of the surface seen at least
  once (58% in this model, checked against a fine grid of the sphere in SageMath), diurnal libration, a Moon that
  would not spin.
- **Precession of the equinoxes** (Coordinates and motions): the celestial pole goes round the ecliptic pole in
  25,772 years (IAU 2006 rate); sky map around the ecliptic pole with the successive pole stars (Thuban around −2800,
  Polaris in 2100, Vega around 13,800), band of IAU constellations along the ecliptic where the vernal point moves back
  (Aquarius in 2598), the Earth's axis sweeping its cone; simple model (fixed ecliptic, constant obliquity).
- **Resonances and chaos** (Renaissance): an asteroid and its twin released 78 km away, under the pull of the Sun and
  Jupiter (restricted problem); Hilda triangle (3:2) and Trojan tadpole in the rotating frame, semi-major axis over
  time near the Kirkwood gaps, distance between the twins on a logarithmic scale: slow on a regular orbit, exponential
  for a comet skimming past Jupiter; checked by an independent integration (SageMath).
- **The Roche limit** (Renaissance): a satellite made of grains spirals in towards its planet; below 2.44 R ∛(ρₚ/ρₛ)
  (fluid) or ∛3 R ∛(ρₚ/ρₛ) (rigid, solved symbolically in SageMath), the tide wins and its debris spreads into a ring;
  close-up of the tidal forces, stretching relative to self-gravity; Saturn and its rings, Mars and Phobos, Jupiter
  and a comet, the Earth and the Moon.
- **Secular precession of an orbit** (Solar System debris): under the pull of the giant planets, the line of apsides
  of a near-Earth asteroid advances and its line of nodes regresses by a few arcseconds per year (Laplace-Lagrange
  theory, A = (n/4) Σ (m/M☉) α² b⁽¹⁾₃/₂(α)); its nodes cross the Earth's orbit four times per turn of ω, and the
  minimum orbit intersection distance (MOID) then drops to zero; Apollo, Icarus, Phaethon, Adonis, Toutatis (SBDB);
  checked in SageMath through the Laplace coefficients (integral and series), an independent minimisation of the MOID
  and a direct Sun-Jupiter integration (rates of ϖ and Ω within 0.2% over 3,000 years).
- **Mutual events of the Galilean satellites** (Solar System): when the Earth and the Sun pass through the orbital
  plane (every six years), one satellite occults another or casts its shadow on it; discs seen from the Earth with
  umbra and penumbra, system seen from the north, light curve of the pair (brightness drop, Δm, duration), limiting
  latitude B; eclipse computed as an integral of the hidden share of the solar disc, checked against a SageMath double
  integral (within 2 × 10⁻⁷).
- **Meteoroid trails** (Solar System debris): at each perihelion passage the comet releases grains (ejection speed,
  size and radiation pressure) that stretch along the orbit; (Δt, Δr) diagram at the node for the current year,
  activity year by year: storms follow the comet's returns; Leonids (55P), Perseids (109P), a fictitious comet whose
  node lies on the Earth's orbit; grain orbits checked by numerical integration in SageMath (positions and node
  passages within 2 × 10⁻⁷).
- **Lagrange points: halo orbits** around L1 and L2 in three dimensions (Richardson, 3rd order; amplitudes, period:
  176.8 days around Sun-Earth L1), seen from the large body; the body released on it follows it for one turn then
  drifts away (instability); checked by a differential correction in SageMath (true periodic orbit within a few per
  cent of the amplitude, half-period within 0.3%).
- **Interference: Newton's rings** (second set-up): air film between a lens and a plate, dark rings at √(kλR/n),
  reflection or transmission, index of the film, white light (Newton's colours); checked in SageMath (exact sphere,
  two Fresnel waves).

## 0.11.0 — 25 November 2026 — Four more course animations

Four new animations of Coupole's own (105 in all), on the desktop as in Coupole Web; formulas and values checked
with SageMath (`outils/verif_anim/{interferometrie,occultation,kozai,lagrange}_verif.sage`), same numbers to the
character in both applications.

- **Interference and interferometry** (Telescopes): two telescopes a baseline B apart, wavefronts and delay B sin α;
  fringes spaced λ / B inside the Airy spot of one aperture; visibility of an unresolved star, of a disc
  (|2 J₁(x)/x|, first zero at 1.22 λ / θ, reversed fringes beyond) and of a pair; from Young's slits to Michelson
  and Pease (Betelgeuse, 1920), the VLTI and CHARA; baseline growing while playing.
- **Occultation of a star by an asteroid** (Small bodies): the shadow sweeps a line of observers, each sees the star
  vanish for the time of one chord; light curves, measured chords with their timing errors, least-squares fitted
  ellipse; shadow speed at opposition, Fresnel scale, giant star only partly hidden; main belt, small Trojan, Eris.
- **The Kozai-Lidov mechanism** (Renaissance): quadrupole secular equations (vector form, regular at e = 0)
  integrated step by step; C = √(1 − e²) cos i conserved, critical inclination 39.23°, eₘₐₓ = √(1 − 5/3 cos² i₀),
  measured period; 3D orbit, e(t) and i(t), phase portrait; asteroid and Jupiter, satellite and Moon, planet and
  companion star.
- **The Lagrange points** (Renaissance): rotating frame of the restricted problem, L1 to L5, regions forbidden by the
  Jacobi constant, effective potential; tadpoles, horseshoes, unstable starts at L1, L2, L3; Hill radius (JWST's
  L2 at 1.5 million km); Sun-Earth, Earth-Moon, Sun-Jupiter, Pluto-Charon (unstable L4).
- Modules and search: the four animations join Telescopes, Small bodies and Renaissance.

## 0.10.0 — 25 November 2026 — Four course animations

Four animations of Coupole's own (101 in all), on the desktop as in Coupole Web, on topics that a first astronomy
course shows as videos or applets; every formula and value checked with SageMath (`outils/verif_anim/*_verif.sage`),
same numbers to the character in both applications.

- **Diffraction and resolving power** (Telescopes): simulated image of two stars and intensity cut; Airy spot of
  radius 1.22 λ / D, Rayleigh criterion (73.5% dip), central obstruction (stronger rings), brightness difference,
  turbulence (long exposure: exact convolution by the seeing Gaussian); from the eye's pupil to the ELT, with the
  diameter beyond which turbulence takes over.
- **The elements of an orbit** (Renaissance): a, e, i, Ω, ω and time in 3D (equator, vernal point γ, nodes, apsides,
  angles drawn, orbit dotted south of the equator and hidden by the Earth), ground track and the orbit in its own
  plane; space station, Sun-synchronous, GPS, Molniya, geostationary; period, perigee, apogee, speeds (vis-viva).
- **The Hohmann transfer** (Renaissance): low orbit to the station, geostationary orbit or the Moon; Earth to Mars,
  Venus, Jupiter; Δv₁, Δv₂, trip time, phase angle, synodic period; leave at the launch window or right now (the
  target then misses the rendezvous), ghost of the target at arrival, speed bars.
- **Meteors and their radiant** (Small bodies): the peak night of seven showers (IMO calendar) in the sky seen from
  below; trails on great circles, extended back to the radiant; rate ZHR × sin h corrected for limiting magnitude;
  radiant altitude and twilight through the night.
- Modules: the four animations join the Renaissance, Telescopes and Small bodies modules; search index rebuilt.

## 0.9.2 — 18 November 2026

- **Signed updates**: each release publishes a manifest (version number and SHA-256 of every archive) signed
  with an Ed25519 key that is not on GitHub. The application now installs an update only if its archive is listed
  in a manifest signed by that key: a stolen GitHub access can no longer push code to installed copies. Verified
  in pure Python (`signature_maj.py`).
- Update: the address reached after redirects is checked as well.

## 0.9.1 — 12 November 2026

- **Newton's cannon, predicted path**: an ellipse leaving the frame (e.g. 10.06 km·s⁻¹ near the ground) kept the way
  out but lost the way back; the view now shows the whole ellipse, closed on the cannon (beyond 30 times the launch
  radius, very close to v₂, the far part is cut and the way back is still drawn).

## 0.9.0 — 11 November 2026 — Newton's cannon

- **v₁ / v₂ magnet**: dropped near a mark (slider or arrow), the speed slider takes the exact value of v₁ or v₂.
  Before, it landed slightly below: the ball crashed near the ground or eventually came back.
- **Play/Pause button** of every animation: icons drawn by Qt instead of the ▶ and ⏸ characters, which showed as an
  empty box with some fonts.
- The cannon idea comes from the Science Étonnante simulator (credited in NOTICE), remade without copying anything.

- **Newton's cannon** (97th animation, Renaissance theme and module): Newton's thought experiment. A cannon on top of a
  mountain fires faster and faster: the ball lands farther and farther away, goes round the body, then escapes. Earth,
  Moon, Mars, Ceres or the asteroid Dimorphos (where a few centimetres per second are enough).
  - **One gesture**: big "Fire!" button (and Space key), pause, "Restart", time ×1 to ×1,000; drag the tip of the green
    arrow to set both angle and speed (snaps to horizontal), synchronised sliders and fields, arrow keys.
  - **Marks**: orbital speed v₁ = √(GM/r) and escape speed v₂ = √(2GM/r) at the cannon's altitude, marked under the
    speed slider and as circles around the cannon; predicted path as a dotted line while setting up; path type,
    eccentricity, periapsis and apoapsis, period (Kepler's 3rd law), energy.
  - **Automatic framing** that follows the ball (wheel to zoom, drag to pan the zoomed view, "Reframe" or double-click
    to go back); previous shots kept in colour, with their legend.
  - **One-click presets** (falls nearby, round trip at ground level, ISS orbit, ellipse, just escaping, hyperbola,
    atmospheric re-entry) and automatically checked **challenges** (circular orbit, just enough to escape, orbit above
    the air, antipodes, satellite of Dimorphos).
  - Optional **real atmosphere** (Earth: layered exponential model from 0 to 1,000 km, CIRA-72; Mars): ball, capsule
    or satellite slowed down; a low orbit decays until re-entry.
  - Computed by the "Gravity and Orbits" engine (4th-order Yoshida); IAU 2015, DE440, Dawn (Ceres), DART (Dimorphos)
    constants; values checked with SageMath; same values as Coupole Web, character for character.
- **"Newton's cannon" outline** (definition, formulas and orders of magnitude, pitfall, "going further") and **5 new
  questions** in the Renaissance module (G24 to G28), written for Coupole.
- Animations: a slider can carry marks (v₁, v₂); an animation can respond to the keyboard when the scene has focus.

## 0.8.6 — 10 November 2026

- **PixInsight 1.9.6 XISF files**: Coupole reads compressed XISF files written under revision 2 of the specification
  (October 2026), as PixInsight 1.9.6 does: block split into 4 MiB subblocks, subblocks that do not compress stored
  as is. Such files used to be rejected ("decompressed size …"). SHA3-256 and SHA3-512 checksums accepted. Files
  that were already readable read as before.

## 0.8.5 — 6 November 2026

- **ASTAP on Windows ARM**: the ASTAP author withdrew the ARM64 build (the link Coupole offered was dead); Coupole
  now offers the x64 installer and command-line version, which Windows 11 ARM runs through emulation, with a note
  explaining it.

## 0.8.4 — 6 November 2026

- **Course calculators, Parallax, Moon diagram**: at ×1 the diagram shows the whole exercise, the Earth and the Moon
  at the same scale, with both lines of sight meeting at the Moon; the zoom slider narrows down to the baseline
  (h₁, h₂, R, horizons). Before, for the Moon, the frame held only the baseline and the zoom changed nothing.

## 0.8.3 — 21 October 2026

- **Earth's atmosphere**: only the settings that matter for the chosen view are shown (temperature and latitude only
  serve refraction, aerosols only extinction); the Extinction view also plots the optical depth along the line of
  sight (τ × X), which follows the altitude. Refraction view: the refraction curve covers every altitude (0 to 90°,
  it stopped at 45°) and the drawn ray follows the altitude down to the horizon (fixed horizontal compression; below
  37°, the drawn angle no longer changed).

## 0.8.2 — 20 October 2026

- **Animations navigation in a logical order**: Modules, Animations, Library, Favourites, Progress. The Library loses
  its “Animations” tab, which repeated the Animations page (grouped by theme, with search); a module's animations
  remain in the module's page.
- **Earth's atmosphere, Refraction view**: the to-scale Sun follows the altitude slider (it was stuck on the horizon);
  the view follows it and shows where the horizon is when it leaves the frame.

## 0.8.1 — 19 October 2026

- **Practical-work calculator « Parallax »**: the ISS TLE is now fetched automatically when computing (CelesTrak), no click needed, and kept for offline use. For an old date, Coupole uses the closest one and says so (the full history needs a free Space-Track account).

## 0.8.0 — 19 October 2026

**DU shared folders.** New module for the collaborative folders of the challenges and practicals (the Observatory's
Nextcloud shares). No link ships with Coupole: you paste the one the team gave you; it stays on your computer
(`partages.json`, readable by you only) and never appears in a report.

- **Several remembered shares** (free name, rename, forget, copy the link), link rights shown (Coupole warns if the
  link allows deleting: it never does).
- **Guessed structure** without downloading anything: file kinds, instant from the name (DD-MM-YY / YY-MM-DD
  ambiguity settled by the upload date, time “from the name” flagged), observers, targets, shots, series; FITS
  headers read with a partial request (first 34 kB). Same layout as the OHP bank: list on the left, content on the
  right, blue “Download (N · size)” button, right-click menu, three-step guide (*Help > Shares guide*), previews
  (FITS, JPEG, PNG, TIFF, SER, AVI), what's-new banner.
- **Checked measurement tables** (xlsx, csv, never modified): normalised formats, latitude/longitude swaps (certain,
  proven by the header, by the Moon or by comparison with reliable sites), local time, US dates, ambiguous date
  settled by the file name, missing files; corrections proposed for the calculations only; normalised CSV export.
- **“Parallax (Moon, ISS)” tool** (extensible tool architecture): simultaneous pairs, Moon centre fitted on the limb
  (saturated Moon flagged), moving object or trail of the ISS, Moon distance by the topocentric vector method —
  **astrometric directions turned into geometric directions** (the light time differs between the observers:
  ≈ 20 km of error otherwise) —, ISS altitude by triangulation with estimated clock offset and plane method,
  comparison with JPL DE440 (file downloaded once) or Meeus and with the TLE, error budget, HTML and PDF reports
  (also from the command line, without a screen).
- **Upload of one's measurement without overwriting anything**: confirmation listing everything, free names,
  conditional uploads (If-None-Match / If-Match), first free row of the table (nothing else changes, byte for byte),
  local copy before the addition, small CSV next to it after three conflicts; the WebDAV client has no delete,
  rename or move method.
- Command line `coupole partages` (add, list, explore, table, headers, pairs, download, measure, compute, upload,
  de440).

**Online astrometry as a last resort (nova.astrometry.net).** Common chain: header solution, ASTAP, installed
astrometry.net, then the free nova.astrometry.net service with **your** API key (*Preferences > Astrometry*, kept
separately) and **your consent before each upload**. Lightened image (16-bit, reduced; solution brought back to the
original image, SIP included), scale and position hints, images not public by default, one submission at a time,
spaced polling, clean abort, resume; an image already sent is never sent twice (cache). Used by the DU shared folders
and the OHP bank (images without a solution when ASTAP is missing).

**Course calculators.** New section: calculators that follow the course exercises and practicals step by step.
First: **Parallax (course practical)**, after the official practical (ISS, Moon): elevations h₁ and h₂,
2α = h₁ − h₂ (or 180° − h₁ − h₂ if the object is between the places), R at the surface (like Google Earth) and as a
chord (astropy's EarthLocation), D = R/2α; then the exact calculation (the horizons make the angle θ; triangulation
with or without azimuths), the chord's **sagitta** and its dip below each horizon, the ephemeris if the time is
given (Moon: DE440 or Meeus; ISS: TLE closest to the instant fetched automatically when calculating, kept in cache, age shown; for an old pass, the warning says history requires a Space-Track account), uncertainties (elevations, places, time).
Positions written **in any way** (decimal, comma, N/S/E/O/W, degrees-minutes-seconds, free order if the letters say
so), swap reported. Drawing of the whole exercise (Earth cross-section, chord, verticals, horizons, lines of sight,
angles, magnifier on the sagitta), numbered steps, fictitious example, CSV export for the “Calculs” sheet. Command
line `coupole td parallax`. Checked against SageMath (chord within 1 mm).

**New animation “Earth's atmosphere: absorption, thickness crossed, refraction”** (96th, Coupole's own, *Telescopes*
theme: the atmosphere is the first instrument light goes through; it decides where and how we observe). Four views:
**thickness crossed** (cross-section of the Earth and atmosphere, layers, 8 km scale height, path growing toward the
horizon; airmass by sec z, Kasten & Young 1989, Pickering 2002 and spherical shell: ≈ 38 at the horizon);
**extinction and reddening** (Rayleigh ∝ λ⁻⁴, Ångström aerosols, ozone; Δm = k X in U B V R I; colour of the
transmitted Sun versus its altitude); **atmospheric windows** (transmission from 0.3 to 30 µm after the ESO sky model —
SkyCalc, Paranal —, J H K L M N Q bands and H₂O, CO₂, O₃ absorptions; sketch of the γ, X, UV, far-infrared,
submillimetre, radio and ionosphere domains; why telescopes go to altitude and to space); **refraction** (ray through
layers of decreasing index, optional exaggeration, apparent and true altitude — Bennett, Sæmundsson, ≈ 34′ at the
horizon —, flattened Sun to scale, earlier rising and later setting versus latitude, dispersion from Ciddor's index,
pressure and temperature). Formulas checked with SageMath, sources in NOTICE; link with the parallax challenge and
the course calculator.

**Sidereal time and hour angle.** The hour angle arc is shown by default (a remembered choice is kept); “In the
southern hemisphere” box (culmination toward the north, sky moving right to left facing north, σ Octantis,
circumpolar stars if δ < −(90° − |φ|)), checked by SageMath.

**Dependencies** (MIT licences): `jplephem` (DE440) and `sgp4` (TLE), shipped in the standalone packages.

**Tests**: fake WebDAV server (PROPFIND, partial GET, conditional PUT, 412, destructive methods refused and
counted), synthetic workbook (styles, formula, second sheet, pre-numbered rows), checks, pairs, calculations against
skyfield + DE440 and SageMath (scripts `outils/verif_parallaxe/`, `outils/verif_td/`), fake nova server, headless
interface and a beginner's journey end to end; 1,623 tests passed.

## 0.7.2 — 15 October 2026

**OHP image bank: download without the manual.** Feedback from a student (0.4.1, Windows): he saw the catalogue,
right-clicked an image and only found “Open (nothing downloaded)”; the real path (“Process this selection →”,
Processing tab, Start) could not be found — and, at 1366 × 768, that button was below the window's edge.

- **A visible “Download” button, in the accent colour**, under the image list: “Download (840 images · 7.15 GB →
  ≈ 2.64 GB as XISF)”. It downloads, checks, converts and sorts right away, with the remembered folder and format; the
  folder is asked the first time (the system's full file dialog). Progress and “Stop” under the button; at the end,
  the status bar says where the images are and how to open them. Greyed out with the reason on hover (“First pick a
  target…”), “Already downloaded ✓” when everything is there.
- **“Process” becomes “Download” everywhere**: the *Processing* tab → *Download*, which keeps progress and the log
  and gathers every setting under *Options* (folder, XISF or FITS format, language of names, duplicates, original
  FITS, quality, astrometry, parallelism); “Process this selection →” → “Download options →”; messages, status bar,
  log, F1 help and manuals follow. Unchanged to stay compatible: internal names (`_traitement/etat.sqlite`…) and the
  command line (`coupole ohp process`).
- **Context menus**: an image's menu starts with “Download this image” (or “these N images”), then Open / Open with /
  Open file location, greyed out with their reason (“not downloaded yet”); a target's menu starts with “Download all
  the images of NGC 6888”. **Double-click** on an image or a target not downloaded yet: Coupole offers to download it.
- **First start**: a three-step guide banner (① pick a target on the left, ② its images on the right, ③ Download),
  each step done ticked, closable (“Got it, hide”), shown again by *Help > Getting started (OHP bank)*; no target
  selected by default any more; explicit empty lists (“No target selected: click a target in the list on the left”).
- **Readability**: a one-line tooltip on every column header; key columns first (images: state, date, telescope,
  filter, exposure; targets: object, owned, volume); “Stacks” and “Anomalies” explained in one line; tabs in order of
  use (Catalogue, Download, Stacks, Sky map, Online record, Anomalies); date and address of the inventory service
  moved to a tooltip. **At 1366 × 768, at 100 % as at 125 %, the Download button is on screen without scrolling**:
  the Download and Stacks tabs scroll on their own and no longer impose their height on the catalogue.
- **Observatory archives**, same logic: “Download the selection (N · size)” in the accent colour right under the
  table, greyed out with the reason; right-click starting with “Download this observation / these N observations”
  (multiple selection); double-click on a missing row offers to download it.
- Tests: `tests/test_parcours_debutant.py` (first start, pick a target, Download from a local server, file present,
  Open available, menus, double-click, 1366 × 768 and 125 %, archives).

**New animation “Gravity and Orbits” (the 95th)**, after the PhET simulation “Gravity and Orbits” of the PhET
Interactive Simulations project at the University of Colorado Boulder: idea and features taken up, code, drawings and
texts are Coupole's own (nothing from PhET is copied; licences checked and cited in `NOTICE`). Done in Coupole Web
0.6.1 first, with the same mechanics (bit-identical numbers, shared cases `tests/gravite_cas.json`) and the same
rendering.

- **Scenarios**: Sun and Earth; Sun, Earth and Moon; Earth and Moon; Earth and space station (ISS); free (Sun, Earth,
  Moon and a comet with a 2.4 au aphelion). The Sun, the Earth and the Moon together start from their **real state on
  1 January 2026** (DE440, orbits brought into the ecliptic about their line of nodes,
  `outils/verif_anim/etat_initial_gravite.py`): a Moon launched on a Keplerian circle would, in the Sun's tidal field,
  get a period of 27.05 to 27.81 d depending on the starting phase.
- **“Model” view** (bodies enlarged, Earth–Moon distance ×78) **and “To scale” view** (the Earth and the Moon seen
  from the Sun: a single dot), smooth transition (QTimer stopped on arrival).
- **Mechanics** `gravite_meca.py`: 4th-order Yoshida, adaptive step, constants CODATA 2018, IAU 2015 and 2012, DE440,
  NASA; collisions; measured periods (Earth 365.26 d, Moon 27.34 d, ISS 92.87 min, comet 671.0 d), energy and angular
  momentum conserved to 10⁻¹⁴; independent SageMath integration (`outils/verif_anim/gravite_orbites_verif.sage` →
  `tests/gravite_orbites_sage.json`): same periods to 2 × 10⁻⁶.
- **Settings**: gravity force (blue), velocity vector (green), paths, grid, measuring tape, gravity, Moon seen from the
  Sun, masses of the Sun, the Earth and the Moon; Step, Rewind, Clear paths; drag a body (satellites included), pull a
  velocity arrow, drag the tape.
- **Moon seen from the Sun**: real path (never loops) and Moon / Earth curvature ratio, always positive, in a panel
  beside the scene (wide window) or below it (tall window), never over the motion; bodies at least 5 px in the
  “Model” view.
- “Renaissance” topic, “Renaissance Astronomy” module (`ANIMATIONS_AJOUTEES` in `outils/importer_contenu.py`); search
  “gravity and orbits” / “gravité et orbites” first (cases regenerated); F1 help; FR and EN manuals (“Gravity and
  Orbits (0.7.2)” section, new screenshots); NOTICE.
- Paths drawn with 1 px strokes (600 points at most): QPainter's fast path (a thicker stroke made it fill the outline
  of the self-crossing path, 20 times slower).
- Tests: `tests/test_anim_gravite.py` (shared cases bit for bit, physics, SageMath, drag, arrow, tape, views and
  transition, values, frame time).

## 0.7.1 — 15 October 2026

**Bilingual search, favourites, library; “Now” and “Live”; eclipse shadows in true geometry; readable fusion.** Done in
Coupole Web 0.6.0 first, with the same search engine, backup and computations (shared reference cases).

- **Bilingual search**: in English or in French, whatever the interface language, search finds the same content
  (modules, animations, questions, outlines, tables, images), shown in the interface language; accents, case, simple
  plurals and small typos tolerated; ranking title > keywords > text; matches in bold; results grouped by type;
  “favourites only”. Engine `classe/recherche.py`, identical line for line to the web one. The animation catalogue
  uses it too.
- **Favourites**: star button in pages (module, question, outline, table, image, animation), right click or Ctrl+D in
  lists, golden star in front of favourites; “My favourites” on the home page and as a page (grouped by type, filter,
  sort, Delete to remove). Shared backup **version 2** (version 1 read as is; export/import with Coupole Web; partial
  reset “all favourites”).
- **“My modules” becomes “Collections”**, in the background; the bar offers *Modules*, *Library*, *Animations*, *My
  favourites*, *My progress*.
- **Library**: ClassAction's original presentation, one tab per type showing all the content, grouped by module in
  the original order; thumbnails; module and favourites filters.
- **“Now”, “Live”, “My location”** in the 19 date-dependent animations: the computer's instant, shown in the system time
  zone (zoneinfo); solar time at the time zone meridian without daylight saving, or at a chosen site's longitude;
  “Live” stops as soon as the date is touched or playback restarted.
- **Eclipse Shadow Simulator** remade: eclipse type in true geometry, cones of the Earth and the Moon, 3D view of the
  tilted orbit and the line of nodes, eclipses replayed with their JPL DE440 geometry; the 133 table eclipses get their
  type back.
- **Proton-proton chain, CNO cycle**: neutrino νₑ, recognisable enlarged light particles, labels without overlap,
  legend.
- **Dragging**: when nothing is grabbed on press, grabbing is retried on move; the canvas takes the focus on press.

## 0.7.0 — 14 October 2026

**Final pass before release: a more modern and lighter look, from 1024 × 600 to 4K, everything tested
automatically, several crashes and freezes fixed, packages checked for real.**

- **Module home page**: equal-width cards in a grid (number, title, contents without zeros and in the singular for 1,
  thin progress bar), each drawn as a single widget (one widget per card instead of five).
- **Navigation**: the current view (*Modules*, *Animations*, *My modules*, *My progress*) is highlighted; more compact
  module page (original title, progress and actions on one row); empty tabs greyed out.
- **Questions**: related resources on the right in a wide window, in a “★ n” menu in a narrow one, nothing when there
  are none; figure limited to 45 % of the height (choices stay visible at 1024 × 600); selected choice outlined;
  verdict in the theme colours; full-screen icon readable in both themes.
- **Question figures readable in both themes**: a text drawn on a painted background (night sky, dark blue oval…)
  takes a contrasting colour; 100 questions were affected in the light theme.
- **Diagrams**: a text wider than planned in the system font is condensed when drawn; no overlap any more, whatever
  the font (Windows, macOS, Linux).
- **Outline, table and image windows**: header (kind, title), size fitted to the content; tables with alternating
  rows, the name column takes the free space. *My progress*: a single table (no more double scroll bar).
- **Animations in a small window**: the scene no longer slides under the controls (the page scrolls); thin scroll
  bars, hover on lists, F1 help starting with the modules.
- **Numbers**: decimal comma in every field in French (rate, search radius…), in sizes and rates (“78,03 Go”,
  “66,6 Mo”) of the OHP bank and the archives, in *My computer* and *About*; typographic minus sign in *Cosmology*.
- **Crashes and freezes fixed**: planetary configurations simulator with two equal orbits (division by zero); very
  fast wheel on the day-night globe; resource window closed then reopened at once (lost from the registry); a module
  whose construction fails no longer stops the application; OHP bank selection kept when the list is rebuilt;
  interface style set only once (shorter theme change, no useless re-polishing).
- **Performance**: spectrum band of the Spectrum Explorer and of Spectroscopic Parallax 4 times faster (bit-identical),
  temperature axis computed once; layouts of control rows and cards memoised: theme change down to 0.2–0.3 s, page
  navigation under 60 ms.
- **Reliability**: the “Erased — Undo” notice and the answer flashing use timers attached to their page (a timer
  outlived a language change and targeted a destroyed label).
- **Tests**: end-to-end automated audit (`tests/test_passe_finale.py`): the 517 questions scored, figure texts
  readable, the 94 animations (every control, every button: no exception, time budget in the GUI thread), random drags
  on every animation, export → erase → import identical, import of a Coupole Web export, language and theme switched
  live, windows reopened, erase then theme change, close and reopen; suite stable in random order; “smoke” test of the
  built application (`python -m coupole.essai_fumee`) in every package (Windows, macOS, Linux); trial build without
  publishing.
- **Common desktop application kit** (the author's standard): updates and incident reports through the common
  modules `updater.py` and `reporting.py`, identical to the template and configured by `kit.json` (Coupole keeps only
  its adaptation: `.deb` package, pip, launcher); report consent and installation identifier carried over without
  loss; no computer name sent; faulthandler armed before reading the previous crash trace; `coupole --check` (full
  headless test) run on every package; bilingual Windows installer and permanent `Coupole-Setup.exe` link; Linux
  packages `Coupole-X-linux-x86_64.tar.gz` / `-arm64` (installed in the user profile, `coupole` command); complete Qt
  file dialog by default on Linux; logo in “About” (single SVG source). Real update tried on Linux: published 0.4.1
  package → 0.7.0 through its old module, then 0.7.0 → 0.7.1 through the new one, data intact; `.deb` package
  installed, checked and removed in a bare Ubuntu.
- Question bank: corrections from the second review copied in.

## 0.6.0 — 14 October 2026

**« Animations » module: navigation through the 22 ClassAction modules, 517 questions, outlines, tables and images,
“My modules”, everything saved; Orion in 3D remade; smoothed spectra.**

- **Module navigation**: the module opens on the home page of the 22 modules (and two bonus ones), with *Modules*,
  *Animations*, *My modules*, *My progress*, a FR/EN search (questions, animations, outlines, tables, images) and a
  breadcrumb. Module page with *Questions* (numbered W/G/C/D, state ○ ◐ ✓ ✗), *Animations*, *Outlines*, *Tables*,
  *Images* tabs; resources in separate windows (several at once); hover preview; right click “Add to…”.
- **517 questions** after ClassAction (Apache 2.0), same data and same engine as Coupole Web (identical fingerprints
  of 8,000 instances): *Adapt question* menus, new draw, vector figures (QPainter), *Check*, *Show answer* (flashes
  orange), hint, explanation, answer elements, “What changed”, related resources ★, previous / next, full screen; keys
  A–H, Enter, R, I, N, F, ← →.
- **110 outlines, 14 tables, 109 diagrams** written for Coupole (Qt widgets, formula engine, diagrams drawn by a
  QPainter engine that reads their description with real text widths, overlap check), free photos with credit and
  licence.
- **My modules** (create, copy, rename, delete with undo, add, remove, reorder) and **everything saved** in
  `sauvegarde.json` (configuration folder, atomic write, previous copy): each animation's settings, answers, scores,
  attempts, progress, My modules, preferences, in Coupole Web's format (34 parity cases); JSON export / import shared
  with the web; reset all or part with confirmation, kept copy and undo; *My progress* page.
- **Orion in 3D remade after the Big Dipper 3D** (main stars at their distances, Earth, lines of sight, figure on the
  celestial sphere, *Face-on* and *From the side* views), **M42 and IC 434 / Horsehead in volume** after their
  published geometry, size enlarged ×12 and said so; no more unfolding or photographs; more legible labels; still
  scene (no rendering at rest); data sheet notes translated into English.
- **Spectrum Explorer**: intensities computed every 1/8 of a type (PCHIP calibration, checked against the model's
  table: 0.01 out of 100), curves without plateaus or kinks; *teaching contrast* of the lines (default, stated on
  screen) or *realistic scale*; also in the Spectroscopic Parallax.
- FR and EN manuals: “Modules, questions and resources (0.6.0)” section, new screenshots; F1 help completed.

## 0.5.0 — 14 October 2026

**« Animations » module: physically based spectra, “Orion in 3D” (94th animation), hover data sheets, true star
colours, typography rule everywhere.**

- **Orion in 3D** (new topic “Interstellar Medium and Star Formation”, between Extrasolar Planets and Milky Way),
  Coupole's own: the constellation as we see it, then gradually unfolded in three dimensions, every star at its
  measured distance (SIMBAD, Gaia DR3, Hipparcos 2007, dedicated measurements) with its error bar; Orion A and B
  molecular clouds (Zucker et al. 2021, Großschedl et al. 2018), λ Orionis ring, Barnard's Loop (Foley et al. 2023),
  the Orion Nebula as a “blister” (Wen & O'Dell 1995, O'Dell et al. 2009), the Horsehead; dive towards M42 and the
  Horsehead with ESO and ESA/Hubble images laid on the sky (CC BY 4.0, credit verbatim on the scene and as a link below
  it). Published distances by default for Alnilam, Mintaka, Meissa and Hatysa, “raw measured distances” option;
  Trapezium at 388 ± 5 pc (VLBA), Gaia DR3 (402 pc) and Menten et al. 2007 (414 pc) in the data sheet; “enhanced
  colours” option, off by default.
- **Generic hover data sheet**: hover, touch or keyboard (Tab, arrows, Escape) open a sheet laid next to the object,
  never over it, read by screen readers: names, type, magnitudes, distance and uncertainty, temperature, radius,
  luminosity, and the source of each value. Wired to Orion in 3D, Big Dipper 3D, the Big Dipper clock, heliacal rising,
  the coordinate systems comparison and the HR diagram (321 sheets).
- **True star colours** (black body → CIE 1931 → sRGB, checked with SageMath) in these animations; HR diagram:
  “Colour = temperature” box; Big Dipper 3D: updated distances (SIMBAD adopted parallaxes).
- **Physically based spectra** (Spectrum Explorer, Spectroscopic Parallax): Saha–Boltzmann on ATLAS9 atmospheres,
  smooth curves per class, axis in spectral type and temperature, 133 NIST lines, TiO and CH bands, coloured Planck
  continuum; G2 V = 5,770 K; extrapolated cases and the former absolute-magnitude calibration flagged on screen. Engine
  and data copied unchanged, with their 100 reference cases.
- **Typography rule** in the 94 animations: SI units (km·s⁻¹, m·s⁻², W·m⁻²…), “−” minus sign, thin spaces, decimal
  comma in French (numeric fields too), powers of ten as superscripts, formulas with stretchy delimiters and radicals,
  word subscripts upright; formatter shared by the desktop, the web and the resources; test on every displayed text.
- **Measurements** (offscreen QPainter, 720 × 470, loaded NAS): Orion in 3D 5.5 ms (sky) to 7.4 ms (3D), 1.7 ms when
  diving; Spectrum Explorer 3.3 ms; Spectroscopic Parallax 3.4 ms.
- **Checked**: SageMath (parsec → light-year, distances and error bars of the data sheets, Trapezium parallax, ICRS →
  galactic matrix); same numbers and same data sheets as Coupole Web (shared references); FR (88 p.) and EN (86 p.)
  manuals; F1 help.

## 0.4.2 — 14 October 2026

**« Animations » module: the Antikythera Mechanism in 3D (93rd animation), panel titles that no longer overflow,
three views of a spectrum fixed, 3D globe by default in the day-night simulator.**

- **Antikythera Mechanism** (“Ancient astronomy” topic, added to the 92 animations after ClassAction), adapted from
  [Anticythere3D](https://github.com/ARP273-ROSE/Anticythere3D), by the same author: the 33 gears, their tooth counts
  (Freeth et al. 2006, 2008), the exact ratios, the arbor layout, the pin and slot, the dials and their Greek
  inscriptions, taken unchanged with their tests. Crank grabbed with the mouse and animated playback; date, Egyptian
  calendar (ring turned to the Sun pointer), zodiac, phase with the half-silvered ball, Cosmos planets (period
  relations of Freeth et al. 2021, geocentric longitude through the epicycle), Metonic and Saros spirals with their
  pointer and eclipse glyphs, Callippic, exeligmos and Games dials; closed or open machine (“Case” box), exploded
  levels, front, back or three-quarter view; hovering over a gear: name, teeth, exact ratio, function; link to the
  full application.
- **Rendering without OpenGL**: orthographic projection, quaternion camera (never an invalid orientation), painter's
  algorithm, engraved dials cached according to the zoom, simplified teeth when they get too small: 1 to 4 ms per
  frame closed, 5 to 9 ms open.
- **Checked**: ratios recomputed with SageMath (Metonic 235/19, Saros 223 lunations, Callippic 1/76, exeligmos
  235/12711, sidereal Moon 254/19, carrier 477/4237, anomalistic month, 17 centre distances, era of Nabonassar);
  Anticythere3D's mechanism tests taken over; values identical to Coupole Web, character for character.
- **Panel titles**: in a narrow window, a panel's title spilled onto the neighbouring panel (Phases of Venus,
  Copernican and Ptolemaic, and 20 other animations). It is now wrapped on two lines, shortened or ended with “…”,
  never wider than its panel; the full title stays in a tooltip and in the scene's accessible name; the 92
  animations are tested at 420 px.
- **Three views of a spectrum**: the telescope at 0°, aiming at the cloud with the bulb in front, announced absorption
  lines; the opaque bulb hides the cloud: continuous spectrum. The order along the line of sight is taken into
  account (absorption only when the gas lies between the telescope and the bulb); the telescope and its label stay
  out of the bulb's halo.
- **Day-night simulator**: opens on the 3D globe (a choice already remembered is kept).
- French and English manuals: “The Antikythera Mechanism” section, new and regenerated screenshots.

## 0.4.1 — 14 October 2026

**« Animations » module: modernised graphics, typeset formulas, labels without overlaps, accurate maps, and the
requested fixes.**

- **Bodies as spheres**: the Sun, Moon, Earth and Mars have volume (radial gradient focused towards the light,
  darkened limb), a night side beyond the terminator when a Sun is in the panel, and the Sun a faint halo; lunar
  phases get the same volume. Vector, antialiased, cached brushes: rendering stays at about 1.5 ms per frame (median
  of the 92 animations at 720 × 470, as before).
- **Formulas**: home-made QPainter layout engine (stacked fractions, superscripts, subscripts, radicals, stretchy
  parentheses, × 10ⁿ as a true superscript, mathematical italic), embedded STIX Two Math font (OFL, 139 kB subset),
  cache; on the canvas (Newton calculator, gravity algebra, distance modulus, small angles, luminosity, flux,
  eccentricity, meridian altitude, stellar velocity) and in descriptions, labels and values.
- **Labels**: common anti-overlap placer (24 positions around the object, avoiding objects and texts, leader line,
  semi-transparent box); a test checks the 92 animations at four sizes and three instants.
- **Maps**: Natural Earth 1:50m coastlines (public domain, 65 kB, loaded on demand) instead of the coarse original
  outline; the daylight simulator offers four projections (equirectangular; North or South polar, down to the equator
  or the tropics, rotating Earth or terminator; 3D globe seen from space rotated freely, with inertia, wheel to zoom,
  double-click to go back to the subsolar point, right click for the observer) with an exact terminator, twilights,
  polar day and night.
- **Milky Way rotation curve**: no more break at the 5 kpc junction; smooth curve from a published mass model
  (McMillan 2017, computed with galpy: bulge, discs, gas, dark-matter halo, components can be shown), real
  measurements with error bars (Eilers et al. 2019, galkin compilation), Keplerian curve from the model's mass within
  the sphere, the Galaxy seen from the North Galactic Pole to scale (Wegg et al. 2015 bar, Reid et al. 2019 arms, Sun
  at 8.21 kpc, direction of rotation, circle of the chosen radius).
- **Eclipses**: the Sun of the shadow simulator is no longer cut; “Replay an eclipse” shows each of the 133 eclipses
  of the 2015–2044 table to true scale, with an instant slider.
- **Fixes**: the globe turned against the drag (longitude/latitude and every sphere); Sun's rays overflowing the
  “View from the Earth” panel of the seasons; stacked labels in the Big Dipper 3D and the hammer thrower (and the Earth
  leaving the image on a very wide screen); texts cut or overlapping in small windows (legends, clocks, hydrogen
  levels, Sun's rays, electromagnetic spectrum, building shadow, Moon phase…), found by a visual audit of the 92
  animations at 420, 1280 and 2560 pixels wide.
- **Help**: no more giant generic tooltip over the scene; a discreet help, specific to each animation, below it.
  Topics in a teaching order (Introduction first, Cosmology last).
- **Web version**: a button opens the animation, with its settings, in Coupole Web
  (arp273-rose.github.io/coupole-web).

## 0.4.0 — 14 October 2026

**« Animations » module, batch 3: the last 32 animations; the ClassAction catalogue is complete (92 out of 92).**

- **Light and spectra (8)**: a nail heated until it melts (colour and brightness computed from Planck's law and human
  vision, instead of the original movie), blackbody curves (five curves, Wien's law, area σT⁴/π, U, B, V, R
  magnitudes and colour indices), spectrum explorer (continuous, emission, absorption, six families of lines versus
  spectral type), electromagnetic spectrum (frequency, photon energy, objects of the same size), Doppler effect
  (crests emitted by a moving source, received signal computed through the retarded time, draggable observer),
  filters (blackbody, Gaussian or Sun; U, B, V, R, atmosphere, Gaussian filter; perceived colour), hydrogen atom
  (absorbed photons, ionization, re-emission, energy levels, event log), Kirchhoff's three laws (telescope dragged
  around a gas cloud and a light bulb).
- **Extrasolar planets (7)**: hammer thrower and star with planet around their center of mass, radial velocity curve
  (Sun and Jupiter, Sun and Earth, 51 Pegasi b), the Sun around the barycenter of the Solar System (true positions of
  the planets from 1800 to 2050), period of an orbiting pulsar, shift of the spectral lines, transit simulator (NAAP,
  9 real planets, noisy measurements), radial velocity simulator (NAAP, eccentric and inclined orbits, real planets).
- **Binary and variable stars (4)**: eclipsing binaries (NAAP) with 46 real systems and their observed light curves,
  seven of them « to complete »; building a light curve measurement after measurement; center of mass; aliasing
  (wagon wheel seen frame by frame).
- **Other topics (13)**: properties of the planets (histograms), formation temperatures and condensation, snow seen
  from a car (radiant of meteor showers), proton-proton chain and CNO cycle (energy of each step), rotation curve of
  the Milky Way and enclosed mass, density waves (tractor and cars), balloon universe and Hubble-Lemaître law, redshift
  of the spectrum of M32, telescope (magnification, field, resolving power, focus), CCD sensor (exposure and readout
  pixel by pixel), Snell's law (total internal reflection, Fresnel, Brewster), lookback time (supernovae of 1054 and
  1006).
- **The original movies** (nail, hammer thrower, balloon, fusion reactions, electromagnetic spectrum, traffic jam…)
  have become interactive simulations.
- **Real data, sources cited (NOTICE)**: Landolt (1992) U, B, V, R filters; CIE 1931 colour matching functions
  corrected by Judd and Vos; spectrum of M32 (Santos et al. 2002); light curves of the Catalog and Atlas of Eclipsing
  Binaries (digitized from the original); exoplanets from the NASA Exoplanet Archive (2026) instead of the 2007 values
  (e.g. HD 209458 b: 1.39 R♃, circular orbit); planets from the NASA Planetary Fact Sheet (2026: 95 moons for Jupiter,
  274 for Saturn); DE440 masses and Standish elements (JPL); AME 2020 mass excesses; Gaia rotation curve (Eilers et al.
  2019) beyond 5 kpc.
- **Corrections of the original**: exact SI constants (σ, Wien's constant from x = 5 (1 − e⁻ˣ), h, c), hydrogen at
  13.598 eV (reduced mass) and hc = 1,239.84 eV nm (the original: 13.6 and 1,240), sRGB transform of the IEC 61966-2-1
  standard, period of 0.1158 d for a = 1 R☉ (the original: 0.1155), surface brightness of binaries in the V filter
  from Planck's law, Rayleigh and Dawes in millimetres, eclipses through the exact overlap area of the discs.
- **Verification**: `outils/verif_anim/verif_anim.sage` recomputes the new quantities by other routes (Wien root,
  numerical integration of Planck's law, Fresnel's sine and tangent laws, retarded time and radial velocities by roots
  and derivatives, overlap area by integration, Seager and Mallén-Ornelas transit duration, barycenter by rotation
  matrices); tests against ERFA (barycenter better than 5 × 10⁻⁵ AU), against the observed light curves of the
  binaries, steady state of the density waves; interface tests (mouse, atom absorbing then re-emitting, complete CCD
  readout, presets).  Rendering ≤ 5 ms per frame.
- Help (F1), FR/EN manuals (tables of the 92 animations, computations and results of batch 3, screenshots), README,
  NOTICE.

## 0.3.1 — 14 October 2026

**« Animations » module, batch 2: the Moon, the Renaissance, ancient astronomy and stellar properties; 60 animations
available.**

- **The Moon (12)**: lunar phase vocabulary, basketball phases, three views (Earth, Sun, free eye), positions and
  phases of two bodies (one may become the moon of the other), phases and the horizon diagram, lunar phase quizzer
  (phase, Moon or Sun hidden, with a verdict), bisecting planes in 3D, full moon declination, synodic lag (sidereal
  and solar day), tides (equilibrium tide of the Moon and the Sun, tidal force, spring and neap tides, level at an
  observer), Moon inclination (eclipse seasons, to-scale view from the Sun), table of the 133 eclipses from 2015 to
  2044 (visibility areas translated).
- **Renaissance and orbits (9)**: phases of Venus according to Copernicus and to Ptolemy, planetary configurations
  simulator (stop or pause at each configuration), synodic period calculator, Kepler's third law, eccentricity of an
  ellipse, gravity algebra (exact fraction), law of gravity from the electron to the Milky Way (stored results), Earth
  orbits.
- **Ancient astronomy (3)**: small-angle approximation, Big Dipper clock (northern sky in stereographic projection,
  SIMBAD stars precessed to the date), heliacal rising (whole year, Sirius, Vega…).
- **The shadow of a building** replaces the original movie (« Union Seasons Demonstrator »): simulation of the cast
  shadow day after day, at a fixed time or at true noon; the whole « coordinates and motions » topic is available.
- **Stellar properties (5)**: stellar luminosity (Stefan-Boltzmann), flux (inverse square), stellar velocity (Doppler
  and proper motion), spectroscopic parallax (spectrum, luminosity classes), HR diagram (NAAP) with the nearest and
  brightest stars, lines of equal radius and comparison with the Sun.
- **Exact computations**: mean lunar phases and argument of latitude (Meeus 49 and 54), node of the lunar orbit, IAU
  1976 precession, equilibrium tide, synodic periods, G (CODATA 2018), GM of the Earth, IAU nominal solar constants
  (T☉ = 5,772 K), bolometric magnitude of the Sun 4.74 and Pogson's factor 2.5 (the original wrote 2.51189), Hα at
  656.28 nm, 1 AU/yr = 4.740 47 km/s, sidereal day with respect to the stars.  The empirical calibrations of the
  original (spectral type, bolometric corrections, HR sequences) are kept as they are.
- **Checks**: `outils/verif_anim/verif_anim.sage` recomputes the new quantities under SageMath (numerical roots,
  precession matrices, law of cosines…); tests: every eclipse of the table within 1.01 day of a mean phase with
  |sin F| < 0.36 and inside an eclipse season, precession against astropy (10⁻⁴ °), heliacal rising of Sirius at
  40.8° N on 11 August, geostationary orbit of 42,164 km; interface tests (mouse, stop at configurations, one exact
  solar day) and FR/EN text keys.
- Help (F1), FR/EN manuals (table of the 60 animations, eight new screenshots, computations), README.

## 0.3.0 — 14 October 2026

**New « Animations » module (batch 1): the ClassAction teaching animations remade in Python.**

- **Animations module**: the ClassAction animations of the University of Nebraska-Lincoln (Flash/ActionScript, Apache
  License 2.0), unreadable since the end of Flash, remade in Python for Windows, macOS and Linux, drawn with QPainter
  (3D by computed projection, no OpenGL nor new dependency), in the default dark theme, in French and English.
  Play / pause, speed (0.1 to 10 ×), reset, sliders and numeric fields, computed values shown, spheres to rotate and
  objects to move with the mouse; settings kept from one session to the next; only one animation runs at a time, and
  only while it is shown.
- **Catalogue** of the 92 original animations by topic, with search (FR/EN, accents ignored), topic and status
  filters, name and description in both languages, original title; « coming » for those of the next batches.
- **Batch 1 — 21 animations**: longitude/latitude demonstrator (globe, coastlines, cities, date line), Sun motions
  (analemma, shadow, sunrise and sunset), seasons simulator (NAAP), lunar phases (NAAP), Sun's rays, azimuth/altitude,
  equatorial coordinates, coordinate systems comparison, sidereal time and hour angle, ecliptic simulator, obliquity,
  ecliptic (zodiac, 13 official constellations), sidereal and solar time, declination ranges, eclipse shadows (with
  Aristarchus' method in real proportions), Ptolemaic orbit of Mars, epicycles, retrograde motion, planetary orbit
  (NAAP, Kepler's laws), parallax calculator, distance modulus.  Behaviours and settings taken from the original
  ActionScript code (decompiled when the source was missing).
- **And 9 more « coordinates and motions » animations** (all of them except the movie of a building's shadow): daylight
  hours, meridional altitude, paths of the Sun, Sun motions overview, Sun's position on the horizon, day and night on a
  map (terminator, twilights), antipodes, Big Dipper 3D, celestial and horizon frames.  30 animations available in
  all.
- **Exact computations** instead of the original approximations: IAU 1982 sidereal time, IAU 2006 obliquity, Meeus
  Sun and equation of time (0.01°), Kepler's equation and vis-viva, IAU parsec and light-year, IAU constellation
  boundaries.  Checked by `outils/verif_anim/verif_anim.sage` (SageMath, 100 bits, by other routes than the code), by
  Meeus' published examples and by astropy.
- **Command line**: `coupole anim liste [--faites] [--json]`, `coupole anim info ID`.
- **Licence**: `NOTICE` file (« after ClassAction, University of Nebraska-Lincoln Astronomy Education, Apache License
  2.0 ») and the Apache licence text in `LICENCES/Apache-2.0.txt`, shipped in the packages; dedicated paragraph in the
  Debian package `copyright`.
- F1 help, tooltips, FR/EN manuals (« Animations » chapter, screenshots), README.  Tests: `tests/test_anim_calculs.py`
  (computations against SageMath, Meeus and astropy) and `tests/test_anim_gui.py` (catalogue, each animation created
  off screen, animated and drawn, kept settings, mouse, panel, command line).

## 0.2.3 — 12 October 2026

**No download rate limit by default any more.**

- **User request: "remove the download speed limit".**  Up to 0.2.2, every download (OHP image bank, Archives,
  command line) was capped at 8 MB/s by default.  Now there is **no cap by default**: downloads run at the speed of
  the connection.  A value of 0 or empty means unlimited everywhere (`debit_max_mo_s`, `archives_debit_mo_s`,
  `--rate 0`).
- **The cap is still available** for anyone who wants to throttle their connection: Preferences and Processing tab,
  **"Limit the rate"** box then the value, range widened to **0.1 to 1,000 MB/s** (instead of 0.5 to 20).  The
  Preferences cap also applies to the Archives (unless the dedicated `archives_debit_mo_s` setting is set).
- **Migration**: an installation that had kept the old default (8 MB/s saved) switches to unlimited on the first
  start of 0.2.3; any other value, chosen by the user, is kept.  The migration runs once: an 8 MB/s cap chosen
  afterwards stays in place.
- **Duration estimates without a cap**: "Download everything" (interface and `coupole ohp tout`) estimates the
  duration from the **rate measured** during previous downloads (saved at the end of each processing run, only when
  it says something about the network and not about the cap); at the cap when one is set and slower; otherwise
  "depends on the connection".  During a download, the time left still follows the rate actually measured.
- **Courtesy towards the public servers remains**: User-Agent naming Coupole, bounded number of simultaneous
  downloads (3 by default, at most 4 for the OHP bank; 2 for the Archives), at most one search per second per
  service, resume of an interrupted file.  Only the rate cap goes.
- FR/EN texts, tooltips, F1 help, command help, FR/EN manuals (Preferences, download, "Download everything",
  Archives) and screenshots updated; tests `tests/test_debit_libre.py`.

## 0.2.2 — 12 October 2026

**Observatory archives: understanding what you download compared with what you take with your telescope.**

- **User report (Windows, 0.2.1): "I don't understand what I get".** Diagnosis on the real downloads: M 16 gave an
  image "black except a strip on the right" — a Hubble "skycell" product (multi-visit mosaic) of 19,806 × 15,741
  pixels (2.49 GB at MAST) where the F775W filter fills only a corner — and a 312 MB full-size mask; Arp 273 gave 17
  files for 3 filters (for each filter: per-visit pipeline `drz`, single-visit mosaic, multi-visit mosaic, plus two
  "total" detection images).
- **Automatic cropping to the useful area**: the WCS follows (CRPIX shifted; `CROPX0`, `CROPY0`, `ORIGNAX1`,
  `ORIGNAX2`), sizes before and after in the status bar, the record and the log. M 16: 762 × 5,217 pixels.
- **Nothing but the prepared product by default**: no original file, no mask. The mask becomes an option
  (compressed 8-bit integers, after cropping); without it, alignment treats exact zeros as "no data".
- **One logical product per filter**, chosen from the MAST and DrizzlePac documentation: the multi-visit mosaic (all
  exposures, CTE-corrected, grid shared by all filters), else per visit the single-visit mosaic (SVM, aligned to
  Gaia), else the standard pipeline; JWST: the `c…` mosaic, else the longest observation. The other products of the
  same exposures become **variants** ("Show variants" box), detection images are left out; the record says why.
  Arp 273: 3 products instead of 17.
- **Nature of the data spelt out**: "nature" (single exposure, combined product, mosaic, detection image) and "total
  exposure" ("8 × 650 s = 5,200 s (1 h 27 min)") columns; "Final product" and "Calibrated exposure" badges;
  calibration level explained; help on units (electrons/s, MJy/sr: not ADU, hence the black image before
  stretching); drz/drc (CTE), SVM/MVM and "skycell" explained.
- **Readable names and filing by field** (as in the OHP image bank):
  `Archives/<field>/<target>_<instrument>_<filter>_<date>_<type>_<n>x<exp>s.xisf`; archive identifier in the header
  and the record. **Reorganise downloads** (button and `coupole archives reorganise`): renames, files, crops, deletes
  full-size masks and puts variants aside, never overwriting, logged. Test on a copy of the real downloads: 18 files
  filed, 11 cropped, 16 masks deleted, 1,641 → 910 MB.
- **Tolerant search.** "jupiter", "saturne" gave nothing: the name was sent to SIMBAD (which does not know the
  planets) and the failure stopped the whole search; moreover OPUS returns Voyager then Cassini and the row limit cut
  Cassini off. Now: French/English table of Solar System bodies (Jupiter, Saturn, Io, Titan, Enceladus, Iapetus,
  Phoebe…), searched **by target name** in MAST (moving target), Voyager/Cassini and Juno; limit shared between
  missions; usual names ("Pillars of Creation", "Carina", "HUDF") and catalogue numbers rewritten ("m16", "ngc6611",
  "arp273"); suggestions as you type; proposals when not found.
- **Criteria-free target catalogue** (new tab, `coupole archives catalog`): Hubble (multi-visit mosaics), JWST, ESO,
  Voyager, Cassini, Juno; most observed first, by object type, pages of 100, 30-day cache, aggregate queries
  (`GROUP BY target_name`); checked famous programmes (HDF, HUDF, HUDF09, HUDF12, Pillars 1995/2014/2022, Carina,
  Stephan's Quintet, Southern Ring, Arp 273).
- **Size shown straight away** (announced, or measured in the background, no more "Estimate" button) and selection
  total.
- **Previews.** MAST provides full-resolution JPEGs (up to 19,806 × 15,741 px) that 0.2.1 truncated at 3 MB: read in
  full, decoded reduced, cropped to the useful area; ESO thumbnails; else a thumbnail made after download; else the
  reason.
- **Progress**: rate, time left (file and total), two-phase bar (download then preparation), final state "Finished:
  N files, X downloaded, Y kept, Z errors — Open the folder".
- **Hubble Ultra Deep Field guide** (tab, `coupole archives hudf`): programmes, `flt`/`flc` exposures versus HLSP
  products already stacked (XDF, HUDF09, HUDF12), exposure times per filter checked on MAST, "3-filter colour" preset
  (XDF F435W, F775W, F160W, 3 × 110 MB).
- **Instruments and filters guide** (tab, filter-name tooltips, `coupole archives instruments`, manual chapter):
  Hubble, JWST, ESO, Spitzer, WISE, 2MASS, SDSS, Keck, Voyager, Cassini, JunoCam; field, scale, wavelengths; amateur
  equivalent (L, R, V, B, Hα, OIII, SII); official sources cited.
- Real tests: Jupiter (Hubble), Saturn (Cassini), Arp 273 (lightest product, 218 MB), HUDF09 F160W; M 16 cell cropped
  from a copy of the existing files. French/English manuals, F1 help, method (`docs/archives_methode.md`, section 5)
  updated.

## 0.2.1 — 9 October 2026

**Ownership recognised on Windows on a network drive; optional libraries bundled in every package.**

- **Ownership not recognised on Windows (user report).** A full copy of the bank on an SMB share, seen through a
  network drive letter (`O:\OHP_DU_ECU`), showed as fully owned on Linux and « everything to download » on Windows,
  state database in DELETE journal mode. **Cause**: the SQLite read URI was built by `Path.resolve().as_uri()`; on
  Windows, `resolve()` replaces a network drive letter by the share's UNC path, and `as_uri()` turns it into
  `file://server/share/…`, which SQLite rejects (« invalid uri authority »). The error was swallowed: unreadable
  database → nothing owned, without a word. UNC paths typed directly (`\\server\share\…`) were not affected. Same
  consequences for processing anomalies and the Archives module database on a network
  drive.
- **Fixes.** URI built without resolving (`file:///O:/…`, `file:////server/share/…`, special characters escaped).
  The state database is read through a **local copy** (user cache, redone only when the database changes) when the
  folder is on a share or the database is in WAL mode (`-wal` copied and checkpointed); direct reading as a
  fallback, and the other way round. A WAL database on a share is therefore never unreadable from Windows any more.
- **Never fail silently again.** Tracking database present but unreadable: **error banner** in the OHP bank (« The
  tracking database of this folder could not be read: … ») with the cause, message on standard error from the command
  line, and a line in `coupole.log`. Every read is recorded there (folder, working database, copy or direct read,
  number of owned images read), as is every synchronisation with a share (direction, working database used).
- **« Tracking folder: <path> — N owned images read »** in the OHP bank summary line and in the status bar: the
  folder really read, and what was found there.
- **Recognise existing files.** When `_traitement/` is missing while converted images are sorted, the banner offers
  it: each file's header (`OHP:Source:URL`, otherwise `HISTORY « converted from … »`) gives the original image,
  recorded as owned with its relative path; in the background, with progress; nothing is downloaded, moved or
  rewritten. Command line: `coupole ohp recognise --dest FOLDER`. Reorganising now prefers the full address in the
  header to the file name alone.
- **Refresh the inventory** also re-reads ownership (checked by a test).
- **Optional libraries bundled.** The standalone packages (Windows installer, .dmg, tar.gz, .deb) did not bundle
  `reproject`: the Archives module fell back on scipy bilinear resampling. They now bundle `reproject` (with
  `astropy-healpix`, `dask`, `zarr`), `sep`, `psutil` and `lxml`; only CuPy (NVIDIA card, unused) stays out. Each
  built package imports and runs them (small resampling, SEP extraction) during its CI check, otherwise publishing
  fails. « My computer » and « About » show the optional libraries present and missing, with their version.
- Windows continuous integration: the machine's real `C$` administrative share (machine name, not « localhost » which SQLite tolerates) as UNC **and** through a network drive letter set
  by `net use` (DRIVE_REMOTE), database in WAL then DELETE mode, first start without a working database and an old
  working database from an earlier attempt.

## 0.2.0 — 9 October 2026

**New « Observatory archives » module: public images from major observatories and space probes, current and past,
like the OHP bank.**

- **Archives covered.** Stage 1: **MAST** (Hubble, JWST, GALEX) through the official TAP service (`dbo.obspointing`
  view: filters, release date, investigator, product and thumbnail address), **ESO** (TAP ObsCore, reduced « Phase
  3 » products), **IRSA** (Spitzer SEIP, AllWISE, 2MASS, through SIA 2 which gives the direct address and size).
  Stage 2: **NOIRLab** (stacks and resampled images), **Keck/KOA** (raw NIRC2, OSIRIS, MOSFIRE frames), **SDSS**
  (calibrated u g r i z images); **Gemini** reported (account required even for public data), **SMOKA** reported
  (web form only). Stage 3: **Voyager ISS** and **Cassini ISS** through OPUS (PDS Ring-Moon Systems Node),
  **JunoCam** through the PDS Imaging Node Atlas. Addresses in `sources.json` (version 3), editable.
- **Search** by name (SIMBAD then Sesame) or coordinates (degrees or sexagesimal) and radius, or by Solar System
  body (French names accepted); mission, instrument, filter and date filters; by default **final products only**
  (JWST `_i2d`, Hubble `_drz`/`_drc`, Phase 3, SEIP, Atlas) and **public data only**; an observation is kept if its
  centre lies in the circle or its footprint contains the target; closest first; truncated answers reported;
  archives queried in parallel, one failure never stops the others.
- **Volume before downloading**: announced or measured sizes (one-byte request, sample per instrument beyond 60
  files), confirmation beyond 2 GB (`archives_seuil_go` setting); capped rate (8 MB/s), two files at a time, an
  interrupted file resumes; a server refusing partial requests (ESO) restarts from the beginning
  (`core/reseau.telecharger`).
- **Preparation**: science (SCI) extension of multi-extension FITS, one file per detector for ESO multi-detector
  exposures, WCS (SIP included), `BUNIT` unit and photometric constants, dates, programme, investigator; NaN set to
  0 with a **mask**; archive **credit** in the header (`CREDIT`) and usage terms in the record; XISF Float32 (bounds
  = data minimum and maximum) or FITS Float32; integers with BZERO read without memory mapping.
- **Planetary formats** (home-made reader, no dependency): PDS3 (attached or detached label, record or byte
  pointers, line prefixes, scaling), VICAR, PDS4; rows flipped so the image shows as in the archive. Cassini PDS3
  label placing the image one line too early: data read from the VICAR header.
- **Filing** `<output>/Archives/<mission>/<target>/<instrument>/<filter>/`, state database and bilingual log in
  `Archives/_etat` (same network-share logic as the OHP bank), **ownership** badges, `coupole archives status`.
- **Alignment** by astrometry: grid of one image or optimal grid, bilinear, adaptive or exact resampling (optional
  **reproject** library: `pip install ".[alignement]"`) or bilinear by scipy without it; per-pixel units corrected
  for the pixel-area ratio; crop to the largest common rectangle; **colour composition** in wavelength order (3
  filters: blue, green, red; more: chromatic palette), PNG preview, `composition.txt` with the PixelMath expression.
- **Interface**: new module in the sidebar (Search and Alignment tabs, thumbnail and observation record, link to the
  archive page, « Open with » menu), tooltips, F1 help, French and English; **command line** `coupole archives list
  | search | estimate | download | prepare | align | status`.
- **Method and sources**: `docs/archives_methode.md` (published practices for reprocessing JWST and Hubble data,
  archive, Siril and reproject documentation, measurements on the real services).
- **Real tests** (files deleted afterwards): JWST MIRI `i2d` F770W and F1130W of the Pillars of Creation (153 MB
  each), Hubble WFC3/IR `drz` F110W and F160W, ESO APEX/LABOCA and HAWK-I (4 detectors), Spitzer MIPS, AllWISE
  W1–W4, 2MASS J, NOIRLab, SDSS g r i of M 51 (colour composite), Keck NIRC2, Voyager 1 (Io, `GEOMED`), Cassini
  (Enceladus, `CALIB`), JunoCam (RDR); alignments MIRI only, MIRI + WFC3/IR, SDSS gri.
- **Tests**: `tests/test_archives.py` (simulated answers of every archive, geometry, coordinates, extraction,
  PDS3/VICAR/PDS4, alignment of synthetic stars with and without reproject, flux conservation, download from a
  local server with interruption, resume and a server without partial requests, 50,000 observations: filters, sort,
  ownership, interface table); network test `tests/test_archives_reseau.py` (`COUPOLE_TEST_RESEAU=1`).

## 0.1.12 — 9 October 2026

**« Open with → PixInsight » really opens the image, and no launch is silent any more.** User feedback (Manjaro/KDE,
0.1.11): nothing happened, and `coupole.log` said nothing.

- **Every launch is logged**: *Open*, *Open with*, *Open file location*, target or stack folder, manual,
  `JOURNAL.txt`, `LOT.txt` — method, program, arguments, process id in `coupole.log`; if the program stops within the
  first 3 seconds, its exit code and the beginning of its output (stdout and stderr captured). The result shows in
  the status bar (« Opening in Siril… », program not found, immediate stop with its message). Always a list of
  arguments, never a shell (safeguard: a test rejects any `shell=True`).
- **PixInsight (Linux)**: started through its `PixInsight.sh` script (the binary alone does not start, according to
  the publisher). This script rebuilds its arguments with an `eval` and only quotes those containing a space: a path
  with `$`, `` ` ``, `'`, `(`, `*`… would be interpreted → it then receives a temporary symbolic link with a safe
  name. Windows: `PixInsight.exe`; macOS: `open -a` (new instance: `open -n -a … --args -n`).
- **PixInsight already open**: without options it hands the image to the running instance and exits (« Yielded
  execution to running application instance #1 »); busy with a script, that instance opens nothing. New setting
  *Preferences > PixInsight already open*: new window (`-n`, **default**) or send to the open window (try). When an
  instance is running, the menu offers both; if PixInsight yields, the status bar says so.
- **Double-click**: if the associated application has a `.desktop` without `%F` (a hand-written
  `pixinsight.desktop`: `xdg-open` started PixInsight without the image), Coupole detects it (`xdg-mime`) and starts
  the program directly; help (F1) and the manual explain how to fix that `.desktop` (Coupole does not touch it).
- **Siril as a flatpak**: `flatpak run --file-forwarding … @@ file @@`; if the sandbox cannot see the folder
  (`flatpak override` setting), a message gives the command to type. **N.I.N.A.** greyed in *Open with*: it does
  not open an image given as an argument (its options, checked in its code: profile, sequence, debug). ASTAP and
  Aladin: program started directly, path as is.
- Started programs no longer inherit the Qt theme Coupole chose for its own dialogs.
- **Public repository: no personal data.** Manuals, history, audits, code, tests and tools reviewed: names, paths
  of a personal infrastructure, machines and hardware replaced by neutral wording (« user feedback »,
  `/mnt/partage/OHP_DU_ECU`…); screenshots redone with a generic home folder and machine;
  `tests/test_confidentialite.py` scans every file of the repository (text, PDF text, PNG, .gz, strings in binaries)
  and fails on these patterns. The reference processing folder of the tests is given by `COUPOLE_REFERENCE`.
- README: badges (Python, licence, platforms, version, tests, languages).

## 0.1.11 — 9 October 2026

**A copy made before Coupole finally opens, context menus can be clicked, Spectra and series' « Open a file » opens on
KDE, and the Quality module really measures N.I.N.A. and ASIAIR frames — sky frames only.** User feedback
(Linux/KDE, 0.1.10, output folder `/mnt/partage/OHP_DU_ECU`).

- **Owned objects (4/4, green dot) but nothing to open.** A user's copy was made by the older `ohp_xisf.py` script, in
  a container: its state database only records the absolute path of the time (« /srv/ancien/OHP_DU_ECU/… »),
  not found on the computer. Coupole now finds each file in the current output folder, in this order: relative path
  recorded in the database (`info.chemin`, new), `final` if inside the folder, `_traitement/journal.csv` (address, then
  original file; read once, cached, read again if it changes), former root or type folder, then the expected name in
  the stack folder (same computation as sorting, « _2 » included). Never another computer's absolute path. Checked
  on the real copy (read only): **7,625 images found in 0.34 s**, 300 random ones all present; former root and
  expected name give the same paths as the journal (7,625/7,625, 100/100).
- **Migration**: paths found through the journal are recorded in the state database, in the background, once, in one
  batch (0.8 s for 7,625 images), through the local working database copied back when the folder is on a share; never
  during processing; a failure changes nothing (the journal still serves). `coupole ohp metadata --rewrite` records
  the locations too (from the files found, then the journal).
- **Target folder**: without any path, the expected folder `<output>/<type>/<object>` when it exists. Double-click,
  *Open*, *Open with*, *Open file location*, *Open the target folder*, *Show stacks*, stack box and completeness
  checked on a reduced reproduction of the real copy (20 real rows of the database and journal), also on a simulated
  share.
- **Processing again into such a copy** no longer breaks anything: sorting maps `final` to the current folder (it would
  have tried to move « missing » files and rewritten `journal.csv` with « ../.. »); an `ohp_xisf.py` database in WAL
  mode is switched to DELETE journalling before writing (otherwise the copy back to the share saw nothing new), and a
  non-empty `-wal` on the share blocks the copy like a `-journal`.
- **Context menus clickable on KDE**: no more tooltips in menus (a greyed entry's tooltip opened over the menu and
  grabbed the mouse); the reason is in the label (« Open with (nothing downloaded) ») and in the status bar on hover;
  menus opened with `popup` (no nested loop), deleted when closed.
- **Spectra and series, « Open a file » did nothing on KDE**: the « (*.fits *.fit …) » filter had no name; the XDG
  portal refuses it (« invalid filter: name is empty », reproduced with a real xdg-desktop-portal-kde: no window;
  fixed: « Open a file — Portal » window). Every dialog goes through a normalised filter (name, patterns without
  duplicates), a visible parent window, a start folder that exists; each opening, its result or exception is logged in
  `coupole.log`. Each of the 13 dialog buttons is tested.
- **Quality: tolerant XISF reader.** A user's 70 N.I.N.A. frames (61 Mpx camera, zlib+sh) were refused
  (« incomplete FITSKeyword »: N.I.N.A. writes `CD1_1` without a comment) and the result stayed empty without a word.
  Reading other programs' files accepts keywords without comment or value, missing `Metadata` (ASIAIR), unknown
  properties, extra elements, colour images; only what prevents reading the pixels is refused. Our own files are still
  checked strictly (`xisf.verifier`). Real frame: 4.2 s, 1,170 MB peak (float32 computation), FWHM 2.08 px = 3.5″ at
  1.695″/px, 400 stars; processes limited from the image size.
- **Never a silent failure**: *status* column (measured, error with a readable reason, excluded), summary « N image(s)
  found, M sky frame(s) measured, K with an error (XISF format not read: …), X calibration file(s) excluded », stack
  trace in `coupole.log`, exit code 1 on the command line when nothing could be measured.
- **Quality: sky frames only.** Excluded while listing, without opening the files, by folder (Flat(s), Dark(s), Bias,
  Offset(s), Calibration, Master(s), cosmetized, registered, Plats, Noirs…) and name (`FLAT_`, `DARK_`, `BIAS_`,
  masters, WBPP outputs `_c`, `_cc`, `_r`…, same family as astrosolver's expression), then when measuring by the header
  (`IMAGETYP`, `FRAME`, `Observation:Image:Type`). *Also include calibration frames* box, `--with-calibration` option,
  *Excluded files…* list.

## 0.1.10 — 9 October 2026

**Processing works towards a folder on a network share.** A user's output folder is on the NAS (SMB share mounted
by cifs on Manjaro): downloading new images, *Download everything* or reorganising into that folder failed.

- **Cause (reproduced on a real Samba server, default cifs mount)**: SQLite cannot write through SMB byte-range
  locks — « database is locked » after 60 s, 0-byte state database. Read-only access (ownership, new images,
  anomalies) and file copies worked.
- **Local working database**: on a share (cifs, nfs, sshfs, gvfs, kio-fuse; smbfs on macOS; UNC or network drive on
  Windows), or when SQLite cannot write within 3 s, the state database is kept in the user's cache folder (one per
  output folder) and **copied back to the share every 30 s**, at the end of the session, on stop and on cancel:
  consistent snapshot, `PRAGMA integrity_check`, copy into a temporary file on the share read back and compared
  (SHA-256), then replaced in one go. No lock is ever taken on the share: no orphan lock is possible, and the NAS or
  another computer always see a complete database. Log and status bar: « Folder on a network share: local working
  database, copied back to the share every 30 s ».
- **At startup**: a newer database on the share (processed elsewhere) is taken over; writes not copied back after a
  crash are copied. **Two writers** (two computers, or the NAS): nothing is overwritten, Coupole warns and offers a
  **merge** (most advanced status wins: converted > duplicate > failed), both original databases are kept; command
  line `coupole ohp merge --dest FOLDER`.
- Ownership, new images and anomalies read the working database when it is up to date (no page-by-page reading over
  the network). `coupole ohp metadata --rewrite` also updates the state database on a share.
- Manuals: section « Output folder on a network share » (Linux, macOS, Windows), troubleshooting; OHP Bank help.
  Audit: `docs/AUDIT2_2026-10.md` § 10; reproducible Samba bench `outils/audit2/samba/`.

## 0.1.9 — 9 October 2026

**The Quality module starts at once on a network share, astronomy programs really open our files, and PixInsight
finds focal length and pixel.** User feedback (Manjaro, 0.1.8, folder on an SMB share).

- **Endless « Listing the folder… » on an SMB share: cause found and measured.** On a real Samba share mounted by the
  kernel cifs client, SQLite cannot write through SMB byte-range locks (« database is locked »): the measurement cache
  was opened three times on the share before the first measurement, 30 s of waiting each — 90.4 s of listing for 831
  XISF, and no cache in the end (0-byte file, found on the NAS). The cache is never written on a share any more (the
  user's cache folder; an old cache on the share is read; local fallback within 3 s if a local database is locked).
- **Listing as a stream**: measuring starts with the first stack found, while the listing goes on (« 1,234 files
  found in 56 stacks… », *Stop* immediate). No file opened while listing, size and date taken from the folder
  listing (at most one `stat` per image); in a Coupole output only the stack folders are read (`INDEX_LOTS.csv`,
  otherwise the state database copied in one block); 32 reading threads on a share. Large folder: the sample is
  measured first and the question (sample or everything) is asked without stopping, with a duration taken from the
  images already measured. Measured on the real share: 92.7 s before the first measurement (10 ms latency) → full
  listing in 0.24–0.57 s, first result in 0.2–0.6 s; at 20 ms: 0.57–1.05 s.
- **Column titles never truncated** (« étoiles mesurées » showed as « toiles mesurée »): every section keeps at least
  its title's width, full title as tooltip, in every table (tested at 100, 150 and 200 %). OHP bank tab tooltips on
  each tab (it stayed displayed over the « Astrometric solution » group).
- **Cosmology**: side by side, the table takes the width of its columns (the « value » column is no longer cut) and
  the curves the rest; stacked, all rows when there is room, curves of at least 300 px. *View > Cosmology layout*:
  automatic (1,550 / 1,450 px hysteresis), side by side or stacked, kept with each layout's splitter position.
  Unambiguous **units**: km s⁻¹ Mpc⁻¹, km s⁻¹, mag arcsec⁻² (CSV and cp1252 console: `km s^-1 Mpc^-1`).
- **Compatibility checked, not assumed**: Siril 1.2.x does not read XISF; 1.4.0 and 1.4.4 (official AppImages, real
  test) read all our codecs bit for bit but keep ADU floats outside their [0, 1] range; N.I.N.A. 3.2 does not
  decompress zstd and maps any float to [0, 1] without reading `bounds` (white image); ASTAP only reads uncompressed
  XISF; PixInsight (PCL code) unchanged. « Who reads what » table in the manuals and under the format list.
- **New « XISF compatible with N.I.N.A. and Siril » format** (`--format xisf16`): UInt16 with a 1,000 ADU pedestal
  (`PEDESTAL`), zlib+sh compression like N.I.N.A. Loss measured on 66 bank exposures: rounding ≤ 0.5 ADU, background
  mean changed by at most 0.014 ADU, 0.012 % of pixels clipped high; without the pedestal, a 10-s exposure with an
  over-subtracted background lost 99.75 % of its pixels. The PixInsight default does not change.
- **Opening an image**: double-click an owned image (OHP bank, Quality) → system application; right-click → *Open
  with* (only installed programs that really read this file, the others greyed with the reason) and *Open file
  location* (file selected: Explorer, Finder, Dolphin/Nautilus through D-Bus). Objects: *Open the target folder*,
  *Show this object's stacks*.
- **Owned ≠ stackable together**: « stacks » column and breakdown by field, instrument and filter in the tooltip
  (« 840 images sorted into 9 stacks: field 1 T120: B 200 · V 300 · R 300; … »).
- **Focal length and pixel for PixInsight and N.I.N.A.**: `FOCALLEN` matched to the measured scale (7,234.1 mm instead
  of 7,200 for the T120, old value in HISTORY) and `Instrument:Sensor:XPixelSize`, `Instrument:Camera:XBinning`…
  properties (what ImageSolver reads, checked in PixInsight's code); Stacks tab: « For PixInsight / N.I.N.A. » box
  (focal length, effective pixel, binning, scale, field, centre, Copy buttons), hideable focal/pixel/scale columns,
  same values in `LOT.txt`; `coupole ohp metadata FOLDER --rewrite` completes already converted files without
  touching the pixels.
- **ASTAP guide**: the official page's « zipped D80 » link is dead (D80 only exists as .exe, .pkg and .deb); outside
  Debian, safe extraction from the `.deb` (checked on the real package); Arch/Manjaro: nothing on the PATH, GTK2
  graphical `astap` not in the official repositories, `astap_cli` is enough (and Coupole now prefers it everywhere);
  a continuous-integration test checks every link for every system.
- Three small test files for testers in `tests/donnees/` (default XISF, compatible XISF, FITS).

## 0.1.8 — 9 October 2026

**The real system file manager, and seeing at a glance what you already own.** Feedback from Manjaro (KDE Plasma,
standalone package 0.1.7, output folder on a NAS).

- **Native file dialogs on Linux**: the standalone package bundles its own Qt, which cannot load the desktop plugin
  installed on the system; the « Output folder » dialog fell back to Qt's, in English and without the system places
  (the NAS mounted in Dolphin could not be reached). At startup, before the application is created and unless the
  user set something (`QT_QPA_PLATFORMTHEME`), Coupole checks in under a second whether the **XDG portal** is
  available with a backend able to choose files, and uses it: Dolphin on KDE, Files on GNOME. Otherwise, on a GTK
  desktop, the GTK dialog; otherwise Qt's dialog, translated, its sidebar listing home folders, `/media`, `/mnt`,
  `/run/media/$USER`, the shares opened in the file manager (gvfs) and cifs, nfs, sshfs mounts. Real test in a
  container (Xvfb, session bus, `xdg-desktop-portal`): the dialog opens in `xdg-desktop-portal-kde` on KDE and
  `xdg-desktop-portal-gtk` on GNOME, attached to Coupole's window. Windows and macOS keep their native dialog
  (Explorer, Finder): no setting disables it. Every file choice goes through a single module (`gui/fichiers.py`),
  with the parent window.
- **Preferences > File dialogs**: *System* (default) or *Qt*, in case the portal is broken on someone's machine;
  bilingual, with tooltip.
- **Texts provided by Qt in French** (standard buttons, context menus of fields, fallback dialog): `qtbase_fr`
  catalogue loaded, reloaded on every language change; the two labels Qt 6 does not translate yet (« Look in »,
  « Files of type ») are completed by the application. Packages keep the `libqxdgdesktopportal` and `libqgtk3`
  plugins and the translations: the build fails if they are missing (Linux, macOS, Windows), and the `.deb` is
  checked in a bare container.
- **Folder on a NAS**: manuals and screen help explain how to pick a share (Linux: gvfs, kio-fuse, cifs/nfs; macOS:
  Connect to Server; Windows: network drive or UNC path). UNC paths fixed: the state database was opened through a
  SQLite URI `file://server/…` that SQLite rejects (non-empty authority); long paths `\\?\UNC\…`; gvfs and
  kio-fuse mounts recognised as network shares.
- **What you own, visible in the object list**: a marker at the start of each row in the legend's colours (green
  check: everything owned, left-out duplicates included; half disc: partly; orange triangle: at least one failure;
  arrow: nothing), object name in the same colour (contrast ≥ 4.5 in both themes), tooltip « 12 owned / 12 · 0 to
  download · 0 failed · 3 duplicate(s) left out ». The « owned » column follows the name (instead of being out of view
  on the right; an order chosen by hand is kept, the original pre-0.1.8 order is migrated) and sorts by state. The
  legend, with the « partly » state, sits below both lists.
- **Ownership summary** in the inventory line (for instance « owned: 7,625 (+ 220 duplicates left out), failed: 0, to download:
  0 »); **empty lists explain themselves** in their centre: « Pick one or more objects… », « Everything is already
  downloaded in … »; at first start, the first object is selected.
- **Changing the output folder** re-reads its ownership in the background (a stale result is ignored) and the status
  bar says so (« Ownership recomputed: N images found in … »).
- **Linux package launcher**: `Coupole.sh` follows symbolic links (links to links included, without `readlink -f`,
  missing from macOS before 12.3); a link `~/.local/bin/coupole` failed (« …/.local/bin/python/bin/python3: no such
  file »). `installer.sh` creates that link itself and reports a `~/.local/bin` missing from the `PATH`; the launcher
  of an already installed package is repaired by the application at startup (updates only replace `app/`).
- Tests: `test_dialogues_systeme.py` (+27, some Linux- or Windows-only: theme decision per desktop, portal probe, preference, parented native or
  Qt dialog, Qt translations, package pruning, UNC URI, gvfs path, real UNC on Windows, launcher through a link and a
  link to a link, launcher repair, installer), `test_catalogue_possession.py` (+16: aggregated states, sorting by
  state, markers and colours, columns, empty lists, summary, folder change).

## 0.1.7 — 9 October 2026

**Fix for an intermittent crash** (the application stopped abruptly, about one time in five in the most exposed
test series, apparently never at the same place).

- **Cause**: Python's garbage collector, which frees objects linked by circular references, ran in whichever thread
  happened to be allocating memory — often a worker thread (inventory loading, probes, map tiles). A closed window
  held only by such circular references was then destroyed **by that worker thread**, while the interface thread
  was still serving the timers of its widgets: a timer of the OHP bank panel read a field that had already been
  destroyed (“wrapped C/C++ object of type QLineEdit has been deleted”), and PyQt6 then stops the process.
- **Fix**: automatic collection is replaced by a collection at a fixed rate (every 100 ms) in the interface thread
  (`coupole/gui/fil_graphique.py`); every Qt object is now destroyed in that thread. Full collections are bounded (at
  most one every 10 s and 2 % of the time) so that the interface never freezes.
- Closed OHP bank panel: its pending display steps and timers are stopped. Deferred saving of the settings: an
  unexpected error is logged, never fatal.
- **Permanent guard in the tests**: a test fails if a display method is called outside the interface thread, if Qt
  reports an object handled from another thread, or if the garbage collector runs outside the interface thread
  (`COUPOLE_GARDE_FIL=1` also enables it in the application).
- Tests: `test_fil_graphique.py` (+6), which reproduce the exact order of the crash (closed window, then a worker
  thread allocating) and fail on 0.1.6. Budget of the loading test at ten times the bank raised to 1.2 s on
  continuous integration (×3 the slowest measurement seen: 0.39 s on macOS); 0.3 s locally.

## 0.1.6 — 9 October 2026

**Settings kept from one session to the next**: everything set on screen and every typed path comes back at the next
start (manual, “Saved settings” section).

- **Window**: size, position, screen, maximised state; safeguards: unplugged screen or position outside the screens →
  window centred again, size larger than the screen → brought back onto it (compatible with the adaptive interface,
  at 100, 150 and 200 %). Size of every dialog (and tab of the Preferences).
- **Layout**: module shown, tab of the OHP bank, splitters, width and order of the columns, sort column and direction
  of every table (columns keep fitting their contents until you choose their widths).
- **OHP bank**: search, type, telescope, “new”, “to check”, “missing only”, “without doubtful dates” boxes, night,
  filter, chosen objects (restored once the inventory is loaded), anomaly and sky-map filters. Processing tab: output
  folder kept **as soon as it is changed** (no longer only when a processing starts), format, language of names,
  “keep duplicates”, “keep FITS”, ASTAP mode, “check quality”; a folder changed in the Preferences is followed by the
  tab.
- **Image quality**: analysed folder, sample mode and N. **Spectra and series**: folder of the open dialog,
  **Recent** menu (10 files, a missing file is greyed out), axis. **Cosmology**: parameter set, custom parameters
  (kept even when going back to Planck), Ωk, z, SH0ES option, and a new **curve scale** (distances logarithmic or
  linear). **Sites and times**: chosen site, zoom and centre of the map, “online map”.
- **File dialogs**: each one opens again in the last folder used (CSV exports, reorganisation, ASTAP, report…).
- A single mechanism (`core/etat_interface.py`, `gui/memoire.py`): versioned `interface.json` next to
  `reglages.json`; **deferred, grouped** writing (at most once every 2 s, plus once on closing), atomic, only when
  something changed — never one write per keystroke; tolerant reading (missing key, wrong type, out-of-range value →
  default; unreadable file set aside); path existence checked in the background (an absent network share does not
  block start-up). Nothing dangerous to replay is kept: a processing never restarts on its own.
- **Reset**: Preferences > “Reset the layout” (immediate, settings untouched) and `coupole --reinitialiser-interface`
  (`--reset-interface`).
- Tests: `test_reglages_conserves.py` (+11) — two successive windows find every element again; corrupt or wrongly
  typed settings → defaults; off-screen position, missing screen, maximised window; no disk write while typing (then a
  single grouped one); reset. Every test starts from a blank layout.

## 0.1.5 — 9 October 2026

The two slow spots left by the second audit (`docs/AUDIT2_2026-10.md`, § 8), measured at ten times the bank
(80,000 rows); nothing displayed changes (sort orders identical to 0.1.4 on the real bank and at ×10; cells,
anomalies, sky map and batches identical).

- **Loading without freezes**: longest silence of the GUI thread while loading **0.55–0.8 s → 55–66 ms** at 80,000
  rows (0.16 s → 40 ms on the bank). It was no longer a GUI-thread computation but GIL contention: sky map,
  anomalies and ownership ran in three threads while the tables were first painted, and every Qt-to-Python callback
  waited for the GIL. They are now computed one after the other by the loading thread, before the inventory is
  handed over; display then happens in short steps; loading starts 0.2 s after the window is first painted (catalogue
  ready ~0.2 s later than before).
- **Sorting by site time and by flags**: integer keys computed once at load time (in the background), numpy sort:
  **0.66–0.78 s → 50–60 ms** at 80,000 rows; every column of the image table now has a fast key (40–80 ms at 80,000
  rows), and the double sort requested by `QTableView.sortByColumn` is no longer done twice.
- "Select all" without a filter no longer walks the inventory (the already sorted list is reused as is).
- Tests: `test_echelle.py` (+4) — real loading of 80,000 rows with no silence > 100 ms (×3 budget), sorting the site
  time / flags columns < 150 ms (×3), every fast key equal to the order of the cells on the real bank, numpy sort
  identical to `sorted`.

## 0.1.4 — 9 October 2026

Second performance audit, under real use and at full scale (`docs/AUDIT2_2026-10.md`): every function that can take
time was timed on the whole bank (7,625 XISF), on a simulated network share (2 ms per access) and, for the interface,
at ten times the bank (80,000 rows). 33 findings, all fixed; no computed result changed.

- **Large lists stay smooth**: sorting uses one key per row in the model (not pairwise Python comparisons: 4 s →
  0.1–0.2 s for 80,000 images, 0.3–0.5 s → 0.05 s on the bank); **lazy** image table (cells computed for the rows shown
  only): “select all” 2.5 s → 0.06–0.37 s at 80,000 images, 0.48 → 0.04 s on the bank; table headers no longer walk
  every row at each drawing after “select all” (0.77 s → 0.02 s, identical rendering); changing the theme only
  recomputes colours (1 s → 0.02 s; 7.4 s at 80,000 rows); catalogue filter in one pass; selection debounced.
- **Nothing slow on the GUI thread**: stack index, estimate (free space included), ownership and per-object counts,
  sky-map points computed in the background; sky map: hovering 14 ms → 0.1 ms; world map: tile decoding capped at
  30 ms per drawing, LRU cache; spectrum plot: hovering 30 ms → 1 ms; CSV export in the background; medoids and field
  grouping in numpy (0.63 and 0.67 s → 0.07 and 0.09 s, identical results).
- **Network share (NAS)**: state database committed at most once per second (instead of 3 times per image: 7.7 s →
  0.07 s for 100 writes), JOURNAL.txt written in batches, duplicates recorded in one pass (12.5 s → 0.06 s); final
  sorting with nothing to move **60.7 s → 1.5 s** (LOT.txt and INDEX_LOTS.csv rewritten only when they changed, no
  more `stat` per file nor full walk); 48 images to a destination on the share: 20.3 → 4.9 s.
- **Reorganise**: no more walk through the inventory for each file (61 million comparisons), headers read by several
  processes, **progress shown and Stop** (interface and command line); whole bank: 243 → 57 s (bound by disk reads).
- **Quality**: a single (parallel) walk of the folder, sizes and dates read in parallel, cache read in one query, the
  dialog's plan reused by the engine: starting again on the already measured bank over a share **72 s → 2 s**;
  QUALITE.csv rewritten at most every 5 s and at the end of a stack (not after each image: O(n²) bytes per stack);
  cache committed in batches. **Fix**: the table sorted FWHM, background, SNR… as text.
- **Fixes**: the new-images check opened the destination database for writing; reading pixel duplicates for the
  anomaly report could raise an exception.
- Tests: +21 (`tests/test_echelle.py`, tolerant time budgets and exact counters: writes, commits, reads per image);
  measurement tools in `outils/audit2/`.

## 0.1.3 — 9 October 2026

- Build: the v0.1.2 release run failed on an apostrophe that slipped into a comment of the `.deb` test
  (`release.yml`); no change to the application. The 0.1.3 assets are those expected for 0.1.2.

## 0.1.2 — 9 October 2026

- **`.deb` package: `ca-certificates` dependency added.** The bundled interpreter (static OpenSSL) reads the certificate
  authorities from `/etc/ssl/certs`: on a minimal system without that package every HTTPS connection failed silently
  (update check, SIMBAD, JPL) — found by trying `coupole maj` in a bare Ubuntu container. The package test in
  `release.yml` now checks an HTTPS connection from the bundled interpreter.

## 0.1.1 — 9 October 2026

- **Debian/Ubuntu package** (`coupole_0.1.1_amd64.deb`, `_arm64.deb`, and stable names `coupole-linux-amd64.deb` /
  `-arm64.deb`) built by `build_deb.py` from the standalone Linux package: files under `/opt/coupole`,
  `/usr/bin/coupole` command (interface without argument, command line with), menu entry, icons, man page, GPL-3
  `copyright`, Qt system dependencies resolved by apt (checked with `ldd` and by installing in bare Ubuntu 22.04 and
  24.04 containers). A `.deb` installation does not update through the archive: Coupole announces the new version
  and points to the Release's `.deb` (*Download the package* button, `coupole update`). `release.yml` builds the
  `.deb`, tries it in a bare container, attaches it to the Release, then **keeps a single Release online** (previous
  ones and their tags are deleted once the new one is complete, as well as the build artifacts); automatic updates
  rely on `releases/latest` and stable names.
- **Lighter Linux/macOS packages**: python-build-standalone « stripped » interpreter (−320 MB unpacked: libpython
  219 MB and a 102 MB binary of debug symbols), Tcl/Tk, headers and orphan Qt plugins removed;
  `Coupole-0.1.1-linux.tar.gz`: 229 → 137 MB; `.deb`: 106 MB.
- **Dark theme by default**; *View > Appearance* menu (checkable *Light* / *Dark* entries, Ctrl+Shift+D toggles)
  applied at once and saved, in sync with the Preferences; a user who had chosen the light theme keeps it. Manual
  screenshots regenerated in dark.
- **OHP bank — what you already own**: from `_traitement/etat.sqlite` (read again in the background when opening,
  after each run and whenever the folder changes), marker and soft colour per image (owned, duplicate left out,
  failed, to download; contrast ≥ 4.5 in both themes; tooltip with status, date and local file), *owned* column
  « 120 / 300 » with mini bar and marker (complete / partial / none) per object, sortable; *To download only* box;
  estimate counting only the missing images; legend; Stacks tab: *complete / incomplete* column;
  `coupole ohp inventory --missing [--json]` and `possedee`, `statut_local`, `fichier_local` columns in the CSV of
  `ohp list`.
- **Cosmology**: redshift slider under the z field (logarithmic scale from 0.001 to 1100, marks per decade) moving
  the curve marker and updating the table live by interpolation on the curve grid (every quantity is now computed
  on it), exact computation on release, field and slider in sync, arrows = fine step. **Fix**: the curves did not
  follow the window when resized while sitting under the table (the panel, taller than the scroll area, kept its
  hinted height): half of the visible height now goes to them.
- **Sharp OpenStreetMap map on dense screens** (Windows at 125–150 %, Mac Retina): tiles of the next zoom level drawn
  at half size (« @2x » equivalent), smoothing on; the map was previously upscaled by the system and looked
  pixelated.
- **Image quality — speed and resume**: 3.7 × faster measurement (1.21 → 0.33 s per T120 image: vectorised Moffat
  model, analytic derivatives, 120 stars per image); measurements in parallel processes (machine plan, economy
  mode, limit; at most 3 on a network folder, detected and announced), free interface, immediate stop; each image
  written at once to `QUALITE.csv` (atomic); `_traitement/qualite.sqlite` cache by (path, size, date): starting
  again redoes nothing, closing then reopening resumes; above 200 images, a sample of 5 per stack is offered (or
  everything, with the duration estimated on 3 images); progress with time left and rate;
  `coupole quality --sample N | --all | --processes N`. **Fix**: on some real stars the fit overflowed
  (`OverflowError`) and stopped the measurement of the image.
- **My computer**: the « GPU computing » line no longer mentions CuPy (nothing to install: no function uses the
  card for now); the detail for developers is in the tooltip and CONTRIBUTING.
- Tests: +37 (ownership, Quality engine on 300 simulated XISF, slider, resizing, dense tiles, Appearance menu,
  `.deb` case of the updater).

## 0.1.0 — 8 October 2026

First release.

- **Audit follow-up** (§ 10 of the report, proposals applied): the Sun altitude used by the « local time written by
  mistake » check is computed in a single astropy call and cached per (site, UTC minute) in each conversion process
  (13.2 → 2.5 ms of CPU per exposure on a series of 20 s exposures, 33 → 13 ms on an isolated image; overall rate
  unchanged, network-bound); on Windows, each conversion process puts itself in a « kill on close » *job object*: on
  cancellation the ASTAP it launched dies immediately with it instead of finishing alone (up to 4 min) — silent
  fallback if the API refuses, Linux and macOS unchanged (signal); when free space at the destination is tight, the
  queue of waiting FITS (2 × conversions + downloads) is **reduced automatically** (never below conversions + 1), with a
  message and a log line, instead of refusing the job. Deliberately not applied: persistent HTTP connections (gain
  < 1 %) and memory budget 500 → 400 MB per conversion (caution: ASTAP adds its own process).
- **Full audit** (`docs/AUDIT_2026-10.md`, French): performance (window shown in 0.42 s instead of 1.51 s: astropy,
  scipy and SEP no longer load before display; peak memory of an IRIS 4096² conversion down from 573 to 365 MB; one
  HTTP request per image instead of two; progress aggregated at 10 Hz), parallelism (manual limit bounded by
  memory; cancellation that terminates conversion processes and ASTAP; a crashed process is survived; closing stops
  and waits for every thread), robustness (corrupt settings set aside; atomic writes everywhere; full disk,
  unwritable folder, damaged FITS and XISF, unknown time zone, cut network tested; Qt signals protected against
  destroyed widgets; freeze watchdog and native crash tested), security (HTTPS required for the remote sources file
  and the collection point; update archive checked: zip slip, symbolic links, bomb; reports bounded to 64 kB,
  computer name masked; safe folder names; no file overwritten when sorting; pip-audit clean), cross-platform
  (Windows cp1252 console; Windows locales; macOS menu roles; long paths), bilingualism (language leak test).
  **Fix**: with « Keep duplicates », an image with identical pixels was deleted instead of kept (and vice versa).
- **OHP bank — Download everything**: the whole bank (≈ 8,000 images, 78 GB → ≈ 30 GB as XISF) with volume,
  estimated duration at the rate cap and free space shown before confirmation; folder asked on first use
  (`Documents/Coupole/OHP_DU_ECU` proposed); resume after a cut or a close; **pause / resume**; end report;
  `coupole ohp all`.
- **Readable log** `_traitement/JOURNAL.txt` (UTC timestamps, bilingual, rotation), « Open the log » button.
- **Reorganise**: sorts files already converted by Coupole (elsewhere, older layout) into the stack tree — moved,
  never copied nor overwritten, logged; `coupole ohp reorganise`.
- **New images in the bank**: check at startup (at most once a day, adjustable, can be disabled) of the TAP inventory
  against the local copy; banner « N new images (M objects, X GB) since … — Download now? / Later / Show »; never a
  download without consent; `coupole ohp new [--download]`.
- **Cosmology**: model list never cut; curves below the table when space is short (SH0ES column always visible
  without scrolling).
- **Cosmology** (new module): from redshift to line-of-sight and transverse comoving, luminosity, angular diameter
  and light-travel distances, lookback time, age at z and present age, E(z) and H(z), distance modulus, scale in kpc
  per arcsecond, comoving volume, three recession velocities; Planck 2018 by default (1σ uncertainty with the
  H₀–Ωm correlation, SH0ES comparison), Planck 2015, WMAP 9, « textbook » ΛCDM, custom set (H₀, Ωm, Ωk);
  out-of-range values refused with an explanation; an object's redshift requested from SIMBAD; distance curves;
  CSV export; `coupole cosmo` command line. Computation core taken from the same author's « cosmologie-redshift »
  calculator, **checked before integration** against astropy and an independent SageMath integration (z from 10⁻⁸
  to 1100, flat and curved universes): no bug, deviation ≤ 3·10⁻⁶ on distances, ≤ 2·10⁻⁵ on ages. Comoving volume:
  series expansion at very small z in curved universes, where astropy's formula loses all its digits (wrong, even
  negative, volume).
- **Online record** (OHP bank, reusable by other modules): SIMBAD (type, coordinates, magnitudes, parallax,
  measured distance, radial velocity and redshift, angular size, spectral and morphological types, identifiers,
  SIMBAD, Aladin Lite and NED links), Sesame fallback, JPL Small-Body Database for small bodies (orbit class,
  elements, diameter, albedo, rotation); optional and never blocking (background thread, 8 s timeout, one request per
  object, 30-day dated cache, offline fallback to the last known record); chosen identifier always shown; « send
  this redshift to the Cosmology module ». Addresses in `sources.json`.
- **Every screen**: interface adapted from 1024×600 (or 1366×768 at 150 %) to 4K, with no truncation or overflow:
  sizes capped to the screen, scrolling content, wrapping text, flexible rows of filters and settings, module bar
  reduced to icons below 1,100 px, exact fractional scaling; checked by tests at 6 screen sizes and at 150/200 %.
- **Fix**: closing the world map while a tile was downloading could crash Python.
- **Appearance**: Coupole's own style, colours and font, independent of the computer's settings (system dark mode,
  GTK/KDE themes, font size); light or dark theme chosen in Preferences; soft colours (off-white, charcoal, slate
  blue) and rounded corners; text/background WCAG contrast ≥ 4.5 checked by a test.

- **Core**: PyQt6 interface and complete command line, French and English everywhere (system language detection,
  forced choice), tooltips on every widget; automatically discovered modules (shipped, installed, or dropped into the
  settings folder); hardware detection (system, processor, cores, memory, disk, graphics card) and adapted
  parallelism; configurable service addresses (sources file, forced values, published file with shape check and
  domain allow-list); anonymous incident reports with consent; automatic package updates from GitHub Releases; PDF
  manual and per-screen help.
- **OHP image bank**: TAP inventory (cache, shipped snapshot, new items flagged); catalogue of 166 objects (JSON
  classification table, rules, optional online resolution, grouping by position, recorded corrections); polite,
  resumable downloads; pixel-fingerprint duplicates; astrometric solution check (consistency, optional ASTAP); headers
  fixed with HISTORY, conditional and idempotent position fix; XISF, lossless compressed FITS and float32 FITS output;
  stackable sets, bilingual `LOT.txt`, `INDEX_LOTS.csv`, `journal.csv`; anomaly report; sky map. Matches the 7-8
  October 2026 reference processing (identical pixels and headers on the real test).
- **Image quality** (optional, SEP): FWHM and ellipticity (Moffat fit, 3 × 3 map), background, noise, gradient,
  residual, saturation, trails, sampling; validated on synthetic images.
- **Spectra and series**: FITS (WCS axis, radio cubes, tables) and CSV reading, radio velocity.
- **Sites and times**: OHP, Meudon, Paris (MPC constants), added sites, OpenStreetMap map, UTC and local time.
- **My computer**: diagnosis (example module).
- **Distribution**: Windows (embedded Python + Inno Setup), macOS (.app, .dmg) and Linux (archive + installer)
  packages, `install.sh` / `install.ps1` / `install.bat` scripts, `pipx`/`pip`.

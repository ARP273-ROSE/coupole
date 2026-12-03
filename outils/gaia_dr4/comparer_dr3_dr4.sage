# Comparaison SageMath (120 bits) Gaia DR3 → Gaia DR4 pour les étoiles réelles de Coupole et Coupole Web.
# Entrées : outils/gaia_dr4/brut/ (réponses brutes de requete_gaia_dr4.py : croisement_dr3_*.csv, dr3_memes_sources_*.csv,
# sources_brillantes.csv) et coupole/modules/anim/donnees/fiches.json.gz (noms des étoiles).
# Pour chaque source DR3 ayant une correspondance DR4 « probable_match » : écarts de parallaxe (brute, et DR4 corrigée
# du biais tentative_parallax_bias), de mouvement propre, de G et de BP−RP, distance 1000/ϖ dans les deux versions.
# Écart en σ : |Δ| / sqrt(σ3² + σ4²) — les deux versions ne sont pas indépendantes (DR4 reprend les observations de
# DR3), ce σ combiné est donc prudent ; un écart > 3σ est signalé.
# Usage : sage outils/gaia_dr4/comparer_dr3_dr4.sage   (écrit outils/gaia_dr4/comparaison_dr3_dr4.txt et .json)
import csv, glob, gzip, io, json, os
R = RealField(120)
ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, '..', '..'))
BRUT = os.path.join(ICI, 'brut')


def lire(p):
    t = open(p, encoding='utf-8').read().splitlines()
    return list(csv.DictReader(io.StringIO('\n'.join(l for l in t if not l.startswith('# ')))))


def r(x):
    return R(x) if x not in (None, '', 'null') else None


dr3 = {x['source_id']: x for p in sorted(glob.glob(os.path.join(BRUT, 'dr3_memes_sources_*.csv'))) for x in lire(p)}
dr4 = {}
for p in sorted(glob.glob(os.path.join(BRUT, 'croisement_dr3_*.csv'))):
    for x in lire(p):
        if x['probable_match'].lower() not in ('true', 't', '1'):
            continue
        a = dr4.get(x['dr3_source_id'])
        if a is None or R(x['angular_distance']) < R(a['angular_distance']):
            dr4[x['dr3_source_id']] = x

noms = {}
F = json.load(gzip.open(os.path.join(DEPOT, 'coupole', 'modules', 'anim', 'donnees', 'fiches.json.gz'), 'rt', encoding='utf-8'))
for f in F['fiches'].values():
    for d in f.get('designations', []):
        if d.startswith('Gaia DR3 '):
            n = f.get('noms') or {}
            noms[d.split()[-1]] = (n.get('fr') if isinstance(n, dict) else None) or f['designations'][0]

lignes, signales = [], []
for sid in sorted(dr4, key=lambda s: noms.get(s, s)):
    a, b = dr3.get(sid), dr4[sid]
    if not a or r(a['parallax']) is None or r(b['parallax']) is None:
        continue
    p3, s3, p4, s4 = r(a['parallax']), r(a['parallax_error']), r(b['parallax']), r(b['parallax_error'])
    bias = r(b['tentative_parallax_bias']) or R(0)
    sc = sqrt(s3 ** 2 + s4 ** 2)
    e = dict(dr3=sid, dr4=b['source_id'], nom=noms.get(sid, ''), plx_dr3=float(p3), err_dr3=float(s3), plx_dr4=float(p4),
             err_dr4=float(s4), biais_dr4=float(bias), dplx=float(p4 - p3), dplx_sigma=float((p4 - p3) / sc),
             d_dr3_pc=float(1000 / p3) if p3 > 0 else None, d_dr4_pc=float(1000 / p4) if p4 > 0 else None,
             d_dr4_corr_pc=float(1000 / (p4 - bias)) if p4 - bias > 0 else None,
             ruwe_dr3=float(r(a['ruwe'])) if r(a['ruwe']) else None, ruwe_dr4=float(r(b['ruwe'])) if r(b['ruwe']) else None)
    for k in ('pmra', 'pmdec'):
        if r(a[k]) is not None and r(b[k]) is not None:
            d = r(b[k]) - r(a[k])
            e['d' + k] = float(d)
            e['d' + k + '_sigma'] = float(d / sqrt(r(a[k + '_error']) ** 2 + r(b[k + '_error']) ** 2))
    if r(a['phot_g_mean_mag']) is not None and r(b['phot_g_mean_mag']) is not None:
        e['dG'] = float(r(b['phot_g_mean_mag']) - r(a['phot_g_mean_mag']))
    if r(a['bp_rp']) is not None and r(b['bp_rp']) is not None:
        e['dbp_rp'] = float(r(b['bp_rp']) - r(a['bp_rp']))
    lignes.append(e)
    trop = [k for k in ('dplx_sigma', 'dpmra_sigma', 'dpmdec_sigma') if abs(e.get(k) or 0) > 3]
    if trop:
        signales.append((e, trop))

sortie = ['Comparaison Gaia DR3 → DR4 (SageMath, RealField(120)) : %d sources appariées (dr3_neighbourhood, probable_match)'
          % len(lignes), '',
          '%-26s %12s %12s %8s %7s %9s %9s %9s %7s %7s' % ('étoile', 'ϖ DR3 (mas)', 'ϖ DR4 (mas)', 'Δϖ/σ', 'biais',
                                                          'd DR3 pc', 'd DR4 pc', 'DR4 corr', 'Δμα*/σ', 'Δμδ/σ')]
for e in lignes:
    sortie.append('%-26s %8.4f±%.4f %8.4f±%.4f %8.2f %+7.4f %9.2f %9.2f %9.2f %7.2f %7.2f' % (
        (e['nom'] or e['dr3'])[:26], e['plx_dr3'], e['err_dr3'], e['plx_dr4'], e['err_dr4'], e['dplx_sigma'], e['biais_dr4'],
        e['d_dr3_pc'] or float('nan'), e['d_dr4_pc'] or float('nan'), e['d_dr4_corr_pc'] or float('nan'),
        e.get('dpmra_sigma', float('nan')), e.get('dpmdec_sigma', float('nan'))))
sortie += ['', 'Écarts > 3σ (σ combiné prudent) : %d' % len(signales)]
for e, k in signales:
    sortie.append('  %s (DR3 %s → DR4 %s) : %s ; RUWE DR3 %s, DR4 %s' % (e['nom'] or '?', e['dr3'], e['dr4'],
                  ', '.join('%s = %.1f' % (x, e[x]) for x in k), e['ruwe_dr3'], e['ruwe_dr4']))
brill = lire(os.path.join(BRUT, 'sources_brillantes.csv'))
sortie += ['', 'gaiadr4.bright_source_astrometry : %d étoiles (astrométrie spéciale des plus brillantes)' % len(brill)]
open(os.path.join(ICI, 'comparaison_dr3_dr4.txt'), 'w', encoding='utf-8').write('\n'.join(sortie) + '\n')
json.dump(dict(n=len(lignes), signales=[dict(e, colonnes=k) for e, k in signales], sources=lignes),
          open(os.path.join(ICI, 'comparaison_dr3_dr4.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=int(1))
print('\n'.join(sortie))

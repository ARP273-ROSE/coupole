# Parallaxe de Proxima du Centaure, Gaia DR3 → Gaia DR4 (SageMath, 120 bits), pour l'animation « parallaxe »
# (parallaxdiag : bouton Proxima, bureau coupole/modules/anim/animations/parallaxe.py et web
# src/anim/animations/parallaxe.ts).
# Entrée : outils/gaia_dr4/brut/proxima_parallaxe.csv (réponse brute de requete_gaia_dr4.py, étape 7).
# Parallaxe DR4 corrigée = parallax − tentative_parallax_bias (Lindegren et al. 2026) ; distance d = 1 / ϖ ;
# σ_d = σ_ϖ / ϖ² (le biais publié est retranché sans incertitude propre) ; 1 pc = 648 000/π ua, 1 al = c × 365,25 j.
# Affichage de l'animation : trois chiffres significatifs (comme l'original).
# Usage : sage outils/gaia_dr4/proxima_parallaxe.sage   (écrit outils/gaia_dr4/proxima_parallaxe.txt et .json)
import csv, io, json, os
R = RealField(120)
ICI = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(ICI, 'brut', 'proxima_parallaxe.csv'), encoding='utf-8').read().splitlines()
x = list(csv.DictReader(io.StringIO('\n'.join(l for l in t if not l.startswith('# ')))))
assert len(x) == 1 and x[0]['source_id'] == '5853498713190525696' and x[0]['probable_match'] == 'true'
x = x[0]

UA = R(149597870700)
PC_M = UA * 648000 / R(pi)
AL_M = R(299792458) * R('365.25') * 86400
PC_EN_AL = PC_M / AL_M

brute, sig, biais = R(x['parallax']), R(x['parallax_error']), R(x['tentative_parallax_bias'])
corr = brute - biais
assert abs(corr - R(x['parallaxe_corrigee'])) < R('1e-9')
dr3, s3 = R(x['dr3_parallax']), R(x['dr3_parallax_error'])


def trois(v):
    """trois chiffres significatifs, comme chiffres() de l'animation"""
    e = floor(log(abs(v), 10))
    return float(round(v, -e + 2))


res = {
    'source': 'Gaia DR4 ' + x['source_id'] + ', brut/proxima_parallaxe.csv',
    'dr4_brute_mas': float(brute), 'dr4_sigma_mas': float(sig), 'biais_mas': float(biais),
    'dr4_corrigee_mas': float(corr), 'dr4_corrigee_mas_arrondi': float(round(corr, 4)),
    'd_pc': float(1000 / corr), 'sigma_d_pc': float(1000 * sig / corr ** 2),
    'd_al': float(1000 / corr * PC_EN_AL),
    'dr3_mas': float(dr3), 'dr3_sigma_mas': float(s3), 'd_pc_dr3': float(1000 / dr3),
    'ecart_dr4_dr3_mas': float(corr - dr3), 'ecart_dr4_dr3_sigma': float((corr - dr3) / sqrt(sig ** 2 + s3 ** 2)),
    'ecart_d_ua': float((1000 / dr3 - 1000 / corr) * PC_M / UA),
    'affiche_3_chiffres': {'arcsec': trois(corr / 1000), 'pc': trois(1000 / corr), 'al': trois(1000 / corr * PC_EN_AL)},
    'affiche_3_chiffres_dr3': {'arcsec': trois(dr3 / 1000), 'pc': trois(1000 / dr3), 'al': trois(1000 / dr3 * PC_EN_AL)},
}
txt = f"""Proxima du Centaure, Gaia DR4 (SageMath, 120 bits)
  DR4 brute      : {brute.n(digits=12)} ± {sig.n(digits=6)} mas
  biais publié   : {(1000 * biais).n(digits=6)} µas (tentative_parallax_bias)
  DR4 corrigée   : {corr.n(digits=12)} mas
  distance       : {(1000 / corr).n(digits=10)} ± {(1000 * sig / corr ** 2).n(digits=3)} pc = {(1000 / corr * PC_EN_AL).n(digits=10)} al
  DR3            : {dr3.n(digits=12)} ± {s3.n(digits=6)} mas → {(1000 / dr3).n(digits=10)} pc
  DR4 − DR3      : {(1000 * (corr - dr3)).n(digits=6)} µas ({res['ecart_dr4_dr3_sigma']:.3f} σ combiné), distance plus courte de {res['ecart_d_ua']:.2f} ua
  affichage (3 chiffres) DR4 : {res['affiche_3_chiffres']}  /  DR3 : {res['affiche_3_chiffres_dr3']}
"""
print(txt)
open(os.path.join(ICI, 'proxima_parallaxe.txt'), 'w', encoding='utf-8').write(txt)
json.dump(res, open(os.path.join(ICI, 'proxima_parallaxe.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

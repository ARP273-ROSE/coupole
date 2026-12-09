# Vérification SageMath de l'animation « Les aberrations optiques (Seidel) » (code propre à Coupole).  Recalcule ici,
# sans le code de Coupole, à partir des seules définitions publiées (J. C. Wyant et K. Creath, « Basic Wavefront
# Aberration Theory for Optical Metrology », Applied Optics and Optical Engineering XI, 1992, chap. 1) :
#  (1) les formes des fronts d'onde W₀₄₀ ρ⁴, W₁₃₁ H ρ³ cos θ, W₂₂₂ H² ρ² cos² θ, W₂₂₀ H² ρ², W₃₁₁ H³ ρ cos θ (éq. 33) et
#      les écarts des rayons ε = −(R/h) ∇W (éq. 29), comparés aux éq. 36, 43, 44 et 48 ;
#  (2) la variance exacte de chaque terme sur le disque unité (éq. 62), seul et équilibré par la défocalisation ou le
#      basculement, comparée au tableau VI (0,289 ; 0,298 ; 0,075 ; 0,250 ; 0,204 ; 0,354 ; 0,118) ; la formule
#      générale σ² par les Zernike (éq. 63) et la correspondance Seidel ↔ Zernike (éq. 59, tableau V) ;
#  (3) le meilleur foyer (σ minimal) : W₀₂₀ = −(W₀₄₀ + W₂₂₂/2 + W₂₂₀), −W₀₄₀ pour la sphérique seule ;
#  (4) le rapport de Strehl exact |∫∫ exp(2iπW)|²/π² (éq. 64) comparé à exp(−(2πσ)²) (éq. 67) ;
#  (5) la taille des taches géométriques : sphérique 8 W₀₄₀ au foyer paraxial, 2 W₀₄₀ au cercle de moindre diffusion
#      (W₀₂₀ = −1,5 W₀₄₀, éq. 39), coma tangentielle 6 et sagittale 2 (× W₁₃₁ H), focales astigmates 8 W₂₂₂ H² et cercle
#      de 4 W₂₂₂ H², distorsion 2 W₃₁₁ H³, en λ/D ; rayon quadratique moyen exact de cas de contrôle.
# Usage : sage outils/verif_anim/seidel_verif.sage   (écrit tests/seidel_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
import scipy.integrate as SI
import math as M
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'seidel_sage.json'))
out = {'sage': VERSION_SAGE}

r, th, x, y = var('r th x y')
a, c, s, k, t, d = var('a c s k t d')
assume(r >= 0)

def moyenne(f):
    """Moyenne sur le disque unité : (1/π) ∫₀^{2π} ∫₀¹ f ρ dρ dθ (exacte)."""
    return (integrate(integrate(f * r, r, 0, 1), th, 0, 2 * pi) / pi).simplify_full()

def polaire(f):
    return f.subs({x: r * cos(th), y: r * sin(th)})

def variance(f, ote=()):
    """Variance sur le disque, f polynôme en x, y ; ote : fonctions (en x, y) projetées puis ôtées (moindres carrés)."""
    g = polaire(f)
    m = moyenne(g)
    v = moyenne((g - m) ** 2)
    for b in ote:
        bb = polaire(b) - moyenne(polaire(b))
        v = v - moyenne((g - m) * bb) ** 2 / moyenne(bb ** 2)
    return v.simplify_full()

# ---------------------------------------------------------------- (1) formes et rayons (x méridien)
rho2 = x ** 2 + y ** 2
W = a * rho2 ** 2 + c * rho2 * x + s * x ** 2 + (k + d) * rho2 + t * x
gx, gy = diff(W, x), diff(W, y)
# ε (λ/D) = −2 ∇W ; contrôles des formes publiées (R/h → 2 en λ/D)
formes = {
    'spherique': bool((diff(a * rho2 ** 2, x) - 4 * a * rho2 * x).simplify_full() == 0),
    'coma_x': bool((polaire(-2 * diff(c * rho2 * x, x)) - (-2 * c * r ** 2 * (2 + cos(2 * th)))).simplify_full() == 0),
    'coma_y': bool((polaire(-2 * diff(c * rho2 * x, y)) - (-2 * c * r ** 2 * sin(2 * th))).simplify_full() == 0),
    'astig': bool((-2 * diff(s * x ** 2, x) - (-4 * s * x)).simplify_full() == 0 and diff(s * x ** 2, y) == 0),
    'distorsion': bool(-2 * diff(t * x, x) == -2 * t),
}
out['formes'] = formes

# ---------------------------------------------------------------- (2) variances exactes
var_termes = {
    'defocus': variance(rho2), 'spherique': variance(rho2 ** 2), 'spherique_defocus': variance(rho2 ** 2 - rho2),
    'astig': variance(x ** 2), 'astig_defocus': variance(x ** 2 - rho2 / 2), 'coma': variance(rho2 * x),
    'coma_tilt': variance(rho2 * x - 2 * x / 3), 'courbure': variance(rho2), 'distorsion': variance(x),
    'spherique_moindre_diffusion': variance(rho2 ** 2 - 3 * rho2 / 2),
}
out['variances'] = {n: str(v) for n, v in var_termes.items()}
out['variances_num'] = {n: float(v) for n, v in var_termes.items()}
TABLEAU_VI = {'defocus': 0.289, 'spherique': 0.298, 'spherique_defocus': 0.075, 'astig': 0.250, 'astig_defocus': 0.204,
              'coma': 0.354, 'coma_tilt': 0.118}
out['tableau_vi'] = {n: [float(sqrt(var_termes[n])), v, bool(abs(float(sqrt(var_termes[n])) - v) < 5e-4)]
                     for n, v in TABLEAU_VI.items()}
# formule générale : variance du front complet, basculement ôté (moindres carrés sur x et y)
v_gen = variance(W, ote=(x, y))
Z8, Z6, Z4, Z3 = a / 6, c / 3, s / 2, a / 2 + s / 4 + (k + d) / 2
formule = Z8 ** 2 / 5 + Z3 ** 2 / 3 + Z4 ** 2 / 6 + Z6 ** 2 / 8
out['formule_generale_exacte'] = bool((v_gen - formule).simplify_full() == 0)
v_avec = variance(W)
Z1 = 2 * c / 3 + t
out['formule_avec_basculement_exacte'] = bool((v_avec - formule - Z1 ** 2 / 4).simplify_full() == 0)
out['variance_generale'] = str(v_gen.expand())
# Seidel ↔ Zernike (Wyant et Creath, tableau III : Z0 = 1, Z1 = ρ cos θ, Z3 = 2ρ² − 1, Z4 = ρ² cos 2θ,
# Z6 = (3ρ² − 2) ρ cos θ, Z8 = 6ρ⁴ − 6ρ² + 1) ; W doit s'écrire Σ Zᵢ Pᵢ avec les Zᵢ de seidel.py
Z0 = a / 3 + s / 4 + (k + d) / 2
P = {'Z0': 1, 'Z1': x, 'Z3': 2 * rho2 - 1, 'Z4': x ** 2 - y ** 2, 'Z6': (3 * rho2 - 2) * x, 'Z8': 6 * rho2 ** 2 - 6 * rho2 + 1}
somme = Z0 * P['Z0'] + Z1 * P['Z1'] + Z3 * P['Z3'] + Z4 * P['Z4'] + Z6 * P['Z6'] + Z8 * P['Z8']
out['zernike_exact'] = bool((somme - W).expand() == 0)
# tableau V : W₀₄₀ = 6 Z8, W₁₃₁ = 3 Z6, W₂₂₂ = 2 Z4 (au signe près), W₀₂₀ = 2 Z3 − 6 Z8 − Z4 (astigmatisme pris +2 Z4)
out['tableau_v'] = {'w040': bool((6 * Z8 - a).simplify_full() == 0), 'w131': bool((3 * Z6 - c).simplify_full() == 0),
                    'w222': bool((2 * Z4 - s).simplify_full() == 0),
                    'w020': bool((2 * Z3 - 6 * Z8 - Z4 - (k + d)).simplify_full() == 0)}

# ---------------------------------------------------------------- (3) meilleur foyer
dstar = solve(diff(v_gen, d) == 0, d)[0].rhs()
out['meilleur_foyer'] = str(dstar)
out['meilleur_foyer_exact'] = bool((dstar - (-(a + s / 2 + k))).simplify_full() == 0)
out['meilleur_foyer_spherique'] = str(dstar.subs({c: 0, s: 0, k: 0, t: 0}))

# ---------------------------------------------------------------- (4) Strehl exact (quadrature adaptative de scipy)
def strehl_exact(A, C, S_, K, T, D_):
    def ph(rr, tt):
        X, Y = rr * M.cos(tt), rr * M.sin(tt)
        R2 = X * X + Y * Y
        return 2 * M.pi * (A * R2 * R2 + C * R2 * X + S_ * X * X + (K + D_) * R2 + T * X)
    re = SI.dblquad(lambda rr, tt: M.cos(ph(rr, tt)) * rr, 0, 2 * M.pi, 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
    im = SI.dblquad(lambda rr, tt: M.sin(ph(rr, tt)) * rr, 0, 2 * M.pi, 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
    return (re * re + im * im) / M.pi ** 2

def sigma2(A, C, S_, K, T, D_, tilt=False):
    sub = {a: A, c: C, s: S_, k: K, t: T, d: D_}
    return float((v_avec if tilt else v_gen).subs(sub))

# ---------------------------------------------------------------- (5) taches géométriques
def eps(A, C, S_, K, T, D_):
    sub = {a: A, c: C, s: S_, k: K, t: T, d: D_}
    return (-2 * gx).subs(sub), (-2 * gy).subs(sub)

def tache_exacte(A, C, S_, K, T, D_):
    """Largeurs en x et y, plus grand écart à l'image gaussienne (maximisés sur le disque fermé par recherche
    numérique fine), centre de gravité et rayon quadratique moyen (intégrales exactes)."""
    ex, ey = eps(A, C, S_, K, T, D_)
    cx, cy = moyenne(polaire(ex)), moyenne(polaire(ey))
    m2 = moyenne(polaire(ex ** 2 + ey ** 2))
    rms = sqrt(m2 - cx ** 2 - cy ** 2)
    fx = fast_callable(polaire(ex), vars=[r, th], domain=RDF)
    fy = fast_callable(polaire(ey), vars=[r, th], domain=RDF)
    pts = [(fx(i / 200, 2 * M.pi * j / 400), fy(i / 200, 2 * M.pi * j / 400)) for i in range(201) for j in range(400)]
    X = [p[0] for p in pts]
    Y = [p[1] for p in pts]
    return {'cx': float(cx), 'cy': float(cy), 'rms': float(rms), 'largeur_x': max(X) - min(X),
            'largeur_y': max(Y) - min(Y), 'rayon_max': max(M.hypot(p[0], p[1]) for p in pts)}

taches = {
    # sphérique W₀₄₀ = 1 : paraxial (rayon 8), moindre diffusion (rayon 2), meilleur foyer σ minimal (rayon 4)
    'spherique_paraxial': tache_exacte(1, 0, 0, 0, 0, 0),
    'spherique_moindre_diffusion': tache_exacte(1, 0, 0, 0, 0, -3 / 2),
    'spherique_meilleur_foyer': tache_exacte(1, 0, 0, 0, 0, -1),
    'coma': tache_exacte(0, 1, 0, 0, 0, 0),
    'astig_sagittal': tache_exacte(0, 0, 1, 0, 0, 0),
    'astig_tangentiel': tache_exacte(0, 0, 1, 0, 0, -1),
    'astig_median': tache_exacte(0, 0, 1, 0, 0, -1 / 2),
    'courbure': tache_exacte(0, 0, 0, 1, 0, 0),
    'distorsion': tache_exacte(0, 0, 0, 0, 1, 0),
}
attendu = {'spherique_paraxial': ('rayon_max', 8), 'spherique_moindre_diffusion': ('rayon_max', 2),
           'spherique_meilleur_foyer': ('rayon_max', 4), 'coma': ('largeur_x', 6), 'astig_sagittal': ('largeur_x', 8),
           'astig_tangentiel': ('largeur_y', 8), 'astig_median': ('largeur_x', 4), 'courbure': ('largeur_x', 8),
           'distorsion': ('rayon_max', 2)}
out['taches'] = taches
out['taches_publiees'] = {n: [q, v, bool(abs(taches[n][q] - v) < 1e-9)] for n, (q, v) in attendu.items()}
out['coma_largeur_y'] = float(taches['coma']['largeur_y'])     # diamètre du cercle de ρ = 1 : 4 ; coma sagittale = rayon = 2

# ---------------------------------------------------------------- cas de contrôle (coefficients effectifs)
CAS = [(0.5, 0, 0, 0, 0, 0), (0.5, 0, 0, 0, 0, -0.5), (0.5, 0, 0, 0, 0, -0.75), (0, 0.5, 0, 0, 0, 0),
       (0, 0, 0.5, 0, 0, -0.25), (0, 0, 0, 0.4, 0, -0.4), (0, 0, 0, 0, 0.7, 0), (0.3, 0.4, -0.25, 0.2, 0.6, -0.1),
       (-0.2, -0.3, 0.3, -0.15, -0.4, 0.35), (1.0, 0.7, 0.5, 0.25, 0.3, -1.2), (0.12, 0.08, 0.1, 0.05, 0.0, -0.1)]
cas = []
for A, C, S_, K, T, D_ in CAS:
    s2 = sigma2(A, C, S_, K, T, D_)
    te = tache_exacte(A, C, S_, K, T, D_)
    cas.append({'co': [A, C, S_, K, T], 'd': D_, 'variance': s2,
                'variance_avec_basculement': sigma2(A, C, S_, K, T, D_, True),
                'meilleur_foyer': float(dstar.subs({a: A, c: C, s: S_, k: K, t: T})),
                'marechal': float(exp(-(2 * pi) ** 2 * s2)),
                'strehl_axe': strehl_exact(A, C, S_, K, T, D_) if (C == 0 and T == 0) else None,
                # au centre de la tache recentrée : basculement des moindres carrés ôté (t → −2c/3)
                'strehl': strehl_exact(A, C, S_, K, -2 * C / 3, D_),
                'cx': te['cx'], 'cy': te['cy'], 'rms': te['rms']})
out['cas'] = cas
# Strehl au meilleur foyer, sphérique seule : exact contre Maréchal (tableau)
out['strehl_spherique'] = [[w4, strehl_exact(w4, 0, 0, 0, 0, -w4), float(exp(-(2 * pi) ** 2 * w4 ** 2 / 180))]
                           for w4 in (0.1, 0.25, 0.5, 0.75, 1.0)]
# critère de Maréchal : σ = λ/14 → exp(−(2π/14)²)
out['marechal_lambda_14'] = float(exp(-(2 * pi / 14) ** 2))
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({q: out[q] for q in ('formes', 'tableau_vi', 'formule_generale_exacte', 'formule_avec_basculement_exacte',
                                      'zernike_exact', 'tableau_v', 'meilleur_foyer', 'meilleur_foyer_exact',
                                      'taches_publiees', 'strehl_spherique', 'marechal_lambda_14')}, indent=1, default=float))

# Vérification SageMath de l'animation « Synthèse d'ouverture » (code propre à Coupole).  Recalcule ici, sans le code
# de Coupole :
#  (1) les coordonnées (u, v, w) d'une base par la géométrie (vecteurs unitaires de la source, de l'est et du nord sur
#      le ciel, base locale est-nord-zénith à la latitude φ), comparées symboliquement aux formules de l'animation
#      (Thompson, Moran et Swenson, 2017), l'ellipse décrite au cours de la rotation et la hauteur ;
#  (2) les nombres du cours : point (u, v) d'une base de 1 km, interfrange, N(N − 1)/2, résolution λ/Bₘₐₓ, plus grande
#      échelle λ/Bₘᵢₙ, lobe primaire 1,03 λ/D (racine de (2J₁(x)/x)² = 1/2), réseaux en Y, VLBI ;
#  (3) le « dirty beam » d'un réseau de trois antennes (instantané, puis 8 h) par une somme de Fourier directe sur
#      les cases mesurées, et la pondération robuste de Briggs (limites R → ±∞) ;
#  (4) l'optique de Fourier : période et orientation des franges d'une composante.
# Usage : sage outils/verif_anim/synthese_verif.sage   (écrit tests/synthese_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'synthese_sage.json'))
RF = RealField(120)
def f15(x):
    return float('%.15g' % float(x))
SEC = RF(648000)/RF(pi)                      # secondes d'arc par radian
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) géométrie
phi, delta, H, E, N, U = var('phi delta H E N U')
zenith = vector([cos(phi), 0, sin(phi)])     # repère équatorial : X vers H = 0, Y vers l'est, Z vers le pôle
nord = vector([-sin(phi), 0, cos(phi)])
est = vector([0, 1, 0])
b = E*est + N*nord + U*zenith
s = vector([cos(delta)*cos(H), -cos(delta)*sin(H), sin(delta)])           # direction de la source
e_ciel = vector([sin(H), cos(H), 0])                                      # −∂s/∂H normalisé : vers l'est (α croît)
n_ciel = vector([-sin(delta)*cos(H), sin(delta)*sin(H), cos(delta)])     # ∂s/∂δ : vers le nord
assert bool((s*e_ciel).simplify_full() == 0) and bool((s*n_ciel).simplify_full() == 0)
assert bool((e_ciel*n_ciel).simplify_full() == 0)
X, Y, Z = b[0], b[1], b[2]
u_formule = sin(H)*X + cos(H)*Y
v_formule = -sin(delta)*cos(H)*X + sin(delta)*sin(H)*Y + cos(delta)*Z
out['u_identique'] = bool(((b*e_ciel) - u_formule).simplify_full() == 0)
out['v_identique'] = bool(((b*n_ciel) - v_formule).simplify_full() == 0)
out['sin_h_identique'] = bool((s*zenith - (sin(phi)*sin(delta) + cos(phi)*cos(delta)*cos(H))).simplify_full() == 0)
# ellipse : u² + ((v − Z cos δ)/sin δ)² = X² + Y² (base au sol, U = 0)
ell = u_formule^2 + ((v_formule - Z*cos(delta))/sin(delta))^2 - (X^2 + Y^2)
out['ellipse_identique'] = bool(ell.simplify_full() == 0)
assert out['u_identique'] and out['v_identique'] and out['sin_h_identique'] and out['ellipse_identique']
cas = []
for (e_, n_, lat, dec, h, lam) in [(1, 0, 45, 45, 0, 100), (-1, 0, 45, 45, 0, 106.5), (0, 0.5, 45, 45, -4, 100),
                                    (1, 0.5, 34.08, 20, 2.5, 30), (-0.3, 1.7, -30, -60, 5, 7), (2, -1, 0, 0, 1, 210),
                                    (0.7, 0.2, 80, 89, -11, 1.3)]:
    sub = {E: RF(e_), N: RF(n_), U: 0, phi: RF(lat)*RF(pi)/180, delta: RF(dec)*RF(pi)/180, H: RF(h)*15*RF(pi)/180}
    u = (b*e_ciel).subs(sub)*1000/RF(lam)
    v = (b*n_ciel).subs(sub)*1000/RF(lam)
    sh = (s*zenith).subs(sub)
    cas.append({'e': e_, 'n': n_, 'lat': lat, 'dec': dec, 'h': h, 'lam': lam, 'u': f15(u), 'v': f15(v),
                'sin_h': f15(sh)})
out['uv'] = cas

# ---------------------------------------------------------------- (2) nombres du cours
out['u_1km_106'] = f15(RF(1000)/RF(0.1065)/1000)                         # kλ
out['interfrange_1km_106_sec'] = f15(RF(0.1065)/RF(1000)*SEC)
out['bases'] = {str(n): n*(n - 1)/2 for n in (2, 3, 5, 8, 12, 27, 40)}
d3 = [RF(1), RF(0.5), sqrt(RF(1.25))]
out['trois_bmin_bmax'] = [f15(min(d3)), f15(max(d3))]
out['trois_res_100mm_sec'] = f15(RF(0.1)/(sqrt(RF(1.25))*1000)*SEC)
out['trois_echelle_100mm_sec'] = f15(RF(0.1)/RF(500)*SEC)
x = var('x')
xm = find_root((2*bessel_J(1, x)/x)^2 - 1/2, 1, 3)
fw = RF(2*xm)/RF(pi)
out['fwhm_airy'] = f15(fw)
out['primaire_25m_100mm_sec'] = f15(fw*RF(0.1)/25*SEC)
out['primaire_25m_210mm_min'] = f15(fw*RF(0.21)/25*SEC/60)
# Y : bras à 120°, R = Bₘₐₓ/√3 ; distance des bouts de deux bras = R √3 = Bₘₐₓ ; antennes r_k = R (k/9)^1,5
y = {}
for cfg, bmax in (('y_d', 1.03), ('y_c', 3.4), ('y_b', 11.1), ('y_a', 36.4)):
    R = RF(bmax)/sqrt(RF(3))
    pts = []
    for az in (0, 120, 240):
        a = RF(az)*RF(pi)/180
        for k in range(1, 10):
            r = R*(RF(k)/9)^RF(1.5)
            pts.append((r*sin(a), r*cos(a)))
    ds = [sqrt((pts[i][0] - pts[j][0])^2 + (pts[i][1] - pts[j][1])^2) for i in range(27) for j in range(i + 1, 27)]
    y[cfg] = {'bmin': f15(min(ds)), 'bmax': f15(max(ds)), 'n': len(ds),
              'res_210mm_sec': f15(RF(0.21)/(max(ds)*1000)*SEC), 'echelle_210mm_sec': f15(RF(0.21)/(min(ds)*1000)*SEC)}
out['y'] = y
# VLA (plus grandes distances du NRAO) à 21 cm, et VLBI : λ = 1,3 mm sur le diamètre de la Terre (12 742 km)
out['vla_a_210mm_sec'] = f15(RF(0.21)/RF(36400)*SEC)
out['vla_d_210mm_sec'] = f15(RF(0.21)/RF(1030)*SEC)
out['vlbi_1300um_terre_microsec'] = f15(RF(0.0013)/RF(12742e3)*SEC*1e6)
out['vlbi_36mm_8000km_mas'] = f15(RF(0.036)/RF(8000e3)*SEC*1000)
out['jour_sideral_deg_h'] = f15(RF(360)/(RF(86164.0905)/3600))

# ---------------------------------------------------------------- (3) dirty beam par somme directe
NG = 128; C0 = NG//2
def cases(antennes, lat, dec, hs, lam, champ):
    du = 1/(RF(champ)/SEC)/1000                                   # kλ
    p_ = RF(lat)*RF(pi)/180; d_ = RF(dec)*RF(pi)/180
    occ = {}
    for t in hs:
        Ht = RF(t)*15*RF(pi)/180
        if sin(p_)*sin(d_) + cos(p_)*cos(d_)*cos(Ht) <= 0:
            continue
        for i in range(len(antennes)):
            for j in range(i + 1, len(antennes)):
                e_ = RF(antennes[j][0] - antennes[i][0]); n_ = RF(antennes[j][1] - antennes[i][1])
                X_, Y_, Z_ = -sin(p_)*n_, e_, cos(p_)*n_
                u = (sin(Ht)*X_ + cos(Ht)*Y_)*1000/RF(lam)
                v = (-sin(d_)*cos(Ht)*X_ + sin(d_)*sin(Ht)*Y_ + cos(d_)*Z_)*1000/RF(lam)
                q = floor(u/du + RF(0.5)); p = floor(v/du + RF(0.5))
                if abs(q) < C0 and abs(p) < C0:
                    occ[(p, q)] = occ.get((p, q), 0) + 1
                    occ[(-p, -q)] = occ.get((-p, -q), 0) + 1
    return occ
def faisceau_direct(occ, pixels):
    sw = sum(occ.values())
    return [f15(sum(w*cos(2*RF(pi)*(q*xx + p*yy)/NG) for (p, q), w in occ.items())/sw) for (yy, xx) in pixels]
TROIS = [(1.0, 0.0), (0.0, 0.0), (0.0, 0.5)]
PIX = [(0, 0), (0, 5), (3, -7), (10, 10), (-20, 13), (40, -33), (63, 1)]
occ0 = cases(TROIS, 45, 45, [0], 100, 100)
hs8 = [-4 + 8*k/80 for k in range(81)]
occ8 = cases(TROIS, 45, 45, hs8, 100, 100)
out['faisceau'] = {'pixels': PIX,
                   'instantane': faisceau_direct(occ0, PIX), 'cases_instantane': sorted([[int(p), int(q), int(w)] for (p, q), w in occ0.items()]),
                   'huit_heures': faisceau_direct(occ8, PIX), 'n_cases_8h': len(occ8), 'somme_8h': int(sum(occ8.values()))}
# pondération robuste : n/(1 + n f²), f² = (5·10^(−R))²/(Σn²/Σn) ; limites R → −∞ (uniforme) et R → +∞ (naturelle)
nn = [1, 2, 5, 9]
s1 = sum(nn); s2 = sum(k^2 for k in nn)
Rv = var('Rv')
w = [k/(1 + k*(5*10^(-Rv))^2/(s2/s1)) for k in nn]
out['briggs'] = {'n': nn, 'R0': [f15(t.subs(Rv=0)) for t in w], 'Rm2': [f15(t.subs(Rv=-2)) for t in w],
                 'Rp2': [f15(t.subs(Rv=2)) for t in w]}
# limites : rapports au poids de la première case → 1 (uniforme) et → n (naturelle)
out['briggs_limite_uniforme'] = [f15(limit(t/w[0], Rv=-oo)) for t in w]
out['briggs_limite_naturelle'] = [f15(limit(t/w[0], Rv=oo)) for t in w]

# ---------------------------------------------------------------- (4) optique de Fourier
fr = []
for (fu, fv, champ) in [(4, 0, 100), (0, 4, 100), (3, 3, 100), (-5, 12, 250), (1, 0, 3000)]:
    f = sqrt(RF(fu^2 + fv^2))
    ang = RF(atan2(fv, fu))*180/RF(pi) + 90
    ang = ang - 180*floor(ang/180)                                 # dans [0, 180[
    fr.append({'fu': fu, 'fv': fv, 'champ': champ, 'periode': f15(RF(champ)/f), 'orientation': f15(ang)})
out['franges'] = fr
out['ping_pong_5'] = 5*4/2
with open(SORTIE, 'w') as fo:
    json.dump(out, fo, indent=1, default=float)
print('uv :', len(cas), 'cas ; faisceau :', out['faisceau']['instantane'][:3], '; FWHM Airy', out['fwhm_airy'])

# Vérification SageMath du montage « bricoler » de l'animation « Synthèse d'ouverture » (optique de Fourier à
# bricoler, code propre à Coupole).  Recalcule ici, sans le code de Coupole ni FFT :
#  (1) sur une petite grille 8 × 8 en arithmétique EXACTE (corps cyclotomique Q(ζ₈)), avec les conventions de
#      l'animation (fréquence nulle au centre, x de −n/2 à n/2 − 1) : Parseval Σ I² = Σ |V|²/n², symétrie
#      hermitienne V(−f) = V(f)* d'une image réelle (indice symétrique (n − i) mod n), aller-retour exact
#      TF⁻¹(TF(I)) = I, et la règle du pinceau (module posé, phase gardée, symétrique conjugué) qui garde l'image
#      réelle ;
#  (2) sur la grille de l'animation (n = 256), par des sommes de Fourier directes : la fente (noyau de Dirichlet, le
#      « sinus cardinal » discret, zéros tous les n/a), la double fente (× |2 cos(π f d/n)|), le réseau (pics tous les
#      n/p, rien ailleurs), le disque (comparé à la tache d'Airy 2 J₁(z)/z), l'anneau fin (comparé à J₀), la
#      sinusoïde (trois pics), et l'énergie Σ I² de chaque forme ;
#  (3) les premiers zéros de J₁ et J₀.
# Usage : sage outils/verif_anim/bricolage_verif.sage   (écrit tests/bricolage_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'bricolage_sage.json'))
RF = RealField(100)
def f15(x):
    return float('%.15g' % float(x))
out = {'sage': VERSION_SAGE}

# ---------------------------------------------------------------- (1) grille 8 × 8 exacte
n = 8
K.<z> = CyclotomicField(n)                    # z = e^(2iπ/8)
c = n // 2
def tfd(img, signe):
    """Σ img(a, b) z^(signe (p a + q b)) sur les indices centrés (ligne = y, colonne = x)."""
    return [[sum(img[i][j]*z^(signe*((pi_ - c)*(i - c) + (qj - c)*(j - c))) for i in range(n) for j in range(n))
             for qj in range(n)] for pi_ in range(n)]
set_random_seed(2026)
I8 = [[ZZ.random_element(-5, 10) for j in range(n)] for i in range(n)]
V8 = tfd(I8, -1)
conj = lambda w: w.conjugate()
energie_i = sum(I8[i][j]^2 for i in range(n) for j in range(n))
energie_v = sum(V8[i][j]*conj(V8[i][j]) for i in range(n) for j in range(n))/n^2
out['petit'] = {'n': n, 'image': I8, 'energie': int(energie_i),
                'parseval_exact': bool(energie_v == energie_i),
                'hermitien_exact': all(V8[(n - i) % n][(n - j) % n] == conj(V8[i][j]) for i in range(n) for j in range(n)),
                'aller_retour_exact': all(tfd(V8, +1)[i][j]/n^2 == I8[i][j] for i in range(n) for j in range(n))}
# règle du pinceau : module A posé en (i, j) en gardant la phase, conjugué au symétrique, case propre réelle
Wq = [[QQbar(V8[i][j]) for j in range(n)] for i in range(n)]
A = 7
for (i, j) in [(c + 1, c + 2), (c - 3, c), (0, c), (c, c), (0, 0)]:
    mi, mj = (n - i) % n, (n - j) % n
    w_ = Wq[i][j]
    if (mi, mj) == (i, j):
        nv = QQbar(-A) if w_.real() < 0 else QQbar(A)      # case propre symétrique : réelle (signe gardé)
    else:
        a_ = w_.abs()
        nv = w_*A/a_ if a_ != 0 else QQbar(A)           # module A, phase gardée
    Wq[i][j] = nv
    Wq[mi][mj] = nv.conjugate()
zq = QQbar(z)
inv = [[sum(Wq[p][q]*zq^(((p - c)*(i - c) + (q - c)*(j - c))) for p in range(n) for q in range(n))/n^2
        for j in range(n)] for i in range(n)]
out['petit']['pinceau_image_reelle'] = all(inv[i][j].imag() == 0 for i in range(n) for j in range(n))
out['petit']['pinceau_modules'] = all(Wq[i][j].abs() == A for (i, j) in [(c + 1, c + 2), (c - 3, c), (0, c), (c, c), (0, 0)])
assert out['petit']['parseval_exact'] and out['petit']['hermitien_exact'] and out['petit']['aller_retour_exact']
assert out['petit']['pinceau_image_reelle'] and out['petit']['pinceau_modules']

# ---------------------------------------------------------------- (2) les formes sur la grille de l'animation
N = 256
C = N // 2
L = N // 4                                    # longueur des fentes
def dirichlet(f, a):
    """|Σ_{x=−a/2}^{a/2−1} e^(−2iπ f x/N)| = |sin(π f a/N) / sin(π f/N)| (a si f = 0)."""
    if f % N == 0:
        return RF(a)
    return abs(sin(RF(pi)*f*a/N)/sin(RF(pi)*f/N))
def somme_directe_1d(xs, f):
    """|Σ_x e^(−2iπ f x/N)| calculée terme à terme."""
    s = sum(exp(-2*I*RF(pi)*f*x/N) for x in xs)
    return abs(CC(s))
FS = [0, 1, 5, 13, 25, 26, 51, 77, 100, 128]
a = 10
xs_fente = list(range(-a//2, a//2))
fente = []
for f in FS:
    d = RF(L)*dirichlet(f, a)
    fente.append({'f': f, 'module': f15(d), 'direct': f15(RF(L)*somme_directe_1d(xs_fente, f)),
                  'sinc_continu': f15(RF(L)*a*(1 if f == 0 else sin(RF(pi)*f*a/N)/(RF(pi)*f*a/N)))})
fv_fente = [{'fv': g, 'module': f15(a*dirichlet(g, L))} for g in (0, 1, 2, 4, 6, 8, 12)]
out['fente'] = {'a': a, 'longueur': L, 'u': fente, 'v': fv_fente, 'energie': a*L, 'premier_zero': f15(RF(N)/a)}
d = 40
xs_double = [x for x in range(-C, C) if (-a/2 <= x - d/2 < a/2) or (-a/2 <= x + d/2 < a/2)]
double = []
for f in FS + [3, 6, 7]:
    m = RF(L)*dirichlet(f, a)*abs(2*cos(RF(pi)*f*d/N))
    double.append({'f': f, 'module': f15(m), 'direct': f15(RF(L)*somme_directe_1d(xs_double, f))})
out['double_fente'] = {'a': a, 'd': d, 'u': double, 'energie': len(xs_double)*L, 'interfrange': f15(RF(N)/d)}
p, ar = 16, 8
# réseau sur toute la grille : bandes (x mod p) < a ; V(f, 0) = N Σ_x e^(−2iπ f x/N), nul hors des multiples de N/p
xs_reseau = [x for x in range(-C, C) if (x % p) < ar]
reseau = []
for f in [0, 1, 8, 15, 16, 17, 32, 48, 64, 80, 96, 112, 128]:
    reseau.append({'f': f, 'module': f15(N*somme_directe_1d(xs_reseau, f))})
out['reseau'] = {'a': ar, 'p': p, 'u': reseau, 'energie': len(xs_reseau)*N, 'pas_des_pics': N//p,
                 'nul_hors_axe': True}      # l'image ne dépend pas de y : V(f, fv) = 0 pour fv ≠ 0 (somme sur y nulle)
# disque de rayon R : V(f, 0) = Σ_{x²+y²≤R²} cos(2π f x/N) (image symétrique : réel) ; Airy de même aire
R = 20
pix = [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if x*x + y*y <= R*R]
npix = len(pix)
compte = {}
for (x, y) in pix:
    compte[x] = compte.get(x, 0) + 1
def profil(compte, f):
    return sum(k*cos(2*RF(pi)*f*x/N) for x, k in compte.items())
Req = sqrt(RF(npix)/RF(pi))                   # rayon du disque continu de même aire
disque = []
for f in range(0, 41):
    zz = 2*RF(pi)*Req*f/N
    airy_ = RF(npix)*(1 if f == 0 else 2*bessel_J(1, zz)/zz)
    disque.append({'f': f, 'module': f15(profil(compte, f)), 'airy': f15(airy_)})
def premier_zero(compte, f0, f1):
    return find_root(lambda t: profil(compte, t), f0, f1)
xb = var('xb')
j1 = find_root(bessel_J(1, xb), 3, 4.5)
j0 = find_root(bessel_J(0, xb), 2, 3)
out['j1_zero'] = f15(j1)
out['j0_zero'] = f15(j0)
fz = premier_zero(compte, 6, 9.5)
out['disque'] = {'R': R, 'pixels': npix, 'u': disque, 'energie': npix, 'premier_zero': f15(fz),
                 'premier_zero_airy_R': f15(j1*N/(2*RF(pi)*R))}
# anneau : rayon extérieur R, épaisseur 2 (R − 2)² < r² ≤ R²
pixa = [(x, y) for x in range(-R, R + 1) for y in range(-R, R + 1) if (R - 2)^2 < x*x + y*y <= R*R]
compte_a = {}
for (x, y) in pixa:
    compte_a[x] = compte_a.get(x, 0) + 1
anneau = [{'f': f, 'module': f15(profil(compte_a, f))} for f in range(0, 21)]
fza = find_root(lambda t: profil(compte_a, t), 3, 7)
out['anneau'] = {'R': R, 'pixels': len(pixa), 'u': anneau, 'energie': len(pixa), 'premier_zero': f15(fza),
                 'premier_zero_j0_R': f15(j0*N/(2*RF(pi)*R)), 'premier_zero_j0_rmoyen': f15(j0*N/(2*RF(pi)*(R - 1)))}
# sinusoïde ½ + ½ cos(2π x/p), p | N : V(0) = N²/2, V(±N/p, 0) = N²/4, rien d'autre ; Σ I² = N² (1/4 + 1/8)
ps = 32
out['sinusoide'] = {'p': ps, 'centre': N^2/2, 'pic': N^2/4, 'f_pic': N//ps, 'energie': N^2*(QQ(1)/4 + QQ(1)/8)}
# vérification exacte de la sinusoïde sur une ligne (somme cyclotomique) : Σ_x (½ + ½ cos) e^(−2iπ f x/N)
KN.<w> = CyclotomicField(N)
lig = lambda f: sum((QQ(1)/2 + (w^(x*N//ps) + w^(-x*N//ps))/4)*w^(-f*x) for x in range(-C, C))
out['sinusoide']['ligne_exacte'] = [str(lig(f)) for f in (0, N//ps, 1, 2*N//ps)]
assert out['sinusoide']['ligne_exacte'] == [str(N/2), str(N/4), '0', '0']
with open(SORTIE, 'w') as fo:
    json.dump(out, fo, indent=1, default=float)
print('petit : exact', out['petit']['parseval_exact'], out['petit']['hermitien_exact'], out['petit']['aller_retour_exact'],
      out['petit']['pinceau_image_reelle'], '; disque : zéro', out['disque']['premier_zero'], 'Airy',
      out['disque']['premier_zero_airy_R'], '; anneau :', out['anneau']['premier_zero'], out['anneau']['premier_zero_j0_R'])

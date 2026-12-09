# Vérification SageMath de l'animation « Ondes gravitationnelles : le chirp » (code propre à Coupole).  Recalcule ici,
# sans le code de Coupole :
#  (1) la loi du chirp à l'ordre quadrupolaire, en symbolique : de ḟ = (96/5) π^(8/3) (G𝓜/c³)^(5/3) f^(11/3)
#      (PRL 116, 061102, éq. 1), intégration exacte → temps restant τ(f), réciproque f(τ) (exposant −3/8), phase
#      Φ(τ) = −2 (τ/(5 G𝓜/c³))^(5/8) (dΦ/dt = 2π f), nombre de cycles entre f₁ et f₂ (intégrale de f dt), amplitude
#      h ∝ (π f)^(2/3) → h ∝ τ^(−1/4) ;
#  (2) les valeurs des deux événements avec les paramètres publiés : GW150914 (PRL 116, 061102 et 241102 : 𝓜 = 30,4 M☉
#      vue par le détecteur, 70,6 M☉ en tout, 410 Mpc) — cycles et durée de 35 à 150 Hz (publié : « environ 8 cycles en
#      0,2 s »), séparation à 75 Hz d'orbite (publié : ≃ 350 km), masse de chirp de 36 et 29 M☉ (publié : ≃ 30 M☉),
#      amplitude de face à 150 Hz ; GW170817 (PRL 119, 161101 : 𝓜 = 1,1977 M☉, 2,74 M☉, 40 Mpc) — temps restant
#      depuis 24 Hz (publié : ≈ 100 s) et cycles dans la bande ;
#  (3) dernière orbite stable, rayons de Schwarzschild, durée et cycles dans la bande 30 Hz – 2 kHz pour des cas libres.
# Usage : sage outils/verif_anim/chirp_verif.sage   (écrit tests/chirp_sage.json)
import json, os
from sage.version import version as VERSION_SAGE
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'chirp_sage.json'))
R = RealField(100)
out = {'sage': VERSION_SAGE}

GM_SOLEIL = R('1.3271244e20')          # m³ s⁻² (UAI 2015 B3)
C = R(299792458)
PC = R('3.0856775814913673e16')        # m (UAI 2015 B2)
T_SOLEIL = GM_SOLEIL / C ** 3
L_SOLEIL = GM_SOLEIL / C ** 2
BANDE = (R(30), R(2048))
out['t_soleil'] = float(T_SOLEIL)

# ---------------------------------------------------------------- (1) loi du chirp, symbolique
f, f1, f2, T, t, tau = var('f f1 f2 T t tau', domain='positive')   # T = G𝓜/c³ (s)
fdot = 96 / 5 * pi ** (QQ(8) / 3) * T ** (QQ(5) / 3) * f ** (QQ(11) / 3)
tau_f = integrate(1 / fdot, f, f, oo)                           # temps restant : ∫_f^∞ df/ḟ
f_formule = (5 / (256 * tau)) ** (QQ(3) / 8) * T ** (-QQ(5) / 8) / pi    # réciproque utilisée par Coupole
assume(f2 - f1 > 0)
ncyc = integrate(f / fdot, f, f1, f2)                            # cycles : ∫ f dt = ∫ f/ḟ df
phi = -2 * (tau / (5 * T)) ** (QQ(5) / 8)
def nul(e):
    return bool(e.canonicalize_radical() == 0)
out['symbolique'] = {
    'tau_f': str(tau_f), 'cycles': str(ncyc.simplify_full()),
    'tau_f_egal_formule': nul(tau_f - 5 / 256 * T ** (-QQ(5) / 3) * (pi * f) ** (-QQ(8) / 3)),
    'f_tau_reciproque': nul(tau_f.subs(f=f_formule) - tau),
    'dphi_egal_2pi_f': nul(-diff(phi, tau) - 2 * pi * f_formule),
    'cycles_egal_formule': nul(ncyc - T ** (-QQ(5) / 3) * (f1 ** (-QQ(5) / 3) - f2 ** (-QQ(5) / 3)) / (32 * pi ** (QQ(8) / 3))),
    'exposant_f': str((diff(log(f_formule), tau) * tau).canonicalize_radical()),
    'exposant_h': str((diff(log(f_formule ** (QQ(2) / 3)), tau) * tau).canonicalize_radical()),
}

def T_de(mc):
    return T_SOLEIL * R(mc)
def tau_de_f(fr, mc):
    return R(5) / 256 * T_de(mc) ** R(-5 / 3) * (R(pi) * R(fr)) ** R(-8 / 3)
def f_de_tau(ta, mc):
    return (R(5) / (256 * R(ta))) ** R(3 / 8) * T_de(mc) ** R(-5 / 8) / R(pi)
def cycles(fa, fb, mc):
    return R(ncyc.subs(f1=R(fa), f2=R(fb), T=T_de(mc)))
def amplitude(fr, mc, d_mpc):
    return 4 * (L_SOLEIL * R(mc)) ** R(5 / 3) * (R(pi) * R(fr) / C) ** R(2 / 3) / (R(d_mpc) * 10 ** 6 * PC)
def separation_km(fr, m_tot):
    return (GM_SOLEIL * R(m_tot) / (R(pi) * R(fr)) ** 2) ** R(1 / 3) / 1000
def f_isco(m_tot):
    return 1 / (R(6) ** R(3 / 2) * R(pi) * T_SOLEIL * R(m_tot))
def masse_chirp(m1, m2):
    m1, m2 = R(m1), R(m2)
    return (m1 * m2) ** R(3 / 5) / (m1 + m2) ** R(1 / 5)
def dans_la_bande(mc, m_tot):
    fi = min(f_isco(m_tot), BANDE[1])
    if fi <= BANDE[0]:
        return R(0), R(0)
    return tau_de_f(BANDE[0], mc) - tau_de_f(fi, mc), cycles(BANDE[0], fi, mc)

# ---------------------------------------------------------------- (2) les deux événements
EV = {'gw150914': (R('30.4'), R('70.6'), R(410)), 'gw170817': (R('1.1977'), R('2.74') * R('1.008'), R(40))}
ev = {}
for k, (mc, mt, d) in EV.items():
    db, nb = dans_la_bande(mc, mt)
    ev[k] = {'mc': float(mc), 'm_tot': float(mt), 'd': float(d), 'f_isco': float(f_isco(mt)),
             'a_isco_km': float(separation_km(f_isco(mt), mt)), 'bande_duree': float(db), 'bande_cycles': float(nb),
             'h_isco': float(amplitude(f_isco(mt), mc, d))}
mc, mt, d = EV['gw150914']
ev['gw150914'].update({
    'cycles_35_150': float(cycles(35, 150, mc)), 'publie_cycles_35_150': 8,
    'duree_35_150': float(tau_de_f(35, mc) - tau_de_f(150, mc)), 'publie_duree_35_150': 0.2,
    'a_150_km_70': float(separation_km(150, 70)), 'publie_a_75_orbite_km': 350,
    'mc_36_29': float(masse_chirp(36, 29)), 'publie_mc': 30, 'mc_35_8_29_1_source': float(masse_chirp('35.8', '29.1')),
    'h_150': float(amplitude(150, mc, d)), 'publie_h_max_mesure': 1.0e-21})
mc, mt, d = EV['gw170817']
ev['gw170817'].update({'tau_24': float(tau_de_f(24, mc)), 'publie_tau_24': 100, 'publie_cycles': 3000,
                       'cycles_24_isco': float(cycles(24, f_isco(mt), mc))})
out['evenements'] = ev

# ---------------------------------------------------------------- (3) points de contrôle
CAS = [(30.4, 70.6, 410, 30), (30.4, 70.6, 410, 50), (1.1977, 2.762, 40, 30), (1.1977, 2.762, 40, 300),
       (float(masse_chirp(10, 10)), 20, 100, 20), (float(masse_chirp(1.4, 1.4)), 2.8, 10, 100),
       (float(masse_chirp(80, 60)), 140, 2000, 10)]
cas = []
for mc, mt, d, fr in CAS:
    ta = tau_de_f(fr, mc)
    cas.append({'mc': mc, 'm_tot': mt, 'd': d, 'f': fr, 'tau': float(ta), 'f_retour': float(f_de_tau(ta, mc)),
                'fdot': float(fdot.subs(f=R(fr), T=T_de(mc))), 'phase': float(phi.subs(tau=ta, T=T_de(mc))),
                'h': float(amplitude(fr, mc, d)), 'a_km': float(separation_km(fr, mt)), 'f_isco': float(f_isco(mt)),
                'cycles_isco': float(cycles(fr, f_isco(mt), mc)) if fr < f_isco(mt) else 0.0,
                'bande': [float(x) for x in dans_la_bande(mc, mt)]})
out['cas'] = cas
out['mc'] = [[m1, m2, float(masse_chirp(m1, m2))] for m1, m2 in ((36, 29), (1.4, 1.4), (10, 1.4), (100, 1))]
out['rs_km'] = [[m, float(2 * L_SOLEIL * R(m) / 1000)] for m in (1, 2.762, 70.6)]
with open(SORTIE, 'w', encoding='utf-8') as fo:
    json.dump(out, fo, ensure_ascii=False, indent=1, default=lambda o: int(o) if o in ZZ else float(o))
print(json.dumps({k: out[k] for k in ('symbolique', 'evenements')}, indent=1, default=float))

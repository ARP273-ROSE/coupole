# Vérification SageMath du planificateur de nuit « Pluies de météores » (td/meteores.py et td/relief.py ; jumeaux
# td_meteores.ts et td_relief.ts de Coupole Web).  Recalcule ici, sans le code de Coupole, avec skyfield et JPL DE440s :
#   1. l'horizon de relief de Chamonix depuis les altitudes brutes du MNT (tests/relief_chamonix.json) :
#      max atan((z − z0 − 1,5 − 0,87 d²/2R)/d), en RealField(80) ;
#   2. pour deux nuits (Observatoire de Paris, horizon plat ; Chamonix, relief) : crépuscules (−0,8333°, −6°, −12°,
#      −18°) par bissection, lever et coucher de la Lune (bord supérieur, réfraction de Bennett, relief ; à plat aussi
#      par l'almanach de skyfield), radiant des Géminides interpolé en longitude solaire dans le tableau 6 de l'IMO,
#      instant où il sort du relief, heures utiles et nombre attendu sur la même grille de 5 min ;
#   3. le champ conseillé bloc par bloc (grille 50-70° × 5°, note et pénalités, champ tenu fixe en α, δ entre 48 et
#      72°), centres convertis par skyfield (from_altaz → radec ICRS) ;
#   4. heure par heure : radiant, ZHR, taux, Lune, champs LM de l'IMO à plus de 40° ;
#   5. magnitude limite : conversion des comptages (tableau 2 de l'IMO), valeur aberrante, moyenne pondérée.
# Usage (conteneur sagemath, fichiers d'entrée copiés à côté, comme meteores_verif_sage.py) :
#   DE440S=chemin/de440s.bsp sage -python planificateur_verif_sage.py     (écrit tests/meteores_planif_sage.json)
import json, os, math, datetime as dt
import numpy as np
from sage.all import RealField, pi, arctan
from sage.version import version as VERSION_SAGE
from skyfield.api import load, load_file, wgs84, Star
from skyfield import almanac
from skyfield.framelib import ecliptic_J2000_frame

R80 = RealField(80)
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
def chemin(*p):
    for base in (ICI, os.path.join(ICI, '..', '..')):
        x = os.path.join(base, *p)
        if os.path.exists(x): return x
    return os.path.join(ICI, os.path.basename(p[-1]))
SORTIE = os.environ.get('SORTIE', os.path.join(ICI, '..', '..', 'tests', 'meteores_planif_sage.json'))
REL = json.load(open(chemin('tests', 'relief_chamonix.json')))
LMD = json.load(open(chemin('coupole', 'modules', 'td', 'donnees', 'lm_imo.json')))
IMO = json.load(open(chemin('coupole', 'modules', 'td', 'donnees', 'meteores_imo.json')))
ts = load.timescale()
eph = load_file(os.environ.get('DE440S', 'de440s.bsp'))
terre, soleil, lune = eph['earth'], eph['sun'], eph['moon']
UTC = dt.timezone.utc
out = {'sage': VERSION_SAGE, 'ephemerides': 'JPL DE440s (skyfield %s)' % __import__('skyfield').__version__}

# ------------------------------------------------------------------------------------------- 1. relief de Chamonix
AZ = list(range(0, 360, 5))
DIST = [0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0]
RT = R80(6371000)
z0 = R80(REL['z0'])
H_REL, D_REL = [], []
for a in range(72):
    best, db = None, None
    for k, d in enumerate(DIST):
        dm = R80(d) * 1000
        ang = arctan((R80(REL['z'][a * 21 + k]) - z0 - R80(1.5) - (1 - R80(0.13)) * dm ** 2 / (2 * RT)) / dm) * 180 / R80(pi)
        if best is None or ang > best: best, db = ang, d
    H_REL.append(float(best)); D_REL.append(db)
def relief(az):
    az = float(az) % 360
    k = int(math.floor(az / 5)) % 72
    f = (az - 5 * math.floor(az / 5)) / 5
    return H_REL[k] * (1 - f) + H_REL[(k + 1) % 72] * f
out['relief'] = {'h': H_REL, 'd': D_REL, 'interp': {str(a): relief(a) for a in (2.5, 37.5, 181.0, 357.5)},
                 'max': max(zip(H_REL, AZ))}

# ------------------------------------------------------------------------------------------- outils
def bennett(h):
    h = max(float(h), -1.0)
    return max(1 / math.tan(math.radians(h + 7.31 / (h + 4.4))), 0) / 60
def vec(a, d):
    a, d = math.radians(a), math.radians(d)
    return np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)])
def sep(u, v): return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u, v))))))
def cap(c, p):
    n = np.cross(c, p); e = np.cross([0, 0, 1.0], c); e = e / np.linalg.norm(e); nn = np.cross(c, e); t = np.cross(n, c)
    return math.degrees(math.atan2(np.dot(t, nn), np.dot(t, e))) % 180
def lam_sol(t):
    lon = terre.at(t).observe(soleil).apparent().frame_latlon(ecliptic_J2000_frame)[1].degrees
    return float(lon) % 360
def wrap(x): return x - 360 * math.floor((x + 180) / 360)
def radiant(code, lam):
    """Interpolation linéaire en longitude solaire du tableau 6 (dates de l'année des tableaux, 0 h TU)."""
    p = [x for x in IMO['pluies'] if x['code'] == code][0]
    an = IMO['annee_tableaux']
    if not p['radiants']: return p['alpha'], p['delta']
    def lamd(mmjj):
        m, j = map(int, mmjj.split('-'))
        return lam_sol(ts.utc(an, m, j))
    l0 = lamd(p['debut'])
    u = lambda l: (l - l0 + 30) % 360 - 30
    pts = sorted((u(lamd(d)), a, de) for d, a, de in p['radiants'])
    a0 = pts[0][1]
    pts = [(x, a0 + wrap(a - a0), de) for x, a, de in pts]
    if len(pts) == 1: return pts[0][1] % 360, pts[0][2]
    x = u(lam)
    i = 0
    while i < len(pts) - 2 and x > pts[i + 1][0]: i += 1
    (x0, a0, d0), (x1, a1, d1) = pts[i], pts[i + 1]
    f = (x - x0) / (x1 - x0)
    return (a0 + f * (a1 - a0)) % 360, d0 + f * (d1 - d0)
def zhr_gem(lam):
    p = [x for x in IMO['pluies'] if x['code'] == 'GEM'][0]
    dl = wrap(lam - p['lambda_max'])
    tot = sum(c[0] for c in p['profil'])
    return p['zhr'] * sum(c[0] * 10 ** (-(c[1] if dl < 0 else c[2]) * abs(dl)) for c in p['profil']) / tot
def iso(t): return t.utc_datetime().strftime('%Y-%m-%dT%H:%M:%SZ')

# ------------------------------------------------------------------------------------------- 2-4. les nuits
CAS = [('paris', 'Observatoire de Paris', 48.8366, 2.336, 67.0, (2026, 12, 13), False, [], ['ANT', 'MON', 'HYD']),
       ('chamonix', 'Chamonix-Mont-Blanc', REL['lat'], REL['lon'], REL['z0'], (2026, 12, 13), True, [(200.0, 260.0)],
        ['ANT', 'MON', 'HYD', 'COM']),
       ('chamonix14', 'Chamonix-Mont-Blanc', REL['lat'], REL['lon'], REL['z0'], (2026, 12, 14), True, [], ['ANT', 'MON', 'HYD'])]
LM_SUPPOSEE = 6.2
out['nuits'] = []
for cle, nom, la, lo, alt, jour, avec_relief, eviter, autres in CAS:
    site = wgs84.latlon(float(la), float(lo), elevation_m=float(alt))
    obs = terre + site
    rel = relief if avec_relief else (lambda az: 0.0)
    t0 = dt.datetime(int(jour[0]), int(jour[1]), int(jour[2]), 12, tzinfo=UTC) - dt.timedelta(hours=float(lo) / 15.0)
    n = 289
    T = ts.from_datetimes([t0 + dt.timedelta(minutes=int(5 * k)) for k in range(n)])
    def h_soleil(t): return obs.at(t).observe(soleil).apparent().altaz()[0].degrees
    def lune_f(t):
        p = obs.at(t).observe(lune).apparent()
        al, az, d = p.altaz()
        r = rel(az.degrees)
        return al.degrees - (r - bennett(max(r, 0)) - math.degrees(math.asin(1737.4 / d.km))), az.degrees
    def biss(f, ta, tb):
        fa = f(ta)
        for _ in range(40):
            tm = ts.tt_jd((ta.tt + tb.tt) / 2)
            fm = f(tm)
            if (fm > 0) == (fa > 0): ta, fa = tm, fm
            else: tb = tm
        return ts.tt_jd((ta.tt + tb.tt) / 2)
    hs = h_soleil(T)
    cre = {}
    for k, s in (('soleil', -0.8333), ('civil', -6.0), ('nautique', -12.0), ('astro', -18.0)):
        g = hs - s
        de = [i for i in range(1, n) if g[i - 1] > 0 >= g[i]]
        mo = [i for i in range(1, n) if g[i - 1] <= 0 < g[i]]
        f = lambda t, s=s: h_soleil(t) - s
        cre[k] = [iso(biss(f, T[de[0] - 1], T[de[0]])) if de else None, iso(biss(f, T[mo[-1] - 1], T[mo[-1]])) if mo else None]
    fl = np.array([lune_f(T[i])[0] for i in range(n)])
    ev = []
    for i in range(1, n):
        if (fl[i - 1] > 0) != (fl[i] > 0):
            t = biss(lambda t: lune_f(t)[0], T[i - 1], T[i])
            ev.append({'type': 'lever' if fl[i] > 0 else 'coucher', 't': iso(t), 'az': float(lune_f(t)[1])})
    alm = []
    if not avec_relief:
        tt, yy = almanac.find_discrete(T[0], T[-1], almanac.risings_and_settings(eph, lune, site))
        alm = [{'type': 'lever' if int(y) else 'coucher', 't': iso(t)} for t, y in zip(tt, yy)]
    # radiant (longitude solaire au milieu de la grille)
    lam_mid = lam_sol(T[n // 2])
    aG, dG = radiant('GEM', lam_mid)
    star = Star(ra_hours=aG / 15.0, dec_degrees=dG)
    al, az, _ = obs.at(T).observe(star).apparent().altaz()
    hR, azR = al.degrees, az.degrees
    hrel = np.array([rel(a) for a in azR])
    noir = hs < -12
    hlv = fl > 0
    lam0, lam1 = lam_sol(T[0]), lam_sol(T[-1])
    lamT = [lam0 + ((lam1 - lam0) % 360) * k / (n - 1) for k in range(n)]
    p = [x for x in IMO['pluies'] if x['code'] == 'GEM'][0]
    frac = obs.at(T[n // 2]).observe(lune).apparent().fraction_illuminated(soleil)
    Z = np.array([zhr_gem(l % 360) for l in lamT])
    taux = Z * np.sin(np.radians(np.clip(hR, 0, None))) / p['r'] ** (6.5 - LM_SUPPOSEE)
    utile = noir & (hR >= np.maximum(20, hrel)) & ((~hlv) | (frac <= 0.25))
    sortie = None
    if avec_relief:
        for i in range(1, n):
            if noir[i] and hR[i] >= hrel[i] and hR[i - 1] < hrel[i - 1]:
                def g(t):
                    a_, z_, _ = obs.at(t).observe(star).apparent().altaz()
                    return a_.degrees - rel(z_.degrees)
                sortie = iso(biss(g, T[i - 1], T[i]))
                break
    # 3. champs bloc par bloc
    vG = vec(aG, dG)
    W = [vec(*radiant(c, lam_mid)) for c in autres]
    dark = [i for i in range(n) if noir[i]]
    idx = list(range(dark[0], dark[-1] + 1, 2))
    ok = hR >= np.maximum(20, hrel)
    alts = [50 + 2.5 * k for k in range(9)]
    azs = [5 * k for k in range(72)]
    blocs = []
    q = 0
    while q < len(idx):
        i = idx[q]
        if not ok[i]: q += 1; continue
        o = obs.at(T[i])
        A = np.repeat(alts, 72); Zc = np.tile(azs, 9)
        pos = o.from_altaz(alt_degrees=A.astype(float), az_degrees=Zc.astype(float))
        ra, de, _ = pos.radec()
        ul = None
        if hlv[i]:
            ra_l, de_l, _ = obs.at(T[i]).observe(lune).apparent().radec()
            pl = o.from_altaz(alt_degrees=float(obs.at(T[i]).observe(lune).apparent().altaz()[0].degrees),
                              az_degrees=float(obs.at(T[i]).observe(lune).apparent().altaz()[1].degrees))
            r_, d_, _ = pl.radec()
            ul = vec(r_._degrees, d_.degrees)
        best, bu = None, None
        for k in range(len(A)):
            u = vec(ra._degrees[k], de.degrees[k])
            d = sep(u, vG)
            if not (30 <= d <= 40): continue
            s = -abs(A[k] - 60) - 1.5 * abs(d - 35)
            if any((Zc[k] - a1) % 360 <= (a2 - a1) % 360 for a1, a2 in eviter): s -= 12
            s -= 0.5 * max(0, rel(Zc[k]) - 10)
            for w in W:
                sw = sep(u, w)
                dc = abs(cap(u, vG) - cap(u, w)); dc = min(dc, 180 - dc)
                if sw < 60 and dc < 15: s -= 15 - dc
                if sw < 20: s -= 2 * (20 - sw)
            if ul is not None: s -= 0.3 * max(0, 90 - sep(u, ul))
            if best is None or s > best: best, bu = s, u
        if bu is None: q += 1; continue
        a_, d_ = math.degrees(math.atan2(bu[1], bu[0])) % 360, math.degrees(math.asin(bu[2]))
        st = Star(ra_hours=a_ / 15.0, dec_degrees=d_)
        hC, azC, _ = obs.at(T).observe(st).apparent().altaz()
        hC, azC = hC.degrees, azC.degrees
        r = q
        while r + 1 < len(idx) and 48 <= hC[idx[r + 1]] <= 72 and ok[idx[r + 1]] and (r + 1 - q) * 2 * 300 < 12 * 3600: r += 1
        if r == q: r = min(q + 1, len(idx) - 1)
        j = idx[r]
        blocs.append({'i': i, 'j': j, 'debut': iso(T[i]), 'fin': iso(T[j]), 'alpha': a_, 'delta': d_,
                      'az0': float(azC[i]), 'h0': float(hC[i]), 'az1': float(azC[j]), 'h1': float(hC[j]),
                      'sep_radiant': sep(bu, vG), 'note': float(best)})
        q = r + 1
    # 4. heure par heure (heures pleines TU de la nuit noire)
    centres = {c['n']: vec(*c['centre']) for c in LMD['champs']}
    hor = []
    ta, tb = T[dark[0]].utc_datetime(), T[dark[-1]].utc_datetime()
    t = ta.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=int(1))
    while t <= tb:
        tt_ = ts.from_datetime(t)
        a1, z1, _ = obs.at(tt_).observe(star).apparent().altaz()
        la_, lz_, _ = obs.at(tt_).observe(lune).apparent().altaz()
        lamh = lam_sol(tt_)
        zz = zhr_gem(lamh)
        vis = []
        for nn, v in centres.items():
            if nn == 14 and LM_SUPPOSEE > 6: continue
            r_, d_ = math.degrees(math.atan2(v[1], v[0])) % 360, math.degrees(math.asin(v[2]))
            hc = obs.at(tt_).observe(Star(ra_hours=r_ / 15, dec_degrees=d_)).apparent().altaz()[0].degrees
            if hc > 40: vis.append(nn)
        hor.append({'t': t.strftime('%Y-%m-%dT%H:%M:%SZ'), 'h': a1.degrees, 'az': z1.degrees, 'zhr': zz,
                    'taux': zz * math.sin(math.radians(max(a1.degrees, 0))) / p['r'] ** (6.5 - LM_SUPPOSEE),
                    'relief': rel(z1.degrees), 'lune_h': la_.degrees, 'lune_az': lz_.degrees, 'champs_lm': vis})
        t += dt.timedelta(hours=int(1))
    out['nuits'].append({'cle': cle, 'nom': nom, 'site': [la, lo, alt], 'jour': '%d-%02d-%02d' % jour,
                         'relief': avec_relief, 'eviter': eviter, 'autres': autres, 'lm': LM_SUPPOSEE,
                         'crepuscules': cre, 'lune': ev, 'lune_almanach': alm, 'lune_frac': float(frac),
                         'radiant': [aG, dG], 'lambda_milieu': lam_mid, 'sortie_relief': sortie,
                         'heures_utiles': float(utile.sum()) * 5 / 60, 'attendu': float((taux * utile).sum()) * 5 / 60,
                         'blocs': blocs, 'horaire': hor})

# ------------------------------------------------------------------------------------------- 5. magnitude limite
T2 = LMD['tables']
def lm(c, nn):
    t = [x for x in T2[str(c)] if x[0] <= nn]
    return R80(t[-1][1])
ex = [(2, 12), (17, 9), (18, 15)]
v = [lm(c, nn) for c, nn in ex]
out['lm'] = {'exemple': ex, 'valeurs': [float(x) for x in v], 'moyenne3': float(sum(v) / 3),
             'ecart17': float((v[0] + v[2]) / 2 - v[1]), 'retenue': float((v[0] + v[2]) / 2),
             'saut_2_4': float(lm(2, 5) - lm(2, 4)),
             'ponderee': float((R80(6.1) * 40 + R80(5.8) * 35) / 75),
             'trous': {'11:55': float(lm(11, 55)), '17:57': float(lm(17, 57)), '26:100': float(lm(26, 100))},
             'derniers': {c: T2[c][-1] for c in T2}}
# ------------------------------------------------------------------------------------------- 6. séance IMO
# Deux séances fictives à Chamonix : près du maximum des Géminides (14/12, intervalles de 15 min), puis loin du
# maximum (11/12, 1 h, coupure par la LM).  Repères : (heure TU, pause min, nuages %, LM, GEM, SPO, magnitudes GEM).
SEANCES = [
    ('pres_max', '2026-12-14', [('00:58', 0, 0, 6.1, 0, 0, {}), ('01:13', 2, 0, None, 21, 4, {1: 3, 2: 5.5, 3: 7.5, 4: 5}),
                               ('01:28', 0, 10, 6.0, 18, 3, {}), ('01:43', 0, 10, None, 25, 2, {}),
                               ('01:58', 3, 30, 5.8, 17, 5, {2: 4, 3: 8, 4: 5})]),
    ('loin_max', '2026-12-11', [('21:00', 0, 0, 6.3, 0, 0, {}), ('21:30', 5, 0, None, 4, 3, {}),
                               ('22:00', 0, 0, 6.1, 5, 2, {}), ('22:30', 0, 20, None, 6, 4, {}),
                               ('23:00', 0, 0, 5.4, 7, 3, {}), ('23:40', 7, 0, None, 9, 5, {})])]
site_c = wgs84.latlon(float(REL['lat']), float(REL['lon']), elevation_m=float(REL['z0']))
obs_c = terre + site_c
pg = [x for x in IMO['pluies'] if x['code'] == 'GEM'][0]
def instant(jour, hm):
    return dt.datetime.fromisoformat('%sT%s:00+00:00' % (jour, hm))
out['seances'] = []
for cle, jour, reps in SEANCES:
    R_ = [{'t': instant(jour, r[0]), 'pause': r[1], 'k': r[2] / 100.0, 'lm': r[3], 'gem': r[4], 'spo': r[5], 'mags': r[6]}
          for r in reps]
    lms = [(x['t'], x['lm']) for x in R_ if x['lm'] is not None]
    per, lm_cour = [], R_[0]['lm']
    for a, b in zip(R_, R_[1:]):
        per.append({'t0': a['t'], 't1': b['t'], 'pause': b['pause'], 'k': b['k'], 'lm': lm_cour if lm_cour is not None else b['lm'],
                    'gem': b['gem'], 'spo': b['spo'], 'mags': b['mags']})
        if b['lm'] is not None: lm_cour = b['lm']
    groupes, cour = [], []
    for x in per:
        if cour:
            lam0 = lam_sol(ts.from_datetime(cour[0]['t0']))
            lim = 15 if zhr_gem(lam0) >= 0.5 * pg['zhr'] else 60
            duree = (x['t1'] - cour[0]['t0']).total_seconds() / 60
            if duree > lim + 1e-6 or abs(x['lm'] - cour[0]['lm']) > 0.5:
                groupes.append(cour); cour = []
        cour.append(x)
    groupes.append(cour)
    res = []
    for g in groupes:
        t0, t1 = g[0]['t0'], g[-1]['t1']
        eff = [R80((x['t1'] - x['t0']).total_seconds()) / 3600 - R80(x['pause']) / 60 for x in g]
        te = sum(eff)
        k = sum(e * R80(x['k']) for e, x in zip(eff, g)) / te
        F = 1 / (1 - k)
        # LM pondérée par la durée (chaque valeur vaut jusqu'à la suivante, la première dès t0)
        tot, sm = R80(0), R80(0)
        for i, (t, v) in enumerate(lms):
            a = t0 if i == 0 else max(t0, t)
            b = t1 if i + 1 == len(lms) else min(t1, lms[i + 1][0])
            if b > a:
                w = R80((b - a).total_seconds()); tot += w; sm += w * R80(v)
        lmv = sm / tot
        tm = t0 + (t1 - t0) / 2
        lam = lam_sol(ts.from_datetime(tm))
        aG, dG = radiant('GEM', lam)
        h = obs_c.at(ts.from_datetime(tm)).observe(Star(ra_hours=aG / 15.0, dec_degrees=dG)).apparent().altaz()[0].degrees
        N = sum(x['gem'] for x in g)
        z = R80(N) * R80(pg['r']) ** (R80(6.5) - lmv) / (F * te * R80(math.sin(math.radians(h))))
        mags = {}
        for x in g:
            for m, v in x['mags'].items(): mags[m] = mags.get(m, 0) + v
        res.append({'debut': t0.strftime('%H:%M'), 'fin': t1.strftime('%H:%M'), 't_eff': float(te), 'k': float(k), 'f': float(F),
                    'lm': float(lmv), 'h': h, 'n_gem': N, 'n_spo': sum(x['spo'] for x in g), 'zhr': float(z),
                    'err': float(z / R80(N).sqrt()) if N else None, 'mags_total': float(sum(mags.values())) if mags else None})
    out['seances'].append({'cle': cle, 'jour': jour, 'reperes': [list(r[:6]) + [{str(k): v for k, v in r[6].items()}] for r in reps],
                           'intervalles': res})

# coins des champs : direction moyenne
out['centres_lm'] = {}
for c in LMD['champs']:
    s = sum(vec(*x) for x in c['coins_radec'])
    out['centres_lm'][str(c['n'])] = [math.degrees(math.atan2(s[1], s[0])) % 360, math.degrees(math.asin(s[2] / np.linalg.norm(s)))]
json.dump(out, open(SORTIE, 'w'), ensure_ascii=False, indent=1)
print('écrit', SORTIE)

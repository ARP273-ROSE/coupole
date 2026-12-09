"""Ondes gravitationnelles : le chirp.  Deux corps compacts spiralent l'un vers l'autre : la fréquence de l'onde et son
amplitude montent jusqu'à la fusion.  La forme de l'onde h(t), la loi f(τ) à l'ordre quadrupolaire comparée pour
GW150914 et GW170817 avec la bande des détecteurs LIGO et Virgo, et l'orbite à l'échelle.  Calculs : ``chirp.py``."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt

from ....core.i18n import tr
from .. import chirp as C
from .. import dessin
from ..base import Animation, nombre
from ..graphe import Axes
from .microlentille import EXPOSANTS, sci
from .spectrographe import axes_egales

DUREE = 8.0           # secondes réelles pour la montée, de f₀ à la dernière orbite stable, à la vitesse ×1
ATTENTE = 0.15        # temps réduit passé à l'arrêt après la fin, avant de recommencer
N_ONDE = 3000         # points de la forme d'onde
CYCLES_DESSINABLES = 80
F_MIN_PISTE = 10.0    # Hz


def chiffres(x: float, n: int = 3) -> str:
    """x avec n chiffres significatifs (au moins aucune décimale)."""
    if x <= 0.0 or not math.isfinite(x):
        return nombre(x, 0)
    return nombre(x, max(0, n - 1 - math.floor(math.log10(x))))


class Chirp(Animation):
    ID = 'gwchirp'
    LECTURE_AU_DEPART = True

    def construire(self):
        self.systeme = self.choix('systeme', [('anim_gwchirp_s_' + k, k) for k in C.ORDRE], 'gw150914')
        self.m1 = self.curseur('m1', 1.0, 100.0, 36.0, dec=1, unite='M☉', log=True)
        self.m2 = self.curseur('m2', 1.0, 100.0, 29.0, dec=1, unite='M☉', log=True)
        self.distance = self.curseur('distance', 1.0, 3000.0, 410.0, dec=0, unite='Mpc', log=True)
        self.f0 = self.curseur('f0', 10.0, 100.0, 30.0, dec=1, unite='Hz', log=True)
        self.x = 0.0
        self._cle_onde = None
        self._onde = []
        self._reglages_utiles()

    def _reglages_utiles(self):
        """Masses et distance réglables seulement pour un système libre (sinon celles de l'événement publié)."""
        libre = self.systeme.currentData() == 'libre'
        self.montrer([(w, libre) for w in (self.m1, self.m2, self.distance)])

    def reglage_change(self):
        if hasattr(self, 'f0'):
            self._reglages_utiles()
        super().reglage_change()

    def etat_initial(self):
        self.x = 0.0

    def avancer(self, dt):
        x = self.x + dt / DUREE
        self.x = 0.0 if x > 1.0 + ATTENTE else x

    # ------------------------------------------------------------ calculs
    def params(self) -> dict:
        return C.systeme(self.systeme.currentData(), self.m1.value(), self.m2.value(), self.distance.value())

    def masses(self) -> tuple:
        """(m₁, m₂) dessinées : celles du réglage libre ; pour GW150914, rapport des masses publiées ; pour
        GW170817, masses égales (hypothèse : seules leurs plages sont publiées)."""
        k = self.systeme.currentData()
        P = self.params()
        if k == 'libre':
            return self.m1.value(), self.m2.value()
        e = C.EVENEMENTS[k]
        if e['m1'] is None:
            return P['m_tot'] / 2.0, P['m_tot'] / 2.0
        return P['m_tot'] * e['m1'] / (e['m1'] + e['m2']), P['m_tot'] * e['m2'] / (e['m1'] + e['m2'])

    def etat(self) -> dict:
        P = self.params()
        return C.etat(P['mc'], P['m_tot'], P['d'], self.f0.value(), min(1.0, self.x))

    def onde(self) -> list:
        P = self.params()
        cle = (P['mc'], P['m_tot'], P['d'], self.f0.value())
        if cle != self._cle_onde:
            self._cle_onde, self._onde = cle, C.forme_onde(P['mc'], P['m_tot'], P['d'], self.f0.value(), N_ONDE)
        return self._onde

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        k = self.systeme.currentData()
        P = self.params()
        E = self.etat()
        m1, m2 = self.masses()
        if k == 'libre':
            mc = tr('anim_gwchirp_mc_libre', mc=chiffres(P['mc'], 4), m1=nombre(m1, 1), m2=nombre(m2, 1))
        else:
            mc = tr('anim_gwchirp_mc_evenement', mc=chiffres(P['mc'], 4), ms=chiffres(C.EVENEMENTS[k]['mc_source'], 4),
                    z=nombre(P['z'], 3))
        fi = C.f_isco(P['m_tot'])
        duree, n_bande = C.dans_la_bande(P['mc'], P['m_tot'])
        bande = tr('anim_gwchirp_bande', d=chiffres(duree, 3), n=nombre(n_bande, 1 if n_bande < 100 else 0))
        if k == 'gw150914':
            pub = tr('anim_gwchirp_pub_gw150914', n=nombre(C.cycles(35.0, 150.0, P['mc']), 1),
                     d=nombre(C.tau_de_f(35.0, P['mc']) - C.tau_de_f(150.0, P['mc']), 2), f=chiffres(fi, 3))
        elif k == 'gw170817':
            pub = tr('anim_gwchirp_pub_gw170817', d=nombre(C.tau_de_f(24.0, P['mc']), 1),
                     n=nombre(C.cycles(24.0, fi, P['mc']), 0))
        else:
            pub = tr('anim_gwchirp_pub_libre')
        isco = tr('anim_gwchirp_isco', f=chiffres(fi, 3), a=chiffres(C.separation_km(fi, P['m_tot']), 3))
        if E['possible']:
            rs = C.rayon_schwarzschild_km(P['m_tot'])
            maintenant = tr('anim_gwchirp_maintenant', t=chiffres(E['tau'] - E['tau_isco'], 3), f=chiffres(E['f'], 3),
                            fd=chiffres(E['fdot'], 3))
            h = tr('anim_gwchirp_h', h=sci(E['h'], 2), dl=sci(E['h'] * C.BRAS_LIGO, 1))
            a = tr('anim_gwchirp_a', a=chiffres(E['a'], 3), r=nombre(E['a'] / rs, 1))
            restants = tr('anim_gwchirp_cycles', n=nombre(E['cycles'], 1 if E['cycles'] < 100 else 0),
                          N=nombre(E['cycles_total'], 1 if E['cycles_total'] < 100 else 0))
        else:
            maintenant = tr('anim_gwchirp_impossible')
            h = a = restants = '—'
        return [(tr('anim_gwchirp_v_systeme'), tr('anim_gwchirp_desc_' + k)),
                (tr('anim_gwchirp_v_mc'), mc),
                (tr('anim_gwchirp_v_maintenant'), maintenant),
                (tr('anim_gwchirp_v_h'), h),
                (tr('anim_gwchirp_v_a'), a),
                (tr('anim_gwchirp_v_cycles'), restants),
                (tr('anim_gwchirp_v_isco'), isco),
                (tr('anim_gwchirp_v_bande'), bande),
                (tr('anim_gwchirp_v_pub'), pub),
                (tr('anim_gwchirp_v_loi'), tr('anim_gwchirp_loi')),
                (tr('anim_gwchirp_v_hypotheses'), tr('anim_gwchirp_hypotheses'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2, 0.5)
        self._onde_dessin(p, dessin.cadre(p, z[0], tr('anim_gwchirp_t_onde')))
        self._pistes(p, dessin.cadre(p, z[1], tr('anim_gwchirp_t_pistes')))
        self._orbite(p, dessin.cadre(p, z[2], tr('anim_gwchirp_t_orbite')))

    def _onde_dessin(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        E = self.etat()
        if not E['possible']:
            dessin.texte(p, r.center().x(), r.center().y(), tr('anim_gwchirp_impossible'), 'accent3')
            return
        pts = self.onde()
        P = self.params()
        span = E['tau0'] - E['tau_isco']
        h_max = C.amplitude(E['f_isco'], P['mc'], P['d'])
        u = 10.0 ** math.floor(math.log10(h_max))
        y1 = h_max / u * 1.2
        ax = Axes(r, -span, 0.0, -y1, y1, marges=(44, 8, 10, 30)).avec(p)
        unite = '10' + str(int(round(math.log10(u)))).translate(EXPOSANTS)
        ax.fond(p, tr('anim_gwchirp_axe_t'), tr('anim_gwchirp_axe_h', u=unite))
        t_now = -(E['tau'] - E['tau_isco'])
        dedans = [(t, h / u) for t, h in pts if t <= t_now + 1e-12]
        if E['cycles_total'] > CYCLES_DESSINABLES:
            env = []
            for k in range(301):
                tau = E['tau0'] - (E['tau0'] - E['tau_isco']) * k / 300.0
                if E['tau_isco'] - tau <= t_now + 1e-12:
                    env.append((E['tau_isco'] - tau, C.amplitude(C.f_de_tau(tau, P['mc']), P['mc'], P['d']) / u))
            if len(env) > 1:
                ax.remplir(env + [(t, -y) for t, y in reversed(env)], 'accent2', 0.45)
            dessin.texte(p, ax.r.left() + 8, ax.r.top() + 30,
                         tr('anim_gwchirp_enveloppe', n=nombre(E['cycles_total'], 0)), 'accent2', centre=False,
                         fond=True)
        else:
            ax.courbe(dedans, 'accent2', 1.4)
        ax.verticale(t_now, 'accent3', 1.0)
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_gwchirp_legende_onde', f=chiffres(E['f'], 3)),
                     'texte', centre=False, fond=True)

    def _pistes(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        ax = Axes(r, 1000.0, 0.001, F_MIN_PISTE, 3000.0, xlog=True, ylog=True, marges=(44, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_gwchirp_axe_tau'), tr('anim_gwchirp_axe_f'))
        p.save()
        p.setClipRect(ax.r)
        y_b0, y_b1 = ax.py(C.BANDE[0]), ax.py(C.BANDE[1])
        p.fillRect(QRectF(ax.r.left(), y_b1, ax.r.width(), y_b0 - y_b1), dessin.c('accent1', 0.12))
        y_s0, y_s1 = ax.py(C.BANDE_SENSIBLE[0]), ax.py(C.BANDE_SENSIBLE[1])
        p.fillRect(QRectF(ax.r.left(), y_s1, ax.r.width(), y_s0 - y_s1), dessin.c('accent1', 0.18))
        k = self.systeme.currentData()
        for cle, couleur in (('gw150914', 'accent2'), ('gw170817', 'meridien')):
            e = C.EVENEMENTS[cle]
            ax.courbe(C.piste(e['mc'], e['m_tot'], F_MIN_PISTE, 120), couleur, 2.2 if cle == k else 1.2,
                      1.0 if cle == k else 0.6)
        P = self.params()
        if k == 'libre':
            ax.courbe(C.piste(P['mc'], P['m_tot'], F_MIN_PISTE, 120), 'accent3', 2.2)
        E = self.etat()
        p.restore()
        if E['possible']:
            dessin.disque(p, ax.px(max(E['tau'], 1e-3)), ax.py(E['f']), 4.0, 'accent3')
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_gwchirp_legende_pistes'), 'texte', centre=False,
                     fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_gwchirp_legende_bande'), 'accent1', centre=False,
                     fond=True)

    def _orbite(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        E = self.etat()
        if not E['possible']:
            return
        P = self.params()
        m1, m2 = self.masses()
        a0 = C.separation_km(self.f0.value(), P['m_tot'])
        L = 0.62 * a0
        ax = axes_egales(r, -L, L, -L, L, marges=(8, 6, 8, 22)).avec(p)
        a = E['a']
        ang = -C.phase(E['tau'], P['mc']) / 2.0
        c, s = math.cos(ang), math.sin(ang)
        r1, r2 = a * m2 / P['m_tot'], a * m1 / P['m_tot']
        ech = ax.px(1.0) - ax.px(0.0)
        p.setPen(dessin.stylo('doux', 1.0, 0.7, pointille=True))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for rr in (r1, r2):
            p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rr * ech, rr * ech)
        for rr, sg, m in ((r1, 1.0, m1), (r2, -1.0, m2)):
            x, y = sg * rr * c, sg * rr * s
            dessin.disque(p, ax.px(x), ax.py(y), max(2.5, C.rayon_schwarzschild_km(m) * ech), 'nuit', bord='texte')
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_gwchirp_legende_orbite', a=chiffres(a, 3)), 'texte',
                     centre=False, fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() + 14, tr('anim_gwchirp_echelle_orbite'), 'doux', centre=False)

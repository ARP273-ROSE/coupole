"""Microlentille gravitationnelle.  Une étoile « lentille » passe devant une étoile plus lointaine : sur le ciel (en
rayons d'Einstein θ_E), la source traverse l'anneau d'Einstein et se dédouble en deux images, de part et d'autre de la
lentille ; leur éclat total suit l'amplification de Paczyński A(u), d'où la courbe de lumière symétrique, réglée par u₀
et t_E.  Une planète de l'étoile lentille ajoute des caustiques et, quand la source les frôle, un pic secondaire
(lentille double, contours des images d'une source de taille finie).  Le dernier panneau montre la géométrie et le
rayon d'Einstein, ou un agrandissement du pic de la planète.  Calculs : ``microlentille.py``."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPolygonF

from ....core.i18n import tr
from .. import dessin, microlentille as M
from ..base import Animation, nombre
from ..graphe import Axes
from .spectrographe import axes_egales

DUREE_PASSAGE = 12.0          # secondes réelles pour traverser la fenêtre t₀ ± 2,5 t_E, à la vitesse ×1
DEMI_CIEL = 2.2               # demi-largeur du plan du ciel (θ_E)
EXPOSANTS = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')


def sci(x: float, dec: int = 1) -> str:
    """« 7,6 × 10⁻⁵ »."""
    if x <= 0.0 or not math.isfinite(x):
        return nombre(x, dec)
    n = math.floor(math.log10(x))
    m = x / 10 ** n
    if round(m, dec) >= 10.0:
        n += 1
        m /= 10.0
    return '%s × 10%s' % (nombre(m, dec), str(n).translate(EXPOSANTS))


class Microlentille(Animation):
    ID = 'microlensing'
    LECTURE_AU_DEPART = True

    def construire(self):
        self.evenement = self.choix('evenement', [('anim_microlensing_e_libre', 'libre'),
                                                  ('anim_microlensing_e_ogle390', 'ogle390')], 'libre')
        self.u0 = self.curseur('u0', 0.005, 1.5, 0.15, dec=3, log=True)
        self.te = self.curseur('te', 1.0, 200.0, 20.0, dec=2, unite='j', log=True)
        self.masse = self.curseur('masse', 0.01, 10.0, 0.3, dec=2, unite='M☉', log=True)
        self.dl = self.curseur('dl', 0.1, 12.0, 4.0, dec=2, unite='kpc')
        self.ds = self.curseur('ds', 0.5, 20.0, 8.0, dec=2, unite='kpc')
        self.rho = self.curseur('rho', 0.001, 0.05, 0.01, dec=4, log=True)
        self.c_planete = self.coche('planete', False)
        self.logq = self.curseur('logq', -5.0, -2.0, -3.0, dec=3)
        self.s = self.curseur('s', 0.4, 2.5, 1.2, dec=3)
        self.alpha = self.curseur('alpha', 0.0, 360.0, 60.0, dec=1, unite='°')
        self._evenement = self.evenement.currentData()
        self.tau = None
        self._cle_courbe = None
        self._courbe = None
        self._reglages_utiles()

    def _reglages_utiles(self):
        on = self.c_planete.isChecked()
        for w in (self.logq, self.s, self.alpha):
            w.setEnabled(on)

    def reglage_change(self):
        k = self.evenement.currentData()
        if k != getattr(self, '_evenement', k):
            self._evenement = k
            e = M.EVENEMENTS.get(k)
            if e is not None:
                for w, cle in ((self.u0, 'u0'), (self.te, 'te'), (self.masse, 'masse'), (self.dl, 'dl'),
                               (self.ds, 'ds'), (self.rho, 'rho'), (self.logq, 'logq'), (self.s, 's'),
                               (self.alpha, 'alpha')):
                    w.setValue(e[cle])
                self.c_planete.setChecked(e['planete'])
        if hasattr(self, 'logq'):
            self._reglages_utiles()
        super().reglage_change()

    def etat_initial(self):
        self.tau = None

    # ------------------------------------------------------------ calculs
    def q(self):
        return 10.0 ** self.logq.value() if self.c_planete.isChecked() else None

    def instant(self) -> float:
        return -M.DEMI_FENETRE if self.tau is None else self.tau

    def avancer(self, dt):
        t = self.instant() + dt * 2.0 * M.DEMI_FENETRE / DUREE_PASSAGE
        self.tau = -M.DEMI_FENETRE if t > M.DEMI_FENETRE else t

    def courbe(self) -> dict:
        cle = (self.u0.value(), self.rho.value(), self.q(), self.s.value(), self.alpha.value())
        if cle != self._cle_courbe:
            self._cle_courbe, self._courbe = cle, M.courbe(*cle)
        return self._courbe

    def source(self) -> complex:
        return complex(M.trajectoire(np.array([self.instant()]), self.u0.value(), self.alpha.value())[0])

    def a_maintenant(self) -> float:
        c = self.courbe()
        return float(M.amplification_source(np.array([self.source()]), self.rho.value(), self.q(), self.s.value(),
                                            c['caustique'])[0])

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        ev = self.evenement.currentData()
        th = M.theta_e_mas(self.masse.value(), self.dl.value(), self.ds.value())
        te = self.te.value()
        u0 = self.u0.value()
        tau = self.instant()
        zeta = self.source()
        a = self.a_maintenant()
        if th > 0.0:
            einstein = tr('anim_microlensing_einstein', t=nombre(th, 3),
                          r=nombre(M.rayon_einstein_ua(th, self.dl.value()), 2))
            mu = tr('anim_microlensing_mu', m=nombre(M.mouvement_mas_an(th, te), 1))
        else:
            einstein = tr('anim_microlensing_devant')
            mu = '—'
        q = self.q()
        if q is None:
            tp, tm, ap, am = M.images_ponctuelle(abs(zeta))
            images = tr('anim_microlensing_images', p=nombre(tp, 3), m=nombre(-tm, 3), ap=nombre(ap, 2),
                        am=nombre(am, 2), e=nombre((tp - tm) * th, 3))
            planete = tr('anim_microlensing_sans_planete')
            ecart = '—'
        else:
            _, _, garde = M.images_double(np.array([zeta]), q, self.s.value())
            images = tr('anim_microlensing_images_double', n=str(int(garde.sum())))
            mp = q * self.masse.value() * M.TERRES_PAR_SOLEIL
            planete = tr('anim_microlensing_planete_val', q=sci(q, 1), m=nombre(mp, 1 if mp < 100 else 0),
                         s=nombre(self.s.value(), 3),
                         a=nombre(self.s.value() * M.rayon_einstein_ua(th, self.dl.value()), 2))
            d, t_d = M.ecart_planete(self.courbe())
            ecart = tr('anim_microlensing_ecart', d=nombre(100.0 * d, 1), t=nombre(t_d * te, 2))
        rho = self.rho.value()
        return [(tr('anim_microlensing_v_evenement'), tr('anim_microlensing_desc_' + ev)),
                (tr('anim_microlensing_v_einstein'), einstein),
                (tr('anim_microlensing_v_mu'), mu),
                (tr('anim_microlensing_v_amax'), tr('anim_microlensing_amax_' + ev, a=nombre(M.amplification(u0), 2),
                                                    u=nombre(u0, 3))),
                (tr('anim_microlensing_v_instant'), tr('anim_microlensing_instant', t=nombre(tau * te, 2),
                                                       u=nombre(abs(zeta), 3), a=nombre(a, 3))),
                (tr('anim_microlensing_v_images'), images),
                (tr('anim_microlensing_v_planete'), planete),
                (tr('anim_microlensing_v_ecart'), ecart),
                (tr('anim_microlensing_v_source'), tr('anim_microlensing_source', r=nombre(rho, 4),
                                                      x=nombre(rho * th * 1000.0, 2))),
                (tr('anim_microlensing_v_roman'), tr('anim_microlensing_roman')),
                (tr('anim_microlensing_v_hypotheses'), tr('anim_microlensing_hypotheses'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2, 0.5)
        self._ciel(p, dessin.cadre(p, z[0], tr('anim_microlensing_t_ciel')))
        self._lumiere(p, dessin.cadre(p, z[1], tr('anim_microlensing_t_courbe')))
        if self.q() is None:
            self._geometrie(p, dessin.cadre(p, z[2], tr('anim_microlensing_t_geometrie')))
        else:
            self._zoom(p, dessin.cadre(p, z[2], tr('anim_microlensing_t_zoom')))

    def _ciel(self, p, r):
        if r.width() < 80 or r.height() < 80:
            return
        L = DEMI_CIEL
        ax = axes_egales(r, -L, L, -L, L, marges=(8, 6, 8, 8)).avec(p)
        q = self.q()
        s = self.s.value()
        c = self.courbe()
        zeta = self.source()
        rho = self.rho.value()
        p.save()
        p.setClipRect(ax.r)
        ech = ax.px(1.0) - ax.px(0.0)
        cx, cy = ax.px(0.0), ax.py(0.0)
        # anneau d'Einstein
        p.setPen(dessin.stylo('accent3', 1.3, 0.9, pointille=True))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(cx, cy), ech, ech)
        # trajectoire de la source
        a = math.radians(self.alpha.value())
        u0 = self.u0.value()
        d0 = complex(-u0 * math.sin(a), u0 * math.cos(a))
        e = complex(math.cos(a), math.sin(a))
        p1, p2 = d0 - 3.0 * e, d0 + 3.0 * e
        p.setPen(dessin.stylo('doux', 1.0, 0.8, pointille=True))
        p.drawLine(QPointF(ax.px(p1.real), ax.py(p1.imag)), QPointF(ax.px(p2.real), ax.py(p2.imag)))
        # caustiques et courbes critiques
        if q is not None:
            crit, caus = M.critiques_caustiques(q, s)
            ax.points([(z.real, z.imag) for z in crit], 'doux', 1.0, 0.6)
            ax.points([(z.real, z.imag) for z in caus], 'accent1', 1.3, 0.9)
        # images de la source
        images = M.images_source(zeta, rho, q, s)
        if q is None:
            for cont in images:
                poly = QPolygonF([QPointF(ax.px(z.real), ax.py(z.imag)) for z in cont])
                p.setPen(dessin.stylo('accent2', 1.6))
                p.setBrush(dessin.c('accent2', 0.55))
                p.drawPolygon(poly)
        else:
            for cont in images:
                p.setPen(dessin.stylo('accent2', 2.2))
                p.drawPolyline(QPolygonF([QPointF(ax.px(z.real), ax.py(z.imag)) for z in cont]))
        p.restore()
        # lentille(s), source
        if q is None:
            dessin.disque(p, cx, cy, 4.5, 'soleil')
        else:
            m1, m2, z1, z2 = M.lentilles(q, s)
            dessin.disque(p, ax.px(z1), ax.py(0.0), 4.5, 'soleil')
            dessin.disque(p, ax.px(z2), ax.py(0.0), 3.0, 'terre')
            dessin.etiquette(p, ax.px(z2), ax.py(0.0), tr('anim_microlensing_n_planete'), 'texte')
        rs = max(2.0, rho * ech)
        p.setPen(dessin.stylo('texte', 1.2))
        p.setBrush(QColor(255, 255, 255, 60))
        p.drawEllipse(QPointF(ax.px(zeta.real), ax.py(zeta.imag)), rs, rs)
        dessin.etiquette(p, ax.px(zeta.real), ax.py(zeta.imag), tr('anim_microlensing_n_source'), 'texte')
        dessin.etiquette(p, cx, cy, tr('anim_microlensing_n_lentille'), 'texte')
        dessin.texte(p, cx, ax.py(1.0) - 8, tr('anim_microlensing_n_anneau'), 'accent3', fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 26, tr('anim_microlensing_legende_images'), 'accent2',
                     centre=False, fond=True)
        if q is not None:
            dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_microlensing_legende_caustiques'), 'accent1',
                         centre=False, fond=True)
        else:
            dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_microlensing_echelle_ciel'), 'doux',
                         centre=False, fond=True)

    def _lumiere(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        c = self.courbe()
        te = self.te.value()
        xs = c['tau'] * te
        amax = max(float(c['a'].max()), M.amplification(self.u0.value()) if self.q() is None else 1.0, 1.5)
        y1 = min(amax * 1.12, 60.0)
        ax = Axes(r, -M.DEMI_FENETRE * te, M.DEMI_FENETRE * te, 0.9, y1, marges=(44, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_microlensing_axe_t'), tr('anim_microlensing_axe_a'))
        if self.q() is None and self.evenement.currentData() == 'libre':
            taus = np.linspace(-M.DEMI_FENETRE, M.DEMI_FENETRE, 161)
            for u in M.COURS:
                ax.courbe([(t * te, M.amplification(math.hypot(u, t))) for t in taus], 'doux', 1.0, 0.7)
            dessin.texte(p, ax.r.left() + 8, ax.r.top() + 30, tr('anim_microlensing_legende_cours'), 'doux',
                         centre=False, fond=True)
        if self.q() is not None:
            ax.courbe(list(zip(xs, c['seul'])), 'doux', 1.2, pointille=True)
        ax.courbe(list(zip(xs, np.minimum(c['a'], y1))), 'accent1', 2.0)
        t = self.instant() * te
        ax.verticale(t, 'accent3', 1.0)
        dessin.disque(p, ax.px(t), ax.py(min(self.a_maintenant(), y1)), 4.0, 'accent1')
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_microlensing_legende_courbe'), 'accent1',
                     centre=False, fond=True)

    def _geometrie(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        dl, ds = self.dl.value(), self.ds.value()
        ax = Axes(r, -0.04 * max(ds, dl), 1.08 * max(ds, dl), -1.0, 1.0, marges=(10, 8, 10, 24)).avec(p)
        y0 = ax.py(0.0)
        p.setPen(dessin.stylo('doux', 1.0, 0.8, pointille=True))
        p.drawLine(QPointF(ax.px(0.0), y0), QPointF(ax.px(ds), y0))
        # rayons courbés (angle exagéré) : source → lentille (à ± b) → observateur
        b = 0.55
        p.setPen(dessin.stylo('accent2', 1.4))
        for sg in (1.0, -1.0):
            p.drawLine(QPointF(ax.px(ds), y0), QPointF(ax.px(dl), ax.py(sg * b)))
            p.drawLine(QPointF(ax.px(dl), ax.py(sg * b)), QPointF(ax.px(0.0), y0))
        dessin.disque(p, ax.px(0.0), y0, 4.0, 'terre')
        dessin.disque(p, ax.px(dl), y0, 4.5, 'soleil')
        dessin.disque(p, ax.px(ds), y0, 3.5, 'etoile')
        for x, cle in ((0.0, 'anim_microlensing_n_observateur'), (dl, 'anim_microlensing_n_lentille'),
                       (ds, 'anim_microlensing_n_source')):
            dessin.texte(p, ax.px(x), y0 + 16, tr(cle), 'texte')
        dessin.texte(p, ax.px(dl / 2.0), ax.py(-0.85), tr('anim_microlensing_g_dl', d=nombre(dl, 2)), 'doux')
        dessin.texte(p, ax.px((dl + ds) / 2.0), ax.py(-0.85), tr('anim_microlensing_g_ds', d=nombre(ds - dl, 2)),
                     'doux')
        th = M.theta_e_mas(self.masse.value(), dl, ds)
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 10,
                     tr('anim_microlensing_geom_theta', t=nombre(th, 3)) if th > 0 else tr('anim_microlensing_devant'),
                     'accent3', centre=False, fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() + 16, tr('anim_microlensing_echelle_geom'), 'doux', centre=False)

    def _zoom(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        c = self.courbe()
        te = self.te.value()
        d, t_d = M.ecart_planete(c)
        w = max(4.0 * self.rho.value(), 0.04)
        sel = (c['tau'] >= t_d - w) & (c['tau'] <= t_d + w)
        if sel.sum() < 2:
            return
        xs = c['tau'][sel] * te
        ys, ss = c['a'][sel], c['seul'][sel]
        y0 = min(float(ys.min()), float(ss.min()))
        y1 = max(float(ys.max()), float(ss.max()))
        marge = max(0.05 * (y1 - y0), 0.01)
        ax = Axes(r, (t_d - w) * te, (t_d + w) * te, y0 - marge, y1 + marge, marges=(44, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_microlensing_axe_t'), tr('anim_microlensing_axe_a'), dec_y=2)
        ax.courbe(list(zip(xs, ss)), 'doux', 1.2, pointille=True)
        ax.courbe(list(zip(xs, ys)), 'accent1', 2.0)
        t = self.instant() * te
        if (t_d - w) * te <= t <= (t_d + w) * te:
            ax.verticale(t, 'accent3', 1.0)
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_microlensing_legende_zoom', d=nombre(100.0 * d, 1)),
                     'accent1', centre=False, fond=True)

"""Foyers et trains de miroirs.  Trois montages : (1) un télescope du VLT à l'échelle et ses quatre foyers (primaire,
Cassegrain, Nasmyth, coudé), rayons tracés, focales calculées comparées aux valeurs de l'ESO, transmission Rⁿ selon le
nombre de miroirs et le revêtement ; (2) Newton, Cassegrain et Ritchey-Chrétien comparés par tracé exact de rayons
(éventail des aberrations transverses, coma) ; (3) la rotation de champ d'une monture alt-azimutale aux foyers
Cassegrain, Nasmyth et coudé, selon l'angle horaire, la déclinaison et la latitude.  Calculs : ``trains_miroirs.py``."""
from __future__ import annotations

import math

from PyQt6.QtCore import QRectF, Qt

from ....core.i18n import tr
from .. import dessin, trains_miroirs as T
from ..base import Animation, nombre
from ..graphe import Axes

MONTAGES = ('foyers', 'combinaisons', 'rotation')
COULEURS = ('accent1', 'accent1', 'accent2', 'accent3', 'meridien', 'meridien')
HAUTEURS = (3.8, 2.6, 1.4, -1.4, -2.6, -3.8)
N_COURBE = 240
TAUX_MAX = 400.0             # ″/s : au-delà (près du zénith), la courbe sort du graphique


def axes_egales(r, x0, x1, y0, y1, marges=(40, 6, 8, 30)):
    """Axes de même échelle en x et en y, centrés sur le cadre demandé (le plus serré des deux sens l'emporte)."""
    g, h, d, b = marges
    w, hh = max(10.0, r.width() - g - d), max(10.0, r.height() - h - b)
    s = max((x1 - x0) / w, (y1 - y0) / hh)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return Axes(r, cx - s * w / 2.0, cx + s * w / 2.0, cy - s * hh / 2.0, cy + s * hh / 2.0, marges=marges)


def miroir_plan(x, y, nx, ny, diametre):
    """Extrémités d'un miroir plan de centre (x, y), de normale (nx, ny) et de diamètre donné (coupe)."""
    n = math.hypot(nx, ny)
    tx, ty = -ny / n, nx / n
    return (x - tx * diametre / 2, y - ty * diametre / 2), (x + tx * diametre / 2, y + ty * diametre / 2)


def normale_bissectrice(a, m, b):
    """Normale d'un miroir en m qui renvoie vers b un rayon venu de a."""
    ux, uy = m[0] - a[0], m[1] - a[1]
    vx, vy = b[0] - m[0], b[1] - m[1]
    nu, nv = math.hypot(ux, uy), math.hypot(vx, vy)
    return vx / nv - ux / nu, vy / nv - uy / nu


def degres_texte(x: float) -> str:
    return '%s°' % nombre(x, 1)


class Foyers(Animation):
    ID = 'telescopefoci'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_telescopefoci_m_' + k, k) for k in MONTAGES], 'foyers')
        self.foyer = self.choix('foyer', [('anim_telescopefoci_f_' + k, k) for k in T.FOYERS], 'nasmyth')
        self.revetement = self.choix('revetement', [('anim_telescopefoci_r_' + k, k) for k, _ in T.REVETEMENTS],
                                     'al_visible')
        self.combinaison = self.choix('combinaison', [('anim_telescopefoci_c_' + k, k) for k in T.COMBINAISONS],
                                      'rc')
        self.champ = self.curseur('champ', 0.0, 15.0, 10.0, dec=1, unite='′')
        self.latitude = self.curseur('latitude', -89.0, 89.0, -24.62, dec=2, unite='°')
        self.declinaison = self.curseur('declinaison', -89.0, 89.0, -40.0, dec=1, unite='°')
        self.horaire = self.curseur('horaire', -6.0, 6.0, 1.0, dec=2, unite='h')
        self.pose = self.curseur('pose', 1.0, 180.0, 60.0, dec=0, unite='min')
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self._reglages_utiles()

    def m(self) -> str:
        return self.montage.currentData()

    def _reglages_utiles(self, *_):
        """Réglages sans effet dans le montage choisi : grisés."""
        m = self.m()
        self.foyer._boite.setEnabled(m != 'combinaisons')
        self.revetement._boite.setEnabled(m == 'foyers')
        self.combinaison._boite.setEnabled(m == 'combinaisons')
        self.champ.setEnabled(m == 'combinaisons')
        for w in (self.latitude, self.declinaison, self.horaire, self.pose):
            w.setEnabled(m == 'rotation')

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        m = self.m()
        if m == 'foyers':
            return self._valeurs_foyers()
        if m == 'combinaisons':
            return self._valeurs_combinaisons()
        return self._valeurs_rotation()

    def _valeurs_foyers(self):
        k = self.foyer.currentData()
        rv = self.revetement.currentData()
        f = T.foyer(k)
        R = T.REFLECTIVITE[rv]
        if f['publiee'] is None:
            focale = tr('anim_telescopefoci_focale_primaire', v=nombre(f['efl'], 2))
        elif k == 'coude':
            focale = tr('anim_telescopefoci_focale_coude', v=nombre(f['efl'], 0))
        else:
            focale = tr('anim_telescopefoci_focale_calculee', v=nombre(f['efl'], 2),
                        p=nombre(f['publiee'], 3 if k == 'cassegrain' else 0))
        rapport = {'primaire': tr('anim_telescopefoci_fd_primaire', v=nombre(f['f_d'], 2)),
                   'cassegrain': tr('anim_telescopefoci_fd_cassegrain', v=nombre(f['f_d'], 2),
                                    p=nombre(T.F_CASSEGRAIN_PUBLIE, 4)),
                   'nasmyth': tr('anim_telescopefoci_fd_nasmyth', v=nombre(f['f_d'], 2)),
                   'coude': tr('anim_telescopefoci_fd_coude', v=nombre(f['f_d'], 1))}[k]
        echelle = tr('anim_telescopefoci_echelle', u=nombre(f['echelle_um'], 0), s=nombre(f['echelle_sec_mm'], 2))
        if k in T.ECHELLE_PUBLIEE:
            echelle = tr('anim_telescopefoci_echelle_publiee', e=echelle, p=nombre(T.ECHELLE_PUBLIEE[k], 0))
        champ = (tr('anim_telescopefoci_champ_total', c=nombre(f['champ'], 0), mm=nombre(f['champ_mm'], 0))
                 if f['champ'] else '—')
        return [(tr('anim_telescopefoci_v_foyer'), tr('anim_telescopefoci_desc_' + k)),
                (tr('anim_telescopefoci_v_miroirs'), tr('anim_telescopefoci_miroirs_' + k)),
                (tr('anim_telescopefoci_v_focale'), focale),
                (tr('anim_telescopefoci_v_fd'), rapport),
                (tr('anim_telescopefoci_v_echelle'), echelle),
                (tr('anim_telescopefoci_v_champ'), champ),
                (tr('anim_telescopefoci_v_transmission'),
                 tr('anim_telescopefoci_transmission', r=nombre(R, 3), n=f['n'],
                    t=nombre(100.0 * T.transmission(R, f['n']), 1))),
                (tr('anim_telescopefoci_v_revetement'), tr('anim_telescopefoci_src_' + rv)),
                (tr('anim_telescopefoci_v_obstruction'),
                 tr('anim_telescopefoci_obstruction', o=nombre(100.0 * T.obstruction(), 1), d=nombre(T.D_M2, 3))),
                (tr('anim_telescopefoci_v_rotation'), tr('anim_telescopefoci_rot_' + k))]

    def _eventail(self):
        c = self.combinaison.currentData()
        return T.eventail(c, self.champ.value())

    def _valeurs_combinaisons(self):
        c = self.combinaison.currentData()
        th = self.champ.value()
        k1, k2 = T.coniques(c)
        r1, r2 = T.rc_troisieme_ordre()
        f = T.focale(c)
        fd = f / T.D_EFF
        e = self._eventail()
        sec = lambda x: x / f * T.SEC_PAR_RAD    # noqa: E731
        if c == 'newton':
            con = tr('anim_telescopefoci_coniques_newton')
        elif c == 'cassegrain':
            con = tr('anim_telescopefoci_coniques_cassegrain', k2=nombre(k2, 5))
        else:
            con = tr('anim_telescopefoci_coniques_rc', k1=nombre(k1, 5), k2=nombre(k2, 5))
        coma = (tr('anim_telescopefoci_coma_corrigee') if c == 'rc'
                else '%s″' % nombre(T.coma_parabole_sec(th, fd), 2))
        return [(tr('anim_telescopefoci_v_combinaison'), tr('anim_telescopefoci_comb_' + c)),
                (tr('anim_telescopefoci_v_coniques'), con),
                (tr('anim_telescopefoci_v_rc3'), tr('anim_telescopefoci_rc3', k1=nombre(r1, 5), k2=nombre(r2, 5))),
                (tr('anim_telescopefoci_v_focale_comb'), tr('anim_telescopefoci_focale_comb', f=nombre(f, 2),
                                                             n=nombre(fd, 2))),
                (tr('anim_telescopefoci_v_image'), tr('anim_telescopefoci_image', h=nombre(1000.0 * e['image'], 1))),
                (tr('anim_telescopefoci_v_etalement'),
                 tr('anim_telescopefoci_etalement', u=nombre(1e6 * e['etalement'], 1), s=nombre(sec(e['etalement']), 3))),
                (tr('anim_telescopefoci_v_etalement_net'),
                 tr('anim_telescopefoci_etalement_net', u=nombre(1e6 * e['etalement_net'], 1),
                    s=nombre(sec(e['etalement_net']), 3), z=nombre(1000.0 * e['mise_au_point'], 1))),
                (tr('anim_telescopefoci_v_coma'), coma)]

    def _valeurs_rotation(self):
        k = self.foyer.currentData()
        lat, dec, h = self.latitude.value(), self.declinaison.value(), self.horaire.value()
        a, A, p = T.positions(lat, dec, h)
        v = T.taux_rotation(k, lat, dec, h)
        rot = T.rotation_pendant(k, lat, dec, h, self.pose.value())
        ad = math.degrees(a)
        if ad < 0:
            pos = tr('anim_telescopefoci_sous_horizon', a=degres_texte(ad), z=degres_texte(math.degrees(A)))
        elif ad > 89.0:
            pos = tr('anim_telescopefoci_zenith', a=degres_texte(ad), z=degres_texte(math.degrees(A)))
        else:
            pos = tr('anim_telescopefoci_position', a=degres_texte(ad), z=degres_texte(math.degrees(A)))
        champ = T.CHAMP_PUBLIE.get('cassegrain' if k == 'primaire' else k)
        if k == 'primaire':
            trainee = '—'
        else:
            r_sec = champ * 30.0
            trainee = tr('anim_telescopefoci_trainee', t=nombre(abs(math.radians(rot)) * r_sec, 1),
                         r=nombre(champ / 2.0, 1))
        return [(tr('anim_telescopefoci_v_position'), pos),
                (tr('anim_telescopefoci_v_parallactique'), degres_texte(math.degrees(p))),
                (tr('anim_telescopefoci_v_formule'), tr('anim_telescopefoci_formule_' + k)),
                (tr('anim_telescopefoci_v_taux'), tr('anim_telescopefoci_taux', v=nombre(v, 2))),
                (tr('anim_telescopefoci_v_pendant'), tr('anim_telescopefoci_pendant', r=nombre(rot, 2),
                                                         t=nombre(self.pose.value(), 0))),
                (tr('anim_telescopefoci_v_trainee'), trainee),
                (tr('anim_telescopefoci_v_omega'), tr('anim_telescopefoci_omega', w=nombre(T.OMEGA_SEC, 4)))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        m = self.m()
        z = dessin.zones(rect, 2, 0.55)
        if m == 'foyers':
            self._vlt(p, dessin.cadre(p, z[0], tr('anim_telescopefoci_t_vlt')))
            self._transmissions(p, dessin.cadre(p, z[1], tr('anim_telescopefoci_t_transmission')))
        elif m == 'combinaisons':
            c = self.combinaison.currentData()
            self._combinaison(p, dessin.cadre(p, z[0], tr('anim_telescopefoci_t_trace',
                                                          c=tr('anim_telescopefoci_c_' + c))))
            self._eventail_graphe(p, dessin.cadre(p, z[1], tr('anim_telescopefoci_t_eventail')))
        else:
            self._courbes_rotation(p, dessin.cadre(p, z[0], tr('anim_telescopefoci_t_angle')), False)
            self._courbes_rotation(p, dessin.cadre(p, z[1], tr('anim_telescopefoci_t_taux')), True)

    @staticmethod
    def _ligne(p, ax, a, b):
        p.drawLine(ax.pt(*a), ax.pt(*b))

    def _vlt(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        k = self.foyer.currentData()
        if k == 'coude':
            ax = axes_egales(r, -4.6, 7.4, -13.6, 14.6).avec(p)
        else:
            ax = axes_egales(r, -4.6, 7.4, -5.0, 15.0).avec(p)
        ax.fond(p, tr('anim_telescopefoci_axe_x'), tr('anim_telescopefoci_axe_y'), grille=False,
                fmt_x=lambda v: nombre(v, 0), fmt_y=lambda v: nombre(v, 0))
        p.save()
        p.setClipRect(ax.r)
        # rayons
        for i, hh in enumerate(HAUTEURS):
            pts = T.rayons_vlt(k, hh)
            for j in range(len(pts) - 1):
                p.setPen(dessin.stylo(COULEURS[min(j, len(COULEURS) - 1)], 1.1, 0.8))
                self._ligne(p, ax, pts[j], pts[j + 1])
        # M1 (deux moitiés de part et d'autre du trou central, schématique)
        p.setPen(dessin.stylo('soleil', 3.0))
        for s in (-1.0, 1.0):
            xs = [s * (0.5 + (T.D_M1 / 2 - 0.5) * i / 30) for i in range(31)]
            for i in range(30):
                self._ligne(p, ax, (xs[i], T.fleche(xs[i], T.R1, T.K1)), (xs[i + 1], T.fleche(xs[i + 1], T.R1, T.K1)))
        if k != 'primaire':
            d = T.chaine(T.DEPLACEMENT_M2 if k == 'cassegrain' else 0.0)['d']
            xs = [-T.D_M2 / 2 + T.D_M2 * i / 20 for i in range(21)]
            for i in range(20):
                self._ligne(p, ax, (xs[i], d + T.fleche(xs[i], T.R2, T.K2)),
                            (xs[i + 1], d + T.fleche(xs[i + 1], T.R2, T.K2)))
        ym3 = T.y_m3()
        dm3 = T.M3_DIMENSIONS[1] / 2.0 / math.sqrt(2.0)
        if k in ('nasmyth', 'coude'):
            self._ligne(p, ax, (-dm3, ym3 + dm3), (dm3, ym3 - dm3))
        elif k == 'cassegrain':
            p.setPen(dessin.stylo('doux', 1.5, 0.7, pointille=True))
            self._ligne(p, ax, (0.0, ym3 - 2 * dm3), (0.0, ym3 + 2 * dm3))
        etiquettes = [('M1', 3.0, -0.9)]
        if k != 'primaire':
            etiquettes.append(('M2', 1.25, T.DISTANCE_M1_M2 + 0.4))
        if k in ('nasmyth', 'coude'):
            etiquettes.append(('M3', -1.1, ym3 + 0.3))
        if k == 'coude':
            c = T.centres_coude()
            p.setPen(dessin.stylo('accent3', 1.6, 0.95))
            for j in range(len(c) - 1):
                self._ligne(p, ax, c[j], c[j + 1])
            p.setPen(dessin.stylo('soleil', 3.0))
            x4, y4 = T.COUDE[0][1], T.COUDE[0][2]
            self._ligne(p, ax, *miroir_plan(x4, y4, -1.0, -1.0, T.COUDE[0][3] * 4))
            for j, (nom, x, y, dia) in enumerate(T.COUDE[1:]):
                nx, ny = normale_bissectrice(c[j], (x, y), c[j + 2])
                self._ligne(p, ax, *miroir_plan(x, y, nx, ny, dia))
            etiquettes += [('M4', x4 + 0.5, y4 + 0.4)] + [(nom, x + (0.7 if x >= 0 else -0.7), y)
                                                         for nom, x, y, _ in T.COUDE[1:]]
        # foyer
        pts = T.rayons_vlt(k, 1.0)
        fx, fy = T.FOYER_COUDE if k == 'coude' else pts[-1]
        dessin.disque(p, ax.px(fx), ax.py(fy), 4.0, 'accent2')
        p.restore()
        for nom, x, y in etiquettes:
            dessin.texte(p, ax.px(x), ax.py(y), nom, 'texte', fond=True)
        dessin.etiquette(p, ax.px(fx), ax.py(fy) - 8, tr('anim_telescopefoci_n_' + k), 'accent2')

    def _transmissions(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        ax = Axes(r, 0.0, 4.0, 0.0, 1.22, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_telescopefoci_axe_foyers'), tr('anim_telescopefoci_axe_transmission'),
                fmt_x=lambda v: '', fmt_y=lambda v: '%s %%' % nombre(100 * v, 0) if v <= 1.0001 else '', n_x=4)
        rv = self.revetement.currentData()
        sel = self.foyer.currentData()
        for i, k in enumerate(T.FOYERS):
            n = T.N_MIROIRS[k]
            t = T.transmission(T.REFLECTIVITE[rv], n)
            x0, x1 = ax.px(i + 0.25), ax.px(i + 0.75)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(dessin.c('accent1' if k == sel else 'accent2', 0.85 if k == sel else 0.5))
            p.drawRect(QRectF(x0, ax.py(t), x1 - x0, ax.py(0.0) - ax.py(t)))
            for k2, r2 in T.REVETEMENTS:
                if k2 != rv:
                    dessin.disque(p, ax.px(i + 0.5), ax.py(T.transmission(r2, n)), 2.5, 'doux')
            dessin.texte(p, ax.px(i + 0.5), ax.py(t) - 8, '%s %%' % nombre(100.0 * t, 1), 'texte', fond=True)
            dessin.texte(p, ax.px(i + 0.5), ax.r.bottom() + 11, tr('anim_telescopefoci_barre_' + k, n=n), 'doux')
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_telescopefoci_legende_barres'), 'accent1', centre=False,
                     fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_telescopefoci_legende_points'), 'doux', centre=False, fond=True)

    def _combinaison(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        c = self.combinaison.currentData()
        th = math.radians(self.champ.value() / 60.0)
        if c == 'newton':
            ax = axes_egales(r, -4.6, 6.2, -0.8, 15.2).avec(p)
        else:
            ax = axes_egales(r, -4.6, 4.6, -5.2, 14.0).avec(p)
        ax.fond(p, tr('anim_telescopefoci_axe_x'), tr('anim_telescopefoci_axe_y'), grille=False,
                fmt_x=lambda v: nombre(v, 0), fmt_y=lambda v: nombre(v, 0))
        k1, k2 = T.coniques(c)
        yd = T.R1 / 2.0 - T.NEWTON_DIAGONAL
        p.save()
        p.setClipRect(ax.r)
        for i, hh in enumerate(HAUTEURS):
            pts, _ = T.tracer(c, hh, th)
            if c == 'newton':
                (xa, ya), (xb, yb) = pts[1], pts[2]
                t = (ya - xa - yd) / ((ya - xa - yd) - (yb - xb - yd))
                xm, ym = xa + t * (xb - xa), ya + t * (yb - ya)
                pts = [pts[0], pts[1], (xm, ym), (yb - yd, xb + yd)]
            for j in range(len(pts) - 1):
                p.setPen(dessin.stylo(COULEURS[min(j, len(COULEURS) - 1)], 1.1, 0.8))
                self._ligne(p, ax, pts[j], pts[j + 1])
        p.setPen(dessin.stylo('soleil', 3.0))
        trou = 0.0 if c == 'newton' else 0.5
        for s in (-1.0, 1.0):
            xs = [s * (trou + (T.D_M1 / 2 - trou) * i / 30) for i in range(31)]
            for i in range(30):
                self._ligne(p, ax, (xs[i], T.fleche(xs[i], T.R1, k1)), (xs[i + 1], T.fleche(xs[i + 1], T.R1, k1)))
        if c == 'newton':
            demi = 1.5                         # le faisceau fait ± 1,39 m à la hauteur du plan
            self._ligne(p, ax, (-demi, yd - demi), (demi, yd + demi))
            fx, fy = T.NEWTON_DIAGONAL, yd
        else:
            xs = [-T.D_M2 / 2 + T.D_M2 * i / 20 for i in range(21)]
            for i in range(20):
                self._ligne(p, ax, (xs[i], T.DISTANCE_M1_M2 + T.fleche(xs[i], T.R2, k2)),
                            (xs[i + 1], T.DISTANCE_M1_M2 + T.fleche(xs[i + 1], T.R2, k2)))
            fx, fy = 0.0, T.chaine()['y_foyer']
        dessin.disque(p, ax.px(fx), ax.py(fy), 4.0, 'accent2')
        p.restore()
        dessin.etiquette(p, ax.px(fx), ax.py(fy) - 8, tr('anim_telescopefoci_le_foyer'), 'accent2')

    def _eventail_graphe(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        e = self._eventail()
        mx = max(1.0, 1.15e6 * max(max(abs(v) for v in e['eps']), max(abs(v) for v in e['residus'])))
        ax = Axes(r, -T.PUPILLE_MAX, T.PUPILLE_MAX, -mx, mx, marges=(56, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_telescopefoci_axe_pupille'), tr('anim_telescopefoci_axe_eps'),
                fmt_x=lambda v: nombre(v, 0))
        ax.horizontale(0.0, 'grille', 1.0)
        for s in (-1.0, 1.0):
            moitie = [(pp, 1e6 * v) for pp, v in zip(e['p'], e['eps']) if pp * s > 0]
            ax.courbe(moitie, 'accent2', 1.5, 0.9, pointille=True)
            moitie = [(pp, 1e6 * v) for pp, v in zip(e['p'], e['residus']) if pp * s > 0]
            ax.courbe(moitie, 'accent1', 2.2)
            ax.points(moitie, 'accent1', 1.8, 0.9)
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_telescopefoci_legende_paraxial'), 'accent2', centre=False,
                     fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_telescopefoci_legende_meilleur'), 'accent1', centre=False,
                     fond=True)

    def _courbes_rotation(self, p, r, taux: bool):
        if r.width() < 60 or r.height() < 60:
            return
        k = self.foyer.currentData()
        lat, dec, h = self.latitude.value(), self.declinaison.value(), self.horaire.value()
        courbes = {}
        for f in ('cassegrain', 'nasmyth', 'coude'):
            if taux:
                courbes[f] = [(-6.0 + 12.0 * i / N_COURBE, T.taux_rotation(f, lat, dec, -6.0 + 12.0 * i / N_COURBE))
                              for i in range(N_COURBE + 1)]
            else:
                courbes[f] = T.courbe_angle(f, lat, dec, -6.0, 6.0, N_COURBE)
        kk = 'cassegrain' if k == 'primaire' else k
        ys = [v for _, v in courbes[kk]]
        if taux:
            mx = min(TAUX_MAX, max(1.0, 1.1 * max(abs(v) for v in ys)))
            y0, y1 = -mx, mx
        else:
            tous = [v for c in courbes.values() for _, v in c]
            y0, y1 = min(tous) - 10.0, max(tous) + 10.0
        ax = Axes(r, -6.0, 6.0, y0, y1, marges=(52, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_telescopefoci_axe_h'), tr('anim_telescopefoci_axe_taux' if taux
                                                       else 'anim_telescopefoci_axe_angle'),
                fmt_x=lambda v: nombre(v, 0), n_x=6)
        # la pose, centrée sur l'angle horaire choisi
        demi = T.OMEGA_TERRE * self.pose.value() * 30.0 * 12.0 / math.pi
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dessin.c('accent3', 0.18))
        xa, xb = ax.px(max(-6.0, h - demi)), ax.px(min(6.0, h + demi))
        p.drawRect(QRectF(xa, ax.r.top(), max(1.0, xb - xa), ax.r.height()))
        p.setClipRect(ax.r)
        if taux:
            ax.horizontale(0.0, 'grille', 1.0)
        for f, c in courbes.items():
            if f != kk:
                ax.courbe(c, 'doux', 1.2, 0.7, pointille=True)
        ax.courbe(courbes[kk], 'accent1', 2.2)
        if taux:
            yv = T.taux_rotation(kk, lat, dec, h)
        else:
            yv = None
            for i in range(len(courbes[kk]) - 1):
                (ha, va), (hb, vb) = courbes[kk][i], courbes[kk][i + 1]
                if ha <= h <= hb:
                    yv = va + (vb - va) * (h - ha) / (hb - ha)
                    break
        if yv is not None:
            dessin.disque(p, ax.px(h), ax.py(max(y0, min(y1, yv))), 4.5, 'accent2')
        p.restore()
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_telescopefoci_n_' + k), 'accent1', centre=False, fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_telescopefoci_legende_autres'), 'doux', centre=False, fond=True)

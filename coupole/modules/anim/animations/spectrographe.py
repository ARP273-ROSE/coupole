"""Spectrographe et résolution spectrale.  Deux montages : (1) le spectrographe à réseau (fente, collimateur, réseau,
caméra) dessiné avec ses vrais angles (équation des réseaux), et le spectre obtenu d'une lampe, d'une nébuleuse ou des
deux raies du cours : profil instrumental calculé (fente × diffraction du réseau), raies résolues ou non ; (2) la
résolution R selon la largeur de fente : limite de la fente λ/Δλ_fente, limite du réseau R = m N, et R = λ/FWHM du
profil, comparées au R nécessaire et aux spectrographes cités par le cours.  Calculs : ``spectrographe.py``."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor

from ....core.i18n import tr
from .. import dessin, spectrographe as S
from ..base import Animation, nombre
from ..graphe import Axes
from ..lumiere import couleur_longueur_onde

MONTAGES = ('spectrographe', 'resolution')
N_SPECTRE = 400
DEMI_RESEAU = 0.35            # demi-longueur du réseau dessiné (les longueurs du schéma ne sont pas à l'échelle)
D_COLL, D_FENTE, D_CAM, D_DET = 1.1, 1.0, 1.1, 1.0


def couleur(lam: float) -> QColor:
    return QColor(*couleur_longueur_onde(lam))


def axes_egales(r, x0, x1, y0, y1, marges):
    """Axes de même échelle en x et en y, centrés sur le cadre demandé."""
    g, h, d, b = marges
    w, hh = max(10.0, r.width() - g - d), max(10.0, r.height() - h - b)
    s = max((x1 - x0) / w, (y1 - y0) / hh)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return Axes(r, cx - s * w / 2.0, cx + s * w / 2.0, cy - s * hh / 2.0, cy + s * hh / 2.0, marges=marges)


def entier(x: float) -> str:
    return nombre(x, 0)


class Spectrographe(Animation):
    ID = 'spectrograph'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_spectrograph_m_' + k, k) for k in MONTAGES], 'spectrographe')
        self.source = self.choix('source', [('anim_spectrograph_s_' + k, k) for k in S.SOURCES_ORDRE], 'sodium')
        self.reseau = self.choix('reseau', [('anim_spectrograph_r_%d' % k, str(k)) for k in S.RESEAUX], '1200')
        self.ordre = self.choix('ordre', [('anim_spectrograph_o_%d' % k, str(k)) for k in (1, 2, 3, 4)], '1')
        self.telescope = self.choix('telescope', [('anim_spectrograph_t_' + k, k) for k, _ in S.TELESCOPES], 'vlt')
        self.incidence = self.curseur('incidence', 0.0, 75.0, 45.0, dec=1, unite='°')
        self.longueur = self.curseur('longueur', 5.0, 200.0, 50.0, dec=0, unite='mm')
        self.fente = self.curseur('fente', 5.0, 500.0, 50.0, dec=0, unite='µm', log=True)
        self.f_coll = self.curseur('f_coll', 100.0, 2000.0, 500.0, dec=0, unite='mm')
        self.f_cam = self.curseur('f_cam', 100.0, 2000.0, 500.0, dec=0, unite='mm')

    # ------------------------------------------------------------ calculs
    def lam0(self) -> float:
        l1, l2 = S.paire(self.source.currentData())
        return 0.5 * (l1 + l2)

    def d_tel(self) -> float:
        return dict(S.TELESCOPES)[self.telescope.currentData()]

    def inst(self, lam: float | None = None) -> dict:
        return S.instrument(self.lam0() if lam is None else lam, float(self.reseau.currentData()),
                            int(self.ordre.currentData()), self.incidence.value(), self.longueur.value(),
                            self.fente.value(), self.f_coll.value(), self.f_cam.value(), self.d_tel())

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        src = self.source.currentData()
        lam = self.lam0()
        d = self.inst()
        m, rho = int(self.ordre.currentData()), int(self.reseau.currentData())
        l1, l2 = S.paire(src)
        sep = S.separation(src, d['fente_nm'], d['delta'])
        if d['possible']:
            beta = tr('anim_spectrograph_beta', b=nombre(d['beta'], 1), l=nombre(lam, 2))
            disp = tr('anim_spectrograph_dispersion', d=nombre(d['dispersion'], 3), i=entier(d['image_fente']),
                      x=nombre(abs(l2 - l1) / d['dispersion'] * 1000.0, 0))
        else:
            beta = tr('anim_spectrograph_impossible', s=nombre(m * rho * lam * 1e-6 - math.sin(math.radians(
                self.incidence.value())), 3))
            disp = '—'
        limite = 'fente' if d['fente_nm'] > d['delta'] else 'reseau'
        th = S.largeur_thermique(src)
        if th is None:
            therm = tr('anim_spectrograph_thermique_lampe')
        else:
            v = th / l1 * S.C_KMS
            therm = tr('anim_spectrograph_thermique_large' if th > d['fwhm'] else 'anim_spectrograph_thermique',
                       t=nombre(th, 4), v=nombre(v, 1))
        return [(tr('anim_spectrograph_v_source'), tr('anim_spectrograph_desc_' + src)),
                (tr('anim_spectrograph_v_beta'), beta),
                (tr('anim_spectrograph_v_traits'), tr('anim_spectrograph_traits', n=entier(d['n']), r=entier(d['r_diff']),
                                                      d=nombre(d['delta'], 4))),
                (tr('anim_spectrograph_v_fente'), tr('anim_spectrograph_fente_val', a=nombre(d['fente_nm'], 4),
                                                     r=entier(d['r_fente']))),
                (tr('anim_spectrograph_v_profil'), tr('anim_spectrograph_profil', w=nombre(d['fwhm'], 4),
                                                      r=entier(d['r_instr']), v=nombre(d['dv'], 1))),
                (tr('anim_spectrograph_v_limite'), tr('anim_spectrograph_limite_' + limite)),
                (tr('anim_spectrograph_v_paire'), tr('anim_spectrograph_paire', s=nombre(abs(l2 - l1), 3),
                                                     r=entier(S.r_necessaire(src)))),
                (tr('anim_spectrograph_v_etat'), tr('anim_spectrograph_etat_' + sep['etat'],
                                                    c=nombre(100.0 * min(sep['creux'], 1.0), 0))
                 if d['possible'] else '—'),
                (tr('anim_spectrograph_v_dispersion'), disp),
                (tr('anim_spectrograph_v_ciel'), tr('anim_spectrograph_ciel', p=nombre(d['fente_ciel'], 2),
                                                    t=tr('anim_spectrograph_t_' + self.telescope.currentData()),
                                                    n=nombre(d['f_tel'], 1), w=entier(d['faisceau']))),
                (tr('anim_spectrograph_v_thermique'), therm),
                (tr('anim_spectrograph_v_ifu'), tr('anim_spectrograph_ifu'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones(rect, 2, 0.55)
        if self.montage.currentData() == 'spectrographe':
            self._schema(p, dessin.cadre(p, z[0], tr('anim_spectrograph_t_schema')))
        else:
            self._courbe_r(p, dessin.cadre(p, z[0], tr('anim_spectrograph_t_resolution')))
        self._spectre(p, dessin.cadre(p, z[1], tr('anim_spectrograph_t_spectre')))

    @staticmethod
    def _directions(alpha_deg: float, beta_deg: float):
        a, b = math.radians(alpha_deg), math.radians(beta_deg)
        return (math.sin(a), -math.cos(a)), (-math.sin(b), math.cos(b))

    def _schema(self, p, r):
        if r.width() < 80 or r.height() < 80:
            return
        d = self.inst()
        al = self.incidence.value()
        rho, m = float(self.reseau.currentData()), int(self.ordre.currentData())
        b0 = d['beta'] if d['possible'] else 0.0
        din, dout = self._directions(al, b0)
        ca = math.cos(math.radians(al))
        coll = (-din[0] * D_COLL, -din[1] * D_COLL)
        fente = (coll[0] - din[0] * D_FENTE, coll[1] - din[1] * D_FENTE)
        cam = (dout[0] * D_CAM, dout[1] * D_CAM)
        det = (cam[0] + dout[0] * D_DET, cam[1] + dout[1] * D_DET)
        xs = [fente[0], coll[0], cam[0], det[0], -0.5, 0.5]
        ys = [fente[1], coll[1], cam[1], det[1], -0.2, 0.2]
        mx = 0.25
        ax = axes_egales(r, min(xs) - mx, max(xs) + mx, min(ys) - mx, max(ys) + mx, marges=(8, 6, 8, 22)).avec(p)

        def pt(q):
            return QPointF(ax.px(q[0]), ax.py(q[1]))
        p.save()
        p.setClipRect(ax.r)
        demi_w = DEMI_RESEAU * ca
        perp_in = (din[1], -din[0])
        # faisceau incident : fente → collimateur → réseau
        p.setPen(dessin.stylo('texte', 1.0, 0.75))
        for s in (-1.0, 1.0):
            e = (coll[0] + s * demi_w * perp_in[0], coll[1] + s * demi_w * perp_in[1])
            t = -e[1] / din[1]                  # jusqu'au plan du réseau (y = 0)
            g = (e[0] + din[0] * t, e[1] + din[1] * t)
            p.drawLine(pt(fente), pt(e))
            p.drawLine(pt(e), pt(g))
        # éventail des couleurs (rayons centraux, 400 à 700 nm, quand l'ordre existe)
        perp_cam = (dout[1], -dout[0])
        for k in range(13):
            lam = 400.0 + 25.0 * k
            b = S.angle_sortie(lam, rho, m, al)
            if b is None:
                continue
            u = self._directions(al, b)[1]
            cosu = u[0] * dout[0] + u[1] * dout[1]
            if cosu <= 0.2:
                continue
            q = (u[0] * D_CAM / cosu, u[1] * D_CAM / cosu)
            f = (cam[0] + D_DET * u[0] / cosu, cam[1] + D_DET * u[1] / cosu)
            p.setPen(dessin.stylo(couleur(lam), 1.0, 0.55))
            p.drawLine(pt((0.0, 0.0)), pt(q))
            p.drawLine(pt(q), pt(f))
        # les raies de la source : faisceaux complets
        for lam, _ in S.raies(self.source.currentData()):
            b = S.angle_sortie(lam, rho, m, al)
            if b is None:
                continue
            u = self._directions(al, b)[1]
            cosu = u[0] * dout[0] + u[1] * dout[1]
            if cosu <= 0.2:
                continue
            f = (cam[0] + D_DET * u[0] / cosu, cam[1] + D_DET * u[1] / cosu)
            p.setPen(dessin.stylo(couleur(lam), 1.4, 0.9))
            for s in (-1.0, 1.0):
                g = (s * DEMI_RESEAU, 0.0)
                # du point g du réseau, parallèle à u, jusqu'au plan de la caméra
                t = ((cam[0] - g[0]) * dout[0] + (cam[1] - g[1]) * dout[1]) / cosu
                q = (g[0] + t * u[0], g[1] + t * u[1])
                p.drawLine(pt(g), pt(q))
                p.drawLine(pt(q), pt(f))
        # optiques
        p.setPen(dessin.stylo('soleil', 3.0))
        p.drawLine(pt((-DEMI_RESEAU, 0.0)), pt((DEMI_RESEAU, 0.0)))
        p.setPen(dessin.stylo('accent1', 2.4))
        h = demi_w * 1.15
        p.drawLine(pt((coll[0] - h * perp_in[0], coll[1] - h * perp_in[1])),
                   pt((coll[0] + h * perp_in[0], coll[1] + h * perp_in[1])))
        hc = demi_w * 1.6
        p.drawLine(pt((cam[0] - hc * perp_cam[0], cam[1] - hc * perp_cam[1])),
                   pt((cam[0] + hc * perp_cam[0], cam[1] + hc * perp_cam[1])))
        p.setPen(dessin.stylo('texte', 2.4))
        hd = 0.45
        p.drawLine(pt((det[0] - hd * perp_cam[0], det[1] - hd * perp_cam[1])),
                   pt((det[0] + hd * perp_cam[0], det[1] + hd * perp_cam[1])))
        hf = 0.06
        p.drawLine(pt((fente[0] - hf * perp_in[0], fente[1] - hf * perp_in[1])),
                   pt((fente[0] - 0.012 * perp_in[0], fente[1] - 0.012 * perp_in[1])))
        p.drawLine(pt((fente[0] + 0.012 * perp_in[0], fente[1] + 0.012 * perp_in[1])),
                   pt((fente[0] + hf * perp_in[0], fente[1] + hf * perp_in[1])))
        # normale au réseau
        p.setPen(dessin.stylo('doux', 1.0, 0.8, pointille=True))
        p.drawLine(pt((0.0, 0.0)), pt((0.0, 0.9)))
        p.restore()
        for nom, q in (('anim_spectrograph_n_fente', fente), ('anim_spectrograph_n_collimateur', coll),
                       ('anim_spectrograph_n_reseau', (0.0, -0.08)), ('anim_spectrograph_n_camera', cam),
                       ('anim_spectrograph_n_detecteur', det)):
            dessin.etiquette(p, ax.px(q[0]), ax.py(q[1]), tr(nom), 'texte')
        if not d['possible']:
            dessin.texte(p, ax.r.center().x(), ax.r.top() + 14, tr('anim_spectrograph_pas_d_ordre'), 'accent2', fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() + 12, tr('anim_spectrograph_echelle_schema'), 'doux', centre=False)

    def _spectre(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        src = self.source.currentData()
        d = self.inst()
        if not d['possible']:
            dessin.texte(p, r.center().x(), r.center().y(), tr('anim_spectrograph_pas_de_spectre'), 'accent2', fond=True)
            return
        x0, x1 = S.fenetre(src, d['fwhm'])
        xs = [x0 + (x1 - x0) * k / N_SPECTRE for k in range(N_SPECTRE + 1)]
        ys = S.spectre(src, xs, d['fente_nm'], d['delta'])
        mx = max(ys) or 1.0
        pts = [(x, y / mx) for x, y in zip(xs, ys)]
        ax = Axes(r, x0, x1, 0.0, 1.25, marges=(44, 22, 10, 30)).avec(p)
        dec = 0 if x1 - x0 > 20 else (1 if x1 - x0 > 2 else (2 if x1 - x0 > 0.2 else 3))
        ax.fond(p, tr('anim_spectrograph_axe_lambda'), tr('anim_spectrograph_axe_intensite'),
                fmt_x=lambda v: nombre(v, dec), n_x=5)
        # bande colorée : le spectre tel qu'il tombe sur le détecteur
        p.save()
        p.setPen(Qt.PenStyle.NoPen)
        n = N_SPECTRE // 2
        larg = ax.r.width() / n
        for k in range(n):
            x = xs[2 * k + 1]
            v = ys[2 * k + 1] / mx
            rr, gg, bb = couleur_longueur_onde(x)
            f = max(0.0, min(1.0, v))
            p.setBrush(QColor(int(rr * f), int(gg * f), int(bb * f)))
            p.drawRect(QRectF(ax.r.left() + k * larg, r.top() + 2, larg + 0.6, 16))
        p.restore()
        for lam, _ in S.raies(src):
            ax.verticale(lam, 'doux', 1.0)
        ax.remplir(pts, 'accent1', 0.18, base=0.0)
        ax.courbe(pts, 'accent1', 2.0)
        sep = S.separation(src, d['fente_nm'], d['delta'])
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_spectrograph_etat_court_' + sep['etat']),
                     'accent2', centre=False, fond=True)
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 30, tr('anim_spectrograph_legende_raies'), 'doux', centre=False,
                     fond=True)

    def _courbe_r(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        src = self.source.currentData()
        lam = self.lam0()
        rho, m = float(self.reseau.currentData()), int(self.ordre.currentData())
        al, L = self.incidence.value(), self.longueur.value()
        cle = (lam, rho, m, al, L, self.f_coll.value())
        if getattr(self, '_courbe_cle', None) != cle:
            self._courbe_cle, self._courbe = cle, S.courbe_resolution(*cle)
        c = self._courbe
        d = self.inst()
        rn = S.r_necessaire(src)
        valeurs = [v for _, a, b in c for v in (a, b)] + [d['r_diff'], rn] + [x for _, x in S.INSTRUMENTS]
        y0, y1 = max(10.0, min(valeurs) / 2.0), max(valeurs) * 2.0
        ax = Axes(r, 5.0, 500.0, y0, y1, xlog=True, ylog=True, marges=(56, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_spectrograph_axe_fente'), tr('anim_spectrograph_axe_r'))
        for k, v in S.INSTRUMENTS:
            ax.horizontale(v, 'doux', 1.0, etiquette=tr('anim_spectrograph_i_' + k))
        ax.horizontale(rn, 'meridien', 1.4, etiquette=tr('anim_spectrograph_r_necessaire'))
        ax.horizontale(d['r_diff'], 'accent3', 1.4, pointille=False, etiquette=tr('anim_spectrograph_r_mn'))
        ax.courbe([(s, a) for s, a, _ in c], 'accent2', 1.6, pointille=True)
        ax.courbe([(s, b) for s, _, b in c], 'accent1', 2.4)
        dessin.disque(p, ax.px(self.fente.value()), ax.py(d['r_instr']), 4.5, 'accent1')
        dessin.texte(p, ax.r.left() + 8, ax.r.bottom() - 28, tr('anim_spectrograph_legende_fente'), 'accent2',
                     centre=False, fond=True)
        dessin.texte(p, ax.r.left() + 8, ax.r.bottom() - 10, tr('anim_spectrograph_legende_fwhm'), 'accent1',
                     centre=False, fond=True)

"""Optique adaptative et étoile laser.  Le front d'onde turbulent d'une étoile guide passe par un analyseur de
Shack-Hartmann (micro-lentilles, taches déplacées par la pente locale) ; le calcul pilote un miroir déformable à n × n
actionneurs, qui retire la partie « basse » du front d'onde ; l'image de l'étoile, sans et avec optique adaptative,
montre le rapport de Strehl gagné.  Le bilan d'erreur classique (fitting, retard, anisoplanétisme) est comparé à la
simulation ; l'étoile laser sodium (90 km) montre l'effet de cône et le basculement qu'elle ne peut pas mesurer.
Calculs : ``optique_adaptative.py`` (écran de ``turbulence.py``, FFT de ``pupille.py``)."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt

from ....core.i18n import tr
from .. import dessin, optique_adaptative as O, turbulence as T
from ..base import Animation, nombre
from ..graphe import Axes
from .jwst import couleurs_tache, qimage_rgb
from .seeing import couleurs_phase, eclat, sec_texte

LAMS = [0.5 + 0.025 * k for k in range(81)]          # 0,5 … 2,5 µm (courbe du Strehl selon λ)
Z_HAUT = 100_000.0                                   # m : sommet du schéma de géométrie


def marechal(strehl: float, variance: float) -> str:
    """Strehl exp(−σ²) écrit, signalé comme approximation au-delà de σ² = 1 rad² (domaine de Maréchal étendu)."""
    if variance > 1.0:
        return tr('anim_adaptiveoptics_hors_marechal', e=nombre(strehl, 3))
    return nombre(strehl, 3)


def grille(rect: QRectF):
    """Huit panneaux : 2 lignes × 4 colonnes si la toile est large, sinon 4 lignes × 2 colonnes."""
    w, h = rect.width(), rect.height()
    cols = 4 if w >= 1.25 * h else 2
    lignes = 8 // cols
    lw, lh = w / cols, h / lignes
    return [QRectF(rect.x() + (i % cols) * lw, rect.y() + (i // cols) * lh, lw, lh) for i in range(8)]


def y_altitude(z: float) -> float:
    """Ordonnée (0–1) du schéma pour l'altitude z (m) : racine carrée, pour voir la couche basse et le sodium."""
    return math.sqrt(max(0.0, z) / Z_HAUT)


class OptiqueAdaptative(Animation):
    ID = 'adaptiveoptics'
    ANIMEE = True
    LECTURE_AU_DEPART = True

    def construire(self):
        self.d = self.curseur('d', 0.5, 8.2, 8.2, dec=2, unite='m', log=True)
        self.r0 = self.curseur('r0', 3.0, 40.0, 12.0, dec=1, unite='cm', log=True)
        self.lam = self.curseur('lambda', 0.5, 2.2, 2.2, dec=2, unite='µm', log=True)
        self.n_act = self.curseur('actionneurs', 2.0, float(O.N_ACT_MAX), 20.0, dec=0)
        self.freq = self.curseur('frequence', 50.0, 3000.0, 1000.0, dec=0, unite='Hz', log=True)
        self.vent = self.curseur('vent', 0.0, 30.0, 10.0, dec=1, unite='m·s⁻¹')
        self.theta = self.curseur('theta', 0.0, 60.0, 0.0, dec=1, unite='″')
        self.h = self.curseur('h', 0.5, 15.0, 3.0, dec=1, unite='km')
        self.guide = self.choix('guide', [('anim_adaptiveoptics_g_' + k, k) for k in O.GUIDES], 'naturelle')
        self.c_tt = self.coche('tiptilt', True)
        self.c_etirer = self.coche('etirer', False)
        self.b_ecran = self.bouton('anim_adaptiveoptics_nouvel_ecran', self.nouvel_ecran)
        self._caches = {}
        self.guide.currentIndexChanged.connect(lambda *_: self._utiles())
        self._utiles()
        self.etat_initial()

    def _utiles(self):
        self.montrer([(self.c_tt, self.guide.currentData() == 'laser')])

    def etat_initial(self):
        self.graine = 1
        self.temps = 0.0

    # ------------------------------------------------------------ calculs (mis en cache)
    def _cle_sys(self):
        return (self.d.value(), self.r0.value(), self.lam.value(), int(round(self.n_act.value())), self.freq.value(),
                self.vent.value(), self.theta.value(), self.h.value(), self.guide.currentData(),
                self.c_tt.isChecked(), self.graine)

    def systeme(self) -> O.Systeme:
        cle = self._cle_sys()
        c = self._caches.get('sys')
        if c is None or c[0] != cle:
            d, r0, lam, n, f, v, th, h, g, tt, gr = cle
            c = (cle, O.Systeme(d, r0 / 100.0, lam, n, f, v, th, 1000.0 * h, g, tt, gr))
            self._caches = {'sys': c}
        return c[1]

    def _memo(self, nom, cle, calcul):
        c = self._caches.get(nom)
        if c is None or c[0] != cle:
            c = (cle, calcul())
            self._caches[nom] = c
        return c[1]

    # ------------------------------------------------------------ actions
    def avancer(self, dt: float):
        self.temps += dt * T.RALENTI

    def nouvel_ecran(self):
        self.graine += 1
        self.temps = 0.0
        self.rafraichir()

    def reglage_change(self):
        if not getattr(self, '_silence', False):
            super().reglage_change()

    def reinitialiser(self):
        self._silence = True
        try:
            super().reinitialiser()
        finally:
            self._silence = False
        self._utiles()

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        s = self.systeme()
        t = self.temps
        mo = s.modele()
        ld = s.lam * 1e-6 / s.d * T.SEC_PAR_RAD
        seeing = T.FWHM_SEEING * s.lam * 1e-6 / s.r0l * T.SEC_PAR_RAD
        I0, I1 = s.image_sans(t), s.image_avec(t)
        v0, v1 = O.variance(s.phase(t), s.t), O.variance(s.residu(t), s.t)
        nm = math.sqrt(v1) * s.lam * 1000.0 / (2.0 * math.pi)
        g = s.guide
        if g == 'laser':
            guide = tr('anim_adaptiveoptics_guide_laser_' + ('tt' if s.tt_naturel else 'sans_tt'),
                       a=nombre(100.0 * s.alpha * s.d, 0) if s.d < 1 else nombre(s.alpha * s.d, 2),
                       u='cm' if s.d < 1 else 'm', t=nombre(s.theta_sec, 1))
        else:
            guide = tr('anim_adaptiveoptics_guide_naturelle', t=nombre(s.theta_sec, 1))
        e_mo = marechal(mo['strehl'], mo['total'])
        if mo['aniso'] is None:
            bilan = tr('anim_adaptiveoptics_bilan_laser', f=nombre(mo['fitting'], 3), r=nombre(mo['temporel'], 3),
                       s=nombre(mo['total'], 3), e=e_mo)
        else:
            bilan = tr('anim_adaptiveoptics_bilan', f=nombre(mo['fitting'], 3), r=nombre(mo['temporel'], 3),
                       a=nombre(mo['aniso'], 3), s=nombre(mo['total'], 3), e=e_mo)
        return [
            (tr('anim_adaptiveoptics_v_r0'), tr('anim_adaptiveoptics_r0_a', r=nombre(100.0 * s.r0l, 1),
                                                 s=sec_texte(seeing), l=sec_texte(ld))),
            (tr('anim_adaptiveoptics_v_actionneurs'), tr('anim_adaptiveoptics_actionneurs_n', n=s.n_act,
                                                          k=nombre(s.actionneurs(), 0),
                                                          d=nombre(100.0 * s.pas_act, 1),
                                                          q=nombre(s.pas_act / s.r0l, 2))),
            (tr('anim_adaptiveoptics_v_boucle'), tr('anim_adaptiveoptics_boucle_t', f=nombre(s.f_boucle, 0),
                                                     r=nombre(1000.0 * s.retard, 2),
                                                     t=nombre(mo['tau0_ms'], 1) if s.vent > 0 else '∞')),
            (tr('anim_adaptiveoptics_v_guide'), guide),
            (tr('anim_adaptiveoptics_v_theta0'), tr('anim_adaptiveoptics_theta0_t', t=nombre(mo['theta0_sec'], 1),
                                                     h=nombre(s.h / 1000.0, 1),
                                                     p=nombre(100.0 * s.recouvrement(), 0))),
            (tr('anim_adaptiveoptics_v_bilan'), bilan),
            (tr('anim_adaptiveoptics_v_residu'), tr('anim_adaptiveoptics_residu_t', n=nombre(nm, 0),
                                                     v=nombre(v1, 3), w=nombre(v0, 1))),
            (tr('anim_adaptiveoptics_v_strehl'), tr('anim_adaptiveoptics_strehl_t', a=nombre(float(I0.max()), 3),
                                                     b=nombre(float(I1.max()), 3),
                                                     m=marechal(math.exp(-v1), v1),
                                                     c=sec_texte(s.decalage_sec(I1)))),
            (tr('anim_adaptiveoptics_v_hypotheses'), tr('anim_adaptiveoptics_hypotheses_t')),
            (tr('anim_adaptiveoptics_v_echantillon'), tr('anim_adaptiveoptics_echantillon_t',
                                                          dx=nombre(100.0 * s.dx, 2), m=s.m,
                                                          t=nombre(1000.0 * t, 1))),
        ]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = grille(rect)
        s = self.systeme()
        t = self.temps
        phi = s.phase(t)
        dedans = s.t > 0.5
        sature = 2.0 * float(np.std(phi[dedans])) if np.any(dedans) else 1.0
        self._panneau_sh(p, dessin.cadre(p, z[0], tr('anim_adaptiveoptics_t_sh')), s, sature)
        self._panneau_carte(p, dessin.cadre(p, z[1], tr('anim_adaptiveoptics_t_miroir', n=s.n_act)), s,
                            'miroir', lambda: s.correction(t), sature, actionneurs=True)
        self._panneau_carte(p, dessin.cadre(p, z[2], tr('anim_adaptiveoptics_t_corrige')), s,
                            'corrige', lambda: s.residu(t), sature)
        self._panneau_geometrie(p, dessin.cadre(p, z[3], tr('anim_adaptiveoptics_t_geometrie')), s)
        log = self.c_etirer.isChecked()
        I0, I1 = s.image_sans(t), s.image_avec(t)
        self._panneau_image(p, dessin.cadre(p, z[4], tr('anim_adaptiveoptics_t_sans', s=nombre(float(I0.max()), 3))),
                            s, 'sans', I0, log)
        self._panneau_image(p, dessin.cadre(p, z[5], tr('anim_adaptiveoptics_t_avec', s=nombre(float(I1.max()), 3))),
                            s, 'avec', I1, log)
        self._panneau_bilan(p, dessin.cadre(p, z[6], tr('anim_adaptiveoptics_t_bilan')), s)
        self._panneau_lambda(p, dessin.cadre(p, z[7], tr('anim_adaptiveoptics_t_lambda')), s)

    @staticmethod
    def _carre(r, marge_g=40.0, marge_b=30.0):
        cote = max(10.0, min(r.width() - marge_g - 6.0, r.height() - marge_b - 4.0))
        x = r.x() + marge_g + (r.width() - marge_g - 6.0 - cote) / 2.0
        return QRectF(x - marge_g, r.y(), cote + marge_g + 6.0, cote + marge_b + 4.0)

    def _axes_pupille(self, p, r, s):
        demi = s.m * s.dx / 2.0
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        fmt = lambda v: nombre(v, 2 if demi < 1 else 1)
        ax.fond(p, tr('anim_adaptiveoptics_axe_m'), '', grille=False, fmt_x=fmt, fmt_y=fmt, n_x=4, n_y=4)
        return ax

    def _image_phase(self, nom, s, w, sature):
        cle = (self._cle_sys(), self.temps, nom)
        return self._memo('img_' + nom, cle, lambda: qimage_rgb(couleurs_phase(s.t, w(), sature)))

    def _panneau_sh(self, p, r, s, sature):
        if r.width() < 60 or r.height() < 60:
            return
        ax = self._axes_pupille(p, r, s)
        mes = s.mesure(self.temps)
        dedans = s.t > 0.5
        moy = float(np.mean(mes[dedans])) if np.any(dedans) else 0.0
        img = self._image_phase('mesure', s, lambda: mes - moy, sature)
        p.save()
        p.drawImage(ax.r, img)
        pentes = s.pentes(self.temps)
        pas = s.pas_act
        cote = ax.px(pas) - ax.px(0.0)
        if pentes and cote >= 3.0:
            # taches : déplacement proportionnel à la pente, écart type ramené à 0,22 sous-pupille (échelle exagérée)
            gx = np.array([q[2] for q in pentes])
            gy = np.array([q[3] for q in pentes])
            gx, gy = gx - gx.mean(), gy - gy.mean()
            e = math.sqrt(float(np.mean(gx * gx + gy * gy))) or 1.0
            k = 0.22 * pas / e
            p.setPen(dessin.stylo('grille', 0.8, 0.55))
            p.setBrush(Qt.BrushStyle.NoBrush)
            for cx, cy, _, _ in pentes:
                p.drawRect(QRectF(ax.px(cx - pas / 2.0), ax.py(cy + pas / 2.0), cote, cote))
            rayon = max(1.0, min(2.5, 0.12 * cote))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(dessin.c('texte'))
            for (cx, cy, _, _), a, b in zip(pentes, gx, gy):
                p.drawEllipse(QPointF(ax.px(cx + k * a), ax.py(cy + k * b)), rayon, rayon)
        p.restore()

    def _panneau_carte(self, p, r, s, nom, w, sature, actionneurs=False):
        if r.width() < 60 or r.height() < 60:
            return
        ax = self._axes_pupille(p, r, s)
        img = self._image_phase(nom, s, w, sature)
        p.save()
        p.drawImage(ax.r, img)
        pas = s.pas_act
        if actionneurs and ax.px(pas) - ax.px(0.0) >= 4.0:
            n = s.n_act
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(dessin.c('texte', 0.7))
            for i in range(n + 1):
                for j in range(n + 1):
                    x, y = -s.d / 2.0 + j * pas, -s.d / 2.0 + i * pas
                    if math.hypot(x, y) <= s.d / 2.0 + 0.5 * pas:
                        p.drawEllipse(QPointF(ax.px(x), ax.py(y)), 1.3, 1.3)
        p.restore()

    def _panneau_image(self, p, r, s, nom, I, log):
        if r.width() < 60 or r.height() < 60:
            return
        demi = s.demi * s.pixel_sec
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        fmt = (lambda v: nombre(v, 2)) if demi < 1 else (lambda v: nombre(v, 1))
        ax.fond(p, tr('anim_adaptiveoptics_axe_sec'), '', grille=False, fmt_x=fmt, fmt_y=fmt, n_x=4, n_y=4)
        img = self._memo('img_' + nom, (self._cle_sys(), self.temps, log),
                         lambda: qimage_rgb(couleurs_tache(eclat(I, log))))
        p.save()
        p.drawImage(ax.r, img)
        ray = 1.22 * s.lam * 1e-6 / s.d * T.SEC_PAR_RAD
        if ray < demi:
            p.setPen(dessin.stylo('accent3', 1.2, 0.8, pointille=True))
            p.setBrush(Qt.BrushStyle.NoBrush)
            rp = ax.px(ray) - ax.px(0.0)
            p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rp, rp)
        p.restore()

    def _panneau_geometrie(self, p, r, s):
        if r.width() < 60 or r.height() < 60:
            return
        ax = Axes(r, -1.0, 1.0, -0.06, 1.04, marges=(8, 8, 8, 8)).avec(p)
        p.save()
        p.setClipRect(ax.r)
        demi = 0.16                                   # demi-pupille dessinée (largeurs à l'échelle de D)
        e = demi / (s.d / 2.0)                        # unités du schéma par mètre (horizontalement)
        yh = y_altitude(s.h)
        yna = y_altitude(O.H_SODIUM)
        # couche de sodium (85–95 km) et couche turbulente
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dessin.c('accent2', 0.18))
        p.drawRect(QRectF(ax.px(-1.0), ax.py(y_altitude(95_000.0)), ax.px(1.0) - ax.px(-1.0),
                          ax.py(y_altitude(85_000.0)) - ax.py(y_altitude(95_000.0))))
        p.setBrush(dessin.c('accent3', 0.22))
        p.drawRect(QRectF(ax.px(-1.0), ax.py(yh + 0.025), ax.px(1.0) - ax.px(-1.0), ax.py(yh - 0.025) - ax.py(yh + 0.025)))
        dessin.texte(p, ax.px(-0.97), ax.py(yna) - 10, tr('anim_adaptiveoptics_geo_sodium'), 'accent2', centre=False)
        dessin.texte(p, ax.px(-0.97), ax.py(yh) - 12, tr('anim_adaptiveoptics_geo_couche', h=nombre(s.h / 1000.0, 1)),
                     'accent3', centre=False)
        # faisceau de la cible : cylindre vertical
        p.setPen(dessin.stylo('accent1', 1.6))
        for x in (-demi, demi):
            p.drawLine(ax.pt(x, 0.0), ax.pt(x, 1.04))
        th = s.theta_sec / T.SEC_PAR_RAD
        zs = [Z_HAUT * (k / 24.0) ** 2 for k in range(25)]

        def faisceau(cle, pointille=False):
            p.setPen(dessin.stylo(cle, 1.4, 0.95, pointille=pointille))
            for x0 in (-demi, demi):
                pts = [ax.pt(x0 + th * z * e, y_altitude(z)) for z in zs]
                for a, b in zip(pts, pts[1:]):
                    p.drawLine(a, b)
        if s.guide == 'laser':
            p.setPen(dessin.stylo('accent2', 1.6))
            for x in (-demi, demi):
                p.drawLine(ax.pt(x, 0.0), ax.pt(0.0, yna))
            p.setPen(dessin.stylo('accent2', 2.2, 0.6))
            p.drawLine(ax.pt(0.0, 0.0), ax.pt(0.0, yna))
            dessin.disque(p, ax.px(0.0), ax.py(yna), 4.0, 'accent2')
            if s.tt_naturel:
                faisceau('doux', pointille=True)
            empreinte = (-s.alpha * demi, s.alpha * demi)
        else:
            faisceau('accent2')
            empreinte = (-demi + th * s.h * e, demi + th * s.h * e)
        # empreintes dans la couche : cible (bleu) et étoile guide (couleur du guide)
        p.setPen(dessin.stylo('accent1', 4.0, 0.9))
        p.drawLine(ax.pt(-demi, yh + 0.012), ax.pt(demi, yh + 0.012))
        p.setPen(dessin.stylo('accent2', 4.0, 0.9))
        p.drawLine(ax.pt(empreinte[0], yh - 0.012), ax.pt(empreinte[1], yh - 0.012))
        # télescope
        p.setPen(dessin.stylo('texte', 3.0))
        p.drawLine(ax.pt(-demi, 0.0), ax.pt(demi, 0.0))
        dessin.texte(p, ax.px(0.0), ax.py(0.0) + 10, tr('anim_adaptiveoptics_geo_telescope'), 'texte')
        p.restore()
        xl = ax.px(0.62)
        dessin.texte(p, xl, ax.py(0.42), tr('anim_adaptiveoptics_geo_cible'), 'accent1', fond=True)
        dessin.texte(p, xl, ax.py(0.42) + 18, tr('anim_adaptiveoptics_geo_' + s.guide), 'accent2', fond=True)

    def _panneau_bilan(self, p, r, s):
        if r.width() < 60 or r.height() < 60:
            return
        mo = s.modele()
        v1 = O.variance(s.residu(self.temps), s.t)
        barres = [('fitting', mo['fitting'], 'accent1'), ('temporel', mo['temporel'], 'accent1'),
                  ('aniso', mo['aniso'], 'accent1'), ('total', mo['total'], 'accent2'), ('simule', v1, 'accent3')]
        haut = max(0.05, max(v for _, v, _ in barres if v is not None)) * 1.25
        ax = Axes(r, 0.0, 5.0, 0.0, haut, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, '', tr('anim_adaptiveoptics_axe_rad2'), fmt_x=lambda v: '', n_x=5)
        for i, (k, v, cle) in enumerate(barres):
            dessin.texte(p, ax.px(i + 0.5), ax.r.bottom() + 11, tr('anim_adaptiveoptics_barre_' + k), 'doux')
            if v is None:
                dessin.texte(p, ax.px(i + 0.5), ax.py(0.0) - 10, '—', 'doux')
                continue
            x0, x1 = ax.px(i + 0.2), ax.px(i + 0.8)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(dessin.c(cle, 0.75))
            hv = min(v, haut)
            p.drawRect(QRectF(x0, ax.py(hv), x1 - x0, ax.py(0.0) - ax.py(hv)))
            dessin.texte(p, ax.px(i + 0.5), ax.py(hv) - 8, nombre(v, 3 if v < 10 else 1), 'texte', fond=True)

    def _panneau_lambda(self, p, r, s):
        if r.width() < 60 or r.height() < 60:
            return
        mo = s.modele()
        ax = Axes(r, LAMS[0], LAMS[-1], 0.0, 1.05, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_adaptiveoptics_axe_lambda'), tr('anim_adaptiveoptics_axe_strehl'),
                fmt_x=lambda v: nombre(v, 1))
        sl = self._memo('courbe', self._cle_sys(), lambda: O.strehl_lambda(mo['total'], s.lam, LAMS))
        ax.courbe(list(zip(LAMS, sl)), 'accent2', 2.0)
        for lb, x in (('J', 1.25), ('H', 1.65), ('K', 2.2)):
            ax.verticale(x, 'grille', 0.8)
            dessin.texte(p, ax.px(x), ax.r.top() + 10, lb, 'doux')
        ax.verticale(s.lam, 'accent3', 1.2)
        dessin.disque(p, ax.px(s.lam), ax.py(mo['strehl']), 4.0, 'accent2')
        dessin.disque(p, ax.px(s.lam), ax.py(min(1.05, float(s.image_avec(self.temps).max()))), 4.0, 'accent3')
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 26, tr('anim_adaptiveoptics_legende_modele'), 'accent2', centre=False,
                     fond=True)
        dessin.texte(p, xl, ax.r.top() + 44, tr('anim_adaptiveoptics_legende_simule'), 'accent3', centre=False,
                     fond=True)

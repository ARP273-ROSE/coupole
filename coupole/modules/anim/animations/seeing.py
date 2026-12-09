"""Seeing contre diffraction.  Un écran de phase de Kolmogorov (r₀ réglable) passe devant un télescope de diamètre D,
poussé par le vent : la pose courte montre l'image instantanée (une tache d'Airy qui danse si D < r₀, des tavelures si
D > r₀), la pose longue les accumule ; le profil moyen se compare à la pose longue théorique et à la tache d'Airy :
λ/r₀ contre λ/D.  Calculs : ``turbulence.py`` (écran par FFT et sous-harmoniques, FFT de l'image de ``pupille.py``)."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt

from ....core.i18n import tr
from .. import dessin, diffraction as Dif, turbulence as T
from ..base import Animation, nombre
from ..graphe import Axes
from .jwst import couleurs_tache, qimage_rgb

DECADES = 3.0
FROID = np.array([60.0, 110.0, 235.0])
CHAUD = np.array([225.0, 75.0, 45.0])
NEUTRE = np.array([235.0, 232.0, 220.0])
FOND = np.array([14.0, 16.0, 22.0])


def couleurs_phase(t, phi, sature: float):
    """Front d'onde : bleu en retard, rouge en avance (phase centrée, couleur la plus vive à ± sature), fond sombre
    hors de la pupille."""
    a = np.clip(phi / max(sature, 1e-9), -1.0, 1.0)[..., None]
    base = np.where(a < 0, NEUTRE * (1 + a) - FROID * a, NEUTRE * (1 - a) + CHAUD * a)
    return FOND + (base - FOND) * np.clip(t, 0, 1)[..., None]


def eclat(I, log: bool):
    """Image → 0–1 rapportée à son propre maximum : racine carrée, ou logarithme sur DECADES décades."""
    mx = float(np.max(I)) if np.size(I) else 0.0
    if mx <= 0:
        return np.zeros_like(I)
    v = I / mx
    if log:
        return np.clip((np.log10(np.maximum(v, 1e-30)) + DECADES) / DECADES, 0.0, 1.0)
    return np.sqrt(np.clip(v, 0.0, 1.0))


def sec_texte(x: float) -> str:
    """Angle en ″ (ou en mas sous 0,2″)."""
    if x < 0.2:
        return '%s mas' % nombre(1000.0 * x, 1 if x < 0.01 else 0)
    return '%s″' % nombre(x, 2 if x < 10 else 1)


class Seeing(Animation):
    ID = 'seeing'
    ANIMEE = True
    LECTURE_AU_DEPART = True

    def construire(self):
        self.d = self.curseur('d', 0.05, 8.2, 1.0, dec=2, unite='m', log=True)
        self.r0 = self.curseur('r0', 3.0, 40.0, 12.0, dec=1, unite='cm', log=True)
        self.lam = self.curseur('lambda', 0.4, 2.2, 0.5, dec=2, unite='µm', log=True)
        self.vent = self.curseur('vent', 0.0, 30.0, 10.0, dec=1, unite='m·s⁻¹')
        self.c_etirer = self.coche('etirer', False)
        self.b_ecran = self.bouton('anim_seeing_nouvel_ecran', self.nouvel_ecran)
        self.b_effacer = self.bouton('anim_seeing_effacer', self.effacer)
        self._caches = {}
        self.etat_initial()

    def etat_initial(self):
        self.graine = 1
        self.temps = 0.0
        self._cumul = None
        self._n = 0
        self._cle_cumul = None

    # ------------------------------------------------------------ calculs (mis en cache)
    def _cle_sim(self):
        return (self.d.value(), self.r0.value(), self.lam.value(), self.graine)

    def simulation(self) -> T.Simulation:
        cle = self._cle_sim()
        c = self._caches.get('sim')
        if c is None or c[0] != cle:
            c = (cle, T.Simulation(cle[0], cle[1] / 100.0, cle[2], cle[3]))
            self._caches['sim'] = c
        c[1].vent = self.vent.value()
        return c[1]

    def _memo(self, nom, cle, calcul):
        c = self._caches.get(nom)
        if c is None or c[0] != cle:
            c = (cle, calcul())
            self._caches[nom] = c
        return c[1]

    def pose_courte(self):
        s = self.simulation()
        return self._memo('courte', (self._cle_sim(), s.vent, self.temps), lambda: s.pose_courte(self.temps))

    def pose_longue(self):
        """Somme des poses courtes vues depuis le dernier changement de réglage, vent compris (au moins la pose courte
        du moment)."""
        cle = (self._cle_sim(), self.vent.value())
        if self._cle_cumul != cle or self._cumul is None:
            self._cle_cumul = cle
            self._cumul = self.pose_courte().copy()
            self._n = 1
        return self._cumul

    def theorie(self):
        """Profils théoriques sur 120 rayons au plus (cases 0 … demi − 1) : pose longue et tache d'Airy (1 au centre)."""
        s = self.simulation()
        cle = self._cle_sim()[:3]

        def calcul():
            k = np.linspace(0.0, s.demi - 1.0, min(s.demi, 120))
            th = k * s.pixel_sec / (s.lam * 1e-6 / s.d * T.SEC_PAR_RAD)          # en λ/D
            return k, T.pose_longue(th, s.d / s.r0l), [Dif.airy(math.pi * t) for t in th]
        return self._memo('theorie', cle, calcul)

    def fwhm_theorie_sec(self) -> float:
        s = self.simulation()
        return self._memo('fwhm', self._cle_sim()[:3], lambda: T.fwhm_pose_longue(s.d / s.r0l)) \
            * s.lam * 1e-6 / s.d * T.SEC_PAR_RAD

    # ------------------------------------------------------------ actions
    def avancer(self, dt: float):
        self.pose_longue()
        self.temps += dt * T.RALENTI
        self._cumul = self._cumul + self.pose_courte()
        self._n += 1

    def nouvel_ecran(self):
        self.graine += 1
        self.temps = 0.0
        self.rafraichir()

    def effacer(self):
        self._cumul = None
        self.rafraichir()

    def reglage_change(self):
        if not getattr(self, '_silence', False):
            super().reglage_change()

    def reinitialiser(self):
        """Sans recalcul à chaque réglage remis (un seul à la fin)."""
        self._silence = True
        try:
            super().reinitialiser()
        finally:
            self._silence = False

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        s = self.simulation()
        r0l = s.r0l
        ld = s.lam * 1e-6 / s.d * T.SEC_PAR_RAD
        lr = s.lam * 1e-6 / r0l * T.SEC_PAR_RAD
        I = self.pose_courte()
        L = self.pose_longue()
        fm = T.fwhm_mesuree(L) * s.pixel_sec
        dr = s.d / r0l
        out = [(tr('anim_seeing_v_r0'), tr('anim_seeing_r0_a', r=nombre(100.0 * r0l, 1), l=nombre(s.lam, 2))),
               (tr('anim_seeing_v_regime'), tr('anim_seeing_regime_' + ('diffraction' if dr < 1 else 'turbulence'),
                                                 q=nombre(dr, 2 if dr < 10 else 1))),
               (tr('anim_seeing_v_diffraction'), tr('anim_seeing_ld', a=sec_texte(ld), b=sec_texte(1.22 * ld))),
               (tr('anim_seeing_v_seeing'), tr('anim_seeing_lr', a=sec_texte(lr), b=sec_texte(T.FWHM_SEEING * lr))),
               (tr('anim_seeing_v_fwhm_theorie'), sec_texte(self.fwhm_theorie_sec())),
               (tr('anim_seeing_v_fwhm_mesuree'), tr('anim_seeing_mesure' if self._n > 1 else 'anim_seeing_mesure_un', f=sec_texte(fm) if fm > 0 else '—',
                                                      n=self._n)),
               (tr('anim_seeing_v_strehl'), nombre(float(np.max(I)), 3)),
               (tr('anim_seeing_v_tavelures'), nombre(dr * dr, 0) if dr > 1 else tr('anim_seeing_une_tache')),
               (tr('anim_seeing_v_tau0'), '%s ms' % nombre(T.tau0_ms(r0l, s.vent), 1) if s.vent > 0 else '—'),
               (tr('anim_seeing_v_temps'), '%s ms' % nombre(1000.0 * self.temps, 1)),
               (tr('anim_seeing_v_echantillon'), tr('anim_seeing_echantillon_' + ('tronque' if T.champ_tronque(r0l, s.dx)
                                                                                    else 'ok'),
                                                     dx=nombre(100.0 * s.dx, 2), m=s.m))]
        return out

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones(rect, 4, 0.8)
        s = self.simulation()
        self._panneau_phase(p, dessin.cadre(p, z[0], tr('anim_seeing_t_phase')), s)
        # images gardées tant que rien ne change (un réglage fait souvent peindre deux fois de suite)
        log = self.c_etirer.isChecked()
        cle = (self._cle_sim(), s.vent, self.temps, log)
        img = self._memo('img_courte', cle, lambda: qimage_rgb(couleurs_tache(eclat(self.pose_courte(), log))))
        self._panneau_image(p, dessin.cadre(p, z[1], tr('anim_seeing_t_courte')), img, s)
        self.pose_longue()
        cle = (self._cle_cumul, self._n, self.temps, log)
        img = self._memo('img_longue', cle, lambda: qimage_rgb(couleurs_tache(eclat(self.pose_longue(), log))))
        self._panneau_image(p, dessin.cadre(p, z[2], tr('anim_seeing_t_longue' if self._n > 1 else 'anim_seeing_t_longue_un', n=self._n)), img, s)
        self._panneau_profils(p, dessin.cadre(p, z[3], tr('anim_seeing_t_profils')), s)

    @staticmethod
    def _carre(r, marge_g=40.0, marge_b=30.0):
        cote = max(10.0, min(r.width() - marge_g - 6.0, r.height() - marge_b - 4.0))
        x = r.x() + marge_g + (r.width() - marge_g - 6.0 - cote) / 2.0
        return QRectF(x - marge_g, r.y(), cote + marge_g + 6.0, cote + marge_b + 4.0)

    def _panneau_phase(self, p, r, s):
        if r.width() < 60 or r.height() < 60:
            return
        demi = s.m * s.dx / 2.0
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        ax.fond(p, tr('anim_seeing_axe_m'), '', grille=False, fmt_x=lambda v: nombre(v, 2 if demi < 1 else 1),
                fmt_y=lambda v: nombre(v, 2 if demi < 1 else 1), n_x=4, n_y=4)
        def image():
            phi = s.phase(self.temps)
            dedans = s.t > 0.5
            moy = float(np.mean(phi[dedans])) if np.any(dedans) else 0.0
            ect = float(np.std(phi[dedans])) if np.any(dedans) else 0.0
            return qimage_rgb(couleurs_phase(s.t, phi - moy, 2.0 * ect))
        img = self._memo('img_phase', (self._cle_sim(), s.vent, self.temps), image)
        p.save()
        p.drawImage(ax.r, img)
        # r₀ à cette longueur d'onde, en barre d'échelle (si elle tient dans le panneau)
        if s.r0l < 1.8 * demi:
            y = -0.9 * demi
            x0 = -0.92 * demi
            p.setPen(dessin.stylo('texte', 2.5))
            p.drawLine(ax.pt(x0, y), ax.pt(x0 + s.r0l, y))
            dessin.texte(p, ax.px(x0 + s.r0l / 2.0), ax.py(y) - 9, 'r₀', 'texte', fond=True)
        p.restore()

    def _panneau_image(self, p, r, img, s):
        if r.width() < 60 or r.height() < 60:
            return
        demi = s.demi * s.pixel_sec
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        fmt = (lambda v: nombre(v, 2)) if demi < 1 else (lambda v: nombre(v, 1))
        ax.fond(p, tr('anim_seeing_axe_sec'), '', grille=False, fmt_x=fmt, fmt_y=fmt, n_x=4, n_y=4)
        p.save()
        p.drawImage(ax.r, img)
        # cercle de la tache d'Airy (1,22 λ/D) pour l'échelle
        ray = 1.22 * s.lam * 1e-6 / s.d * T.SEC_PAR_RAD
        if ray < demi:
            p.setPen(dessin.stylo('accent3', 1.2, 0.8, pointille=True))
            p.setBrush(Qt.BrushStyle.NoBrush)
            rp = ax.px(ray) - ax.px(0.0)
            p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rp, rp)
        p.restore()

    def _panneau_profils(self, p, r, s):
        if r.width() < 60 or r.height() < 60:
            return
        pix = s.pixel_sec
        xmax = s.demi * pix
        ax = Axes(r, 0.0, xmax, 0.0, 1.08, marges=(46, 6, 10, 30)).avec(p)
        fmt = (lambda v: nombre(v, 2)) if xmax < 1 else (lambda v: nombre(v, 1))
        ax.fond(p, tr('anim_seeing_axe_rayon'), tr('anim_seeing_axe_intensite'), fmt_x=fmt)
        ax.horizontale(0.5, 'grille', 1.0)
        k, th, airy = self.theorie()
        ax.courbe([(x * pix, v) for x, v in zip(k, airy)], 'doux', 1.4, 0.9)
        if th[0] > 0:
            ax.courbe([(x * pix, v / th[0]) for x, v in zip(k, th)], 'accent2', 1.6, 0.95, pointille=True)
        m = self._memo('profil', (self._cle_cumul, self._n, self.temps), lambda: T.profil_moyen(self.pose_longue()))
        if m and m[0][1] > 0:
            mx = max(v for _, v in m)
            ax.courbe([(x * pix, v / mx) for x, v in m], 'accent1', 2.2)
        ax.verticale(0.5 * self.fwhm_theorie_sec(), 'accent2', 1.0)
        xl = ax.r.left() + 0.66 * ax.r.width()
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_seeing_legende_mesure'), 'accent1', fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_seeing_legende_theorie'), 'accent2', fond=True)
        dessin.texte(p, xl, ax.r.top() + 48, tr('anim_seeing_legende_airy'), 'doux', fond=True)

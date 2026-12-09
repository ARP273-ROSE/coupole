"""Les aberrations optiques (Seidel).  Trois montages : (1) l'image d'un point : front d'onde W, tache de diffraction
par FFT et rayons tracés, rapport de Strehl selon la défocalisation (meilleur foyer) ; (2) le champ : une grille de
points vue à travers le système (taches de chaque point, distorsion), surfaces focales sagittale, tangentielle et de
Petzval, distorsion selon H ; (3) les combinaisons de miroirs : ce que corrigent le paraboloïde (Newton), le
Cassegrain, le Ritchey-Chrétien et l'anastigmat à trois miroirs (JWST).  Calculs : ``seidel.py`` (FFT de
``pupille.py``).  Tracé exact des miroirs : « Foyers et trains de miroirs » ; chromatisme : « Lentilles »."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt

from ....core.i18n import tr
from .. import dessin, seidel as S
from ..base import Animation, nombre
from ..graphe import Axes
from .jwst import couleurs_tache, qimage_rgb
from .seeing import couleurs_phase, eclat

MONTAGES = ('point', 'champ', 'telescopes')
INDICES = {'w040': '₀₄₀', 'w131': '₁₃₁', 'w222': '₂₂₂', 'w220': '₂₂₀', 'w311': '₃₁₁'}
N_GRILLE = 7                 # points du champ par côté
DEMI_CHAMP = math.sqrt(0.5)  # carré de champ inscrit dans H ≤ 1
N_FRONT = 64                 # cases de la carte du front d'onde
F_MIN, F_MAX = 4.0, 32.0
ZOOMS = (5.0, 10.0, 20.0)     # demi-largeurs possibles de la vue de la tache (λ/D)


def lambda_texte(x: float, dec: int = 2) -> str:
    return '%s λ' % nombre(x, dec)


class Seidel(Animation):
    ID = 'aberrations'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_aberrations_m_' + k, k) for k in MONTAGES], 'point')
        self.telescope = self.choix('telescope', [('anim_aberrations_c_' + k, k) for k in S.COMBINAISONS], 'rc')
        self.w040 = self.curseur('w040', -S.COEF_MAX, S.COEF_MAX, 0.5, dec=2, unite='λ')
        self.w131 = self.curseur('w131', -S.COEF_MAX, S.COEF_MAX, 0.5, dec=2, unite='λ')
        self.w222 = self.curseur('w222', -S.COEF_MAX, S.COEF_MAX, 0.25, dec=2, unite='λ')
        self.w220 = self.curseur('w220', -S.COEF_MAX, S.COEF_MAX, 0.25, dec=2, unite='λ')
        self.w311 = self.curseur('w311', -S.COEF_MAX, S.COEF_MAX, 0.5, dec=2, unite='λ')
        self.champ = self.curseur('champ', 0.0, 1.0, 0.0, dec=2)
        self.ouverture = self.curseur('ouverture', F_MIN, F_MAX, S.N_REF, dec=1, log=True)
        self.defocus = self.curseur('defocus', -S.DEFOCUS_MAX, S.DEFOCUS_MAX, 0.0, dec=2, unite='λ')
        self.c_rayons = self.coche('rayons', True)
        self.c_log = self.coche('log', False)
        self.b_foyer = self.bouton('anim_aberrations_meilleur', self.meilleur_foyer)
        self._caches = {}
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self.champ.valueChanged.connect(self._libelles_h0)
        self._reglages_utiles()

    def m(self) -> str:
        return self.montage.currentData()

    def _reglages_utiles(self, *_):
        """Réglages sans effet dans le montage choisi : masqués.  « Combinaison » ne sert qu'au montage « télescopes » :
        ses coefficients d'illustration (1 λ par terme non corrigé) ne sont pas des valeurs à reporter dans les W."""
        t = self.m() == 'telescopes'
        self.montrer([(self.telescope, t)]
                     + [(w, not t) for w in (self.w040, self.w131, self.w222, self.w220, self.w311, self.defocus,
                                             self.b_foyer, self.champ)]
                     + [(w, self.m() == 'point') for w in (self.c_rayons, self.c_log)])
        self._libelles_h0()

    def _libelles_h0(self, *_):
        """Image d'un point au centre du champ (H = 0) : les termes en H n'agissent pas ; leur libellé le dit (sinon le
        réglage semble cassé)."""
        h0 = self.m() == 'point' and self.champ.value() == 0.0
        for k in ('w131', 'w222', 'w220', 'w311'):
            t = tr('anim_aberrations_' + k)
            getattr(self, k).setLibelle(tr('anim_aberrations_sans_effet_h0', t=t) if h0 else t)

    # ------------------------------------------------------------ état
    def w(self) -> dict:
        return {k: getattr(self, k).value() for k in S.TERMES}

    def n(self) -> float:
        return self.ouverture.value()

    def co(self) -> dict:
        return S.effectifs(self.w(), self.champ.value(), self.n())

    def d(self) -> float:
        return self.defocus.value()

    def _memo(self, nom, cle, calcul):
        c = self._caches.get(nom)
        if c is None or c[0] != cle:
            c = (cle, calcul())
            self._caches[nom] = c
        return c[1]

    def _cle_etat(self):
        return (tuple(self.w().values()), self.champ.value(), self.n(), self.d())

    def tache(self):
        return self._memo('tache', self._cle_etat(), lambda: S.tache(self.co(), self.d()))

    def diffraction(self):
        """Tache de diffraction, ou None si la grille de la FFT ne suffit pas."""
        def calcul():
            co, d = self.co(), self.d()
            return S.psf(co, d) if S.fft_possible(co, d) else None
        return self._memo('psf', self._cle_etat(), calcul)

    def strehl(self) -> float:
        return self._memo('strehl', self._cle_etat(), lambda: S.strehl(self.co(), self.d()))

    def meilleur_foyer(self):
        v = max(-S.DEFOCUS_MAX, min(S.DEFOCUS_MAX, S.meilleur_foyer(self.co())))
        self.defocus.setValue(round(v, 2))
        self.rafraichir()

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        return self._valeurs_telescopes() if self.m() == 'telescopes' else self._valeurs_seidel()

    def _valeurs_seidel(self):
        co, d, n, h = self.co(), self.d(), self.n(), self.champ.value()
        out = [(tr('anim_aberrations_v_ouverture'),
                tr('anim_aberrations_ouverture_val', n=nombre(n, 1), h=nombre(h, 2), u=nombre(S.ld_um(n), 2),
                   l=nombre(S.LAMBDA_NM, 0)))]
        for k, c in zip(S.TERMES, ('a', 'c', 's', 'k', 't')):
            out.append((tr('anim_aberrations_v_' + k), lambda_texte(co[c], 3)))
        best = S.meilleur_foyer(co)
        out.append((tr('anim_aberrations_v_defocus'),
                    tr('anim_aberrations_defocus_val', d=lambda_texte(d), b=lambda_texte(best, 3))))
        s, sb = S.sigma(co, d), S.sigma(co, best)
        out.append((tr('anim_aberrations_v_sigma'), tr('anim_aberrations_sigma_val', s=nombre(s, 3), b=nombre(sb, 3))))
        st = tr('anim_aberrations_strehl_val', f=nombre(self.strehl(), 3), m=nombre(S.marechal(s), 3))
        out.append((tr('anim_aberrations_v_strehl'), st))
        out.append((tr('anim_aberrations_v_fft'), tr('anim_aberrations_fft_' + ('oui' if self.diffraction() is not None
                                                                              else 'non'))))
        mo = S.moments_tache(co, d)
        out.append((tr('anim_aberrations_v_tache'),
                    tr('anim_aberrations_tache_val', r=nombre(mo['rms'], 2), u=nombre(mo['rms'] * S.ld_um(n), 1))))
        z = S.zernike(co, d)
        out.append((tr('anim_aberrations_v_zernike'),
                    tr('anim_aberrations_zernike_val', z3=nombre(z['Z3'], 3), z4=nombre(z['Z4'], 3),
                       z6=nombre(z['Z6'], 3), z8=nombre(z['Z8'], 3))))
        dd = -2.0 * co['t']
        sens = 'nulle' if abs(dd) < 5e-4 else ('barillet' if co['t'] > 0 else 'coussinet')
        out.append((tr('anim_aberrations_v_distorsion'),
                    tr('anim_aberrations_distorsion_' + sens, d=nombre(abs(dd), 3))))
        out.append((tr('anim_aberrations_v_hypotheses'), tr('anim_aberrations_hypotheses')))
        out.append((tr('anim_aberrations_v_liens'), tr('anim_aberrations_liens')))
        return out

    def _valeurs_telescopes(self):
        c = self.telescope.currentData()
        n = self.n()
        corr = ', '.join(tr('anim_aberrations_nom_' + k) for k in S.CORRIGEES[c])
        reste = ', '.join(tr('anim_aberrations_nom_' + k) for k in S.VISEES if k not in S.CORRIGEES[c])
        coma = S.coma_sec(c, S.CHAMP_COMA, n)
        if c in ('newton', 'cassegrain'):
            cv = tr('anim_aberrations_coma_' + c, s=nombre(coma, 2), n=nombre(n, 1), c=nombre(S.CHAMP_COMA, 0))
        else:
            cv = tr('anim_aberrations_coma_nulle')
        return [(tr('anim_aberrations_v_combinaison'), tr('anim_aberrations_desc_' + c)),
                (tr('anim_aberrations_v_corrigees'), corr),
                (tr('anim_aberrations_v_restent'), reste or tr('anim_aberrations_aucune')),
                (tr('anim_aberrations_v_distorsion_comb'), tr('anim_aberrations_distorsion_comb')),
                (tr('anim_aberrations_v_coma', c=nombre(S.CHAMP_COMA, 0)), cv),
                (tr('anim_aberrations_v_source'), tr('anim_aberrations_source_' + c)),
                (tr('anim_aberrations_v_hypotheses'), tr('anim_aberrations_hypotheses_comb',
                                                         i=nombre(S.ILLUSTRATION, 0))),
                (tr('anim_aberrations_v_liens'), tr('anim_aberrations_liens_comb'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2)
        m = self.m()
        if m == 'point':
            self._tache(p, dessin.cadre(p, z[0], tr('anim_aberrations_t_tache')))
            self._front(p, dessin.cadre(p, z[1], tr('anim_aberrations_t_front')))
            self._strehl(p, dessin.cadre(p, z[2], tr('anim_aberrations_t_strehl')))
        elif m == 'champ':
            self._grille(p, dessin.cadre(p, z[0], tr('anim_aberrations_t_grille')), self.w(), self.d())
            self._surfaces(p, dessin.cadre(p, z[1], tr('anim_aberrations_t_surfaces')))
            self._distorsion(p, dessin.cadre(p, z[2], tr('anim_aberrations_t_distorsion')))
        else:
            self._tableau(p, dessin.cadre(p, z[0], tr('anim_aberrations_t_tableau')))
            self._grille(p, dessin.cadre(p, z[1], tr('anim_aberrations_t_illustration')),
                         S.illustration(self.telescope.currentData()), 0.0, n=S.N_REF)
            self._coma(p, dessin.cadre(p, z[2], tr('anim_aberrations_t_coma')))

    @staticmethod
    def _carre(r, marge_g=40.0, marge_b=30.0):
        cote = max(10.0, min(r.width() - marge_g - 6.0, r.height() - marge_b - 4.0))
        x = r.x() + marge_g + (r.width() - marge_g - 6.0 - cote) / 2.0
        return QRectF(x - marge_g, r.y(), cote + marge_g + 6.0, cote + marge_b + 4.0)

    def _tache(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        t = self.tache()
        img = self.diffraction()
        demi = self.demi_affiche(t['rayon_max'], img is not None)
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_ld'), '', grille=False, fmt_x=lambda v: nombre(v, 0),
                fmt_y=lambda v: nombre(v, 0), n_x=4, n_y=4)
        p.save()
        p.setClipRect(ax.r)
        if img is not None:
            log = self.c_log.isChecked()
            k = int(round(demi * S.CASES_PAR_LD))
            vue = img[S.DEMI - k:S.DEMI + k, S.DEMI - k:S.DEMI + k]
            q = self._memo('qimg', (self._cle_etat(), log, k), lambda: qimage_rgb(couleurs_tache(eclat(vue, log))))
            p.setRenderHint(p.RenderHint.SmoothPixmapTransform, True)
            p.drawImage(ax.r, q)
        else:
            p.fillRect(ax.r, dessin.c('fond'))
        if self.c_rayons.isChecked() or img is None:
            p.setPen(dessin.stylo('accent2', 2.0, 0.85))
            p.drawPoints(dessin.polygone(ax.r.left() + (np.asarray(t['ex']) - ax.x0) / (ax.x1 - ax.x0) * ax.r.width(),
                                         ax.r.bottom() - (np.asarray(t['ey']) - ax.y0) / (ax.y1 - ax.y0) * ax.r.height()))
        # cercle d'Airy (1,22 λ/D) et image gaussienne
        p.setPen(dessin.stylo('accent3', 1.2, 0.8, pointille=True))
        p.setBrush(Qt.BrushStyle.NoBrush)
        rp = ax.px(1.22) - ax.px(0.0)
        p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rp, rp)
        p.setPen(dessin.stylo('texte', 1.0, 0.8))
        x0, y0 = ax.px(0.0), ax.py(0.0)
        p.drawLine(QPointF(x0 - 6, y0), QPointF(x0 + 6, y0))
        p.drawLine(QPointF(x0, y0 - 6), QPointF(x0, y0 + 6))
        p.restore()
        xl = ax.r.left() + 8
        if img is None:
            dessin.texte(p, xl, ax.r.top() + 12, tr('anim_aberrations_sans_fft'), 'accent3', centre=False, fond=True)
        else:
            dessin.texte(p, xl, ax.r.top() + 12, tr('anim_aberrations_legende_fft'), 'texte', centre=False, fond=True)
        if self.c_rayons.isChecked() or img is None:
            dessin.texte(p, xl, ax.r.top() + 30, tr('anim_aberrations_legende_rayons'), 'accent2', centre=False,
                         fond=True)
        dessin.texte(p, xl, ax.r.bottom() - 10, tr('anim_aberrations_legende_airy'), 'accent3', centre=False,
                     fond=True)

    @staticmethod
    def demi_affiche(rayon_max: float, fft: bool) -> float:
        """Demi-largeur (λ/D) de la vue : 5, 10 ou 20 λ/D selon la taille de la tache ; sans FFT, toute la tache."""
        if not fft:
            return max(S.DEMI_LD, 1.1 * rayon_max)
        for v in ZOOMS:
            if v >= 1.2 * max(rayon_max, 2.0):
                return v
        return S.DEMI_LD

    def _front(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        co, d = self.co(), self.d()
        ax = Axes(self._carre(r, 34.0, 26.0), -1.0, 1.0, -1.0, 1.0, marges=(34, 2, 6, 26)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_pupille'), '', grille=False, fmt_x=lambda v: nombre(v, 0),
                fmt_y=lambda v: nombre(v, 0), n_x=2, n_y=2)

        def carte():
            v = (np.arange(N_FRONT) + 0.5) / N_FRONT * 2.0 - 1.0
            X, Y = np.meshgrid(v, v)
            dedans = np.hypot(X, Y) <= 1.0
            W = S.front(co, d, X, Y)
            mo = float(W[dedans].mean())
            ecart = float(np.abs(W[dedans] - mo).max()) if dedans.any() else 0.0
            pv = float(W[dedans].max() - W[dedans].min())
            return qimage_rgb(couleurs_phase(dedans.astype(float), W - mo, max(ecart, 1e-6))), pv
        q, pv = self._memo('front', self._cle_etat(), carte)
        p.drawImage(ax.r, q)
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_aberrations_pv', v=nombre(pv, 2)), 'texte',
                     centre=False, fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_aberrations_legende_front'), 'doux',
                     centre=False, fond=True)

    def _strehl(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        co, d = self.co(), self.d()
        best = S.meilleur_foyer(co)
        x0, x1 = self.plage_defocus(best, d)
        ax = Axes(r, x0, x1, 0.0, 1.05, marges=(40, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_defocus'), tr('anim_aberrations_axe_strehl'))
        pts = [(x0 + (x1 - x0) * i / 160.0, S.marechal(S.sigma(co, x0 + (x1 - x0) * i / 160.0))) for i in range(161)]
        ax.horizontale(0.8, 'grille', 1.0, etiquette=tr('anim_aberrations_marechal'))
        ax.courbe(pts, 'accent1', 2.2)
        ax.verticale(best, 'accent3', 1.2)
        ax.verticale(d, 'texte', 1.0, pointille=False)
        dessin.disque(p, ax.px(d), ax.py(self.strehl()), 4.5, 'accent2')
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_aberrations_legende_marechal'), 'accent1', centre=False, fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_aberrations_legende_point'), 'accent2', centre=False, fond=True)
        dessin.texte(p, xl, ax.r.top() + 48, tr('anim_aberrations_legende_meilleur'), 'accent3', centre=False, fond=True)

    @staticmethod
    def plage_defocus(best: float, d: float):
        """Axe de la défocalisation : centré sur le meilleur foyer, assez large pour le plan choisi (bornes des
        réglages)."""
        L = max(1.5, 1.3 * abs(d - best))
        return max(-S.DEFOCUS_MAX, best - L), min(S.DEFOCUS_MAX, best + L)

    # ------------------------------------------------------------ le champ
    def _grille(self, p, r, w, d, n=None):
        if r.width() < 80 or r.height() < 80:
            return
        n = self.n() if n is None else n
        cote = min(r.width() - 20.0, r.height() - 40.0)
        if cote < 40:
            return
        cx, cy = r.center().x(), r.y() + 12.0 + cote / 2.0
        demi_px = cote / 2.0 * 0.86
        ech = demi_px / DEMI_CHAMP                       # px par unité de H
        sp = 2.0 * demi_px / (N_GRILLE - 1)
        xs, ys = S.grille_rayons(6, 24)
        wt = dict(w, w311=0.0)                           # taches autour de leur image (la distorsion à part)
        noeuds = [(-DEMI_CHAMP + 2 * DEMI_CHAMP * i / (N_GRILLE - 1), -DEMI_CHAMP + 2 * DEMI_CHAMP * j / (N_GRILLE - 1))
                  for i in range(N_GRILLE) for j in range(N_GRILLE)]
        taches = []
        rmax = 0.0
        for hx, hy in noeuds:
            ex, ey = S.rayon_champ(wt, n, d, hx, hy, xs, ys)
            taches.append((ex, ey))
            rmax = max(rmax, float(np.hypot(ex, ey).max()))
        # échelle des taches : la plus grande tient dans 0,45 intervalle ; au moins 2 λ/D pour l'échelle
        k_tache = 0.45 * sp / max(rmax, 2.0)
        dmax = max(abs(S.distorsion(w, n, 1.0)), 1e-12)
        k_dist = 0.07 * demi_px / dmax if abs(S.distorsion(w, n, 1.0)) > 1e-9 else 0.0

        def place(hx, hy):
            h = math.hypot(hx, hy)
            dr = S.distorsion(w, n, h) * k_dist
            ux, uy = (hx / h, hy / h) if h > 0 else (0.0, 0.0)
            return cx + hx * ech + ux * dr, cy - hy * ech - uy * dr
        p.save()
        p.setClipRect(r)
        # grille non déformée, puis déformée
        p.setPen(dessin.stylo('grille', 1.0, 0.7, pointille=True))
        v = [-DEMI_CHAMP + 2 * DEMI_CHAMP * i / (N_GRILLE - 1) for i in range(N_GRILLE)]
        for a in v:
            p.drawLine(QPointF(cx + a * ech, cy - DEMI_CHAMP * ech), QPointF(cx + a * ech, cy + DEMI_CHAMP * ech))
            p.drawLine(QPointF(cx - DEMI_CHAMP * ech, cy - a * ech), QPointF(cx + DEMI_CHAMP * ech, cy - a * ech))
        p.setPen(dessin.stylo('doux', 1.2, 0.9))
        t = [-DEMI_CHAMP + 2 * DEMI_CHAMP * i / 30 for i in range(31)]
        for a in v:
            p.drawPolyline(dessin.polygone(*zip(*[place(a, b) for b in t])))
            p.drawPolyline(dessin.polygone(*zip(*[place(b, a) for b in t])))
        p.setPen(dessin.stylo('accent1', 2.0, 0.85))
        for (hx, hy), (ex, ey) in zip(noeuds, taches):
            X, Y = place(hx, hy)
            p.drawPoints(dessin.polygone(X + k_tache * ex, Y - k_tache * ey))
        p.restore()
        # barre d'échelle des taches
        for L in (1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0):
            if k_tache * L >= 0.25 * sp:
                break
        y = cy + demi_px / 0.86 + 12.0
        x0 = r.left() + 12.0
        p.setPen(dessin.stylo('accent1', 2.0))
        p.drawLine(QPointF(x0, y), QPointF(x0 + k_tache * L, y))
        dessin.texte(p, x0 + k_tache * L + 6, y + 4, tr('anim_aberrations_echelle_taches', l=nombre(L, 0)), 'accent1',
                     centre=False)
        if k_dist > 0:
            dessin.texte(p, r.right() - 8 - p.fontMetrics().horizontalAdvance(
                tr('anim_aberrations_echelle_dist', d=nombre(abs(S.distorsion(w, n, 1.0)), 2))), y + 4,
                tr('anim_aberrations_echelle_dist', d=nombre(abs(S.distorsion(w, n, 1.0)), 2)), 'doux', centre=False)

    def _surfaces(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        w, n, d = self.w(), self.n(), self.d()
        hs = [i / 50.0 for i in range(51)]
        courbes = {k: [(h, S.surfaces_focales(w, n, h)[k]) for h in hs]
                   for k in ('sagittale', 'tangentielle', 'petzval', 'meilleure')}
        ys = [v for c in courbes.values() for _, v in c] + [d]
        y0, y1 = min(ys), max(ys)
        marge = 0.12 * (y1 - y0) + 0.1
        ax = Axes(r, 0.0, 1.0, y0 - marge, y1 + marge, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_h'), tr('anim_aberrations_axe_w020'))
        ax.horizontale(d, 'texte', 1.0, pointille=False, etiquette=tr('anim_aberrations_plan'))
        ax.courbe(courbes['petzval'], 'doux', 1.4, 0.9, pointille=True)
        ax.courbe(courbes['meilleure'], 'accent3', 1.6, 0.9, pointille=True)
        ax.courbe(courbes['sagittale'], 'accent1', 2.2)
        ax.courbe(courbes['tangentielle'], 'accent2', 2.2)
        xl = ax.r.left() + 8
        for i, (k, cle) in enumerate((('sagittale', 'accent1'), ('tangentielle', 'accent2'), ('petzval', 'doux'),
                                      ('meilleure', 'accent3'))):
            dessin.texte(p, xl, ax.r.top() + 12 + 18 * i, tr('anim_aberrations_legende_' + k), cle, centre=False,
                         fond=True)

    def _distorsion(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        w, n = self.w(), self.n()
        pts = [(i / 50.0, S.distorsion(w, n, i / 50.0)) for i in range(51)]
        m = max(1.0, 1.15 * max(abs(v) for _, v in pts))
        ax = Axes(r, 0.0, 1.0, -m, m, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_h'), tr('anim_aberrations_axe_deplacement'))
        ax.horizontale(0.0, 'grille', 1.0)
        ax.courbe(pts, 'accent2', 2.2)
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_aberrations_legende_distorsion'), 'accent2',
                     centre=False, fond=True)

    # ------------------------------------------------------------ combinaisons
    def _tableau(self, p, r):
        if r.width() < 120 or r.height() < 100:
            return
        choisie = self.telescope.currentData()
        lignes = S.COMBINAISONS
        cols = S.TERMES
        x0, y0 = r.left() + 10.0, r.top() + 36.0
        larg_nom = 0.30 * (r.width() - 20.0)
        lc = (r.width() - 20.0 - larg_nom) / len(cols)
        hl = min(64.0, (r.height() - 90.0) / (len(lignes) + 1))
        for j, k in enumerate(cols):
            dessin.texte(p, x0 + larg_nom + (j + 0.5) * lc, y0 + hl / 2, tr('anim_aberrations_col_' + k), 'doux')
        for i, c in enumerate(lignes):
            y = y0 + (i + 1) * hl
            if c == choisie:
                p.save()
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(dessin.c('accent1', 0.18))
                p.drawRoundedRect(QRectF(x0 - 4, y + 2, r.width() - 12, hl - 4), 6, 6)
                p.restore()
            dessin.texte(p, x0, y + hl / 2 - 3, tr('anim_aberrations_c_' + c), 'texte', centre=False)
            if hl >= 36:
                p.save()
                dessin.police(p, 0.8)
                dessin.texte(p, x0, y + hl / 2 + 12, tr('anim_aberrations_court_' + c), 'doux', centre=False)
                p.restore()
            for j, k in enumerate(cols):
                if k not in S.VISEES:
                    etat, cle = 'non_visee', 'doux'
                elif k in S.CORRIGEES[c]:
                    etat, cle = 'corrigee', 'accent2'
                else:
                    etat, cle = 'reste', 'accent3'
                dessin.texte(p, x0 + larg_nom + (j + 0.5) * lc, y + hl / 2 + 4, tr('anim_aberrations_etat_' + etat), cle)
        y = y0 + (len(lignes) + 1) * hl + 14
        dessin.texte(p, x0, y, tr('anim_aberrations_tableau_note'), 'doux', centre=False)

    def _coma(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        n = self.n()
        th = [15.0 * i / 30.0 for i in range(31)]
        par = [(x, S.coma_sec('newton', x, n)) for x in th]
        m = max(0.05, 1.15 * par[-1][1])
        ax = Axes(r, 0.0, 15.0, 0.0, m, marges=(46, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_aberrations_axe_champ'), tr('anim_aberrations_axe_coma'), fmt_x=lambda v: nombre(v, 0))
        c = self.telescope.currentData()
        ax.courbe(par, 'accent3', 2.4 if c in ('newton', 'cassegrain') else 1.4)
        ax.courbe([(x, 0.0) for x in th], 'accent2', 2.4 if c in ('rc', 'tma') else 1.4)
        ax.verticale(S.CHAMP_COMA, 'doux', 1.0)
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_aberrations_legende_coma_par', n=nombre(n, 1)), 'accent3',
                     centre=False, fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_aberrations_legende_coma_rc'), 'accent2', centre=False, fond=True)

"""Télescopes X : l'incidence rasante.  Trois montages : (1) la réflexion des rayons X sur l'or et l'iridium — indice
n = 1 − δ − iβ (facteurs de Henke, CXRO), réflectivité de Fresnel selon l'angle rasant et l'énergie, angle critique
θc ≈ √(2δ), distance entre atomes vue réduite à d sin θ (schéma du cours) ; (2) l'optique de Wolter I de XMM-Newton
(58 coquilles d'or) et de Chandra (4 paires en iridium) : coupe tracée exactement, surface efficace selon l'énergie
comparée aux valeurs publiées, angles rasants des coquilles face à θc ; (3) le masque codé des rayons γ (une dimension,
motif MURA d'ordre 53 comme IBIS) : ombre sur le détecteur, reconstruction par corrélation.  Calculs : ``rayons_x.py``."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt

from ....core.i18n import tr
from .. import dessin
from .. import rayons_x as X
from ..base import Animation, nombre
from ..graphe import Axes
from .microlentille import sci

MONTAGES = ('reflexion', 'wolter', 'masque')
COULEURS_REV = {'au': 'accent1', 'ir': 'accent2'}
N_COURBE = 160


def arcmin(x_rad: float) -> float:
    return x_rad / X.ARCMIN


class RayonsX(Animation):
    ID = 'xraymirrors'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_xraymirrors_m_' + k, k) for k in MONTAGES], 'reflexion')
        self.revetement = self.choix('revetement', [('anim_xraymirrors_r_' + k, k) for k in X.ORDRE_REVETEMENTS], 'au')
        self.energie = self.curseur('energie', 0.1, 12.0, 1.0, dec=2, unite='keV', log=True)
        self.angle = self.curseur('angle', 2.0, 300.0, 30.0, dec=1, unite='′', log=True)
        self.telescope = self.choix('telescope', [('anim_xraymirrors_t_' + k, k) for k in X.ORDRE_TELESCOPES], 'xmm')
        self.scene = self.choix('scene', [('anim_xraymirrors_s_' + k, k) for k in X.ORDRE_SCENES], 'deux')
        self.decalage = self.curseur('decalage', -26.0, 26.0, 0.0, dec=0)
        self.coups = self.curseur('coups', 1.0, 10000.0, 100.0, dec=0, log=True)
        self.telescope.currentIndexChanged.connect(self._revetement_du_telescope)
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self._reglages_utiles()

    def m(self) -> str:
        return self.montage.currentData()

    def _revetement_du_telescope(self, *_):
        """Changer de télescope remet son vrai revêtement (or pour XMM-Newton, iridium pour Chandra)."""
        rev = X.TELESCOPES[self.telescope.currentData()]['rev']
        i = self.revetement.findData(rev)
        if i != self.revetement.currentIndex():
            self.revetement.setCurrentIndex(i)

    def _reglages_utiles(self, *_):
        """Réglages sans effet dans le montage choisi : masqués."""
        m = self.m()
        self.montrer([(self.revetement, m != 'masque'), (self.energie, m != 'masque'), (self.angle, m == 'reflexion'),
                      (self.telescope, m == 'wolter')] + [(w, m == 'masque') for w in (self.scene, self.decalage,
                                                                                         self.coups)])

    def e_ev(self) -> float:
        return 1000.0 * self.energie.value()

    def rev(self) -> str:
        return self.revetement.currentData()

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        m = self.m()
        if m == 'reflexion':
            return self._valeurs_reflexion()
        if m == 'wolter':
            return self._valeurs_wolter()
        return self._valeurs_masque()

    def _valeurs_reflexion(self):
        e, rev = self.e_ev(), self.rev()
        d, b = X.indice(rev, e)
        tc = X.angle_critique(rev, e)
        th = self.angle.value() * X.ARCMIN
        r = X.reflectivite(rev, e, th)
        autre = 'ir' if rev == 'au' else 'au'
        return [(tr('anim_xraymirrors_v_photon'), tr('anim_xraymirrors_photon', e=nombre(e / 1000.0, 2),
                                                     l=nombre(X.longueur_onde_m(e) * 1e9, 3))),
                (tr('anim_xraymirrors_v_indice'), tr('anim_xraymirrors_indice', rev=tr('anim_xraymirrors_r_' + rev),
                                                     d=sci(d, 2), b=sci(b, 2))),
                (tr('anim_xraymirrors_v_critique'), tr('anim_xraymirrors_critique', t=nombre(arcmin(tc), 1),
                                                       g=nombre(math.degrees(tc), 2),
                                                       a=nombre(arcmin(X.angle_critique(autre, e)), 1),
                                                       rev=tr('anim_xraymirrors_r_' + autre))),
                (tr('anim_xraymirrors_v_reflectivite'), tr('anim_xraymirrors_reflectivite', r=nombre(100.0 * r, 1),
                                                           t=nombre(self.angle.value(), 1), k=nombre(th / tc, 2),
                                                           r2=nombre(100.0 * r * r, 1))),
                (tr('anim_xraymirrors_v_projection'), tr('anim_xraymirrors_projection', f=nombre(math.sin(th), 4),
                                                         n=nombre(1.0 / math.sin(th), 0))),
                (tr('anim_xraymirrors_v_constantes'), tr('anim_xraymirrors_constantes')),
                (tr('anim_xraymirrors_v_hypotheses'), tr('anim_xraymirrors_hypotheses_reflexion'))]

    def _valeurs_wolter(self):
        tel, rev, e = self.telescope.currentData(), self.rev(), self.e_ev()
        t = X.TELESCOPES[tel]
        ang = X.angles_coquilles(tel)
        tc = arcmin(X.angle_critique(rev, e))
        a = X.surface_efficace(tel, rev, e)
        geo = X.surface_geometrique(tel)
        n_ok = sum(1 for x in ang if x < tc)
        pub = tr('anim_xraymirrors_sep').join(tr('anim_xraymirrors_pub_point', a=nombre(p, 0), e=nombre(ee / 1000.0, 2),
                           m=nombre(X.surface_efficace(tel, t['rev'], ee), 0)) for ee, p in t['publie'])
        if tel == 'chandra':
            geo_txt = tr('anim_xraymirrors_geo_chandra', g=nombre(geo, 0))
            cones = X.cones_sortie(tel)
            extra = tr('anim_xraymirrors_cones', c=tr('anim_xraymirrors_sep').join('%s–%s°' % (nombre(b, 2), nombre(h, 2)) for h, b in cones))
        else:
            geo_txt = tr('anim_xraymirrors_geo_xmm', g=nombre(geo, 0))
            extra = tr('anim_xraymirrors_jeu', j=nombre(X.jeu_xmm(), 2))
        vrai = '' if rev == t['rev'] else tr('anim_xraymirrors_pas_le_vrai', rev=tr('anim_xraymirrors_r_' + t['rev']))
        return [(tr('anim_xraymirrors_v_telescope'), tr('anim_xraymirrors_desc_' + tel)),
                (tr('anim_xraymirrors_v_angles'), tr('anim_xraymirrors_angles', a=nombre(ang[0], 1), b=nombre(ang[-1], 1),
                                                     n=len(ang))),
                (tr('anim_xraymirrors_v_geo'), geo_txt),
                (tr('anim_xraymirrors_v_surface'), tr('anim_xraymirrors_surface', a=nombre(a, 0), e=nombre(e / 1000.0, 2),
                                                      rev=tr('anim_xraymirrors_r_' + rev), p=nombre(100.0 * a / geo, 1)) + vrai),
                (tr('anim_xraymirrors_v_coquilles'), tr('anim_xraymirrors_coquilles', n=n_ok, N=len(ang),
                                                        t=nombre(tc, 1))),
                (tr('anim_xraymirrors_v_publie'), pub),
                (tr('anim_xraymirrors_v_controle'), extra),
                (tr('anim_xraymirrors_v_hypotheses'), tr('anim_xraymirrors_hypotheses_' + tel))]

    def _mesure_masque(self):
        src = X.scene(self.scene.currentData(), int(round(self.decalage.value())), self.coups.value())
        fond = 0.5 * self.coups.value()
        attendu = X.ombre(src, fond)
        d = X.bruiter(attendu, 80 + 7 * int(round(self.coups.value())) + int(round(self.decalage.value())))
        return src, fond, attendu, d, X.reconstruire(d)

    def _valeurs_masque(self):
        src, fond, _, d, s = self._mesure_masque()
        res = X.resolution_arcmin()
        loin = [v for k, v in enumerate(s) if all(X.distance_cyclique(k, kk) > 1 for kk, _ in src)]
        bruit = math.sqrt(sum(v * v for v in loin) / len(loin)) if loin else 0.0
        pic = s[src[0][0] % X.P_MURA]
        srcs = tr('anim_xraymirrors_sep').join(tr('anim_xraymirrors_source', p=nombre(k * res, 0), f=nombre(f, 0)) for k, f in src)
        snr = nombre(pic / bruit, 1) if bruit > 0 else '∞'
        return [(tr('anim_xraymirrors_v_masque'), tr('anim_xraymirrors_masque')),
                (tr('anim_xraymirrors_v_resolution'), tr('anim_xraymirrors_resolution', r=nombre(res, 1))),
                (tr('anim_xraymirrors_v_sources'), srcs),
                (tr('anim_xraymirrors_v_detecteur'), tr('anim_xraymirrors_detecteur', n=nombre(sum(d), 0),
                                                        f=nombre(fond, 0))),
                (tr('anim_xraymirrors_v_reconstruction'), tr('anim_xraymirrors_reconstruction', s=nombre(pic, 0),
                                                             v=nombre(src[0][1], 0), b=nombre(bruit, 1), r=snr)),
                (tr('anim_xraymirrors_v_hypotheses'), tr('anim_xraymirrors_hypotheses_masque'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2)
        m = self.m()
        if m == 'reflexion':
            self._courbe_angle(p, dessin.cadre(p, z[0], tr('anim_xraymirrors_t_angle')))
            self._courbe_energie(p, dessin.cadre(p, z[1], tr('anim_xraymirrors_t_energie')))
            self._rasant(p, dessin.cadre(p, z[2], tr('anim_xraymirrors_t_rasant')))
        elif m == 'wolter':
            self._coupe(p, dessin.cadre(p, z[0], tr('anim_xraymirrors_t_coupe')))
            self._surface(p, dessin.cadre(p, z[1], tr('anim_xraymirrors_t_surface')))
            self._angles(p, dessin.cadre(p, z[2], tr('anim_xraymirrors_t_angles')))
        else:
            self._masque(p, dessin.cadre(p, z[0], tr('anim_xraymirrors_t_masque')))
            self._ciel(p, dessin.cadre(p, z[1], tr('anim_xraymirrors_t_ciel')))
            self._correlation(p, dessin.cadre(p, z[2], tr('anim_xraymirrors_t_correlation')))

    # ---- réflexion
    def _courbe_angle(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        e = self.e_ev()
        tcs = {rev: arcmin(X.angle_critique(rev, e)) for rev in X.ORDRE_REVETEMENTS}
        t1 = min(600.0, max(3.0 * max(tcs.values()), 1.3 * self.angle.value(), 30.0))
        ax = Axes(r, 0.0, t1, 0.0, 1.05, marges=(44, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_angle'), tr('anim_xraymirrors_axe_r'))
        for rev in X.ORDRE_REVETEMENTS:
            d, b = X.indice(rev, e)
            pts = [(t1 * k / N_COURBE, X.reflectivite_n(d, b, t1 * k / N_COURBE * X.ARCMIN)) for k in range(N_COURBE + 1)]
            actif = rev == self.rev()
            ax.courbe(pts, COULEURS_REV[rev], 2.2 if actif else 1.2, 1.0 if actif else 0.6)
            ax.verticale(tcs[rev], COULEURS_REV[rev], 1.0, etiquette=tr('anim_xraymirrors_etiq_tc',
                                                                        rev=tr('anim_xraymirrors_r_' + rev)) if actif else '')
        th = self.angle.value()
        ax.verticale(th, 'accent3', 1.4, pointille=False)
        dessin.disque(p, ax.px(th), ax.py(X.reflectivite(self.rev(), e, th * X.ARCMIN)), 4.0, 'accent3')
        dessin.texte(p, ax.r.right() - 6 - p.fontMetrics().horizontalAdvance(tr('anim_xraymirrors_legende_rev')),
                     ax.r.top() + 12, tr('anim_xraymirrors_legende_rev'), 'texte', centre=False, fond=True)

    def _courbe_energie(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        th = self.angle.value() * X.ARCMIN
        ax = Axes(r, X.E_MIN / 1000.0, X.E_MAX / 1000.0, 0.0, 1.05, xlog=True, marges=(40, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_e'), tr('anim_xraymirrors_axe_r'))
        for rev in X.ORDRE_REVETEMENTS:
            pts = [(e / 1000.0, X.reflectivite(rev, e, th)) for e in X.energies(N_COURBE)]
            actif = rev == self.rev()
            ax.courbe(pts, COULEURS_REV[rev], 2.0 if actif else 1.1, 1.0 if actif else 0.6)
        ax.verticale(self.energie.value(), 'accent3', 1.2)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_xraymirrors_legende_e', t=nombre(self.angle.value(), 1)),
                     'texte', centre=False, fond=True)

    def _rasant(self, p, r):
        """Schéma du cours : sous l'incidence θ, la distance d entre atomes est vue réduite à d sin θ."""
        if r.width() < 80 or r.height() < 60:
            return
        th = self.angle.value() * X.ARCMIN
        vu = max(th, math.radians(6.0))              # angle dessiné (exagéré s'il est trop petit pour se voir)
        w, h = r.width(), r.height()
        y0 = r.top() + 0.68 * h
        d = w / 9.0
        x0 = r.left() + 1.8 * d
        p.save()
        for k in range(7):
            dessin.disque(p, x0 + k * d, y0, 4.0, 'texte')
        L = min(2.8 * d, (y0 - r.top() - 24) / max(math.sin(vu), 1e-3))
        p.setPen(dessin.stylo('accent2', 2.0))
        for k in (0, 1):
            xa = x0 + k * d
            dessin.fleche(p, xa - L * math.cos(vu), y0 - L * math.sin(vu), xa, y0, dessin.stylo('accent2', 2.0))
        # projection d sin θ, perpendiculaire aux rayons
        px_, py_ = x0 + d * math.sin(vu) * math.sin(vu), y0 - d * math.sin(vu) * math.cos(vu)
        p.setPen(dessin.stylo('accent3', 2.4))
        p.drawLine(QPointF(x0, y0), QPointF(px_, py_))
        p.setPen(dessin.stylo('texte', 1.0, 0.8))
        p.drawLine(QPointF(x0, y0 + 14), QPointF(x0 + d, y0 + 14))
        p.restore()
        dessin.texte(p, x0 + d / 2.0, y0 + 26, 'd', 'texte')
        dessin.texte(p, px_ + 4, py_ - 12, tr('anim_xraymirrors_dsin', f=nombre(math.sin(th), 4)), 'accent3',
                     centre=False, fond=True)
        if vu > th:
            dessin.texte(p, r.left() + 6, r.top() + 12, tr('anim_xraymirrors_exagere'), 'doux', centre=False)
        dessin.texte(p, r.left() + 6, r.bottom() - 10, tr('anim_xraymirrors_lambda',
                                                         l=nombre(X.longueur_onde_m(self.e_ev()) * 1e9, 3)),
                     'texte', centre=False, fond=True)

    # ---- Wolter
    def _coupe(self, p, r):
        if r.width() < 100 or r.height() < 80:
            return
        tel = self.telescope.currentData()
        t = X.TELESCOPES[tel]
        cs = X.coquilles(tel)
        F, L = t['F'], t['L']
        rmax = cs[-1]['r_entree'] * 1.08
        ax = Axes(r, -0.04 * F, F + 1.25 * L, -rmax, rmax, marges=(48, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_z'), tr('anim_xraymirrors_axe_rayon'))
        e, rev = self.e_ev(), self.rev()
        d, b = X.indice(rev, e)
        p.save()
        p.setClipRect(ax.r)
        pas_r = max(1, len(cs) // 8)
        for i, c in enumerate(cs):
            zs_p = [F + L * k / 8.0 for k in range(9)]
            zs_h = [F - L * k / 8.0 for k in range(9)]
            for sg in (1.0, -1.0):
                ax.courbe([(z, sg * X.r_paraboloide(c, z)) for z in zs_p], 'accent1', 1.0, 0.9, couper=False)
                ax.courbe([(z, sg * X.r_hyperboloide(c, z)) for z in zs_h], 'meridien', 1.0, 0.8, couper=False)
            if i % pas_r == 0 or i == len(cs) - 1:
                rr = 0.5 * (c['r0'] + c['r_entree'])
                tt = X.tracer(c, rr)
                if tt is None:
                    continue
                rf = X.reflectivite_n(d, b, tt['a1']) * X.reflectivite_n(d, b, tt['a2'])
                for sg in (1.0, -1.0):
                    ax.courbe([(F + 1.25 * L, sg * rr), (tt['z1'], sg * rr), (tt['z2'], sg * tt['r2']), (0.0, 0.0)],
                              'accent3', 1.3, max(0.12, rf))
        p.restore()
        dessin.disque(p, ax.px(0.0), ax.py(0.0), 4.0, 'accent3')
        dessin.texte(p, ax.px(0.0) + 8, ax.py(0.0) - 12, tr('anim_xraymirrors_foyer'), 'accent3', centre=False, fond=True)
        for i, (s, cle) in enumerate(zip(tr('anim_xraymirrors_legende_coupe').split(tr('anim_xraymirrors_sep')),
                                         ('accent1', 'meridien', 'accent3', 'doux'))):
            dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12 + 17.0 * i, s, cle, centre=False, fond=True)

    def _surface(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        tel = self.telescope.currentData()
        t = X.TELESCOPES[tel]
        geo = X.surface_geometrique(tel)
        ax = Axes(r, X.E_MIN / 1000.0, X.E_MAX / 1000.0, 0.0, geo * 1.15, xlog=True, marges=(46, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_e'), tr('anim_xraymirrors_axe_surface'))
        for rev in X.ORDRE_REVETEMENTS:
            actif = rev == self.rev()
            ax.courbe([(e / 1000.0, a) for e, a in X.courbe_surface(tel, rev)], COULEURS_REV[rev], 2.0 if actif else 1.0,
                      1.0 if actif else 0.5)
        ax.horizontale(geo, 'doux', 1.0, etiquette=tr('anim_xraymirrors_etiq_geo'))
        ax.points([(e / 1000.0, a) for e, a in t['publie']], 'accent3', 4.0, 1.0)
        ax.verticale(self.energie.value(), 'accent3', 1.0)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_xraymirrors_legende_surface'), 'texte',
                     centre=False, fond=True)

    def _angles(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        tel = self.telescope.currentData()
        ang = X.angles_coquilles(tel)
        tc = arcmin(X.angle_critique(self.rev(), self.e_ev()))
        ymax = max(60.0, 1.2 * ang[-1])
        ax = Axes(r, 0.5, len(ang) + 0.5, 0.0, ymax, marges=(40, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_coquille'), tr('anim_xraymirrors_axe_alpha'))
        p.save()
        p.setClipRect(ax.r)
        lw = max(1.0, 0.7 * (ax.px(1.0) - ax.px(0.0)))
        for i, a in enumerate(ang):
            x = ax.px(i + 1.0)
            p.fillRect(QRectF(x - lw / 2, ax.py(a), lw, ax.py(0.0) - ax.py(a)),
                       dessin.c('accent2' if a < tc else 'doux', 0.85))
        p.restore()
        ax.horizontale(min(tc, ymax), 'accent3', 1.4, etiquette=tr('anim_xraymirrors_etiq_tc_e',
                                                                   t=nombre(tc, 1)))

    # ---- masque codé
    def _masque(self, p, r):
        if r.width() < 100 or r.height() < 80:
            return
        src, fond, attendu, d, _ = self._mesure_masque()
        m = X.motif_mura()
        n = len(m)
        mr = [m[(i - (n - 1) // 2) % n] for i in range(2 * n - 1)]     # élément i au-dessus du pixel i − 26
        w = r.width() - 20
        el = w / (2 * n - 1)
        x0 = r.left() + 10
        y_m = r.top() + 0.42 * r.height()
        y_d = r.top() + 0.86 * r.height()
        xd0 = x0 + (n - 1) / 2.0 * el            # détecteur centré sous le masque répliqué
        p.save()
        # sources et faisceaux (une flèche par source, décalage proportionnel à la position)
        for i, (k, f) in enumerate(src):
            cle = ('accent3', 'accent1', 'meridien')[i]
            xs = xd0 + n * el / 2.0 + k * el
            for frac in (0.0, 1.0):
                xa = xd0 + frac * n * el
                dessin.fleche(p, xa + k * el * (y_d - r.top() - 26) / (y_d - y_m), r.top() + 26, xa, y_d,
                              dessin.stylo(cle, 1.1, 0.5))
            dessin.texte(p, xs, r.top() + 14, tr('anim_xraymirrors_etiq_source', i=i + 1), cle, fond=True)
        for i, v in enumerate(mr):
            if not v:
                p.fillRect(QRectF(x0 + i * el, y_m - 4, el, 8), dessin.c('texte', 0.9))
        hmax = max(attendu) * 1.25
        hz = 0.30 * r.height()
        for j in range(n):
            hh = hz * d[j] / hmax
            p.fillRect(QRectF(xd0 + j * el + 0.5, y_d - hh, el - 1.0, hh), dessin.c('accent2', 0.85))
        p.setPen(dessin.stylo('texte', 1.4))
        p.drawLine(QPointF(xd0, y_d), QPointF(xd0 + n * el, y_d))
        p.restore()
        dessin.texte(p, r.left() + 6, y_m - 16, tr('anim_xraymirrors_etiq_masque'), 'texte', centre=False, fond=True)
        dessin.texte(p, r.left() + 6, y_d + 14, tr('anim_xraymirrors_etiq_detecteur'), 'texte', centre=False, fond=True)

    def _ciel(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        src, _, _, _, s = self._mesure_masque()
        res = X.resolution_arcmin()
        n = len(s)
        h = n // 2
        pts = [((k - h) * res, s[(k - h) % n]) for k in range(n)]
        ymax = max(max(v for _, v in pts), max(f for _, f in src)) * 1.2
        ymin = min(0.0, min(v for _, v in pts) * 1.2)
        ax = Axes(r, -(h + 0.5) * res, (h + 0.5) * res, ymin, ymax, marges=(44, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_ciel'), tr('anim_xraymirrors_axe_coups'))
        p.save()
        p.setClipRect(ax.r)
        lw = max(1.0, 0.8 * (ax.px(res) - ax.px(0.0)))
        for x, v in pts:
            y0, y1 = ax.py(max(v, 0.0)), ax.py(min(v, 0.0))
            p.fillRect(QRectF(ax.px(x) - lw / 2, y0, lw, y1 - y0), dessin.c('accent2', 0.85))
        p.restore()
        for i, (k, f) in enumerate(src):
            cle = ('accent3', 'accent1', 'meridien')[i]
            dessin.disque(p, ax.px(k * res), ax.py(f), 4.0, cle)
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_xraymirrors_legende_ciel'), 'texte', centre=False,
                     fond=True)

    def _correlation(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        m = X.motif_mura()
        g = X.decodage(m)
        n = len(m)
        c = [sum(m[i] * g[(i + k) % n] for i in range(n)) for k in range(n)]
        h = n // 2
        ax = Axes(r, -h - 0.5, h + 0.5, -2.0, max(c) * 1.15, marges=(40, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_xraymirrors_axe_decalage'), tr('anim_xraymirrors_axe_mg'))
        ax.courbe([(k - h, c[(k - h) % n]) for k in range(n)], 'accent1', 1.6)
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_xraymirrors_legende_correlation', n=sum(m)), 'texte',
                     centre=False, fond=True)

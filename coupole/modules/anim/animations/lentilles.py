"""Lentilles, chromatisme et rapport f/D.  Deux montages : (1) le chromatisme d'une lentille simple en verre crown
(N-BK7) ou flint (F2), indices de Sellmeier du catalogue SCHOTT, et le doublet achromatique qui ramène le bleu (F) et le
rouge (C) au même foyer, avec le spectre secondaire qui reste ; (2) le rapport f/D : éclairement d'un objet étendu en
(D/f)², flux d'une étoile en D², échantillonnage 206 265 p/f comparé au seeing et à λ/D.  Calculs : ``lentilles.py``.
Les aberrations des miroirs (Newton, Cassegrain, Ritchey-Chrétien) sont dans « Foyers et trains de miroirs »."""
from __future__ import annotations

import math

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor

from ....core.i18n import tr
from .. import dessin, lentilles as L
from ..base import Animation, nombre
from ..graphe import Axes
from ..lumiere import couleur_longueur_onde

MONTAGES = ('chromatisme', 'fd')
RAIES_DESSIN = ('g', 'F', 'd', 'C')
DEMI_GRILLE = 4                      # fenêtre de 9 × 9 pixels autour de l'étoile
N_MIN, N_MAX = 1.5, 30.0


def couleur(lam: float) -> QColor:
    return QColor(*couleur_longueur_onde(lam))


class Lentilles(Animation):
    ID = 'lenses'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_lenses_m_' + k, k) for k in MONTAGES], 'chromatisme')
        self.lentille = self.choix('lentille', [('anim_lenses_l_' + k, k) for k in L.LENTILLES], 'nbk7')
        self.focale = self.curseur('focale', 200.0, 3000.0, 1000.0, dec=0, unite='mm')
        self.diametre = self.curseur('diametre', 20.0, 300.0, 100.0, dec=0, unite='mm')
        self.diametre_fd = self.curseur('diametre_fd', 50.0, 10000.0, 250.0, dec=0, unite='mm', log=True)
        self.rapport = self.curseur('rapport', N_MIN, N_MAX, 8.0, dec=1, log=True)
        self.pixel = self.curseur('pixel', 1.0, 25.0, 3.76, dec=2, unite='µm')
        self.seeing = self.curseur('seeing', 0.2, 5.0, 2.5, dec=2, unite='″')
        self.lam = self.curseur('lambda', 350.0, 2200.0, 550.0, dec=0, unite='nm')
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self._reglages_utiles()

    def m(self) -> str:
        return self.montage.currentData()

    def _reglages_utiles(self, *_):
        """Réglages sans effet dans le montage choisi : grisés."""
        c = self.m() == 'chromatisme'
        self.lentille._boite.setEnabled(c)
        for w in (self.focale, self.diametre):
            w.setEnabled(c)
        for w in (self.diametre_fd, self.rapport, self.pixel, self.seeing, self.lam):
            w.setEnabled(not c)

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        return self._valeurs_chromatisme() if self.m() == 'chromatisme' else self._valeurs_fd()

    def _chromatisme(self):
        return L.chromatisme(self.lentille.currentData(), self.focale.value(), self.diametre.value())

    def _valeurs_chromatisme(self):
        k = self.lentille.currentData()
        fd = self.focale.value()
        c = self._chromatisme()
        if k == 'doublet':
            ind = tr('anim_lenses_indices_doublet', c1=nombre(L.indice('nbk7', L.RAIES['d']), 5),
                     c2=nombre(L.indice('f2', L.RAIES['d']), 5), n1=nombre(L.abbe('nbk7'), 2), n2=nombre(L.abbe('f2'), 2))
            k1, k2 = L.courbures(k, fd)
            nu = tr('anim_lenses_courbures', k1=nombre(1000.0 * k1, 3), k2=nombre(1000.0 * k2, 3))
            sec = tr('anim_lenses_secondaire', s=nombre(c['secondaire'], 3), r=nombre(fd / c['secondaire'], 0),
                     l=nombre(c['lambda_min'], 0))
        else:
            ind = tr('anim_lenses_indices', f=nombre(L.indice(k, L.RAIES['F']), 5), d=nombre(L.indice(k, L.RAIES['d']), 5),
                     c=nombre(L.indice(k, L.RAIES['C']), 5))
            nd, vd = L.CATALOGUE[k]
            nu = tr('anim_lenses_abbe', v=nombre(L.abbe(k), 2), vp=nombre(vd, 2), n=nombre(nd, 5 if k == 'f2' else 4))
            sec = tr('anim_lenses_secondaire_simple')
        ecart = c['ecart_fc']
        rapport = tr('anim_lenses_ecart', e=nombre(ecart, 2), r=nombre(fd / L.abbe(k), 1)) if k != 'doublet' else \
            tr('anim_lenses_ecart_doublet', e=nombre(abs(ecart), 3))
        fois = c['tache_sec'] / c['airy_sec']
        return [(tr('anim_lenses_v_lentille'), tr('anim_lenses_desc_' + k)),
                (tr('anim_lenses_v_indices'), ind),
                (tr('anim_lenses_v_abbe' if k != 'doublet' else 'anim_lenses_v_courbures'), nu),
                (tr('anim_lenses_v_foyers'), tr('anim_lenses_foyers', g=nombre(c['f']['g'], 2), f=nombre(c['f']['F'], 2),
                                                d=nombre(c['f']['d'], 2), c=nombre(c['f']['C'], 2))),
                (tr('anim_lenses_v_ecart'), rapport),
                (tr('anim_lenses_v_secondaire'), sec),
                (tr('anim_lenses_v_tache'), tr('anim_lenses_tache', u=nombre(c['tache_um'], 0), s=nombre(c['tache_sec'], 2))),
                (tr('anim_lenses_v_airy'), tr('anim_lenses_airy', s=nombre(c['airy_sec'], 2), n=nombre(c['f_sur_d'], 1),
                                              x=nombre(fois, 1))),
                (tr('anim_lenses_v_miroirs'), tr('anim_lenses_miroirs'))]

    def _fd(self):
        return L.rapport_fd(self.diametre_fd.value(), self.rapport.value(), self.pixel.value(), self.seeing.value(),
                            self.lam.value())

    def _valeurs_fd(self):
        r = self._fd()
        n = self.rapport.value()
        return [(tr('anim_lenses_v_focale'), tr('anim_lenses_focale_fd', f=nombre(r['f'], 0), n=nombre(n, 1))),
                (tr('anim_lenses_v_echelle'), tr('anim_lenses_echelle', e=nombre(r['echelle'], 2))),
                (tr('anim_lenses_v_pixel'), tr('anim_lenses_pixel_val', p=nombre(r['pixel'], 3))),
                (tr('anim_lenses_v_etoile'), tr('anim_lenses_etoile', w=nombre(r['fwhm'], 2), a=nombre(r['airy_fwhm'], 3))),
                (tr('anim_lenses_v_diffraction'), tr('anim_lenses_diffraction', d=nombre(r['diffraction'], 3),
                                                     q=nombre(r['nyquist_diffraction'], 3))),
                (tr('anim_lenses_v_echantillonnage'), tr('anim_lenses_ech_' + r['etat'], k=nombre(r['pixels_par_fwhm'], 1))),
                (tr('anim_lenses_v_etendu'), tr('anim_lenses_etendu', u=nombre(r['eclairement'], 4),
                                                x=nombre(r['etendu_relatif'], 2), t=nombre(r['pose_relative'], 2))),
                (tr('anim_lenses_v_etoile_signal'), tr('anim_lenses_etoile_signal', d=nombre(r['flux_etoile_relatif'], 2),
                                                       p=nombre(100.0 * r['part_centrale'], 1),
                                                       x=nombre(r['pic_etoile_relatif'], 2))),
                (tr('anim_lenses_v_hypotheses'), tr('anim_lenses_hypotheses'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2)
        if self.m() == 'chromatisme':
            self._zoom(p, dessin.cadre(p, z[0], tr('anim_lenses_t_zoom')))
            self._schema(p, dessin.cadre(p, z[1], tr('anim_lenses_t_schema')))
            self._decalage(p, dessin.cadre(p, z[2], tr('anim_lenses_t_decalage')))
        else:
            self._capteur(p, dessin.cadre(p, z[0], tr('anim_lenses_t_capteur')))
            self._echantillonnage(p, dessin.cadre(p, z[1], tr('anim_lenses_t_echantillonnage')))
            self._signaux(p, dessin.cadre(p, z[2], tr('anim_lenses_t_signaux')))

    def _lentille_dessin(self, p, ax, x, demi):
        """Profil d'une lentille (ou du doublet) à l'abscisse x, de demi-hauteur demi (unités des axes)."""
        k = self.lentille.currentData()
        e = 0.04 * (ax.x1 - ax.x0)
        p.save()
        if k == 'doublet':
            p.setBrush(dessin.c('accent1', 0.25))
            p.setPen(dessin.stylo('accent1', 1.2))
            p.drawPolygon(dessin.polygone([ax.px(x - e), ax.px(x), ax.px(x), ax.px(x - e)],
                                          [ax.py(demi), ax.py(demi), ax.py(-demi), ax.py(-demi)]))
            p.setBrush(dessin.c('accent2', 0.25))
            p.setPen(dessin.stylo('accent2', 1.2))
            p.drawPolygon(dessin.polygone([ax.px(x), ax.px(x + 0.6 * e), ax.px(x + 0.6 * e), ax.px(x)],
                                          [ax.py(demi), ax.py(demi), ax.py(-demi), ax.py(-demi)]))
        else:
            p.setBrush(dessin.c('accent1' if k == 'nbk7' else 'accent2', 0.25))
            p.setPen(dessin.stylo('accent1' if k == 'nbk7' else 'accent2', 1.2))
            r = QRectF(ax.px(x - e), ax.py(demi), ax.px(x + e) - ax.px(x - e), ax.py(-demi) - ax.py(demi))
            p.drawEllipse(r)
        p.restore()

    def _schema(self, p, r):
        if r.width() < 60 or r.height() < 50:
            return
        fd, D = self.focale.value(), self.diametre.value()
        c = self._chromatisme()
        ax = Axes(r, -0.25 * fd, 1.15 * fd, -0.75 * D, 0.75 * D, marges=(8, 6, 8, 8)).avec(p)
        p.save()
        p.setClipRect(ax.r)
        p.setPen(dessin.stylo('grille', 1.0))
        p.drawLine(ax.pt(-0.25 * fd, 0.0), ax.pt(1.15 * fd, 0.0))
        for k in ('F', 'd', 'C'):
            f = c['f'][k]
            p.setPen(dessin.stylo(couleur(L.RAIES[k]), 1.3, 0.9))
            for s in (-1.0, 1.0):
                h = s * D / 2.0
                p.drawLine(ax.pt(-0.25 * fd, h), ax.pt(0.0, h))
                p.drawLine(ax.pt(0.0, h), ax.pt(1.15 * fd, h * (1.0 - 1.15 * fd / f)))
        self._lentille_dessin(p, ax, 0.0, D / 2.0)
        # cadre du zoom
        w = self._largeur_zoom(c, fd)
        p.setPen(dessin.stylo('texte', 1.0, 0.7, pointille=True))
        p.setBrush(Qt.BrushStyle.NoBrush)
        yz = D / 2.0 * 1.3 * w / fd
        x0, x1 = ax.px(fd - w), ax.px(fd + w)
        p.drawRect(QRectF(min(x0, x1 - 6), ax.py(max(yz, 0.06 * D)), max(6.0, x1 - x0),
                          ax.py(-max(yz, 0.06 * D)) - ax.py(max(yz, 0.06 * D))))
        p.restore()
        dessin.texte(p, ax.px(fd), ax.r.top() + 10, tr('anim_lenses_zone_zoom'), 'doux', fond=True)

    @staticmethod
    def _largeur_zoom(c, fd):
        return 1.35 * max(abs(c['f'][k] - fd) for k in RAIES_DESSIN) + 0.0005 * fd

    def _zoom(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        fd, D = self.focale.value(), self.diametre.value()
        c = self._chromatisme()
        w = self._largeur_zoom(c, fd)
        ymax = D / 2.0 * w / (fd - w) * 1000.0            # µm : rayon marginal à l'entrée du zoom
        ax = Axes(r, -w, w, -ymax, ymax, marges=(56, 8, 10, 32)).avec(p)
        ax.fond(p, tr('anim_lenses_axe_z'), tr('anim_lenses_axe_y'))
        p.save()
        p.setClipRect(ax.r)
        ax.horizontale(0.0, 'grille', 1.0, pointille=False)
        for k in RAIES_DESSIN:
            f = c['f'][k]
            col = couleur(L.RAIES[k])
            p.setPen(dessin.stylo(col, 1.8, 0.95))
            for s in (-1.0, 1.0):
                # rayon marginal y(x) = s (D/2)(1 − x/f), x compté depuis la lentille ; ici x = f_d + z
                ya = s * D / 2.0 * (1.0 - (fd - w) / f) * 1000.0
                yb = s * D / 2.0 * (1.0 - (fd + w) / f) * 1000.0
                p.drawLine(ax.pt(-w, ya), ax.pt(w, yb))
            dessin.disque(p, ax.px(f - fd), ax.py(0.0), 3.5, col)
        ax.verticale(0.0, 'texte', 1.0)
        p.restore()
        for i, k in enumerate(RAIES_DESSIN):
            f = c['f'][k]
            dessin.etiquette(p, ax.px(f - fd), ax.py(0.0) + 4 + 14 * (i % 2),
                             tr('anim_lenses_foyer_raie', r=k, l=nombre(L.RAIES[k], 1)), 'texte')
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_lenses_plan_d'), 'texte', centre=False, fond=True)

    def _decalage(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        k = self.lentille.currentData()
        fd = self.focale.value()
        courbes = {x: L.courbe_decalage(x, fd) for x in L.LENTILLES}
        ys = [v for _, v in courbes[k]]
        y0, y1 = min(ys), max(ys)
        marge = 0.12 * (y1 - y0) + 1e-6 * fd
        ax = Axes(r, L.LAMBDA_MIN, L.LAMBDA_MAX, y0 - marge, y1 + marge, marges=(52, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_lenses_axe_lambda'), tr('anim_lenses_axe_df'), fmt_x=lambda v: nombre(v, 0))
        ax.bande_visible(0.16)
        ax.horizontale(0.0, 'grille', 1.0)
        for rr in ('g', 'F', 'd', 'C'):
            ax.verticale(L.RAIES[rr], 'doux', 0.8)
        for x, cb in courbes.items():
            if x != k:
                ax.courbe(cb, 'doux', 1.2, 0.8, pointille=True)
        ax.courbe(courbes[k], 'accent1', 2.4)
        xl = ax.r.left() + 8
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_lenses_l_' + k), 'accent1', centre=False, fond=True)
        dessin.texte(p, xl, ax.r.top() + 30, tr('anim_lenses_legende_autres'), 'doux', centre=False, fond=True)

    # ------------------------------------------------------------ rapport f/D
    def _capteur(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        rf = self._fd()
        n = 2 * DEMI_GRILLE + 1
        larg = r.width() / 2.0 - 16.0
        cote = max(2.0, min(larg / n, (r.height() - 54.0) / n))
        grille = L.pixels_etoile(rf['pixel'], rf['fwhm'], DEMI_GRILLE)
        part0 = rf['part_reference']
        y0 = r.top() + max(24.0, (r.height() - n * cote) / 2.0 - 10.0)
        for j, (titre, val) in enumerate(((tr('anim_lenses_capteur_etoile'), None),
                                          (tr('anim_lenses_capteur_nebuleuse'), rf['etendu_relatif']))):
            x0 = r.left() + j * r.width() / 2.0 + (r.width() / 2.0 - n * cote) / 2.0
            p.save()
            p.setPen(Qt.PenStyle.NoPen)
            for a in range(n):
                for b in range(n):
                    if val is None:
                        v = rf['flux_etoile_relatif'] * grille[b][a] / part0
                    else:
                        v = val
                    g = max(0.0, min(1.0, 0.5 * v))
                    p.setBrush(QColor.fromRgbF(g, g, g))
                    p.drawRect(QRectF(x0 + a * cote, y0 + b * cote, cote - 1.0, cote - 1.0))
            p.restore()
            dessin.texte(p, x0 + n * cote / 2.0, y0 - 12.0, titre, 'texte')
            if val is None:
                rayon = 0.5 * rf['fwhm'] / rf['pixel'] * cote
                if rayon < 4.0 * n * cote:
                    p.save()
                    p.setClipRect(QRectF(x0, y0, n * cote, n * cote))
                    p.setPen(dessin.stylo('accent2', 1.4, 0.95, pointille=True))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    cx, cy = x0 + n * cote / 2.0, y0 + n * cote / 2.0
                    p.drawEllipse(QRectF(cx - rayon, cy - rayon, 2 * rayon, 2 * rayon))
                    p.restore()
                txt = tr('anim_lenses_capteur_pic', x=nombre(rf['pic_etoile_relatif'], 2))
            else:
                txt = tr('anim_lenses_capteur_niveau', x=nombre(val, 2))
            dessin.texte(p, x0 + n * cote / 2.0, y0 + n * cote + 14.0, txt, 'doux')
        dessin.texte(p, r.left() + 8, r.bottom() - 10, tr('anim_lenses_capteur_legende'), 'doux', centre=False)

    def _echantillonnage(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        rf = self._fd()
        d, pu = self.diametre_fd.value(), self.pixel.value()
        pts = [(N_MIN * (N_MAX / N_MIN) ** (i / 60.0),
                L.echantillonnage(pu, N_MIN * (N_MAX / N_MIN) ** (i / 60.0) * d)) for i in range(61)]
        bas = min(pts[-1][1], rf['fwhm'] / 3.0, rf['nyquist_diffraction']) / 1.6
        haut = max(pts[0][1], rf['fwhm']) * 1.6
        ax = Axes(r, N_MIN, N_MAX, bas, haut, xlog=True, ylog=True, marges=(52, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_lenses_axe_n'), tr('anim_lenses_axe_pixel'))
        p.save()
        p.setClipRect(ax.r)
        y2, y3 = ax.py(rf['fwhm'] / 2.0), ax.py(rf['fwhm'] / 3.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dessin.c('accent3', 0.2))
        p.drawRect(QRectF(ax.r.left(), y2, ax.r.width(), y3 - y2))
        p.restore()
        ax.horizontale(rf['fwhm'], 'accent2', 1.2, etiquette=tr('anim_lenses_ligne_fwhm'))
        ax.horizontale(rf['nyquist_diffraction'], 'doux', 1.0, etiquette=tr('anim_lenses_ligne_nyquist'))
        ax.courbe(pts, 'accent1', 2.2)
        dessin.disque(p, ax.px(self.rapport.value()), ax.py(rf['pixel']), 4.5, 'accent2')
        dessin.texte(p, ax.r.left() + 8, ax.r.bottom() - 10, tr('anim_lenses_bande'), 'accent3', centre=False, fond=True)

    def _signaux(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        d, pu, see, lam = self.diametre_fd.value(), self.pixel.value(), self.seeing.value(), self.lam.value()
        ns = [N_MIN * (N_MAX / N_MIN) ** (i / 60.0) for i in range(61)]
        ext, etl = [], []
        for n in ns:
            q = L.rapport_fd(d, n, pu, see, lam)
            ext.append((n, q['etendu_relatif']))
            etl.append((n, q['pic_etoile_relatif']))
        tous = [v for _, v in ext + etl if v > 0]
        bas, haut = min(tous) / 1.5, max(tous) * 1.5
        ax = Axes(r, N_MIN, N_MAX, bas, haut, xlog=True, ylog=True, marges=(52, 6, 10, 30)).avec(p)
        ax.fond(p, tr('anim_lenses_axe_n'), tr('anim_lenses_axe_signal'))
        ax.horizontale(1.0, 'grille', 1.0)
        ax.courbe(ext, 'accent1', 2.2)
        ax.courbe(etl, 'accent2', 2.2, pointille=True)
        rf = self._fd()
        n0 = self.rapport.value()
        dessin.disque(p, ax.px(n0), ax.py(rf['etendu_relatif']), 4.0, 'accent1')
        dessin.disque(p, ax.px(n0), ax.py(rf['pic_etoile_relatif']), 4.0, 'accent2')
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 12, tr('anim_lenses_legende_etendu'), 'accent1', centre=False,
                     fond=True)
        dessin.texte(p, ax.r.left() + 8, ax.r.top() + 30, tr('anim_lenses_legende_etoile'), 'accent2', centre=False,
                     fond=True)

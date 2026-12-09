"""Les miroirs du JWST, à bricoler.  Premier montage, le trajet de la lumière : primaire segmenté, secondaire, tertiaire,
miroir de pointage fin, instruments (positions et rayons de courbure publiés, focales paraxiales) ; un clic sur un
miroir affiche son rôle.  Second montage, la pupille : les 18 segments hexagonaux (à retirer, ou à déphaser en
piston, tip et tilt), le secondaire et ses trois bras (à retirer, déplacer, faire pivoter), la tache image calculée
par transformée de Fourier (aigrettes de diffraction comprises), le rapport de Strehl, et la comparaison avec la même
pupille sans erreur, un miroir circulaire plein de même surface ou Hubble.  Calculs : ``pupille.py`` et
``jwst_optique.py``."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QImage, QPainter, QPolygonF

from ....core.i18n import tr
from .. import dessin, jwst_optique as J, pupille as P
from ..base import Animation, nombre
from ..graphe import Axes

DECADES = 5.0                 # étirement logarithmique des taches images
DDM_SATURE = 500.0            # nm de front d'onde pour la couleur la plus vive de la pupille
OR = np.array([212.0, 175.0, 55.0])
BLEU = np.array([60.0, 110.0, 235.0])
ROUGE = np.array([225.0, 55.0, 45.0])
COMPARAISONS = ('parfait', 'disque', 'hubble')
CHAMPS = (8, 16, 32)          # demi-champ de l'image, en λ / (N · PAS) × 4 ≈ λ / D du JWST : DEMI = 4 × champ


def eclat_log(I):
    """Intensité (1 = pic sans erreur) → 0–1 sur DECADES décades."""
    return np.clip((np.log10(np.maximum(I, 1e-30)) + DECADES) / DECADES, 0.0, 1.0)


def couleurs_tache(t):
    """0–1 → noir, rouge sombre, orange, blanc (n × n × 3)."""
    t = np.clip(t, 0.0, 1.0)
    return np.stack([255.0 * np.clip(1.6 * t, 0, 1), 255.0 * np.clip(1.6 * t - 0.45, 0, 1),
                     255.0 * np.clip(2.2 * t - 1.2, 0, 1)], axis=-1)


def couleurs_pupille(t, ddm):
    """Transmission (luminosité) et différence de marche (or au repos, bleu en retard, rouge en avance)."""
    a = np.clip(ddm / DDM_SATURE, -1.0, 1.0)[..., None]
    base = np.where(a < 0, OR * (1 + a) - BLEU * a, OR * (1 - a) + ROUGE * a)
    fond = np.array([14.0, 16.0, 22.0])
    return fond + (base - fond) * np.clip(t, 0, 1)[..., None]


def qimage_rgb(rgb):
    """Tableau n × n × 3 (ligne 0 = en bas) → QImage."""
    rgb = np.asarray(rgb)[::-1, :]
    n0, n1 = rgb.shape[0], rgb.shape[1]
    bgra = np.empty((n0, n1, 4), dtype=np.uint8)
    bgra[..., 0] = np.clip(rgb[..., 2], 0, 255)
    bgra[..., 1] = np.clip(rgb[..., 1], 0, 255)
    bgra[..., 2] = np.clip(rgb[..., 0], 0, 255)
    bgra[..., 3] = 255
    return QImage(np.ascontiguousarray(bgra).data, n1, n0, 4 * n1, QImage.Format.Format_ARGB32).copy()


def mas_texte(x: float) -> str:
    if x >= 1000.0:
        return '%s″' % nombre(x / 1000.0, 2 if x < 10000 else 1)
    return '%s mas' % nombre(x, 1 if x < 100 else 0)


class Jwst(Animation):
    ID = 'jwstmirrors'
    ANIMEE = False

    def construire(self):
        self.montage = self.choix('montage', [('anim_jwstmirrors_m_trajet', 'trajet'),
                                              ('anim_jwstmirrors_m_pupille', 'pupille')], 'trajet')
        self.miroir = self.choix('miroir', [('anim_jwstmirrors_mi_' + k, k) for k in J.CLES], 'primaire')
        self.comparer = self.choix('comparer', [('anim_jwstmirrors_c_' + k, k) for k in COMPARAISONS], 'hubble')
        self.champ = self.choix('champ', [('anim_jwstmirrors_ch_%d' % c, c) for c in CHAMPS], 32)
        self.lam = self.curseur('lambda', P.LAMBDA_MIN, P.LAMBDA_MAX, P.LAMBDA_STREHL, dec=2, unite='µm', log=True)
        self.segment = self.curseur('segment', 1.0, float(P.N_SEGMENTS), 1.0, dec=0)
        self.c_present = self.coche('present', True)
        self.piston = self.curseur('piston', -1000.0, 1000.0, 0.0, dec=0, unite='nm')
        self.tip = self.curseur('tip', -2000.0, 2000.0, 0.0, dec=0, unite='nm')
        self.tilt = self.curseur('tilt', -2000.0, 2000.0, 0.0, dec=0, unite='nm')
        self.b_phaser = self.bouton('anim_jwstmirrors_phaser', self.phaser)
        self.sigma = self.curseur('sigma', 0.0, 500.0, 30.0, dec=0, unite='nm')
        self.b_hasard = self.bouton('anim_jwstmirrors_hasard', self.hasard)
        self.c_secondaire = self.coche('secondaire', True)
        self.decal_x = self.curseur('decal_x', -1.5, 1.5, 0.0, dec=2, unite='m')
        self.decal_y = self.curseur('decal_y', -1.5, 1.5, 0.0, dec=2, unite='m')
        self.rotation = self.curseur('rotation', -180.0, 180.0, 0.0, dec=0, unite='°')
        self.largeur = self.curseur('largeur', 0.0, 0.4, P.LARGEUR_BRAS, dec=3, unite='m')
        self.c_etirer = self.coche('etirer', True)
        self._silence = False
        self._caches = {}
        self._ax_pupille = None
        self._ax_trajet = []
        self.etat_initial()
        # réglages gardés d'une séance à l'autre : le segment choisi reprend les valeurs affichées
        self._ecrire_segment()
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self._reglages_utiles()

    def etat_initial(self):
        self.presents = [True] * P.N_SEGMENTS
        self.pistons = [0.0] * P.N_SEGMENTS
        self.tips = [0.0] * P.N_SEGMENTS
        self.tilts = [0.0] * P.N_SEGMENTS
        self._graine = 0
        if hasattr(self, 'segment'):
            self._seg = int(round(self.segment.value())) - 1

    def trajet(self) -> bool:
        return self.montage.currentData() == 'trajet'

    def _reglages_utiles(self, *_):
        """Réglages sans effet dans le montage choisi : grisés (pas masqués : réafficher 17 réglages coûte 30 à 50 ms
        de mise en page, griser est immédiat)."""
        t = self.trajet()
        if getattr(self, '_montre', None) == t:
            return
        self._montre = t
        self.miroir._boite.setEnabled(t)
        for w in (self.comparer._boite, self.champ._boite, self.lam, self.segment, self.c_present, self.piston, self.tip,
                  self.tilt, self.b_phaser, self.sigma, self.b_hasard, self.c_secondaire, self.decal_x, self.decal_y,
                  self.rotation, self.largeur, self.c_etirer):
            w.setEnabled(not t)

    # ------------------------------------------------------------ état des segments
    def _ecrire_segment(self):
        k = self._seg
        self.presents[k] = self.c_present.isChecked()
        self.pistons[k] = self.piston.value()
        self.tips[k] = self.tip.value()
        self.tilts[k] = self.tilt.value()

    def _lire_segment(self):
        """Les réglages du segment montrent ses valeurs (sans recalcul intermédiaire)."""
        k = self._seg
        self._silence = True
        try:
            self.c_present.setChecked(self.presents[k])
            self.piston.setValue(self.pistons[k])
            self.tip.setValue(self.tips[k])
            self.tilt.setValue(self.tilts[k])
        finally:
            self._silence = False

    def choisir_segment(self, k: int):
        self.segment.setValue(float(k + 1))

    def phaser(self):
        self.etat_initial()
        self._lire_segment()
        self.rafraichir()

    def hasard(self):
        self._graine += 1
        self.pistons, self.tips, self.tilts = (list(v) for v in P.erreurs_hasard(self._graine, self.sigma.value()))
        self._lire_segment()
        self.rafraichir()

    def reinitialiser(self):
        self._silence = True
        try:
            super().reinitialiser()
        finally:
            self._silence = False
        self._lire_segment()
        self.rafraichir()

    def reglage_change(self):
        if getattr(self, '_silence', False) or not hasattr(self, 'c_etirer'):
            return
        k = int(round(self.segment.value())) - 1
        if k != self._seg:
            self._seg = k
            self._lire_segment()
        else:
            self._ecrire_segment()
        super().reglage_change()

    # ------------------------------------------------------------ calculs (mis en cache)
    def _cache(self, nom, cle, calcul):
        c = self._caches.get(nom)
        if c is None or c[0] != cle:
            c = (cle, calcul())
            self._caches[nom] = c
        return c[1]

    def _cle_geometrie(self):
        return (tuple(self.presents), self.c_secondaire.isChecked(), self.decal_x.value(), self.decal_y.value(),
                self.rotation.value(), self.largeur.value())

    def _cle_pupille(self):
        return (self._cle_geometrie(), tuple(self.pistons), tuple(self.tips), tuple(self.tilts))

    def pupille(self) -> P.Pupille:
        g = self._cle_geometrie()
        return self._cache('pupille', self._cle_pupille(),
                           lambda: P.jwst(self.presents, self.pistons, self.tips, self.tilts, g[1], (g[2], g[3]), g[4],
                                          g[5]))

    def _cle_comparee(self):
        k = self.comparer.currentData()
        if k == 'parfait':
            return (k, self._cle_geometrie())
        if k == 'disque':
            return (k, round(self.pupille().aire, 9))
        return (k,)

    def pupille_comparee(self) -> P.Pupille:
        cle = self._cle_comparee()
        g = self._cle_geometrie()
        if cle[0] == 'parfait':
            return self._cache('cmp', cle, lambda: P.jwst(self.presents, None, None, None, g[1], (g[2], g[3]), g[4],
                                                          g[5]))
        if cle[0] == 'disque':
            return self._cache('cmp', cle, lambda: P.disque(2.0 * math.sqrt(cle[1] / math.pi)))
        return self._cache('cmp', cle, P.hubble)

    def demi(self) -> int:
        return min(P.N // 2, 4 * int(self.champ.currentData()))

    def tache(self):
        lam, d = self.lam.value(), self.demi()
        return self._cache('tache', (self._cle_pupille(), lam, d), lambda: P.psf(self.pupille(), lam, d))

    def tache_comparee(self):
        lam, d = self.lam.value(), self.demi()
        return self._cache('tache_cmp', (self._cle_comparee(), lam, d), lambda: P.psf(self.pupille_comparee(), lam, d))

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        if self.trajet():
            c = J.chaine()
            k = self.miroir.currentData()
            return [(tr('anim_jwstmirrors_v_role'), tr('anim_jwstmirrors_role_' + k)),
                    (tr('anim_jwstmirrors_v_f1'), '%s m' % nombre(c['f1'], 2)),
                    (tr('anim_jwstmirrors_v_efl12'), tr('anim_jwstmirrors_publie', v=nombre(c['efl12'], 1),
                                                         p=nombre(J.EFL_PRIMAIRE_SECONDAIRE_PUBLIEE, 1))),
                    (tr('anim_jwstmirrors_v_efl'), tr('anim_jwstmirrors_publie', v=nombre(c['efl'], 1),
                                                       p=nombre(J.EFL_PUBLIEE, 1))),
                    (tr('anim_jwstmirrors_v_fnombre'), 'f/%s' % nombre(c['f_nombre'], 1))]
        lam = self.lam.value()
        p = self.pupille()
        I = self.tache()
        s = P.strehl(I)
        q = self.pupille_comparee()
        out = [(tr('anim_jwstmirrors_v_ld'), mas_texte(P.lambda_sur_d_mas(lam, 6.5))),
               (tr('anim_jwstmirrors_v_strehl'), nombre(s, 3)),
               (tr('anim_jwstmirrors_v_marechal'), nombre(P.marechal(p, lam), 3)),
               (tr('anim_jwstmirrors_v_sigma'), '%s nm' % nombre(p.sigma_ddm(), 0)),
               (tr('anim_jwstmirrors_v_aire'), tr('anim_jwstmirrors_aire', a=nombre(p.aire, 2),
                                                   n=sum(self.presents))),
               (tr('anim_jwstmirrors_v_deq'), '%s m' % nombre(2.0 * math.sqrt(p.aire / math.pi), 2)),
               (tr('anim_jwstmirrors_v_pic'), nombre(s * (p.aire / q.aire) ** 2 if q.aire > 0 else 0.0, 2)),
               (tr('anim_jwstmirrors_v_pixel'), mas_texte(P.pixel_mas(lam)))]
        return out

    # ------------------------------------------------------------ souris
    def presser(self, pos, bouton):
        if self.trajet():
            for ax in self._ax_trajet:
                if ax.r.contains(pos):
                    k = self._miroir_sous(ax, pos)
                    if k is not None:
                        self.miroir.setCurrentIndex(self.miroir.findData(k))
                        return True
            return False
        ax = self._ax_pupille
        if ax is None or not ax.r.contains(pos):
            return False
        k = P.segment_sous(ax.x_de_px(pos.x()), ax.y_de_px(pos.y()))
        if k is not None:
            self.choisir_segment(k)
        return True

    def double_clic(self, pos) -> bool:
        if self.trajet():
            return False
        ax = self._ax_pupille
        if ax is None or not ax.r.contains(pos):
            return False
        k = P.segment_sous(ax.x_de_px(pos.x()), ax.y_de_px(pos.y()))
        if k is None:
            return False
        self.choisir_segment(k)
        self.c_present.setChecked(not self.presents[k])
        return True

    def _miroir_sous(self, ax, pos):
        """Miroir le plus proche du clic (à 12 px près), d'après les points de son profil."""
        meilleur, dmin = None, 12.0
        for k in J.CLES:
            for z, y in self._points_miroir(k):
                d = math.hypot(ax.px(z) - pos.x(), ax.py(y) - pos.y())
                if d < dmin:
                    meilleur, dmin = k, d
        return meilleur

    @staticmethod
    def _points_miroir(k):
        if k == 'instruments':
            z = J.chaine()['z_foyer']
            return [(z + dz, dy) for dz in (-0.3, 0.0, 0.3) for dy in (-0.3, 0.0, 0.3)]
        return [pt for morceau in J.profil(k, 21) for pt in morceau]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        if self.trajet():
            self._dessiner_trajet(p, rect)
        else:
            self._dessiner_pupille(p, rect)

    def _dessiner_trajet(self, p, rect):
        z = dessin.zones(rect, 2, 0.9)
        self._ax_trajet = []
        self._vue_trajet(p, dessin.cadre(p, z[0], tr('anim_jwstmirrors_t_ensemble')), -3.0, 9.6, 3.9)
        self._vue_trajet(p, dessin.cadre(p, z[1], tr('anim_jwstmirrors_t_coeur')), -2.6, 2.0, 0.5)

    def _vue_trajet(self, p, r, z0, z1, ydemi):
        if r.width() < 60 or r.height() < 60:
            return
        ax = Axes(r, z0, z1, -ydemi, ydemi, marges=(40, 6, 8, 30)).avec(p)
        ax.fond(p, tr('anim_jwstmirrors_axe_v1'), tr('anim_jwstmirrors_axe_v3'), fmt_x=lambda v: nombre(v, 1),
                fmt_y=lambda v: nombre(v, 2 if ydemi < 1 else 0))
        self._ax_trajet.append(ax)
        c = J.chaine()
        p.save()
        p.setClipRect(ax.r)
        # rayons : un faisceau de hauteurs réparties sur le primaire (hors du trou central)
        hs = [h for h in (3.2, 2.4, 1.6, 0.9) for h in (h, -h)]
        couleurs = ('accent1', 'accent1', 'accent2', 'accent2', 'accent3', 'meridien')
        for h in hs:
            pts = J.rayon(h)
            for i in range(len(pts) - 1):
                p.setPen(dessin.stylo(couleurs[min(i, len(couleurs) - 1)], 1.1, 0.75))
                p.drawLine(ax.pt(*pts[i]), ax.pt(*pts[i + 1]))
        # miroirs
        sel = self.miroir.currentData()
        for k in J.CLES[:-1]:
            ep = 4.0 if k == sel else 2.6
            p.setPen(dessin.stylo('texte' if k == sel else 'soleil', ep))
            for morceau in J.profil(k, 41):
                for i in range(len(morceau) - 1):
                    p.drawLine(ax.pt(*morceau[i]), ax.pt(*morceau[i + 1]))
        # instruments, derrière le primaire
        zf = c['z_foyer']
        boite = QRectF(ax.pt(zf - 0.45, 0.32), ax.pt(zf + 0.25, -0.32)).normalized()
        p.setPen(dessin.stylo('texte' if sel == 'instruments' else 'doux', 2.0 if sel == 'instruments' else 1.2,
                              pointille=sel != 'instruments'))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(boite)
        # foyers
        for zz, cle in ((c['z_inter'], 'anim_jwstmirrors_foyer_inter'), (zf, 'anim_jwstmirrors_foyer_final')):
            dessin.disque(p, ax.px(zz), ax.py(0.0), 3.0, 'accent2')
            if ydemi < 1.0:
                dessin.etiquette(p, ax.px(zz), ax.py(0.0) - 6, tr(cle), 'doux')
        p.restore()
        for k in J.CLES:
            zc, yc = self._position_nom(k, c, ydemi)
            if ax.x0 <= zc <= ax.x1:
                dessin.texte(p, ax.px(zc), ax.py(yc), tr('anim_jwstmirrors_n_' + k),
                             'texte' if k == sel else 'doux', fond=True)

    @staticmethod
    def _position_nom(k, c, ydemi):
        if k == 'primaire':
            return 0.5, 0.86 * ydemi if ydemi > 1 else 0.42
        if k == 'secondaire':
            return 7.2, 0.62
        if k == 'tertiaire':
            return -0.8, -0.82 * ydemi if ydemi < 1 else -0.9
        if k == 'fsm':
            return 1.05, 0.2 if ydemi < 1 else -1.5
        return c['z_foyer'], 0.42 if ydemi < 1 else 1.0

    def _dessiner_pupille(self, p, rect):
        z = dessin.zones(rect, 4, 0.8)
        lam = self.lam.value()
        self._panneau_pupille(p, dessin.cadre(p, z[0], tr('anim_jwstmirrors_t_pupille')))
        self._panneau_tache(p, dessin.cadre(p, z[1], tr('anim_jwstmirrors_t_tache', l=nombre(lam, 2))), self.tache())
        self._panneau_tache(p, dessin.cadre(p, z[2], tr('anim_jwstmirrors_t_compare',
                                                         c=tr('anim_jwstmirrors_c_' + self.comparer.currentData()))),
                            self.tache_comparee())
        self._panneau_profils(p, dessin.cadre(p, z[3], tr('anim_jwstmirrors_t_profils')))

    @staticmethod
    def _carre(r, marge_g=40.0, marge_b=30.0):
        cote = max(10.0, min(r.width() - marge_g - 6.0, r.height() - marge_b - 4.0))
        x = r.x() + marge_g + (r.width() - marge_g - 6.0 - cote) / 2.0
        return QRectF(x - marge_g, r.y(), cote + marge_g + 6.0, cote + marge_b + 4.0)

    def _panneau_pupille(self, p, r):
        self._ax_pupille = None
        if r.width() < 60 or r.height() < 60:
            return
        pp = self.pupille()
        demi = P.M / 2 * P.PAS
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        ax.fond(p, tr('anim_jwstmirrors_axe_m'), '', grille=False, fmt_x=lambda v: nombre(v, 0),
                fmt_y=lambda v: nombre(v, 0), n_x=5, n_y=5)
        self._ax_pupille = ax
        p.save()
        p.drawImage(ax.r, qimage_rgb(couleurs_pupille(pp.t, pp.ddm_carte())))
        # segment choisi
        cx, cy = P.CENTRES[self._seg]
        rh = P.SEGMENT_PLATS / math.sqrt(3.0)
        poly = QPolygonF([ax.pt(cx + rh * math.cos(math.radians(60 * i)), cy + rh * math.sin(math.radians(60 * i)))
                          for i in range(6)])
        p.setPen(dessin.stylo('texte', 2.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPolygon(poly)
        dessin.police(p, 0.8)
        for k, (x, y) in enumerate(P.CENTRES):
            dessin.texte(p, ax.px(x), ax.py(y) + 4, str(k + 1), 'texte' if k == self._seg else 'doux', alpha=0.8)
        dessin.police(p, 1 / 0.8)
        p.restore()

    def _panneau_tache(self, p, r, I):
        if r.width() < 60 or r.height() < 60:
            return
        demi = self.demi() * P.pixel_mas(self.lam.value())
        ax = Axes(self._carre(r), -demi, demi, -demi, demi, marges=(40, 2, 6, 30)).avec(p)
        fmt = (lambda v: nombre(v / 1000.0, 1)) if demi >= 1000 else (lambda v: nombre(v, 0))
        ax.fond(p, tr('anim_jwstmirrors_axe_sec' if demi >= 1000 else 'anim_jwstmirrors_axe_mas'), '', grille=False,
                fmt_x=fmt, fmt_y=fmt, n_x=4, n_y=4)
        t = eclat_log(I) if self.c_etirer.isChecked() else np.clip(I, 0, 1)
        p.save()
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        p.drawImage(ax.r, qimage_rgb(couleurs_tache(t)))
        p.restore()

    def _panneau_profils(self, p, r):
        if r.width() < 60 or r.height() < 60:
            return
        lam = self.lam.value()
        pix = P.pixel_mas(lam)
        a = P.moyenne_azimutale(self.tache())
        b = P.moyenne_azimutale(self.tache_comparee())
        xmax = self.demi() * pix
        ax = Axes(r, 0.0, xmax, 10 ** -DECADES, 1.2, ylog=True, marges=(46, 6, 10, 30)).avec(p)
        fmt = (lambda v: nombre(v / 1000.0, 1)) if xmax >= 1000 else (lambda v: nombre(v, 0))
        ax.fond(p, tr('anim_jwstmirrors_axe_rayon_sec' if xmax >= 1000 else 'anim_jwstmirrors_axe_rayon_mas'),
                tr('anim_jwstmirrors_axe_intensite'), fmt_x=fmt)
        ax.courbe([(k * pix, max(v, 1e-30)) for k, v in b], 'accent2', 1.5, 0.9, pointille=True)
        ax.courbe([(k * pix, max(v, 1e-30)) for k, v in a], 'accent1', 2.2)
        ax.verticale(1.22 * P.lambda_sur_d_mas(lam, 6.5), 'doux', 1.0)
        xl = ax.r.left() + 0.68 * ax.r.width()
        dessin.texte(p, xl, ax.r.top() + 12, tr('anim_jwstmirrors_legende_jwst'), 'accent1', fond=True)
        dessin.texte(p, xl, ax.r.top() + 30,
                     tr('anim_jwstmirrors_c_' + self.comparer.currentData()), 'accent2', fond=True)

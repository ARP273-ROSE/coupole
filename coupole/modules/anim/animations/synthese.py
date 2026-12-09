"""Synthèse d'ouverture (interférométrie radio) : chaque couple d'antennes mesure un point du plan de Fourier (u, v)
de l'image du ciel ; la rotation de la Terre étire ces points en arcs d'ellipses ; la transformée inverse donne le
« dirty beam » (réponse à un point) et la « dirty image » (le ciel vu par le réseau), nettoyée au besoin par CLEAN.
Second montage, l'optique de Fourier : image, module de sa transformée, masque (centre ou extérieur), image refaite,
et le réseau de franges d'un point choisi du plan.  Troisième montage, « bricoler » : on dessine au pinceau dans
l'image ou dans le module de sa transformée (symétrie hermitienne gardée), formes toutes faites, image chargée, phase,
échange module/phase entre deux images.  Inspiré des simulateurs de synthèse d'ouverture utilisés en cours (dont
APSYNSIM) et, pour le troisième montage, du site « 2D FFT » cité en cours (idée seulement) ; code propre.  Calculs :
``synthese.py``, ``bricolage.py``."""
from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QImage, QPainter

from ....core.i18n import tr
from .. import bricolage as BR, dessin, synthese as S
from ..base import Animation, nombre
from ..graphe import Axes

N = S.N_GRILLE
NITER_MAX = 500
GAIN_CLEAN = 0.1
MAX_ANTENNES = 40
MIN_ANTENNES = 2
SEUIL_AFFICHAGE = 1e-9            # × n² : plancher du module sous lequel la phase est montrée en gris

# palette des images (proche de « jet ») et niveaux de gris pour les franges
_ARRETS = np.array([0.0, 0.15, 0.35, 0.5, 0.65, 0.85, 1.0])
_COULEURS = np.array([(0, 0, 96), (0, 48, 200), (0, 170, 230), (70, 215, 120), (235, 225, 45), (240, 110, 25),
                      (150, 0, 0)], dtype=float)


def angle_texte(x: float) -> str:
    """Angle (secondes d'arc) en mas, ″, ′ ou ° selon sa taille."""
    if not math.isfinite(x):
        return '∞'
    if x < 0.1:
        return '%s mas' % nombre(x * 1000.0, 1 if x * 1000.0 < 10 else 0)
    if x < 60.0:
        return '%s″' % nombre(x, 2 if x < 1 else (1 if x < 10 else 0))
    if x < 3600.0:
        m = x / 60.0
        return '%s′' % nombre(m, 1 if m < 10 else 0)
    d = x / 3600.0
    return '%s°' % nombre(d, 1 if d < 10 else 0)


def km_texte(x: float) -> str:
    if x < 1.0:
        return '%s m' % nombre(x * 1000.0, 0)
    return '%s km' % nombre(x, 2 if x < 10 else 1)


def couleurs(t):
    """Tableau de valeurs 0–1 → couleurs (n × n × 3, 0–255)."""
    t = np.clip(t, 0.0, 1.0)
    return np.stack([np.interp(t, _ARRETS, _COULEURS[:, k]) for k in range(3)], axis=-1)


def qimage(arr, mode: str = 'couleur', ciel: bool = True, attenue=None):
    """Tableau n × n (ligne = y vers le haut, colonne = x) → QImage (y vers le haut ; l'est à gauche si ciel) ;
    `attenue` : masque (1 = gardé) hors duquel l'image est assombrie."""
    a = np.asarray(arr, dtype=float)
    lo, hi = float(a.min()), float(a.max())
    t = (a - lo) / (hi - lo) if hi > lo else np.zeros_like(a)
    if attenue is not None:
        t = np.where(attenue > 0, t, 0.3 * t)
    if mode == 'gris':
        rgb = np.repeat((t * 255.0)[..., None], 3, axis=-1)
    else:
        rgb = couleurs(t)
    rgb = rgb[::-1, ::-1] if ciel else rgb[::-1, :]
    n0, n1 = rgb.shape[0], rgb.shape[1]
    bgra = np.empty((n0, n1, 4), dtype=np.uint8)
    bgra[..., 0] = rgb[..., 2]
    bgra[..., 1] = rgb[..., 1]
    bgra[..., 2] = rgb[..., 0]
    bgra[..., 3] = 255
    img = QImage(np.ascontiguousarray(bgra).data, n1, n0, 4 * n1, QImage.Format.Format_ARGB32)
    return img.copy()


def couleurs_phase(phi, defini):
    """Phase (−π à π) → roue des teintes (rouge à 0, cyan à ±π) ; gris sombre là où elle n'est pas définie."""
    h = (np.asarray(phi, dtype=float) / (2.0 * math.pi)) % 1.0 * 6.0
    k = np.floor(h)
    f = h - k
    q, t = 1.0 - f, f
    ki = k.astype(int) % 6
    r = np.choose(ki, [1.0, q, 0.0, 0.0, t, 1.0])
    g = np.choose(ki, [t, 1.0, 1.0, q, 0.0, 0.0])
    b = np.choose(ki, [0.0, 0.0, t, 1.0, 1.0, q])
    rgb = np.stack([r, g, b], axis=-1) * 255.0
    rgb[~np.asarray(defini, dtype=bool)] = 48.0
    return rgb


def qimage_rgb(rgb):
    """Tableau n × n × 3 (ligne = y vers le haut) → QImage (x vers la droite)."""
    rgb = np.asarray(rgb)[::-1, :]
    n0, n1 = rgb.shape[0], rgb.shape[1]
    bgra = np.empty((n0, n1, 4), dtype=np.uint8)
    bgra[..., 0] = rgb[..., 2]
    bgra[..., 1] = rgb[..., 1]
    bgra[..., 2] = rgb[..., 0]
    bgra[..., 3] = 255
    return QImage(np.ascontiguousarray(bgra).data, n1, n0, 4 * n1, QImage.Format.Format_ARGB32).copy()


def module_log(V):
    """log₁₀ du module du spectre, sur six décades sous le maximum."""
    amp = np.log10(1e-12 + np.abs(V))
    return np.clip(amp, float(amp.max()) - 6.0, None)


def chiffres(x: float) -> str:
    """Nombre avec quatre chiffres significatifs (au plus)."""
    if x == 0 or not math.isfinite(x):
        return nombre(x, 0)
    return nombre(x, max(0, 3 - math.floor(math.log10(abs(x)))))


def etirer(a, puissance: float = 0.5):
    """Étirement des images modèles : valeurs positives à la puissance donnée (les régions faibles ressortent)."""
    m = float(a.max())
    return np.power(np.clip(a / m, 0.0, None), puissance) if m > 0 else a


def apercu_modele(img):
    """Image modèle pour l'affichage seulement : adoucie sur deux pixels (une source ponctuelle reste visible) et
    étirée."""
    return etirer(S.convoluer(img, S.gaussienne_centree(N, 2.0)), 0.6)


class Synthese(Animation):
    ID = 'aperturesynthesis'

    def construire(self):
        self.montage = self.choix('montage', [('anim_aperturesynthesis_m_synthese', 'synthese'),
                                              ('anim_aperturesynthesis_m_fourier', 'fourier'),
                                              ('anim_aperturesynthesis_m_bricoler', 'bricoler')], 'synthese')
        self.reseau = self.choix('reseau', [('anim_aperturesynthesis_r_' + k, k) for k in S.RESEAUX], 'trois')
        self.modele = self.choix('modele', [('anim_aperturesynthesis_o_' + k, k) for k in S.MODELES], 'point')
        self.lat = self.curseur('lat', -90.0, 90.0, 45.0, dec=1, unite='°')
        self.dec = self.curseur('dec', -90.0, 90.0, 45.0, dec=1, unite='°')
        self.h0 = self.curseur('h0', -12.0, 12.0, -4.0, dec=2, unite='h')
        self.h1 = self.curseur('h1', -12.0, 12.0, 4.0, dec=2, unite='h')
        self.lam = self.curseur('lambda', 0.3, 3000.0, 100.0, dec=1, unite='mm', log=True)
        self.champ = self.curseur('champ', 10.0, 3000.0, 100.0, dec=0, unite='″', log=True)
        self.diametre = self.curseur('diametre', 1.0, 100.0, S.D_ANTENNE, dec=1, unite='m', log=True)
        self.ponderation = self.choix('ponderation', [('anim_aperturesynthesis_p_' + k, k) for k in S.PONDERATIONS],
                                      'naturelle')
        self.robuste = self.curseur('robuste', -2.0, 2.0, 0.0, dec=1)
        self.c_primaire = self.coche('primaire', False)
        self.c_clean = self.coche('clean', False)
        self.niter = self.curseur('niter', 0.0, NITER_MAX, 200.0, dec=0)
        self.b_ajouter = self.bouton('anim_aperturesynthesis_ajouter', self.ajouter)
        self.b_retirer = self.bouton('anim_aperturesynthesis_retirer', self.retirer)
        self.masque = self.choix('masque', [('anim_aperturesynthesis_k_' + k, k) for k in S.MASQUES], 'centre')
        self.rayon = self.curseur('rayon', 1.0, 63.0, 8.0, dec=0)
        self.fu = self.curseur('fu', -40.0, 40.0, 4.0, dec=0)
        self.fv = self.curseur('fv', -40.0, 40.0, 0.0, dec=0)
        # optique de Fourier à bricoler
        self.forme = self.choix('forme', [('anim_aperturesynthesis_f_' + k, k) for k in BR.FORMES], 'double_fente')
        self.taille = self.curseur('taille', *BR.TAILLE, dec=0, unite='px')
        self.periode = self.curseur('periode_forme', *BR.PERIODE, dec=0, unite='px')
        self.angle = self.curseur('angle', 0.0, 180.0, 0.0, dec=0, unite='°')
        self.outil = self.choix('outil', [('anim_aperturesynthesis_g_dessiner', 'dessiner'),
                                          ('anim_aperturesynthesis_g_gommer', 'gommer')], 'dessiner')
        self.pinceau = self.curseur('pinceau', *BR.PINCEAU, dec=1, unite='px')
        self.b_charger = self.bouton('anim_aperturesynthesis_charger', self.charger)
        self.b_charger.setProperty('dialogue', True)      # ouvre un dialogue de fichier (modal)
        self.b_zero = self.bouton('anim_aperturesynthesis_zero', self.remettre_a_zero)
        self.c_echange = self.coche('echange', False)
        self.image_b = self.choix('image_b', [('anim_aperturesynthesis_f_' + k, k) for k in BR.FORMES], 'radiogalaxie')
        self._reseau_applique = self.reseau.currentData()
        self.antennes = S.reseau(self._reseau_applique)
        self._caches = {}
        self._ax_reseau = None
        self._ax_spectre = None
        self._etendue_figee = None
        self._ax_image = None
        self._ax_module = None
        self.etat_initial()
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self.ponderation.currentIndexChanged.connect(self._reglages_utiles)
        self.c_clean.toggled.connect(self._reglages_utiles)
        self.c_echange.toggled.connect(self._reglages_utiles)
        self._reglages_utiles()

    def etat_initial(self):
        self.h_cour = None                 # angle horaire courant pendant la lecture (None : toute la plage)
        self._pause = 0.0
        self._tirage = S.Aleatoire(4242)   # positions des antennes ajoutées au bouton
        self.brico = BR.Bricolage()        # optique de Fourier à bricoler : l'image et son spectre
        self._cle_forme = None             # forme posée (forme, a, p, angle) ; une autre forme réglée la remplace
        self.contenu = 'forme'             # forme, retouche, dessin, fichier, vide
        self._trait = None                 # trait en cours : (cible, valeur, dernier point)
        if hasattr(self, 'reseau'):
            self._reseau_applique = self.reseau.currentData()
            self.antennes = S.reseau(self._reseau_applique)

    def fourier(self) -> bool:
        return self.montage.currentData() == 'fourier'

    def bricoler(self) -> bool:
        return self.montage.currentData() == 'bricoler'

    def _reglages_utiles(self, *_):
        """Chaque montage ne montre que ses réglages (masqués, pas grisés) : le modèle et le champ servent aux deux
        premiers ; le paramètre robuste seulement en pondération robuste, les itérations seulement avec CLEAN, l'image B
        seulement pour l'échange module/phase."""
        m = self.montage.currentData()
        cle = (m, self.ponderation.currentData(), self.c_clean.isChecked(), self.c_echange.isChecked())
        if getattr(self, '_montre', None) == cle:
            return
        self._montre = cle
        s, b = m == 'synthese', m == 'bricoler'
        self.montrer([(w, s) for w in (self.reseau, self.lat, self.dec, self.h0, self.h1, self.lam, self.diametre,
                                       self.ponderation, self.c_primaire, self.c_clean, self.b_ajouter, self.b_retirer)]
                     + [(self.robuste, s and self.ponderation.currentData() == 'robuste'),
                        (self.niter, s and self.c_clean.isChecked())]
                     + [(w, not b) for w in (self.modele, self.champ)]
                     + [(w, m == 'fourier') for w in (self.masque, self.rayon, self.fu, self.fv)]
                     + [(w, b) for w in (self.forme, self.taille, self.periode, self.angle, self.outil, self.pinceau,
                                         self.b_charger, self.b_zero, self.c_echange)]
                     + [(self.image_b, b and self.c_echange.isChecked())])

    def reinitialiser(self):
        """Réglages remis un à un sans recalcul intermédiaire (CLEAN, FFT) : un seul calcul à la fin."""
        self._silence = True
        try:
            super().reinitialiser()
        finally:
            self._silence = False
        self.rafraichir()

    def reglage_change(self):
        if getattr(self, '_silence', False):
            return
        k = self.reseau.currentData()
        if k != getattr(self, '_reseau_applique', k):
            self._reseau_applique = k
            self.antennes = S.reseau(k)
        super().reglage_change()

    # ------------------------------------------------------------ antennes
    def ajouter(self):
        if len(self.antennes) >= MAX_ANTENNES:
            return
        e = self._etendue()
        x = (2.0 * self._tirage() - 1.0) * 0.8 * e
        y = (2.0 * self._tirage() - 1.0) * 0.8 * e
        self.antennes = self.antennes + [(x, y)]
        self.rafraichir()

    def retirer(self):
        if len(self.antennes) > MIN_ANTENNES:
            self.antennes = self.antennes[:-1]
            self.rafraichir()

    def _etendue(self) -> float:
        """Demi-largeur (km) du panneau du réseau."""
        if self._etendue_figee is not None:
            return self._etendue_figee
        m = max([max(abs(e), abs(n)) for e, n in self.antennes] + [0.4])
        return m * 1.25

    def _antenne_sous(self, pos):
        ax = self._ax_reseau
        if ax is None or not ax.r.contains(pos):
            return None, ax
        meilleur, dmin = None, 10.0
        for i, (e, n) in enumerate(self.antennes):
            d = math.hypot(ax.px(e) - pos.x(), ax.py(n) - pos.y())
            if d < dmin:
                meilleur, dmin = i, d
        return meilleur, ax

    def presser(self, pos, bouton):
        if self.bricoler():
            return self._commencer_trait(pos)
        if self.fourier():
            ax = self._ax_spectre
            if ax is not None and ax.r.contains(pos):
                self._glisse = self._choisir_point
                self._choisir_point(pos)
                return True
            return False
        i, ax = self._antenne_sous(pos)
        if i is None:
            return False
        self._etendue_figee = self._etendue()
        self._glisse = lambda q, i=i: self._deplacer(i, q)
        return True

    def _deplacer(self, i, pos):
        ax = self._ax_reseau
        e = self._etendue()
        x = max(-e, min(e, ax.x_de_px(pos.x())))
        y = max(-e, min(e, ax.y_de_px(pos.y())))
        if math.isfinite(x) and math.isfinite(y) and 0 <= i < len(self.antennes):
            a = list(self.antennes)
            a[i] = (x, y)
            self.antennes = a

    def glisser(self, pos, dx, dy):
        if self._trait is not None and callable(self._glisse):
            self._glisse(pos)
            self.toile.update()            # la FFT est refaite à l'affichage (une par image), les valeurs au lâcher
            return
        super().glisser(pos, dx, dy)

    def relacher(self, pos):
        super().relacher(pos)
        if self._trait is not None:
            self._trait = None
            self.rafraichir()
        if self._etendue_figee is not None:
            self._etendue_figee = None
            self.rafraichir()

    def double_clic(self, pos) -> bool:
        if self.fourier() or self.bricoler():
            return False
        i, ax = self._antenne_sous(pos)
        if ax is None or not ax.r.contains(pos):
            return False
        if i is not None:
            if len(self.antennes) > MIN_ANTENNES:
                self.antennes = self.antennes[:i] + self.antennes[i + 1:]
        elif len(self.antennes) < MAX_ANTENNES:
            x, y = ax.x_de_px(pos.x()), ax.y_de_px(pos.y())
            if math.isfinite(x) and math.isfinite(y):
                self.antennes = self.antennes + [(x, y)]
        self.rafraichir()
        return True

    def _choisir_point(self, pos):
        ax = self._ax_spectre
        fu = round(ax.x_de_px(max(ax.r.left(), min(ax.r.right(), pos.x()))))
        fv = round(ax.y_de_px(max(ax.r.top(), min(ax.r.bottom(), pos.y()))))
        self.fu.setValue(max(self.fu.mini, min(self.fu.maxi, fu)))
        self.fv.setValue(max(self.fv.mini, min(self.fv.maxi, fv)))

    # ------------------------------------------------------------ bricoler : pinceau, formes, image chargée
    def _case(self, ax, pos):
        """Position (colonne, ligne) continue de la case sous le pointeur, bornée à la grille."""
        n = self.brico.n
        x = max(ax.r.left(), min(ax.r.right(), pos.x()))
        y = max(ax.r.top(), min(ax.r.bottom(), pos.y()))
        return ax.x_de_px(x) + n // 2, ax.y_de_px(y) + n // 2

    def _commencer_trait(self, pos) -> bool:
        for cible, ax in (('image', self._ax_image), ('spectre', self._ax_module)):
            if ax is not None and ax.r.contains(pos):
                self._appliquer_forme()
                gomme = self.outil.currentData() == 'gommer'
                valeur = 0.0 if gomme else self.brico.valeur_pinceau(cible)
                q = self._case(ax, pos)
                self._trait = (cible, valeur, q, ax)
                self.brico.trait(cible, [q], self.pinceau.value(), valeur)
                self._retouche()
                self._glisse = self._continuer_trait
                return True
        return False

    def _continuer_trait(self, pos):
        if self._trait is None:
            return
        cible, valeur, q0, ax = self._trait
        q = self._case(ax, pos)
        self.brico.trait(cible, [q0, q], self.pinceau.value(), valeur)
        self._trait = (cible, valeur, q, ax)

    def _retouche(self):
        if self.contenu == 'forme':
            self.contenu = 'retouche'
        elif self.contenu == 'vide':
            self.contenu = 'dessin'

    def _cle_forme_reglee(self):
        return (self.forme.currentData(), self.taille.value(), self.periode.value(), self.angle.value())

    def _appliquer_forme(self):
        """Pose la forme réglée si elle a changé depuis la dernière fois (sinon l'image dessinée ou chargée reste)."""
        cle = self._cle_forme_reglee()
        if cle != self._cle_forme:
            self._cle_forme = cle
            self.brico.poser(BR.forme(cle[0], self.brico.n, cle[1], cle[2], cle[3]))
            self.contenu = 'forme'

    def remettre_a_zero(self):
        self._appliquer_forme()
        self.brico.zero()
        self.contenu = 'vide'
        self.rafraichir()

    def charger(self):
        from ....gui import fichiers
        chemin, _ = fichiers.choisir_fichier(self, tr('anim_aperturesynthesis_charger'), '',
                                             tr('anim_aperturesynthesis_fichiers') + ' (*.png *.jpg *.jpeg)')
        if chemin:
            self.charger_fichier(chemin)

    def charger_fichier(self, chemin: str) -> bool:
        """Image PNG ou JPEG mise en niveaux de gris dans le carré n × n (proportions gardées, fond noir)."""
        source = QImage(chemin)
        if source.isNull():
            return False
        n = self.brico.n
        x, y, lw, lh = BR.place_image(source.width(), source.height(), n)
        carre = QImage(n, n, QImage.Format.Format_RGBA8888)
        carre.fill(Qt.GlobalColor.black)
        p = QPainter(carre)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.drawImage(QRectF(x, y, lw, lh), source)
        p.end()
        octets = carre.constBits()
        octets.setsize(n * n * 4)
        self._appliquer_forme()
        self.brico.poser(BR.niveaux_de_gris(np.frombuffer(bytes(octets), dtype=np.uint8), n))
        self.contenu = 'fichier'
        self.rafraichir()
        return True

    def calcul_bricoler(self) -> dict:
        self._appliquer_forme()
        b = self.brico
        I = b.image()
        V = b.spectre()
        out = {'I': I, 'V': V, 'module': self._cache('b_module', b.version, lambda: module_log(V))}
        n = b.n
        out['phase'] = self._cache('b_phase', b.version, lambda: couleurs_phase(
            BR.phase(V), np.abs(V) > 1e-6 * max(float(np.abs(V).max()), SEUIL_AFFICHAGE * n * n)))
        if self.c_echange.isChecked():
            cle_b = (self.image_b.currentData(), self.taille.value(), self.periode.value(), self.angle.value())
            Ib = self._cache('b_image_b', cle_b, lambda: BR.forme(cle_b[0], n, cle_b[1], cle_b[2], cle_b[3]))
            Vb = self._cache('b_spectre_b', cle_b, lambda: BR.tf(Ib))
            ab, ba = self._cache('b_echange', (b.version, cle_b), lambda: BR.echange(V, Vb))
            out.update({'Ib': Ib, 'ab': ab, 'ba': ba})
        return out

    # ------------------------------------------------------------ temps
    def avancer(self, dt):
        if self.fourier() or self.bricoler():
            return
        h0, h1 = self.h0.value(), self.h1.value()
        if h1 <= h0:
            self.h_cour = None
            return
        if self.h_cour is None:
            self.h_cour = h0
            self._pause = 0.0
        elif self._pause > 0.0:
            self._pause -= dt
            if self._pause <= 0.0:
                self._pause = 0.0
                self.h_cour = h0
        else:
            self.h_cour = min(h1, max(h0, self.h_cour) + S.VITESSE_H * dt)
            if self.h_cour >= h1:
                self._pause = S.PAUSE_FIN

    # ------------------------------------------------------------ calculs (mis en cache)
    def _cache(self, nom, cle, calcul):
        c = self._caches.get(nom)
        if c is None or c[0] != cle:
            c = (cle, calcul())
            self._caches[nom] = c
        return c[1]

    def calcul(self) -> dict:
        lat, dec, h0, h1 = self.lat.value(), self.dec.value(), self.h0.value(), self.h1.value()
        lam, champ, dia = self.lam.value(), self.champ.value(), self.diametre.value()
        pond, rob = self.ponderation.currentData(), self.robuste.value()
        mod, prim = self.modele.currentData(), self.c_primaire.isChecked()
        cl, nit = self.c_clean.isChecked(), int(round(self.niter.value()))
        ant = tuple(self.antennes)
        h_fin = self.h_cour                # pendant la lecture : mesures jusqu'à l'angle horaire courant
        cle_uv = (ant, lat, dec, h0, h1, lam, h_fin)
        U, V, M, ts = self._cache('uv', cle_uv, lambda: S.echantillons(list(ant), lat, dec, h0, h1, lam, h_fin))
        C, hors = self._cache('grille', (cle_uv, champ), lambda: S.couverture(U, V, M, champ))
        W = self._cache('poids', (cle_uv, champ, pond, rob), lambda: S.poids(C, pond, rob))
        B = self._cache('faisceau', (cle_uv, champ, pond, rob), lambda: S.faisceau(W))
        lobe = self._cache('lobe', (cle_uv, champ, pond, rob), lambda: S.lobe_principal(B))
        img = self._cache('modele', mod, lambda: S.modele(mod))
        pb = self._cache('primaire', (champ, dia, lam), lambda: S.lobe_primaire(N, champ, dia, lam)) if prim else None
        vu = img * pb if prim else img
        Vm = self._cache('tf_modele', (mod, prim, champ, dia, lam), lambda: S.tf(vu))
        apercu = self._cache('apercu', (mod, prim, champ, dia, lam), lambda: apercu_modele(vu))
        D = self._cache('sale', (cle_uv, champ, pond, rob, mod, prim, dia), lambda: S.image_sale(W, Vm))
        bmin, bmax = S.longueurs(list(ant))
        res = S.resolution_sec(bmax, lam)
        pix = champ / N
        fwhm_px = lobe[3] if lobe[1] and lobe[3] > 0 else (res / pix if math.isfinite(res) else 2.0)
        out = {'U': U, 'V': V, 'M': M, 'ts': ts, 'C': C, 'hors': hors, 'W': W, 'B': B, 'lobe': lobe, 'modele': img,
               'vu': vu, 'apercu': apercu, 'sale': D, 'bmin': bmin, 'bmax': bmax, 'res': res, 'pix': pix, 'fwhm_px': fwhm_px}
        if cl:
            def nettoyer():
                comp, R, k = S.clean(D, B, GAIN_CLEAN, nit)
                rest = S.convoluer(comp, S.gaussienne_centree(N, fwhm_px)) + R
                return comp, R, k, rest
            out['clean'] = self._cache('clean', (cle_uv, champ, pond, rob, mod, prim, dia, nit), nettoyer)
        else:
            out['lisse'] = self._cache('lisse', (mod, prim, champ, dia, lam, round(res / pix, 6) if math.isfinite(res)
                                                 else 0.0), lambda: S.convoluer(
                vu, S.gaussienne_centree(N, res / pix if math.isfinite(res) else 2.0)))
        return out

    def calcul_fourier(self) -> dict:
        mod, champ = self.modele.currentData(), self.champ.value()
        mode, r = self.masque.currentData(), self.rayon.value()
        img = self._cache('modele', mod, lambda: S.modele(mod))
        V = self._cache('tf_brut', mod, lambda: S.tf(img))
        m = S.masque_fourier(N, mode, r)
        rec = self._cache('reconstruit', (mod, mode, r), lambda: S.reconstruire(V, m))
        return {'img': img, 'V': V, 'masque': m, 'rec': rec, 'energie': S.energie_gardee(V, m),
                'apercu': self._cache('apercu_f', mod, lambda: apercu_modele(img))}

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        if self.bricoler():
            return self._valeurs_bricoler()
        if self.fourier():
            return self._valeurs_fourier()
        c = self.calcul()
        n = len(self.antennes)
        lam = self.lam.value()
        out = [(tr('anim_aperturesynthesis_v_antennes'), tr('anim_aperturesynthesis_n_bases', n=n, b=nombre(S.n_bases(n), 0))),
               (tr('anim_aperturesynthesis_v_bases'), tr('anim_aperturesynthesis_de_a', a=km_texte(c['bmin']),
                                                         b=km_texte(c['bmax']))),
               (tr('anim_aperturesynthesis_v_resolution'), angle_texte(c['res'])),
               (tr('anim_aperturesynthesis_v_echelle'), angle_texte(S.resolution_sec(c['bmin'], lam))),
               (tr('anim_aperturesynthesis_v_champ'), angle_texte(S.champ_primaire_sec(self.diametre.value(), lam)))]
        nt = int(c['M'][0].sum()) if c['M'].shape[0] else 0
        out.append((tr('anim_aperturesynthesis_v_points'), tr('anim_aperturesynthesis_points', n=nombre(2 * int(c['M'].sum()), 0),
                                                              b=nombre(S.n_bases(n), 0), t=nt)))
        rmax = (c['bmax'] * 1000.0 / lam) / S.pas_uv(self.champ.value())
        out.append((tr('anim_aperturesynthesis_v_couvert'), '%s %%' % nombre(100.0 * S.fraction_couverte(c['C'], rmax),
                                                                              1)))
        _, borne, second, _ = c['lobe']
        if int(c['M'].sum()) == 0:
            out.append((tr('anim_aperturesynthesis_v_lobe'), tr('anim_aperturesynthesis_aucune')))
        else:
            out.append((tr('anim_aperturesynthesis_v_lobe'),
                        angle_texte(c['lobe'][3] * c['pix']) if borne else tr('anim_aperturesynthesis_non_borne')))
            out.append((tr('anim_aperturesynthesis_v_second'), '%s %%' % nombre(100.0 * second, 0)))
        out.append((tr('anim_aperturesynthesis_v_heure'), self._texte_heure()))
        if c['hors']:
            out.append((tr('anim_aperturesynthesis_v_hors'), '%s %%' % nombre(
                100.0 * c['hors'] / max(1, 2 * int(c['M'].sum())), 0)))
        if 'clean' in c:
            comp, _, k, _ = c['clean']
            out.append((tr('anim_aperturesynthesis_v_clean'), tr('anim_aperturesynthesis_clean_res', k=k,
                                                                 f=nombre(float(comp.sum()), 2))))
        return out

    def _texte_heure(self) -> str:
        h0, h1 = self.h0.value(), self.h1.value()
        lat, dec = self.lat.value(), self.dec.value()
        if S.heures_levee(lat, dec, h0, max(h0, h1)) == 0.0:
            return tr('anim_aperturesynthesis_couchee')
        if h1 <= h0:
            return tr('anim_aperturesynthesis_instantane', h=nombre(h0, 1))
        if self.h_cour is not None:
            return tr('anim_aperturesynthesis_h_courant', h=nombre(self.h_cour, 1), a=nombre(h0, 1), b=nombre(h1, 1))
        return tr('anim_aperturesynthesis_plage', a=nombre(h0, 1), b=nombre(h1, 1), d=nombre(h1 - h0, 1))

    def _valeurs_fourier(self):
        c = self.calcul_fourier()
        champ, r, mode = self.champ.value(), self.rayon.value(), self.masque.currentData()
        fu, fv = int(round(self.fu.value())), int(round(self.fv.value()))
        out = [(tr('anim_aperturesynthesis_v_garde'), tr('anim_aperturesynthesis_garde_' + mode, r=nombre(r, 0)))]
        if mode != 'tout':
            out.append((tr('anim_aperturesynthesis_v_' + ('fin' if mode == 'centre' else 'grand')),
                        angle_texte(S.periode_franges(champ, r, 0.0))))
        out.append((tr('anim_aperturesynthesis_v_energie'), '%s %%' % nombre(100.0 * c['energie'], 1)))
        out.append((tr('anim_aperturesynthesis_v_point'), tr('anim_aperturesynthesis_point_fu', u=fu, v=fv)))
        if fu or fv:
            out.append((tr('anim_aperturesynthesis_v_periode'), tr('anim_aperturesynthesis_periode', p=angle_texte(
                S.periode_franges(champ, fu, fv)), a=nombre(S.orientation_franges(-fu, fv), 0))))  # à l'écran, l'est (x > 0) est à gauche
        else:
            out.append((tr('anim_aperturesynthesis_v_periode'), tr('anim_aperturesynthesis_fond_uniforme')))
        return out

    def _valeurs_bricoler(self):
        c = self.calcul_bricoler()
        n = self.brico.n
        cle = self.forme.currentData()
        a, p_ = self.taille.value(), self.periode.value()
        if self.contenu in ('forme', 'retouche'):
            quoi = tr('anim_aperturesynthesis_c_' + self.contenu, f=tr('anim_aperturesynthesis_f_' + cle))
        else:
            quoi = tr('anim_aperturesynthesis_c_' + self.contenu)
        out = [(tr('anim_aperturesynthesis_v_grille'), tr('anim_aperturesynthesis_grille', n=n)),
               (tr('anim_aperturesynthesis_v_contenu'), quoi)]
        att = BR.attendu(cle, n, a, p_) if self.contenu == 'forme' else None
        if att is not None:
            out.append((tr('anim_aperturesynthesis_v_attendu'), tr('anim_aperturesynthesis_att_' + att[0],
                                                                   f=nombre(att[1], 1))))
        e_i, e_v = BR.parseval(c['I'], c['V'])
        out.append((tr('anim_aperturesynthesis_v_parseval'), tr('anim_aperturesynthesis_parseval', a=chiffres(e_i),
                                                                b=chiffres(e_v))))
        out.append((tr('anim_aperturesynthesis_v_reelle'), tr('anim_aperturesynthesis_reelle_oui'
                                                              if self.brico.imag_max < 1e-12
                                                              else 'anim_aperturesynthesis_reelle_non')))
        if 'ab' in c:
            out.append((tr('anim_aperturesynthesis_v_ab'), tr('anim_aperturesynthesis_ressemble', b=nombre(
                BR.correlation(c['ab'], c['Ib']), 2), a=nombre(BR.correlation(c['ab'], c['I']), 2))))
            out.append((tr('anim_aperturesynthesis_v_ba'), tr('anim_aperturesynthesis_ressemble', b=nombre(
                BR.correlation(c['ba'], c['Ib']), 2), a=nombre(BR.correlation(c['ba'], c['I']), 2))))
        return out

    # ------------------------------------------------------------ dessin
    @staticmethod
    def _grille(rect, n, rapports):
        """n panneaux en colonnes × lignes selon la forme de la toile."""
        w, h = rect.width(), rect.height()
        cols = 1
        for c, seuil in rapports:
            if w / max(1.0, h) >= seuil:
                cols = c
                break
        lignes = (n + cols - 1) // cols
        lw, lh = w / cols, h / lignes
        return [QRectF(rect.x() + (i % cols) * lw, rect.y() + (i // cols) * lh, lw, lh) for i in range(n)]

    def dessiner(self, p, rect):
        if self.bricoler():
            self._dessiner_bricoler(p, rect)
            return
        if self.fourier():
            self._dessiner_fourier(p, rect)
            return
        c = self.calcul()
        z = self._grille(rect, 6, ((3, 1.15), (2, 0.55)))
        self._reseau(p, dessin.cadre(p, z[0], tr('anim_aperturesynthesis_t_reseau', n=len(self.antennes))))
        self._plan_uv(p, dessin.cadre(p, z[1], tr('anim_aperturesynthesis_t_uv')), c)
        self._image(p, dessin.cadre(p, z[2], tr('anim_aperturesynthesis_t_faisceau')), c['B'], 'couleur')
        r = self._image(p, dessin.cadre(p, z[3], tr('anim_aperturesynthesis_t_modele')), c['apercu'],
                        'couleur')
        if r is not None:
            self._cercle_primaire(p, r)
        self._image(p, dessin.cadre(p, z[4], tr('anim_aperturesynthesis_t_sale')), c['sale'], 'couleur')
        if 'clean' in c:
            self._image(p, dessin.cadre(p, z[5], tr('anim_aperturesynthesis_t_clean')), c['clean'][3], 'couleur')
        else:
            self._image(p, dessin.cadre(p, z[5], tr('anim_aperturesynthesis_t_lisse')), etirer(c['lisse'], 0.7),
                        'couleur')

    def _carre(self, r, marge_g=36.0, marge_b=26.0):
        """Rectangle carré pour une image, avec place pour les graduations à gauche et en bas."""
        cote = max(10.0, min(r.width() - marge_g - 6.0, r.height() - marge_b - 4.0))
        x = r.x() + marge_g + (r.width() - marge_g - 6.0 - cote) / 2.0
        return QRectF(x, r.y() + 2.0, cote, cote)

    def _axes_image(self, r, demi, ciel=True):
        q = self._carre(r)
        ax = Axes(QRectF(q.x() - 36, q.y() - 2, q.width() + 42, q.height() + 30), demi if ciel else -demi,
                  -demi if ciel else demi, -demi, demi, marges=(36, 2, 6, 28))
        return ax

    def _image(self, p, r, arr, mode, ciel=True):
        if r.width() < 40 or r.height() < 40:
            return None
        demi = self.champ.value() / 2.0
        ax = self._axes_image(r, demi, ciel)
        ax.fond(p, tr('anim_aperturesynthesis_axe_x'), '', grille=False, fmt_x=lambda v: nombre(v, 0),
                fmt_y=lambda v: nombre(v, 0), n_x=4, n_y=4)
        p.save()
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.drawImage(ax.r, qimage(arr, mode, ciel))
        p.restore()
        return ax

    def _cercle_primaire(self, p, ax):
        """Lobe primaire d'une antenne (largeur à mi-hauteur) dessiné sur le modèle, s'il tient dans l'image."""
        f = S.champ_primaire_sec(self.diametre.value(), self.lam.value())
        if not self.c_primaire.isChecked() or f / 2.0 > 2.0 * self.champ.value():
            return
        rr = abs(ax.px(f / 2.0) - ax.px(0.0))
        p.save()
        p.setClipRect(ax.r)
        p.setPen(dessin.stylo('texte', 1.2, 0.9, pointille=True))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rr, rr)
        p.restore()

    def _reseau(self, p, r):
        e = self._etendue()
        q = self._carre(r)
        ax = Axes(QRectF(q.x() - 36, q.y() - 2, q.width() + 42, q.height() + 30), -e, e, -e, e,
                  marges=(36, 2, 6, 28))
        self._ax_reseau = ax
        ax.fond(p, tr('anim_aperturesynthesis_axe_e'), '', n_x=4, n_y=4)
        dessin.texte(p, ax.r.left() + 4, ax.r.top() + 12, tr('anim_aperturesynthesis_axe_n'), 'doux', centre=False)
        n = len(self.antennes)
        if n <= 8:
            p.setPen(dessin.stylo('doux', 0.8, 0.5))
            for i in range(n):
                for j in range(i + 1, n):
                    a, b = self.antennes[i], self.antennes[j]
                    p.drawLine(ax.pt(*a), ax.pt(*b))
        rp = 5.0 if n <= 12 else 3.5
        for i, (x, y) in enumerate(self.antennes):
            dessin.disque(p, ax.px(x), ax.py(y), rp, 'horizon')
            if n <= 12:
                dessin.texte(p, ax.px(x) + 8, ax.py(y) - 7, str(i + 1), 'texte', centre=False)

    def _plan_uv(self, p, r, c):
        lam = self.lam.value()
        du = S.pas_uv(self.champ.value())
        bord = (N // 2 - 0.5) * du
        R = max(c['bmax'] * 1000.0 / lam * 1.15, 4.0 * du)
        q = self._carre(r)
        ax = Axes(QRectF(q.x() - 36, q.y() - 2, q.width() + 42, q.height() + 30), R, -R, -R, R,
                  marges=(36, 2, 6, 28))
        ax.fond(p, tr('anim_aperturesynthesis_axe_u'), '', n_x=4, n_y=4)
        dessin.texte(p, ax.r.left() + 4, ax.r.top() + 12, tr('anim_aperturesynthesis_axe_v'), 'doux', centre=False)
        p.save()
        p.setClipRect(ax.r)
        if bord < R:
            p.setPen(dessin.stylo('accent3', 1.0, 0.8, pointille=True))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(QRectF(ax.pt(bord, bord), ax.pt(-bord, -bord)).normalized())
        U, V, M = c['U'], c['V'], c['M']
        nb, nt = U.shape[0], U.shape[1]
        pas = max(1, math.ceil(2 * nb * nt / 20000))      # au plus ~20 000 sommets : tracé rapide
        kx = ax.r.width() / (ax.x1 - ax.x0)
        ky = ax.r.height() / (ax.y1 - ax.y0)
        x0, y0 = ax.px(0.0), ax.py(0.0)
        p.setPen(dessin.stylo('horizon', 1.6 if nb <= 30 else 1.0))
        for sg in (1.0, -1.0):
            for i in range(nb):
                ks = [k for k in range(0, nt, pas) if M[i, k]]
                if nt - 1 not in ks and M[i, nt - 1]:
                    ks.append(nt - 1)
                if not ks:
                    continue
                pts = [QPointF(x0 + sg * U[i, k] * kx, y0 - sg * V[i, k] * ky) for k in ks]
                if len(pts) == 1:
                    dessin.disque(p, pts[0].x(), pts[0].y(), 3.0, 'horizon')
                else:
                    p.drawPolyline(pts)
        p.setPen(dessin.stylo('texte', 1.0, 0.8))
        p.drawLine(ax.pt(0.06 * R, 0.0), ax.pt(-0.06 * R, 0.0))
        p.drawLine(ax.pt(0.0, 0.06 * R), ax.pt(0.0, -0.06 * R))
        p.restore()

    def _dessiner_fourier(self, p, rect):
        c = self.calcul_fourier()
        z = self._grille(rect, 4, ((4, 2.6), (2, 0.55)))
        self._image(p, dessin.cadre(p, z[0], tr('anim_aperturesynthesis_t_image')), c['apercu'],
                    'couleur')
        self._spectre(p, dessin.cadre(p, z[1], tr('anim_aperturesynthesis_t_spectre')), c)
        self._image(p, dessin.cadre(p, z[2], tr('anim_aperturesynthesis_t_refaite')), c['rec'], 'couleur')
        fu, fv = int(round(self.fu.value())), int(round(self.fv.value()))
        self._image(p, dessin.cadre(p, z[3], tr('anim_aperturesynthesis_t_franges', u=fu, v=fv)),
                    S.franges(N, fu, fv), 'gris')

    def _spectre(self, p, r, c):
        if r.width() < 40 or r.height() < 40:
            self._ax_spectre = None
            return
        demi = N // 2
        ax = self._axes_image(r, demi, True)
        self._ax_spectre = ax
        ax.fond(p, tr('anim_aperturesynthesis_axe_f'), '', grille=False, fmt_x=lambda v: nombre(v, 0),
                fmt_y=lambda v: nombre(v, 0), n_x=4, n_y=4)
        amp = np.log10(1e-12 + np.abs(c['V']))
        amp = np.clip(amp, float(amp.max()) - 6.0, None)          # six décades
        p.save()
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        # la case (q, p) du plan est centrée en (q − n/2) : l'image couvre de −n/2 − ½ à n/2 − ½
        p.drawImage(QRectF(ax.pt(demi - 0.5, demi - 0.5), ax.pt(-demi - 0.5, -demi - 0.5)).normalized(),
                    qimage(amp, 'couleur', True, c['masque']))
        p.setClipRect(ax.r)
        mode = self.masque.currentData()
        if mode != 'tout':
            rr = abs(ax.px(self.rayon.value()) - ax.px(0.0))
            p.setPen(dessin.stylo('texte', 1.4, 0.9, pointille=True))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(ax.px(0.0), ax.py(0.0)), rr, rr)
        fu, fv = self.fu.value(), self.fv.value()
        for sg in (1.0, -1.0):
            p.setPen(dessin.stylo('texte', 2.0))
            p.setBrush(dessin.c('accent3'))
            p.drawEllipse(ax.pt(sg * fu, sg * fv), 4.5, 4.5)
        p.restore()

    # ------------------------------------------------------------ bricoler
    def _panneau_pixels(self, p, r, img, lisse: bool, titre_x: str):
        """Image n × n posée case pour case (x vers la droite, y vers le haut) ; rend ses axes (ou None)."""
        if r.width() < 40 or r.height() < 40:
            return None
        c = self.brico.n // 2
        q = self._carre(r)
        ax = Axes(QRectF(q.x() - 36, q.y() - 2, q.width() + 42, q.height() + 30), -c - 0.5, c - 0.5, -c - 0.5,
                  c - 0.5, marges=(36, 2, 6, 28))
        ax.fond(p, titre_x, '', grille=False, fmt_x=lambda v: nombre(v, 0), fmt_y=lambda v: nombre(v, 0), n_x=4,
                n_y=4)
        p.save()
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, lisse)
        p.drawImage(ax.r, img)
        p.restore()
        return ax

    def _dessiner_bricoler(self, p, rect):
        c = self.calcul_bricoler()
        ech = 'ab' in c
        z = self._grille(rect, 6 if ech else 3, ((3, 1.15), (2, 0.55)) if ech else ((3, 1.2), (2, 0.55)))
        px_, f_ = tr('anim_aperturesynthesis_axe_px'), tr('anim_aperturesynthesis_axe_f')
        self._ax_image = self._panneau_pixels(p, dessin.cadre(p, z[0], tr('anim_aperturesynthesis_t_b_image')),
                                              qimage(c['I'], 'gris', False), False, px_)
        self._ax_module = self._panneau_pixels(p, dessin.cadre(p, z[1], tr('anim_aperturesynthesis_t_b_module')),
                                               qimage(c['module'], 'couleur', False), False, f_)
        self._panneau_pixels(p, dessin.cadre(p, z[2], tr('anim_aperturesynthesis_t_b_phase')),
                             qimage_rgb(c['phase']), False, f_)
        if ech:
            self._panneau_pixels(p, dessin.cadre(p, z[3], tr('anim_aperturesynthesis_t_b_image_b', f=tr(
                'anim_aperturesynthesis_f_' + self.image_b.currentData()))), qimage(c['Ib'], 'gris', False), False, px_)
            self._panneau_pixels(p, dessin.cadre(p, z[4], tr('anim_aperturesynthesis_t_b_ab')),
                                 qimage(c['ab'], 'gris', False), False, px_)
            self._panneau_pixels(p, dessin.cadre(p, z[5], tr('anim_aperturesynthesis_t_b_ba')),
                                 qimage(c['ba'], 'gris', False), False, px_)

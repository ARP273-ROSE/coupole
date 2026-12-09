"""Socle commun des animations : toile dessinée (QPainter), lecture / pause / vitesse / réinitialisation,
réglages (curseur + champ numérique synchronisés, cases, listes) gardés d'une session à l'autre, valeurs affichées.

Une animation hérite de `Animation`, déclare `ID` (identifiant du catalogue ClassAction) et redéfinit :
``construire()`` (réglages), ``avancer(dt)`` (dt en secondes réelles × vitesse), ``dessiner(p, rect)``,
``valeurs()`` (liste de (libellé, valeur) affichée sous la toile) et, si besoin, ``presser`` / ``glisser`` /
``relacher`` (souris).  Rien de lourd n'est calculé : une image coûte quelques millisecondes (anti-gel)."""
from __future__ import annotations

import math
import time

from PyQt6.QtCore import QLocale, QPointF, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QPalette
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                             QSlider, QVBoxLayout, QWidget)

from ...core.i18n import langue, tr
from ...gui import memoire
from ...gui.adaptatif import Flux
from ...gui.outils import aide
from . import dessin, formule
from .typo import typo

PERIODE_MS = 33                 # ≈ 30 images par seconde
VITESSE_MIN, VITESSE_MAX = 0.1, 10.0


def nombre(x: float, dec: int = 1) -> str:
    """Nombre dans la langue courante (virgule décimale en français, espace fine pour les milliers)."""
    if x is None or not math.isfinite(x):
        return '—'
    s = '{:,.{d}f}'.format(x, d=dec).replace(',', ' ')
    if s.startswith('-') and float(s.replace(' ', '').replace(',', '.') or 0) == 0:
        s = s[1:]
    # signe moins typographique (U+2212), comme le web
    s = s.replace('-', '\u2212')
    return s.replace('.', ',') if langue() == 'fr' else s


def angle(x: float, dec: int = 1) -> str:
    return nombre(x, dec) + '°'


def heures_minutes(h: float, secondes: bool = False) -> str:
    """Heures décimales → « 13 h 05 » (fr) / « 13:05 » (en), modulo 24."""
    h = h % 24.0
    tot = int(round(h * (3600 if secondes else 60)))
    if secondes:
        hh, reste = divmod(tot, 3600)
        mm, ss = divmod(reste, 60)
        hh %= 24
        return ('%d h %02d min %02d s' if langue() == 'fr' else '%d:%02d:%02d') % (hh, mm, ss)
    hh, mm = divmod(tot, 60)
    hh %= 24
    return ('%d h %02d' if langue() == 'fr' else '%d:%02d') % (hh, mm)


def duree_hm(h: float) -> str:
    """Durée en heures → « 15 h 57 min » / « 15 h 57 min »."""
    tot = int(round(h * 60))
    hh, mm = divmod(tot, 60)
    return tr('anim_duree_hm', h=hh, m='%02d' % mm)


MOIS_JOURS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def date_du_jour(jour: float) -> str:
    """Jour de l'année (0 = 1er janvier, année de 365 jours) → « 21 mars » / « March 21 »."""
    j = int(math.floor(jour % 365.0))
    m = 0
    while j >= MOIS_JOURS[m]:
        j -= MOIS_JOURS[m]
        m += 1
    nom = tr('anim_mois_%d' % (m + 1))
    return ('%d %s' % (j + 1, nom)) if langue() == 'fr' else ('%s %d' % (nom, j + 1))


def jour_de_date(mois: int, jour: int) -> int:
    return sum(MOIS_JOURS[:mois - 1]) + jour - 1


class Reglage(QWidget):
    """Libellé + curseur + champ numérique synchronisés (échelle linéaire ou logarithmique).

    La valeur exacte est gardée à part : le champ n'en montre qu'un arrondi, et une animation peut avancer par
    petits pas sans que l'arrondi du champ ne les perde."""

    valueChanged = pyqtSignal(float)
    PAS = 1000

    def __init__(self, texte: str, mini: float, maxi: float, valeur: float, dec: int = 1, unite: str = '',
                 log: bool = False, cle_aide: str = '', parent=None):
        super().__init__(parent)
        self.mini, self.maxi, self.log = mini, maxi, log
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 8, 0)
        self.libelle = QLabel()
        self.setLibelle(texte)
        h.addWidget(self.libelle)
        self.curseur = QSlider(Qt.Orientation.Horizontal)
        self.curseur.setRange(0, self.PAS)
        self.curseur.setMinimumWidth(110)
        self.curseur.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        h.addWidget(self.curseur, 1)
        self.champ = QDoubleSpinBox()
        # règle typographique : virgule décimale en français, point en anglais (la langue de l'interface)
        self.champ.setLocale(QLocale(QLocale.Language.French if langue() == 'fr' else QLocale.Language.English))
        self.champ.setDecimals(dec)
        self.champ.setRange(mini, maxi)
        self.champ.setSingleStep(10 ** (-dec) if dec > 0 else 1)
        self.champ.setKeyboardTracking(False)
        if unite:
            self.champ.setSuffix(' ' + unite)
        h.addWidget(self.champ)
        if cle_aide:
            for w in (self.libelle, self.curseur, self.champ):
                aide(w, cle_aide)
        self._v = float(valeur)
        self._sync = True
        self.champ.setValue(valeur)
        self.curseur.setValue(self._pos(valeur))
        self._sync = False
        self.curseur.valueChanged.connect(self._curseur_bouge)
        self.champ.valueChanged.connect(self._champ_change)


    def setLibelle(self, texte: str):
        """Change le libellé affiché (formules enrichies comme à la construction)."""
        self.texte = texte
        if any(g == 'formule' for g, _ in formule.morceaux(texte)):
            px, col, _ = formule.contexte_widget(self.libelle)
            self.libelle.setTextFormat(Qt.TextFormat.RichText)
            self.libelle.setText(formule.enrichir(texte, px, col))
        else:
            self.libelle.setTextFormat(Qt.TextFormat.PlainText)
            self.libelle.setText(texte)
    def sizeHint(self):
        s = super().sizeHint()
        return QSize(max(s.width(), 300), s.height())

    def _pos(self, v: float) -> int:
        if self.log:
            v = max(v, self.mini)
            t = (math.log10(v) - math.log10(self.mini)) / (math.log10(self.maxi) - math.log10(self.mini))
        else:
            t = (v - self.mini) / (self.maxi - self.mini) if self.maxi > self.mini else 0
        return int(round(max(0.0, min(1.0, t)) * self.PAS))

    def _val(self, pos: int) -> float:
        t = pos / self.PAS
        if self.log:
            return 10 ** (math.log10(self.mini) + t * (math.log10(self.maxi) - math.log10(self.mini)))
        return self.mini + t * (self.maxi - self.mini)

    def _vers_curseur(self, v):
        self._sync = True
        self.curseur.setValue(self._pos(v))
        self._sync = False

    def _curseur_bouge(self, pos):
        if self._sync:
            return
        v = self._val(pos)
        aimante = False
        if abs(pos - self._pos(self._v)) > 1:     # glisser (pas un simple pas du clavier) : aimant des repères
            w = self.aimanter(v)
            aimante, v = w != v, w
        self._appliquer(v, curseur=aimante)       # aimanté : la poignée saute sur le repère

    #: aimant des repères, en positions de la glissière (sur PAS)
    AIMANT = 4

    def aimanter(self, v: float) -> float:
        """Valeur exacte du repère le plus proche si v en est à moins de AIMANT positions de la glissière (sinon v) :
        posé « sur » v₁ ou v₂, le curseur donne v₁ ou v₂ exactement, pas un peu moins (le boulet s'écraserait ou
        reviendrait)."""
        reps = getattr(getattr(self, '_regle', None), 'reperes', None) or []
        proches = [(abs(self._pos(v) - self._pos(r)), r) for r, _, _ in reps]
        proches = [x for x in proches if x[0] <= self.AIMANT]
        return min(proches)[1] if proches else v

    def _champ_change(self, v):
        if self._sync:
            return
        self._appliquer(v, champ=False)

    def _appliquer(self, v: float, champ: bool = True, curseur: bool = True):
        v = max(self.mini, min(self.maxi, float(v)))
        change = v != self._v
        self._v = v
        self._sync = True
        if champ:
            self.champ.setValue(v)
        if curseur:
            self.curseur.setValue(self._pos(v))
        self._sync = False
        if change:
            self.valueChanged.emit(v)

    def value(self) -> float:
        return self._v

    def setValue(self, v: float):
        self._appliquer(v)

    def relire_champ(self):
        """Après le rétablissement du champ par la mémoire de l'interface : la valeur exacte suit le champ."""
        self._v = float(self.champ.value())
        self._vers_curseur(self._v)

    def poser_reperes(self, reperes: list):
        """Repères sous le curseur : [(valeur, texte, clé de couleur)] (ex. vitesses de satellisation et de libération
        du canon de Newton) ; liste vide : aucun.  Décrits aussi dans l'info-bulle et le nom accessible du curseur."""
        reperes = [(float(v), str(t), str(k)) for v, t, k in reperes]
        if getattr(self, '_regle', None) is None:
            if not reperes:
                return
            boite = QWidget()
            boite.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            boite.setMinimumWidth(110)
            v = QVBoxLayout(boite)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(0)
            self.layout().replaceWidget(self.curseur, boite)
            v.addWidget(self.curseur)
            self._regle = _Regle(self)
            v.addWidget(self._regle)
            self.layout().setStretchFactor(boite, 1)
            boite.setVisible(True)
            self.curseur.setVisible(True)
            self._aide_base = self.curseur.toolTip()
        self._regle.reperes = reperes
        self._regle.setVisible(bool(reperes))
        self._regle.update()
        desc = ' · '.join('%s = %s' % (t, nombre(v, self.champ.decimals()) + self.champ.suffix()) for v, t, _ in reperes)
        self.curseur.setAccessibleDescription(desc)
        self.curseur.setToolTip((self._aide_base + '\n' if self._aide_base else '') + desc)

    def position_ecran(self, v: float) -> float:
        """Abscisse (pixels du curseur) de la valeur v sur la glissière."""
        from PyQt6.QtWidgets import QStyle, QStyleOptionSlider
        opt = QStyleOptionSlider()
        self.curseur.initStyleOption(opt)
        st = self.curseur.style()
        rail = st.subControlRect(QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderGroove, self.curseur)
        poignee = st.subControlRect(QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderHandle,
                                    self.curseur)
        etendue = rail.width() - poignee.width()
        return rail.x() + poignee.width() / 2 + st.sliderPositionFromValue(0, self.PAS, self._pos(v), etendue)

    def borner(self, mini: float, maxi: float):
        """Change les bornes (le simulateur du module de distance les fait suivre le verrou choisi)."""
        self.mini, self.maxi = mini, maxi
        self._sync = True
        self.champ.setRange(mini, maxi)
        self._sync = False
        self._appliquer(self._v)
        self._vers_curseur(self._v)


class _Regle(QWidget):
    """Repères dessinés sous la glissière d'un Reglage (petit trait + texte court)."""

    def __init__(self, reglage):
        super().__init__()
        self.r = reglage
        self.reperes = []
        f = self.font()
        f.setPointSizeF(f.pointSizeF() * 0.82)
        self.setFont(f)
        self.setFixedHeight(self.fontMetrics().height() + 5)

    def paintEvent(self, ev):
        from PyQt6.QtGui import QPainter
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fm = self.fontMetrics()
        poses = []
        for v, t, k in sorted(self.reperes):
            if not (self.r.mini <= v <= self.r.maxi):
                continue
            x = self.r.position_ecran(v)
            col = dessin.c(k) if k in dessin.PALETTES[dessin.theme()] else self.palette().text().color()
            p.setPen(dessin.stylo(col, 2.0))
            p.drawLine(QPointF(x, 0), QPointF(x, 4))
            w = fm.horizontalAdvance(t)
            x0 = max(0.0, min(self.width() - w, x - w / 2))
            if poses and x0 < poses[-1] + 4:
                x0 = poses[-1] + 4
            poses.append(x0 + w)
            p.setPen(col)
            p.drawText(QPointF(x0, 4 + fm.ascent()), t)
        p.end()


class Toile(QWidget):
    """Surface de dessin d'une animation ; la souris est transmise à l'animation."""

    def __init__(self, anim):
        super().__init__(anim)
        self.anim = anim
        self.setMinimumSize(300, 250)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        # suivi de la souris sans bouton : info-bulle des titres abrégés, survol propre à l'animation
        self.setMouseTracking(True)
        self._dernier = None
        self._depart = None
        self._bouge = False
        self._titres = []
        self._infobulle = False
        # Tab entre dans la toile et parcourt ses objets à fiche (étoiles, nébuleuses)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._designe = None                     # (fiche, origine) de l'objet dont la fiche est montrée
        self._fiche = None                       # FicheFlottante, créée à la première fiche

    def sizeHint(self):
        return QSize(720, 470)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        r = QRectF(self.rect())
        p.fillRect(r, dessin.c('fond'))
        self.anim._vues = []
        dessin.debut_image(p, r)
        self.anim.survolables = []
        try:
            self.anim.dessiner(p, r)
        finally:
            p.end()
        self._maj_titres()
        self._suivre_fiche()
        self.anim._maj_credits()

    def _maj_titres(self):
        """Titres complets des panneaux dans le nom accessible de la toile ; boîtes gardées pour l'info-bulle."""
        self._titres = dessin.titres_poses()
        noms = list(dict.fromkeys(t['complet'] for t in self._titres))
        nom = '%s — %s' % (self.anim.nom_accessible(), ' ; '.join(noms)) if noms else self.anim.nom_accessible()
        if nom != self.accessibleName():
            self.setAccessibleName(nom)

    def _survol_titre(self, pos):
        """Info-bulle du titre complet seulement au-dessus d'un titre abrégé (rien ailleurs sur la toile)."""
        for t in self._titres:
            x, y, w, h = t['boite']
            if t['abrege'] and x <= pos.x() <= x + w and y <= pos.y() <= y + h:
                if self.toolTip() != t['complet']:
                    self.setToolTip(t['complet'])
                self._infobulle = True
                return
        if self._infobulle:
            self.setToolTip('')
            self._infobulle = False

    # ------------------------------------------------------------ fiche de l'objet désigné
    def designer(self, o, origine: str = 'souris'):
        """Désigne un objet à fiche (dict de survolable) ou aucun (None) et montre sa fiche."""
        self._designe = (o['fiche'], origine) if o else None
        if o is None:
            if self._fiche is not None:
                self._fiche.cacher()
            return
        if self._fiche is None:
            from .fiche_flottante import FicheFlottante
            self._fiche = FicheFlottante(self)
        self._fiche.suivre((o['fiche'], o['x'], o['y'], o['r']))

    def _suivre_fiche(self):
        """Après chaque image : la fiche suit son objet (qui a pu bouger), ou disparaît avec lui."""
        if self._designe is None:
            return
        o = next((u for u in self.anim.survolables if u['fiche'] == self._designe[0]), None)
        if o is None:
            self.designer(None)
        elif self._fiche is not None:
            self._fiche.suivre((o['fiche'], o['x'], o['y'], o['r']))

    def objet_suivant(self, sens: int, boucler: bool) -> bool:
        """Clavier : objet suivant (+1) ou précédent (−1), du plus brillant au plus faible ; faux au bout de la liste."""
        liste = self.anim.objets_ordonnes()
        if not liste:
            return False
        i = next((k for k, o in enumerate(liste) if self._designe and o['fiche'] == self._designe[0]), -1)
        j = (0 if sens > 0 else len(liste) - 1) if i < 0 else i + sens
        if j < 0 or j >= len(liste):
            if not boucler:
                self.designer(None)
                return False
            j %= len(liste)
        self.designer(liste[j], 'clavier')
        return True

    def focusNextPrevChild(self, suivant: bool) -> bool:
        # Tab / Maj+Tab parcourent d'abord les objets à fiche, puis le focus quitte la toile
        if self.anim.survolables and self.objet_suivant(1 if suivant else -1, False):
            return True
        return super().focusNextPrevChild(suivant)

    def keyPressEvent(self, ev):
        k = ev.key()
        if self._designe is None and self.anim.touche(ev):
            ev.accept()
            return
        if k == Qt.Key.Key_Escape and self._designe is not None:
            self.designer(None)
            ev.accept()
            return
        if self._designe is not None and self._designe[1] == 'clavier' and k in (
                Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down):
            self.objet_suivant(1 if k in (Qt.Key.Key_Right, Qt.Key.Key_Down) else -1, True)
            ev.accept()
            return
        super().keyPressEvent(ev)

    def focusOutEvent(self, ev):
        super().focusOutEvent(ev)
        if self._designe is not None and self._designe[1] == 'clavier':
            self.designer(None)

    def leaveEvent(self, ev):
        super().leaveEvent(ev)
        if self._designe is not None and self._designe[1] == 'souris':
            self.designer(None)

    def mousePressEvent(self, ev):
        pos = ev.position()
        self._dernier = pos
        self._depart = pos
        self._bouge = False
        self._bouton = ev.button()
        self.setFocus(Qt.FocusReason.MouseFocusReason)
        self._pris = bool(self.anim.presser(pos, ev.button()))

    def mouseMoveEvent(self, ev):
        if self._dernier is None:
            pos = ev.position()
            self._survol_titre(pos)
            if self.anim.survoler(pos):
                self.update()
            o = self.anim.objet_sous(pos, 4)
            if o is not None:
                if self._designe is None or self._designe[0] != o['fiche']:
                    self.designer(o, 'souris')
            elif self._designe is not None and self._designe[1] == 'souris':
                self.designer(None)
            return
        pos = ev.position()
        dx, dy = pos.x() - self._dernier.x(), pos.y() - self._dernier.y()
        self._dernier = pos
        if self._depart is not None and math.hypot(pos.x() - self._depart.x(), pos.y() - self._depart.y()) > 8:
            self._bouge = True
        # rien n'a été saisi à l'appui (scène pas encore dessinée, réglage changé à cet instant…) : on retente ici, le
        # glisser ne dépend ainsi ni du focus ni de ce qui s'est passé juste avant (comme Coupole Web)
        if not getattr(self, '_pris', True):
            self._pris = bool(self.anim.presser(pos, getattr(self, '_bouton', Qt.MouseButton.LeftButton)))
            if self._pris:
                self.update()
            return
        self.anim.glisser(pos, dx, dy)

    def mouseReleaseEvent(self, ev):
        self._dernier = None
        pos = ev.position()
        self.anim.relacher(pos)
        if not self._bouge:
            # toucher (ou clic) sans glisser : l'objet touché montre sa fiche ; à côté, la fiche se ferme
            tactile = False
            try:
                from PyQt6.QtGui import QInputDevice
                tactile = ev.pointingDevice().type() == QInputDevice.DeviceType.TouchScreen
            except Exception:
                pass
            o = self.anim.objet_sous(pos, 14 if tactile else 4)
            if o is not None:
                self.designer(o, 'toucher' if tactile else 'souris')
            elif self._designe is not None and self._designe[1] != 'souris':
                self.designer(None)
        self._depart = None

    def wheelEvent(self, ev):
        if self.anim.molette(ev.position(), ev.angleDelta().y()):
            ev.accept()
        else:
            super().wheelEvent(ev)

    def mouseDoubleClickEvent(self, ev):
        if not self.anim.double_clic(ev.position()):
            super().mouseDoubleClickEvent(ev)


class Animation(QWidget):
    ID = ''
    ANIMEE = True               # boutons lecture / pause / vitesse
    LECTURE_AU_DEPART = False
    FICHES = False              # l'animation enregistre des objets à fiche (survol, toucher, clavier) : l'aide le dit
    TEMPS = ()                  # réglages de date et d'heure que « Maintenant » règle (« En direct » s'arrête si on y touche)
    PAS_DIRECT = 1              # « En direct » : mise à jour toutes les PAS_DIRECT secondes
    HEURE_SOLAIRE = False       # l'heure de l'animation est une heure solaire (l'affichage le précise)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.survolables = []                    # objets à fiche de la dernière image (survolable())
        self._signature_credits = None
        self._defauts = {}                       # cle → (widget, valeur par défaut)
        self._vues = []                          # (rect, Vue3D) des sphères qu'on fait tourner à la souris
        self._glisse = None                      # vue en cours de rotation, ou rappel de déplacement d'objet
        self.en_lecture = False
        self._t_dernier = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.nb_vues = 0                         # sphères qu'on fait tourner au glisser (pour l'aide)
        self.toile = Toile(self)
        v.addWidget(self.toile, 1)
        # aide propre à l'animation, discrète, sous la scène (jamais d'info-bulle par-dessus le dessin)
        self.l_aide = QLabel('')
        self.l_aide.setWordWrap(True)
        self.l_aide.setObjectName('anim_aide_scene')
        f = self.l_aide.font()
        f.setPointSizeF(f.pointSizeF() * 0.9)
        self.l_aide.setFont(f)
        self.l_aide.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        v.addWidget(self.l_aide)
        # crédits des images posées dans la scène (texte mot pour mot, lien actif), seulement quand elles se voient
        self.l_credits = QLabel('')
        self.l_credits.setObjectName('anim_credits_images')
        self.l_credits.setTextFormat(Qt.TextFormat.RichText)
        self.l_credits.setOpenExternalLinks(True)
        self.l_credits.setWordWrap(True)
        self.l_credits.setFont(f)
        self.l_credits.hide()
        v.addWidget(self.l_credits)
        self.barre = Flux()
        v.addLayout(self.barre)
        self.flux = Flux()
        v.addLayout(self.flux)
        self.l_valeurs = QLabel('')
        self.l_valeurs.setWordWrap(True)
        self.l_valeurs.setTextFormat(Qt.TextFormat.RichText)
        self.l_valeurs.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        v.addWidget(self.l_valeurs)
        self.minuteur = QTimer(self)
        self.minuteur.setInterval(PERIODE_MS)
        self.minuteur.timeout.connect(self._battement)
        if self.ANIMEE:
            self.b_lecture = QPushButton(tr('anim_lecture'))
            self._icone_lecture()
            aide(self.b_lecture, 'anim_lecture_aide')
            self.b_lecture.clicked.connect(self.basculer_lecture)
            self.barre.addWidget(self.b_lecture)
            self.vitesse = self.curseur('vitesse', VITESSE_MIN, VITESSE_MAX, 1.0, dec=2, log=True,
                                        cle_texte='anim_vitesse', cle_aide='anim_vitesse_aide', unite='×',
                                        flux=self.barre, rafraichir=False)
        b = QPushButton(tr('anim_reinitialiser'))
        aide(b, 'anim_reinitialiser_aide')
        b.clicked.connect(self.reinitialiser)
        self.barre.addWidget(b)
        self.construire()
        self._preparer_maintenant()
        self.l_aide.setText(self.aide_interaction())
        self.rafraichir()
        if self.ANIMEE and self.LECTURE_AU_DEPART:
            self.basculer_lecture()

    # ------------------------------------------------------------ à redéfinir
    def construire(self):
        pass

    def maintenant(self, m):
        """Règle la date et l'heure de l'animation sur l'instant `m` (maintenant.Moment) ; rien par défaut."""

    # ------------------------------------------------------------ « Maintenant », « En direct », « Ma position »
    def observateur(self) -> dict:
        """Réglages de position de l'observateur : {'lat': Reglage|None, 'lon': Reglage|None}."""
        out = {}
        for k, cle in (('lat', 'latitude'), ('lon', 'longitude')):
            w = self._defauts.get(cle, (None,))[0]
            out[k] = w if isinstance(w, Reglage) else None
        return out

    def poser(self, r, v):
        """Pose une valeur dans les bornes du réglage."""
        if r is not None and math.isfinite(v):
            r.setValue(max(r.mini, min(r.maxi, v)))

    def _preparer_maintenant(self):
        """Boutons « Maintenant », « En direct » et « Ma position » des animations qui dépendent de la date : l'instant
        de l'appareil (TU absolu, fuseau IANA pour l'affichage, maintenant.py) ; « En direct » met l'heure à jour toutes
        les secondes (ou minutes) sans rendu continu, et s'arrête dès qu'on touche un réglage de date ou qu'on relance
        la lecture ; « Ma position » se choisit explicitement parmi les sites connus (jamais de géolocalisation
        automatique)."""
        self._direct = None
        self._applique = False
        self._position = None
        if type(self).maintenant is Animation.maintenant:
            return
        from PyQt6.QtWidgets import QMenu
        from . import maintenant as M
        self._M = M
        self.b_maintenant = QPushButton(tr('anim_maintenant'))
        aide(self.b_maintenant, 'anim_maintenant_aide')
        self.b_maintenant.clicked.connect(lambda: (self._arreter_direct(), self._appliquer_maintenant()))
        self.b_direct = QPushButton(tr('anim_en_direct'))
        self.b_direct.setCheckable(True)
        aide(self.b_direct, 'anim_en_direct_aide')
        self.b_direct.toggled.connect(self._basculer_direct)
        self.barre.addWidget(self.b_maintenant)
        self.barre.addWidget(self.b_direct)
        obs = self.observateur()
        if obs['lat'] is not None or obs['lon'] is not None:
            self.b_position = QPushButton(tr('anim_ma_position'))
            aide(self.b_position, 'anim_ma_position_aide')
            menu = QMenu(self.b_position)
            menu.aboutToShow.connect(lambda m=menu: self._menu_positions(m))
            self.b_position.setMenu(menu)
            self.barre.addWidget(self.b_position)
        self.l_maintenant = QLabel('')
        self.l_maintenant.setObjectName('anim_maintenant')
        self.l_maintenant.setWordWrap(True)
        self.l_maintenant.hide()
        self.layout().insertWidget(self.layout().indexOf(self.l_valeurs), self.l_maintenant)
        self._minuteur_direct = QTimer(self)
        self._minuteur_direct.setInterval(int(self.PAS_DIRECT * 1000))
        self._minuteur_direct.timeout.connect(self._appliquer_maintenant)
        for cle in self.TEMPS:
            w = self._defauts.get(cle, (None,))[0]
            sig = getattr(w, 'valueChanged', None) or getattr(w, 'currentIndexChanged', None) or getattr(w, 'toggled', None)
            if sig is not None:
                sig.connect(lambda *_: None if self._applique else self._arreter_direct())

    def _menu_positions(self, menu):
        from ...core import sites as S
        menu.clear()
        for s in S.sites():
            a = menu.addAction('%s (%s, %s)' % (s.nom, angle(s.lat), angle(s.lon)))
            a.triggered.connect(lambda _=False, s=s: self._choisir_position(s.lat, s.lon))

    def _choisir_position(self, lat, lon):
        self._position = (lat, lon)
        self._appliquer_maintenant()

    def _appliquer_maintenant(self):
        M = self._M
        i = M.maintenant()
        self._applique = True
        try:
            if self.en_lecture:
                self.basculer_lecture()
            self.maintenant(M.moment(i, self._position))
        finally:
            self._applique = False
        self.rafraichir()
        lg = langue()
        texte = '%s · %s' % (M.texte_date(i, lg), M.texte_heure(i, lg))
        if self._position:
            texte += ' — ' + tr('anim_position_retenue', lat=angle(self._position[0]), lon=angle(self._position[1]))
        elif self.HEURE_SOLAIRE:
            texte += ' — ' + tr('anim_heure_solaire_fuseau', lon=angle(M.meridien_du_fuseau(i)))
        self.l_maintenant.setText(texte)
        self.l_maintenant.show()

    def _basculer_direct(self, actif):
        if actif:
            self._appliquer_maintenant()
            self._minuteur_direct.start()
        else:
            self._minuteur_direct.stop()

    def _arreter_direct(self):
        if getattr(self, 'b_direct', None) is not None and self.b_direct.isChecked():
            self.b_direct.setChecked(False)

    def avancer(self, dt: float):
        pass

    def dessiner(self, p, rect: QRectF):
        pass

    def valeurs(self) -> list:
        return []

    def presser(self, pos: QPointF, bouton) -> bool:
        for r, vue in self._vues:
            if r.contains(pos):
                self._glisse = vue
                return True
        return False

    def glisser(self, pos: QPointF, dx: float, dy: float):
        if callable(self._glisse):
            self._glisse(pos)
            self.rafraichir()
        elif self._glisse is not None:
            self._glisse.tourner(dx, dy)
            self.toile.update()

    def relacher(self, pos: QPointF):
        self._glisse = None

    def survoler(self, pos: QPointF) -> bool:
        """Souris qui survole la toile sans bouton enfoncé : vrai s'il faut redessiner (rien par défaut)."""
        return False

    # ------------------------------------------------------------ objets à fiche (survol, toucher, clavier)
    def survolable(self, p, fiche: str, x: float, y: float, r: float, ordre: float = 0.0):
        """À appeler dans dessiner() pour chaque objet qui a une fiche : (x, y) et r dans le repère courant du peintre
        (ramenés au repère de la toile).  Ignoré si une valeur n'est pas finie."""
        if not fiche or not all(math.isfinite(v) for v in (x, y, r)):
            return
        q = p.transform().map(QPointF(x, y))
        if not (math.isfinite(q.x()) and math.isfinite(q.y())):
            return
        k = math.sqrt(abs(p.transform().determinant())) or 1.0
        self.survolables.append({'fiche': fiche, 'x': q.x(), 'y': q.y(), 'r': max(2.0, r * k),
                                 'ordre': ordre if math.isfinite(ordre) else 0.0})

    def objet_sous(self, pos, marge: float = 4.0):
        """Objet à fiche le plus proche sous le point (marge en pixels autour du rayon de prise), ou None."""
        meilleur, dmin = None, math.inf
        for o in self.survolables:
            d = math.hypot(o['x'] - pos.x(), o['y'] - pos.y()) - o['r']
            if d <= marge and d < dmin:
                dmin, meilleur = d, o
        return meilleur

    def objets_ordonnes(self) -> list:
        """Objets à fiche dans l'ordre du clavier (sans doublon de fiche)."""
        vus, out = set(), []
        for o in sorted(self.survolables, key=lambda u: u['ordre']):
            if o['fiche'] not in vus:
                vus.add(o['fiche'])
                out.append(o)
        return out

    def credits_visibles(self) -> list:
        """Crédits des images affichées en ce moment : [(texte, adresse)] (vide par défaut)."""
        return []

    def _maj_credits(self):
        cr = self.credits_visibles()
        if cr == self._signature_credits:
            return
        self._signature_credits = list(cr)
        import html
        self.l_credits.setText(' · '.join('<a href="%s">%s</a>' % (html.escape(u), html.escape(t)) for t, u in cr))
        self.l_credits.setVisible(bool(cr))

    def nom_accessible(self) -> str:
        """Nom de la scène pour les lecteurs d'écran (les titres complets des panneaux y sont ajoutés)."""
        return tr('anim_nom_' + self.ID.lower()) if self.ID else ''

    def touche(self, ev) -> bool:
        """Touche pressée quand la toile a le focus (QKeyEvent) ; rend True si l'animation s'en sert."""
        return False

    def molette(self, pos: QPointF, delta: float) -> bool:
        """Molette sur la toile (delta en huitièmes de degré) ; rend True si l'animation s'en sert."""
        return False

    def double_clic(self, pos: QPointF) -> bool:
        return False

    # ------------------------------------------------------------ réglages
    def _cle(self, cle: str) -> str:
        return 'modules.anim.%s.%s' % (self.ID, cle)

    def _texte(self, cle: str, cle_texte: str | None) -> str:
        return cle_texte or 'anim_%s_%s' % (self.ID.lower(), cle)

    def curseur(self, cle: str, mini: float, maxi: float, defaut: float, dec: int = 1, unite: str = '',
                log: bool = False, cle_texte: str | None = None, cle_aide: str | None = None, flux=None,
                rafraichir: bool = True) -> Reglage:
        ct = self._texte(cle, cle_texte)
        r = Reglage(tr(ct), mini, maxi, defaut, dec, unite, log, cle_aide or ct + '_aide')
        memoire.nombre(r.champ, self._cle(cle))
        r.relire_champ()
        self._defauts[cle] = (r, defaut)
        if rafraichir:
            r.valueChanged.connect(lambda *_: self.reglage_change())
        (flux or self.flux).addWidget(r)
        return r

    def coche(self, cle: str, defaut: bool = False, cle_texte: str | None = None, flux=None) -> QCheckBox:
        ct = self._texte(cle, cle_texte)
        w = QCheckBox(tr(ct))
        w.setChecked(defaut)
        aide(w, ct + '_aide')
        memoire.case(w, self._cle(cle))
        self._defauts[cle] = (w, defaut)
        w.toggled.connect(lambda *_: self.reglage_change())
        (flux or self.flux).addWidget(w)
        return w

    def choix(self, cle: str, options: list, defaut, cle_texte: str | None = None, flux=None) -> QComboBox:
        """options : [(clé du texte, donnée)]."""
        ct = self._texte(cle, cle_texte)
        w = QComboBox()
        for cle_opt, donnee in options:
            w.addItem(tr(cle_opt), donnee)
        w.setCurrentIndex(max(0, w.findData(defaut)))
        aide(w, ct + '_aide')
        memoire.liste(w, self._cle(cle))
        self._defauts[cle] = (w, defaut)
        w.currentIndexChanged.connect(lambda *_: self.reglage_change())
        boite = QWidget()
        h = QHBoxLayout(boite)
        h.setContentsMargins(0, 0, 8, 0)
        lab = QLabel(tr(ct))
        aide(lab, ct + '_aide')
        h.addWidget(lab)
        h.addWidget(w)
        (flux or self.flux).addWidget(boite)
        w._boite = boite                         # pour masquer la liste avec son libellé
        return w

    def bouton(self, cle_texte: str, rappel, flux=None) -> QPushButton:
        b = QPushButton(tr(cle_texte))
        aide(b, cle_texte + '_aide')
        b.clicked.connect(rappel)
        (flux or self.flux).addWidget(b)
        return b

    def vue(self, az: float, alt: float, alt_min: float = -89.0, alt_max: float = 89.0) -> dessin.Vue3D:
        self.nb_vues += 1
        return dessin.Vue3D(az, alt, alt_min, alt_max)

    def aide_interaction(self) -> str:
        """Ce que fait la souris dans cette animation précise (texte « souris » propre à l'animation s'il existe,
        sinon selon qu'elle a une sphère à tourner et/ou des objets à déplacer)."""
        from ...core import i18n
        cles = i18n.toutes_les_cles()
        ident = self.ID.lower()
        propre = next((k for k in ('anim_%s_souris' % ident, 'anim_%s_aide_souris' % ident) if k in cles), None)
        deplace = type(self).presser is not Animation.presser
        fiches = (' ' + tr('anim_aide_fiche')) if self.FICHES else ''
        if propre:
            return tr(propre) + fiches
        if self.nb_vues:
            return tr('anim_aide_tourner_deplacer' if deplace else 'anim_aide_tourner') + fiches
        if deplace:
            return tr('anim_aide_deplacer') + fiches
        return fiches.strip()

    def zone_rotative(self, rect: QRectF, vue: dessin.Vue3D):
        """À appeler dans dessiner() : la souris fait tourner `vue` dans `rect`."""
        self._vues.append((QRectF(rect), vue))

    def etat_reglages(self, modifies: bool = True) -> dict:
        """Réglages courants (clé → valeur), seulement ceux qui diffèrent du défaut si `modifies`."""
        out = {}
        for cle, (w, defaut) in self._defauts.items():
            if isinstance(w, Reglage):
                v = round(w.champ.value(), w.champ.decimals())
                d = round(float(defaut), w.champ.decimals())
            elif isinstance(w, QCheckBox):
                v, d = w.isChecked(), defaut
            elif isinstance(w, QComboBox):
                v, d = w.currentData(), defaut
            else:
                continue
            if not modifies or v != d:
                out[cle] = v
        return out

    def adresse_web(self) -> str:
        """Fragment de l'adresse partageable de Coupole Web pour cette animation (« #/a/<id>?clé=valeur&… »)."""
        from urllib.parse import quote, urlencode
        parametres = []
        for cle, v in self.etat_reglages().items():
            if isinstance(v, bool):
                s = 'true' if v else 'false'
            elif isinstance(v, float):
                s = repr(int(v)) if v == int(v) else repr(v)
            else:
                s = str(v)
            if len(s) <= 80:
                parametres.append((cle, s))
        q = urlencode(parametres)
        return '#/a/%s%s' % (quote(self.ID, safe=''), '?' + q if q else '')

    def montrer(self, paires):
        """Montre ou masque des réglages [(widget, visible)] (une liste de choix() avec son libellé) : un réglage sans
        effet dans le montage courant est masqué, pas grisé (un réglage grisé ne dit pas pourquoi).  La disposition est
        suspendue pendant la bascule puis refaite une fois (Qt la refait sinon à chaque widget montré, ~20 ms)."""
        a_faire = [(w, bool(v)) for w, v in ((getattr(w, '_boite', w), v) for w, v in paires) if w.isHidden() == bool(v)]
        if not a_faire:
            return
        lay = self.layout()
        if lay is not None:
            lay.setEnabled(False)
        try:
            for w, v in a_faire:
                w.setVisible(v)
        finally:
            if lay is not None:
                lay.setEnabled(True)
                lay.activate()

    def reglage_change(self):
        self.rafraichir()

    def reinitialiser(self):
        # valeurs recalculées une seule fois, à la fin : sinon chaque défaut reposé les recalcule pour un état
        # intermédiaire (simulation numérique : une intégration complète par réglage)
        self._en_reinit = True
        try:
            for cle, (w, defaut) in self._defauts.items():
                if isinstance(w, Reglage):
                    w.setValue(defaut)
                elif isinstance(w, QCheckBox):
                    w.setChecked(defaut)
                elif isinstance(w, QComboBox):
                    w.setCurrentIndex(max(0, w.findData(defaut)))
        finally:
            self._en_reinit = False
        for v in self.__dict__.values():
            if isinstance(v, dessin.Vue3D):
                v.reinitialiser()
        self.etat_initial()
        if self.en_lecture:
            self.basculer_lecture()
        self.rafraichir()

    def etat_initial(self):
        """Remet l'état interne (temps, positions) à son origine ; appelé par Réinitialiser."""

    # ------------------------------------------------------------ lecture
    def _icone_lecture(self):
        # Icônes dessinées par le style Qt : les glyphes ▶/⏸ manquent dans certaines polices (carré vide).
        from PyQt6.QtWidgets import QStyle
        sp = QStyle.StandardPixmap.SP_MediaPause if self.en_lecture else QStyle.StandardPixmap.SP_MediaPlay
        self.b_lecture.setIcon(self.style().standardIcon(sp))

    def basculer_lecture(self):
        self.en_lecture = not self.en_lecture
        if self.en_lecture and not getattr(self, '_applique', False):
            self._arreter_direct()                 # lecture relancée : le temps de l'animation reprend la main
        if self.ANIMEE:
            self.b_lecture.setText(tr('anim_pause' if self.en_lecture else 'anim_lecture'))
            self._icone_lecture()
        self._t_dernier = time.monotonic()
        if self.en_lecture and self.isVisible():
            self.minuteur.start()
        else:
            self.minuteur.stop()

    def arreter(self):
        if self.en_lecture:
            self.basculer_lecture()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._hauteur_minimale()
        self.rafraichir()

    def _hauteur_minimale(self):
        """Hauteur minimale réelle à cette largeur (0.7.0) : les rangées de réglages (dispositions en flux) et les
        textes à la ligne ont une hauteur qui dépend de la largeur, que Qt ne compte pas dans la taille minimale.  En
        petite fenêtre (1024 × 600), la scène gardait ses 250 px et passait sous les boutons ; la page défile
        désormais."""
        lay = self.layout()
        if lay is None:
            return
        w = max(1, self.width())
        m = lay.contentsMargins()
        visibles = [lay.itemAt(i) for i in range(lay.count()) if not lay.itemAt(i).isEmpty()]
        h = m.top() + m.bottom() + max(0, len(visibles) - 1) * max(0, lay.spacing())
        for it in visibles:
            h += it.heightForWidth(w) if it.hasHeightForWidth() else it.minimumSize().height()
        if abs(self.minimumHeight() - h) > 1:
            self.setMinimumHeight(h)

    def showEvent(self, ev):
        super().showEvent(ev)
        if self.en_lecture:
            self._t_dernier = time.monotonic()
            self.minuteur.start()

    def hideEvent(self, ev):
        super().hideEvent(ev)
        self.minuteur.stop()

    def _battement(self):
        t = time.monotonic()
        dt = min(0.2, t - (self._t_dernier or t))
        self._t_dernier = t
        v = self.vitesse.value() if self.ANIMEE else 1.0
        self.avancer(dt * v)
        self.rafraichir()

    def pas(self, dt: float = 0.1):
        """Fait avancer d'un pas (tests, boutons pas à pas)."""
        self.avancer(dt)
        self.rafraichir()

    # ------------------------------------------------------------ affichage
    def rafraichir(self):
        self.toile.update()
        if getattr(self, '_en_reinit', False):
            return
        lignes = self.valeurs()
        texte = ''
        if lignes:
            par_ligne = 2 if len(lignes) > 4 and self.width() >= 700 else 1
            px, col, _ = formule.contexte_widget(self.l_valeurs)
            rangs = []
            for i in range(0, len(lignes), par_ligne):
                rangs.append(''.join('<td style="padding-right:8px">%s</td><td style="padding-right:24px"><b>%s</b></td>'
                                     % (formule.enrichir(typo(a), px, col), formule.enrichir(typo(b), px, col, valeur=True))
                                     for a, b in lignes[i:i + par_ligne]))
            texte = '<table>%s</table>' % ''.join('<tr>%s</tr>' % r for r in rangs)
        if texte != self.l_valeurs.text():
            self.l_valeurs.setText(texte)

    def image(self, largeur: int = 720, hauteur: int = 470):
        """Rendu hors écran (tests, captures du manuel)."""
        from PyQt6.QtGui import QImage
        img = QImage(largeur, hauteur, QImage.Format.Format_ARGB32_Premultiplied)  # comme l’écran
        img.fill(dessin.c('fond'))
        p = QPainter(img)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self._vues = []
        self.survolables = []
        r = QRectF(0, 0, largeur, hauteur)
        dessin.debut_image(p, r)
        try:
            self.dessiner(p, r)
        finally:
            p.end()
        return img

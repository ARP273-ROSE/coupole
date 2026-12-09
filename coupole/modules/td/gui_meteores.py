"""Panneau « Pluies de météores » : lieu, lieux gardés, relief et réglages à gauche ; onglets Calendrier, Une nuit
(graphique, crépuscules, Lune, où regarder bloc par bloc, heure par heure, exports), Campagne (meilleures nuits, agenda
.ics), Réduction (ZHR, indice r, magnitude limite par comptage d'étoiles) et Séance IMO (intervalles du formulaire).
Calcul : meteores.py et relief.py."""
from __future__ import annotations

import datetime as D
import html
import math
import re
import threading

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (QAbstractItemView, QCheckBox, QFormLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel,
                             QSpinBox, QSplitter, QTableWidget, QTableWidgetItem, QTabWidget, QTextBrowser,
                             QVBoxLayout, QWidget)

from ...core.i18n import langue, tr
from ...gui import fichiers, memoire
from ...gui.adaptatif import Flux, defilable
from ...gui.outils import Tache, aide, bouton, bouton_principal, champ, decimal, liste
from . import coordonnees as K
from . import meteo as MT
from . import meteores as M
from . import planif as P
from . import relief as RL
from .presentation import _n

UTC = D.timezone.utc
COULEURS = ('#e0803a', '#3a9be0', '#4caf50', '#b05fd0', '#d0b030')


def _nom(p) -> str:
    return p['nom'].get(langue(), p['nom']['fr']) if isinstance(p, dict) else p.nom.get(langue(), p.nom['fr'])


def lire_date(texte: str) -> D.date:
    try:
        return D.date.fromisoformat(texte.strip())
    except ValueError:
        raise K.CoordonneeIllisible('mt_err_date', texte=texte) from None


def lire_instant(texte: str, locale: bool) -> D.datetime:
    t = texte.strip().replace('T', ' ')
    try:
        v = D.datetime.fromisoformat(t)
    except ValueError:
        raise K.CoordonneeIllisible('mt_err_date', texte=texte) from None
    if v.tzinfo is None:
        v = v.astimezone() if locale else v.replace(tzinfo=UTC)
    return v.astimezone(UTC)


def lire_magnitudes(texte: str) -> dict:
    out = {}
    for morceau in texte.replace(',', ' ').replace(';', ' ').split():
        m, _, n = morceau.partition(':')
        try:
            out[int(m)] = out.get(int(m), 0) + int(n)
        except ValueError:
            raise K.CoordonneeIllisible('mt_r_mags_aide') from None
    return out


def lire_secteurs(texte: str) -> list:
    """« 120-160 300-330 » → [(120, 160), (300, 330)] (azimuts en degrés)."""
    out = []
    for m in texte.replace(',', ' ').replace(';', ' ').split():
        x = re.fullmatch(r'(\d+(?:\.\d+)?)[-–/](\d+(?:\.\d+)?)', m)
        if not x or float(x.group(1)) > 360 or float(x.group(2)) > 360:
            raise K.CoordonneeIllisible('mt_err_lueurs', texte=texte)
        out.append((float(x.group(1)), float(x.group(2))))
    return out


def lire_comptages_lm(texte: str) -> list:
    """« 2:12 17:9 18:15 » → [(2, 12), (17, 9), (18, 15)]."""
    out = []
    for m in texte.replace(',', ' ').replace(';', ' ').split():
        x = re.fullmatch(r'(\d{1,2})[:=/](\d{1,3})', m)
        if not x:
            raise K.CoordonneeIllisible('mt_lm_err_saisie')
        out.append((int(x.group(1)), int(x.group(2))))
    if not out:
        raise K.CoordonneeIllisible('mt_lm_err_saisie')
    return out


def lire_comptes(texte: str) -> dict:
    """« GEM:21 SPO:4 » → {'GEM': 21, 'SPO': 4}."""
    out = {}
    for m in texte.replace(',', ' ').replace(';', ' ').split():
        x = re.fullmatch(r'([A-Za-z]{3})[:=](\d{1,4})', m)
        if not x:
            raise K.CoordonneeIllisible('mt_s_err_saisie', texte=m)
        out[x.group(1).upper()] = out.get(x.group(1).upper(), 0) + int(x.group(2))
    return out


def lire_mags_seance(texte: str) -> dict:
    """« GEM 1:3 2:5.5 ; SPO 3:4 » → {'GEM': {1: 3, 2: 5.5}, 'SPO': {3: 4}} (demi-météores permis)."""
    out, code = {}, None
    for m in texte.replace(';', ' ; ').split():
        if m == ';':
            code = None
            continue
        if re.fullmatch(r'[A-Za-z]{3}', m):
            code = m.upper()
            out.setdefault(code, {})
            continue
        x = re.fullmatch(r'([+−-]?\d)[:=](\d+(?:[.,]5)?)', m)
        if not x or code is None:
            raise K.CoordonneeIllisible('mt_s_err_saisie', texte=m)
        k = int(x.group(1).replace('−', '-'))
        out[code][k] = out[code].get(k, 0.0) + float(x.group(2).replace(',', '.'))
    return out


def _az_h(az, h) -> str:
    return 'az %s°, h %s°' % (_n(az, 0), _n(h, 0))


def html_ou_regarder(blocs, f_heure, nom: str, autres) -> str:
    e = html.escape
    L = ['<h4>%s</h4>' % e(tr('mt_o_titre', nom=nom))]
    if not blocs:
        L.append('<p>%s</p>' % tr('mt_o_aucun'))
        return '\n'.join(L)
    L.append('<p>%s</p>' % tr('mt_o_intro'))
    L.append('<table border="1" cellspacing="0" cellpadding="3"><tr>' + ''.join(
        '<th>%s</th>' % e(tr(k)) for k in ('mt_o_de', 'mt_o_regarder', 'mt_o_centre', 'mt_o_repere', 'mt_o_rad')) + '</tr>')
    for k, b in enumerate(blocs):
        L.append('<tr><td>%d. %s → %s</td><td>%s → %s</td><td>α ≈ %d°, δ ≈ %+d°</td><td>%s (%s°)</td><td>%s°</td></tr>' % (
            k + 1, e(f_heure(b['debut'])), e(f_heure(b['fin'])), _az_h(b['az0'], b['h0']), _az_h(b['az1'], b['h1']),
            b['alpha10'], b['delta10'], e(b['repere'].get(langue(), b['repere']['fr'])), _n(b['sep_repere'], 0),
            _n(b['sep_radiant'], 0)))
    L.append('</table>')
    L.append('<p><small>%s</small></p>' % e(tr('mt_o_hyp', autres=', '.join(autres) or '—')))
    return '\n'.join(L)


def html_horaire(lignes, f_heure, lm: float) -> str:
    e = html.escape
    if not lignes:
        return ''
    cols = ('mt_h_heure', 'mt_h_hrad', 'mt_h_azrad', 'mt_h_relief', 'mt_h_zhr', 'mt_h_taux', 'mt_h_lune', 'mt_h_champs',
            'mt_h_champ')
    L = ['<h4>%s</h4>' % e(tr('mt_h_titre')),
         '<table border="1" cellspacing="0" cellpadding="3"><tr>' + ''.join('<th>%s</th>' % e(tr(k)) for k in cols) + '</tr>']
    for x in lignes:
        if x['taux'] is None:
            taux = tr('mt_h_cache')
        else:
            taux = _n(x['taux'], 0)
            if x['bas']:
                taux = '(%s)' % taux
        lune = '%s°' % _n(x['lune_h'], 0) if x['lune_visible'] else tr('mt_h_couchee')
        L.append('<tr><td>%s</td><td align="right">%s°</td><td align="right">%s°</td><td align="right">%s°</td>'
                 '<td align="right">%s</td><td align="right">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                     e(f_heure(x['t'])), _n(x['h'], 0), _n(x['az'], 0), _n(x['relief'], 0), _n(x['zhr'], 0), e(taux),
                     e(lune), ', '.join('%d' % n for n, _ in x['champs_lm']),
                     '' if x['bloc'] is None else '%d' % (x['bloc'] + 1)))
    L.append('</table><p><small>%s</small></p>' % e(tr('mt_h_note', lm=_n(lm, 1))))
    return '\n'.join(L)


def html_soleil_lune(N, f_heure) -> list[str]:
    c = N.crepuscules
    if c:
        f = lambda x: f_heure(x) if x else '—'
        L = [tr('mt_n_crepuscules', c=f(c['soleil'][0]), civ=f(c['civil'][0]), nau=f(c['nautique'][0]),
                ast=f(c['astro'][0]), ast2=f(c['astro'][1]), nau2=f(c['nautique'][1]), civ2=f(c['civil'][1]),
                l=f(c['soleil'][1]))]
    else:
        L = []
    if N.lune_evenements:
        L.append(tr('mt_n_lune_ev', rel=tr('mt_n_lune_rel') if N.horizon is not None else '',
                    liste=', '.join(tr('mt_lune_' + x['type'], h=f_heure(x['t']), az=_n(x['az'], 0))
                                    for x in N.lune_evenements)))
    else:
        L.append(tr('mt_n_lune_sans'))
    return L


class Graphe(QWidget):
    """Nuit de midi à midi (on montre la nuit et une heure de part et d'autre) : hauteurs des radiants, de la Lune,
    taux attendu de la première pluie (aire), crépuscule en gris."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.N, self.t = None, None
        self.setMinimumHeight(220)
        aide(self, 'mt_graphe_aide')

    def montrer(self, N, t):
        self.N, self.t = N, t
        self.update()

    def paintEvent(self, ev):
        N = self.N
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.palette()
        texte = pal.color(pal.ColorRole.WindowText)
        if N is None:
            return
        n = len(N.soleil)
        nuit = [i for i in range(n) if N.soleil[i] < 0]
        i0, i1 = (max(nuit[0] - 12, 0), min(nuit[-1] + 12, n - 1)) if nuit else (0, n - 1)
        fm = p.fontMetrics()
        g, d, hh, b = fm.horizontalAdvance('90°') + 10, fm.horizontalAdvance('000') + 12, fm.height() + 6, \
            fm.height() * 2 + 6
        R = QRectF(g, hh, max(self.width() - g - d, 50), max(self.height() - hh - b, 50))
        X = lambda i: R.left() + (i - i0) / max(i1 - i0, 1) * R.width()
        Y = lambda h: R.bottom() - max(min(h, 90.0), 0.0) / 90.0 * R.height()
        gris = QColor(texte)
        gris.setAlpha(35)
        debut = None                                              # crépuscule (Soleil > −12°), par plages
        for i in range(i0, i1 + 1):
            clair = N.soleil[i] >= M.SOLEIL_MAX and i < i1
            if clair and debut is None:
                debut = i
            elif not clair and debut is not None:
                p.fillRect(QRectF(X(debut), R.top(), X(i) - X(debut), R.height()), gris)
                debut = None
        grille = QColor(texte)
        grille.setAlpha(70)
        p.setPen(QPen(grille, 1, Qt.PenStyle.DotLine))
        for h in (20, 30, 60, 90):
            p.drawLine(QPointF(R.left(), Y(h)), QPointF(R.right(), Y(h)))
            p.drawText(QRectF(0, Y(h) - fm.height() / 2, g - 4, fm.height()),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, '%d°' % h)
        p.setPen(QPen(texte, 1))
        p.drawRect(R)
        t0 = self.t(N.instant(i0))                                # heures paires (fuseau affiché)
        marque = t0.replace(minute=0, second=0, microsecond=0) + D.timedelta(hours=1)
        while marque <= self.t(N.instant(i1)):
            if marque.hour % 2 == 0:
                x = X(i0 + (marque - t0).total_seconds() / N.pas_s)
                p.drawLine(QPointF(x, R.bottom()), QPointF(x, R.bottom() + 4))
                p.drawText(QRectF(x - 30, R.bottom() + 4, 60, fm.height()), Qt.AlignmentFlag.AlignHCenter,
                           marque.strftime('%Hh'))
            marque += D.timedelta(hours=1)
        # taux de la première pluie (aire, axe de droite)
        if N.pluies:
            e = N.pluies[0]
            tm = max(float(max(e['taux'][i0:i1 + 1])), 1.0)
            k = 10 ** math.floor(math.log10(tm))
            ech = next(m * k for m in (1, 2, 5, 10) if m * k >= tm)      # graduation « ronde » ≥ taux maximal
            c = QColor(COULEURS[0])
            c.setAlpha(60)
            chemin = QPainterPath(QPointF(X(i0), R.bottom()))
            for i in range(i0, i1 + 1):
                v = float(e['taux'][i]) if e['utile'][i] else 0.0
                chemin.lineTo(QPointF(X(i), R.bottom() - v / ech * R.height()))
            chemin.lineTo(QPointF(X(i1), R.bottom()))
            p.fillPath(chemin, c)
            p.setPen(QPen(texte, 1))
            for v in (0, ech / 2, ech):
                y = R.bottom() - v / ech * R.height()
                p.drawText(QRectF(R.right() + 4, y - fm.height() / 2, d, fm.height()),
                           Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, '%g' % v)
        # relief dans la direction du radiant de la première pluie (aire brune, sous les courbes)
        relief = N.horizon is not None and N.pluies and float(max(N.pluies[0]['relief'][i0:i1 + 1])) > 0
        if relief:
            rel = N.pluies[0]['relief']
            c = QColor('#6b8f5a')
            c.setAlpha(110)
            chemin = QPainterPath(QPointF(X(i0), R.bottom()))
            for i in range(i0, i1 + 1):
                chemin.lineTo(QPointF(X(i), Y(float(rel[i]))))
            chemin.lineTo(QPointF(X(i1), R.bottom()))
            p.fillPath(chemin, c)
        # courbes
        def courbe(vals, couleur, style=Qt.PenStyle.SolidLine):
            p.setPen(QPen(QColor(couleur), 2, style))
            ch, dedans = QPainterPath(), False
            for i in range(i0, i1 + 1):
                if vals[i] > 0:
                    pt = QPointF(X(i), Y(float(vals[i])))
                    ch.lineTo(pt) if dedans else ch.moveTo(pt)
                    dedans = True
                else:
                    dedans = False
            p.drawPath(ch)
        courbe(N.lune, texte, Qt.PenStyle.DashLine)
        lg = [(tr('mt_leg_lune') + ' %d %%' % round(100 * N.lune_frac), None)]
        for k, e in enumerate(N.pluies[:len(COULEURS)]):
            courbe(e['h'], COULEURS[k])
            lg.append((e['code'], COULEURS[k]))
        if relief:
            lg.append((tr('mt_leg_relief'), '#6b8f5a'))
        x = R.left()
        p.setPen(QPen(texte, 1))
        p.drawText(QRectF(R.left(), 0, R.width(), hh), Qt.AlignmentFlag.AlignLeft, tr('mt_axe_h'))
        p.drawText(QRectF(R.left(), 0, R.width() + d, hh), Qt.AlignmentFlag.AlignRight, tr('mt_axe_taux'))
        y = R.bottom() + fm.height() + 6
        for nom, c in lg:
            p.setPen(QPen(QColor(c) if c else texte, 2, Qt.PenStyle.SolidLine if c else Qt.PenStyle.DashLine))
            p.drawLine(QPointF(x, y + fm.height() / 2), QPointF(x + 16, y + fm.height() / 2))
            p.setPen(QPen(texte, 1))
            w = fm.horizontalAdvance(nom)
            p.drawText(QRectF(x + 20, y, w + 4, fm.height()), Qt.AlignmentFlag.AlignLeft, nom)
            x += w + 36


def html_nuit(N, t, f_heure, meteo=None, blocs=None, horaire=None, relief_absent=False, autres=None) -> str:
    """Détail d'une nuit ; `meteo` = (instants, [evaluer_site], date d'obtention en texte) ou None ; `blocs` (où
    regarder) et `horaire` (heure par heure) : pour la première pluie."""
    e = html.escape
    L = ['<h3>%s</h3>' % e(tr('mt_n_titre', date=t(N.debut, '%d/%m/%Y')))]
    if N.nuit:
        L.append('<p>%s</p>' % tr('mt_n_noire', debut=e(f_heure(N.instant(N.nuit[0]))),
                                  fin=e(f_heure(N.instant(N.nuit[1])))))
    else:
        L.append('<p>%s</p>' % tr('mt_n_pas_nuit'))
    L += ['<p>%s</p>' % e(x) for x in html_soleil_lune(N, f_heure)]
    L.append('<p>%s%s</p>' % (tr('mt_n_lune', p='%d' % round(100 * N.lune_frac)),
                              tr('mt_n_lune_ok' if N.lune_frac <= M.LUNE_NEGLIGEABLE else 'mt_n_lune_ko')))
    if relief_absent:
        L.append('<p><b>%s</b></p>' % e(tr('mt_n_relief_absent')))
    if not N.pluies:
        L.append('<p>%s</p>' % tr('mt_n_aucune'))
    for x in N.pluies:
        if x['meilleur'] is None or x['attendu'] <= 0:
            s = tr('mt_n_pluie_rien', nom=e(_nom(x)))
        else:
            i = x['meilleur']
            s = tr('mt_n_pluie', nom=e(_nom(x)), n=_n(x['attendu'], 0), heures=_n(x['heures'], 1),
                   taux=_n(float(x['taux'][i]), 0 if x['taux'][i] >= 10 else 1), heure=e(f_heure(N.instant(i))),
                   h=_n(float(x['h'][i]), 0), z=_n(float(x['zhr'][i]), 0 if x['zhr'][i] >= 10 else 1))
            if x['champ'] and not (blocs is not None and x is N.pluies[0]):
                s += ' ' + tr('mt_n_champ', az=_n(x['champ'][0], 0), h=_n(x['champ'][1], 0))
        if x['variable']:
            s += tr('mt_n_var')
        L.append('<p>%s</p>' % s)
        if x.get('sortie_relief'):
            t_, az_, r_ = x['sortie_relief']
            L.append('<p>%s</p>' % e(tr('mt_n_sortie', nom=_nom(x), rel=_n(r_, 0), az=_n(az_, 0), h=f_heure(t_))))
        note = M.sources().get('notes', {}).get(x['code'])
        if note and x is N.pluies[0]:
            L.append('<p><small>%s</small></p>' % e(note.get(langue(), note['fr'])))
    if blocs is not None and N.pluies:
        if autres is None:
            autres = [x['code'] for x in N.pluies[1:]]
        L.append(html_ou_regarder(blocs, f_heure, _nom(N.pluies[0]), autres))
    if horaire:
        L.append(html_horaire(horaire, f_heure, N.lm))
    if meteo:
        L.append('<h4>%s</h4>' % e(tr('wx_d_titre_nuit')))
        L += ['<p>%s</p>' % x for x in MT.lignes_nuit(meteo[1], meteo[0], f_heure, meteo[2])]
    L.append('<p><i>%s</i></p>' % tr('mt_n_conseil'))
    L.append('<p><small>%s</small></p>' % tr('mt_sources'))
    return '\n'.join(L)


def _tableau(cles, cle_aide):
    t = aide(QTableWidget(0, len(cles)), cle_aide)
    t.setHorizontalHeaderLabels([tr(k) for k in cles])
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    t.horizontalHeader().setStretchLastSection(True)
    return t


def _tableau_textes(entetes, cle_aide):
    t = aide(QTableWidget(0, len(entetes)), cle_aide)
    t.setHorizontalHeaderLabels(entetes)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    t.horizontalHeader().setStretchLastSection(True)
    return t


def _remplir(t, lignes, droite=()):
    t.setRowCount(len(lignes))
    for i, vals in enumerate(lignes):
        for j, x in enumerate(vals):
            it = QTableWidgetItem(x)
            if j in droite:
                it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            t.setItem(i, j, it)


class PanneauMeteores(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._taches = []
        self.N = None
        self.blocs, self.horaire = None, []
        self.meteo_nuit = None
        self.camp = []
        self.seance = []
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        intro = QLabel(tr('mt_intro'))
        intro.setWordWrap(True)
        v.addWidget(intro)
        sp = QSplitter(Qt.Orientation.Horizontal)
        gauche = QWidget()
        vg = QVBoxLayout(gauche)
        vg.setContentsMargins(0, 0, 0, 0)
        g = QGroupBox(tr('mt_lieu'))
        fl = QFormLayout(g)
        self.e = {}
        for cle, aide_, indice in (('nom', 'pl_nom_aide', 'pl_nom_indice'), ('p', 'td_p_aide', 'td_p_indice'),
                                   ('alt', 'td_alt_aide', 'td_alt_indice')):
            w = champ(aide_, '', indice)
            self.e[cle] = w
            fl.addRow(tr('pl_nom' if cle == 'nom' else 'td_' + cle), w)
            memoire.champ(w, 'modules.td.meteores.%s' % cle)
        fl.addRow('', bouton('lieu_bouton', self.choisir_lieu))
        self.e_lueurs = champ('mt_lueurs_aide', '', 'mt_lueurs_indice')
        memoire.champ(self.e_lueurs, 'modules.td.meteores.lueurs')
        fl.addRow(tr('mt_lueurs'), self.e_lueurs)
        # lieux gardés (nom, position, altitude, LM habituelle, lueurs)
        self.lieux = [x for x in memoire.etat().lire('modules.td.meteores.lieux', [], list) if isinstance(x, dict)]
        memoire.memoire().suivre('modules.td.meteores.lieux', lambda: list(self.lieux), None)
        self.c_lieux = liste('mt_lieux_aide', [])
        self.c_lieux.activated.connect(self._lieu_choisi)
        fl.addRow(tr('mt_lieux'), self.c_lieux)
        fb = Flux()
        fb.addWidget(bouton('mt_lieu_garder', self.garder_lieu))
        fb.addWidget(bouton('mt_lieu_oublier', self.oublier_lieu))
        fl.addRow('', self._enveloppe(fb))
        self._remplir_lieux()
        vg.addWidget(g)
        g = QGroupBox(tr('rl_titre'))
        fr_ = QFormLayout(g)
        self.c_relief = aide(QCheckBox(tr('rl_case')), 'rl_case_aide')
        memoire.case(self.c_relief, 'modules.td.meteores.relief')
        fr_.addRow(self.c_relief)
        self.e_relief = champ('rl_manuel_aide', '', 'rl_manuel_indice')
        memoire.champ(self.e_relief, 'modules.td.meteores.relief_manuel')
        fr_.addRow(tr('rl_manuel'), self.e_relief)
        self.b_relief = bouton('rl_mnt', self.telecharger_relief)
        fr_.addRow('', self.b_relief)
        self.l_relief = QLabel('')
        self.l_relief.setWordWrap(True)
        fr_.addRow(self.l_relief)
        vg.addWidget(g)
        self.H_mnt = None                                  # profil du terrain du lieu courant (cache ou réseau)
        self._rl_prog = None                               # [k, n, clé du texte] pendant un téléchargement
        self._rl_arret = None                              # threading.Event : annulation du téléchargement en cours
        self._rl_minuteur = QTimer(self)
        self._rl_minuteur.setInterval(400)
        self._rl_minuteur.timeout.connect(self._relief_progression)
        f = QFormLayout()
        self.s_lm = decimal('mt_lm_aide', 2.0, 7.5, 6.0)
        self.s_f = decimal('mt_f_aide', 0.1, 1.0, 1.0)
        self.s_f.setDecimals(2)
        self.s_f.setSingleStep(0.05)
        f.addRow(tr('mt_lm'), self.s_lm)
        f.addRow(tr('mt_f'), self.s_f)
        vg.addLayout(f)
        memoire.nombre(self.s_lm, 'modules.td.meteores.lm')
        memoire.nombre(self.s_f, 'modules.td.meteores.f')
        self.c_locale = aide(QCheckBox(tr('mt_locale')), 'mt_locale_aide')
        memoire.case(self.c_locale, 'modules.td.meteores.locale')
        self.c_locale.toggled.connect(lambda _: self._rafraichir())
        vg.addWidget(self.c_locale)
        fl = Flux()
        fl.addWidget(bouton('pl_exemple', self.exemple))
        vg.addLayout(fl)
        vg.addStretch(1)
        sp.addWidget(defilable(gauche))
        self.onglets = QTabWidget()
        self.onglets.addTab(self._onglet_calendrier(), tr('mt_onglet_calendrier'))
        self.onglets.addTab(self._onglet_nuit(), tr('mt_onglet_nuit'))
        self.onglets.addTab(self._onglet_campagne(), tr('mt_onglet_campagne'))
        self.onglets.addTab(defilable(self._onglet_reduction()), tr('mt_onglet_reduction'))
        self.onglets.addTab(defilable(self._onglet_seance()), tr('mt_onglet_seance'))
        for k, cle in enumerate(('calendrier', 'nuit', 'campagne', 'reduction', 'seance')):
            self.onglets.setTabToolTip(k, tr('mt_onglet_%s_aide' % cle))
        memoire.onglets(self.onglets, 'modules.td.meteores.onglet')
        sp.addWidget(self.onglets)
        sp.setStretchFactor(0, 2)
        sp.setStretchFactor(1, 5)
        memoire.separateur(sp, 'modules.td.meteores.separateur')
        v.addWidget(sp, 1)
        self.l_etat = QLabel('')
        self.l_etat.setWordWrap(True)
        v.addWidget(self.l_etat)
        self.e['p'].textChanged.connect(lambda _: self.calendrier())   # culmination au nouveau lieu (carte, saisie)
        self.e['p'].textChanged.connect(lambda _: self._relief_du_lieu())
        self.e_relief.textChanged.connect(lambda _: self._relief_du_lieu())
        self.c_relief.toggled.connect(lambda _: self._relief_du_lieu())
        self.calendrier()
        self._relief_du_lieu()

    @staticmethod
    def _enveloppe(layout):
        w = QWidget()
        layout.setContentsMargins(0, 0, 0, 0)
        w.setLayout(layout)
        return w

    # ------------------------------------------------------------------ onglets
    def _onglet_calendrier(self):
        w = QWidget()
        v = QVBoxLayout(w)
        h = QHBoxLayout()
        h.addWidget(QLabel(tr('mt_annee')))
        self.s_annee = aide(QSpinBox(), 'mt_annee_aide')
        self.s_annee.setRange(1900, 2100)
        self.s_annee.setValue(D.date.today().year + (1 if D.date.today().month == 12 else 0))
        self.s_annee.valueChanged.connect(lambda _: self.calendrier())
        h.addWidget(self.s_annee)
        h.addWidget(bouton('mt_voir_nuit', self.voir_nuit_du_max))
        h.addStretch(1)
        v.addLayout(h)
        self.t_cal = _tableau(('mt_col_pluie', 'mt_col_activite', 'mt_col_max', 'mt_col_zhr', 'mt_col_r',
                               'mt_col_v', 'mt_col_radiant', 'mt_col_culm', 'mt_col_lune'), 'mt_calendrier_aide')
        self.t_cal.cellDoubleClicked.connect(lambda *_: self.voir_nuit_du_max())
        v.addWidget(self.t_cal, 1)
        s = QLabel(tr('mt_sources'))
        s.setWordWrap(True)
        v.addWidget(s)
        return w

    def _onglet_nuit(self):
        w = QWidget()
        v = QVBoxLayout(w)
        fl = Flux()
        fl.addWidget(QLabel(tr('mt_nuit_date')))
        self.e_nuit = champ('mt_nuit_date_aide', D.date.today().isoformat(), 'mt_nuit_indice')
        fl.addWidget(self.e_nuit)
        fl.addWidget(QLabel(tr('mt_nuit_pluie')))
        self.c_pluie = liste('mt_nuit_pluie', [(tr('mt_pluie_toutes'), '')] +
                             [('%s (%s)' % (_nom(p), p.code), p.code) for p in M.pluies()])
        fl.addWidget(self.c_pluie)
        fl.addWidget(QLabel(tr('mt_zhr_force')))
        self.s_zhr = decimal('mt_zhr_force_aide', 0.0, 10000.0, 0.0)
        self.s_zhr.setDecimals(0)
        fl.addWidget(self.s_zhr)
        self.b_nuit = bouton_principal('mt_calculer', self.calculer_nuit)
        fl.addWidget(self.b_nuit)
        from ...core import config
        self.c_meteo = aide(QCheckBox(tr('wx_nuit')), 'wx_nuit_aide')
        self.c_meteo.setChecked(bool(config.reglages().get('services_en_ligne', True)))
        memoire.case(self.c_meteo, 'modules.td.meteores.meteo')
        fl.addWidget(self.c_meteo)
        self.b_hcsv = bouton('mt_exporter_nuit', self.exporter_horaire)
        self.b_hhtml = bouton('mt_imprimer_nuit', self.exporter_page)
        for b in (self.b_hcsv, self.b_hhtml):
            b.setEnabled(False)
            fl.addWidget(b)
        v.addLayout(fl)
        sp = QSplitter(Qt.Orientation.Vertical)
        self.graphe = Graphe()
        sp.addWidget(self.graphe)
        self.d_nuit = aide(QTextBrowser(), 'mt_detail_aide')
        self.d_nuit.setOpenExternalLinks(True)
        sp.addWidget(self.d_nuit)
        sp.setSizes([300, 260])
        v.addWidget(sp, 1)
        return w

    def _onglet_campagne(self):
        w = QWidget()
        v = QVBoxLayout(w)
        fl = Flux()
        fl.addWidget(QLabel(tr('mt_du')))
        self.e_du = champ('mt_du_aide', '', 'mt_nuit_indice')
        fl.addWidget(self.e_du)
        fl.addWidget(QLabel(tr('mt_au')))
        self.e_au = champ('mt_au_aide', '', 'mt_nuit_indice')
        fl.addWidget(self.e_au)
        fl.addWidget(QLabel(tr('mt_min')))
        self.s_min = decimal('mt_min_aide', 1.0, 1000.0, 20.0, 'mt_unite_met')
        self.s_min.setDecimals(0)
        fl.addWidget(self.s_min)
        memoire.nombre(self.s_min, 'modules.td.meteores.min')
        self.b_camp = bouton_principal('mt_chercher', self.chercher)
        fl.addWidget(self.b_camp)
        self.b_ics = bouton('mt_ics', self.exporter_ics)
        self.b_csv = bouton('mt_csv', self.exporter_csv)
        for b in (self.b_ics, self.b_csv):
            b.setEnabled(False)
            fl.addWidget(b)
        v.addLayout(fl)
        self.t_camp = _tableau(('mt_col_nuit', 'mt_col_pluie', 'mt_col_attendus', 'mt_col_heures',
                                'mt_col_meilleur', 'mt_col_taux', 'mt_col_hr', 'mt_col_lune', 'mt_col_note'),
                               'mt_campagne_aide')
        self.t_camp.cellDoubleClicked.connect(self._voir_nuit_campagne)
        v.addWidget(self.t_camp, 1)
        return w

    def _onglet_reduction(self):
        w = QWidget()
        v = QVBoxLayout(w)
        lab = QLabel(tr('mt_r_intro'))
        lab.setWordWrap(True)
        v.addWidget(lab)
        f = QFormLayout()
        self.c_rpluie = liste('mt_nuit_pluie', [('%s (%s)' % (_nom(p), p.code), p.code) for p in M.pluies()])
        self.c_rpluie.currentIndexChanged.connect(self._r_de_la_pluie)
        f.addRow(tr('mt_r_pluie'), self.c_rpluie)
        self.e_rdeb = champ('mt_r_heure_aide', '', 'pl_debut_indice')
        self.e_rfin = champ('mt_r_heure_aide', '', 'pl_debut_indice')
        f.addRow(tr('mt_r_debut'), self.e_rdeb)
        f.addRow(tr('mt_r_fin'), self.e_rfin)
        self.s_pause = decimal('mt_r_pause_aide', 0.0, 600.0, 0.0, 'mt_unite_min')
        self.s_pause.setDecimals(0)
        f.addRow(tr('mt_r_pause'), self.s_pause)
        self.s_n = aide(QSpinBox(), 'mt_r_n_aide')
        self.s_n.setRange(0, 100000)
        f.addRow(tr('mt_r_n'), self.s_n)
        self.s_r = decimal('mt_r_r_aide', 1.2, 5.0, 2.5)
        self.s_r.setDecimals(2)
        f.addRow(tr('mt_r_r'), self.s_r)
        v.addLayout(f)
        fl = Flux()
        fl.addWidget(bouton_principal('mt_r_calculer', self.reduire))
        v.addLayout(fl)
        self.l_zhr = QLabel('')
        self.l_zhr.setWordWrap(True)
        self.l_zhr.setTextFormat(Qt.TextFormat.RichText)
        v.addWidget(self.l_zhr)
        f = QFormLayout()
        self.e_mags = champ('mt_r_mags_aide', '', 'mt_r_mags_indice')
        f.addRow(tr('mt_r_mags'), self.e_mags)
        v.addLayout(f)
        fl = Flux()
        fl.addWidget(bouton('mt_r_r_calc', self.estimer_r))
        v.addLayout(fl)
        self.l_r = QLabel('')
        self.l_r.setWordWrap(True)
        v.addWidget(self.l_r)
        g = QGroupBox(tr('mt_lm_titre'))
        vl = QVBoxLayout(g)
        lab = QLabel(tr('mt_lm_intro'))
        lab.setWordWrap(True)
        vl.addWidget(lab)
        f = QFormLayout()
        self.e_lmc = champ('mt_lm_mesures_aide', '', 'mt_lm_mesures_indice')
        f.addRow(tr('mt_lm_mesures'), self.e_lmc)
        vl.addLayout(f)
        fl = Flux()
        fl.addWidget(bouton('mt_lm_calculer', self.lm_par_comptage))
        vl.addLayout(fl)
        self.l_lmc = QLabel('')
        self.l_lmc.setWordWrap(True)
        self.l_lmc.setTextFormat(Qt.TextFormat.RichText)
        vl.addWidget(self.l_lmc)
        v.addWidget(g)
        v.addStretch(1)
        for wd, cle in ((self.c_rpluie, 'rpluie'),):
            memoire.liste(wd, 'modules.td.meteores.' + cle)
        self._r_de_la_pluie()
        return w

    def _onglet_seance(self):
        w = QWidget()
        v = QVBoxLayout(w)
        lab = QLabel(tr('mt_s_intro'))
        lab.setWordWrap(True)
        v.addWidget(lab)
        fl = Flux()
        self.e_s = {}
        for cle, aide_, indice, larg in (('heure', 'mt_s_intro', 'mt_s_heure_indice', 70),
                                         ('pause', 'mt_s_pause', '0', 50), ('nuages', 'mt_s_nuages', '0', 50),
                                         ('lm', 'mt_s_lm', '6.2', 50), ('comptes', 'mt_s_comptes_aide',
                                                                        'mt_s_comptes_indice', 160),
                                         ('mags', 'mt_s_mags_aide', 'mt_s_mags_indice', 220)):
            fl.addWidget(QLabel(tr('mt_s_' + cle)))
            e = champ(aide_, '', indice if indice.startswith('mt_') else None)
            if not indice.startswith('mt_'):
                e.setPlaceholderText(indice)
            e.setMinimumWidth(larg)
            self.e_s[cle] = e
            fl.addWidget(e)
        v.addLayout(fl)
        fl = Flux()
        fl.addWidget(bouton_principal('mt_s_ajouter', self.ajouter_repere))
        fl.addWidget(bouton('mt_s_retirer', self.retirer_repere))
        fl.addWidget(bouton('mt_s_vider', self.vider_seance))
        v.addLayout(fl)
        self.t_seance = _tableau_textes(tr('mt_s_col_reperes').split(';'), 'mt_s_intro')
        v.addWidget(self.t_seance, 1)
        f = QFormLayout()
        self.e_obs = champ('mt_s_observateur_aide', '')
        memoire.champ(self.e_obs, 'modules.td.meteores.observateur')
        f.addRow(tr('mt_s_observateur'), self.e_obs)
        v.addLayout(f)
        fl = Flux()
        fl.addWidget(bouton_principal('mt_s_calculer', self.calculer_seance))
        self.b_s_csv = bouton('mt_s_exporter', self.exporter_seance)
        self.b_s_csv.setEnabled(False)
        fl.addWidget(self.b_s_csv)
        v.addLayout(fl)
        self.d_seance = aide(QTextBrowser(), 'mt_s_regle')
        self.d_seance.setMinimumHeight(160)
        v.addWidget(self.d_seance, 1)
        self.seance = [x for x in memoire.etat().lire('modules.td.meteores.seance', [], list) if isinstance(x, dict)]
        memoire.memoire().suivre('modules.td.meteores.seance', lambda: list(self.seance), None)
        self._remplir_seance()
        self.intervalles = []
        return w

    # ------------------------------------------------------------------ saisie
    def choisir_lieu(self):
        from .gui_lieu import choisir
        choisir(self, self.e['p'], self.e['alt'], self.e['nom'])

    def exemple(self):
        self.e['nom'].setText('Paris')
        self.e['p'].setText('48.8366 N, 2.3360 E')
        self.e['alt'].setText('67')
        self.calendrier()

    def site(self, obligatoire=True) -> P.Site | None:
        txt = self.e['p'].text()
        if not txt.strip():
            if obligatoire:
                raise K.CoordonneeIllisible('mt_err_lieu')
            return None
        pos = K.lire_position(txt)
        return P.Site(pos.lat, pos.lon, K.lire_altitude(self.e['alt'].text()), self.e['nom'].text().strip())

    # ------------------------------------------------------------------ lieux gardés
    def _remplir_lieux(self):
        self.c_lieux.clear()
        if not self.lieux:
            self.c_lieux.addItem(tr('mt_lieux_aucun'), None)
        for k, x in enumerate(self.lieux):
            self.c_lieux.addItem(str(x.get('nom') or x.get('p', '?')), k)

    def _lieu_choisi(self, *_):
        k = self.c_lieux.currentData()
        if k is None or not (0 <= k < len(self.lieux)):
            return
        x = self.lieux[k]
        self.e['nom'].setText(str(x.get('nom', '')))
        self.e['alt'].setText(str(x.get('alt', '')))
        self.e['p'].setText(str(x.get('p', '')))
        self.e_lueurs.setText(str(x.get('lueurs', '')))
        try:
            self.s_lm.setValue(float(x.get('lm', self.s_lm.value())))
        except (TypeError, ValueError):
            pass

    def garder_lieu(self):
        try:
            self.site()
            lire_secteurs(self.e_lueurs.text())
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        nom = self.e['nom'].text().strip() or self.e['p'].text().strip()
        x = {'nom': nom, 'p': self.e['p'].text().strip(), 'alt': self.e['alt'].text().strip(),
             'lm': round(self.s_lm.value(), 1), 'lueurs': self.e_lueurs.text().strip()}
        self.lieux = [y for y in self.lieux if y.get('nom') != nom] + [x]
        self.lieux.sort(key=lambda y: str(y.get('nom', '')).lower())
        self._remplir_lieux()
        self.c_lieux.setCurrentIndex(self.c_lieux.findText(nom))
        memoire.memoire().signaler()
        self.l_etat.setText(tr('mt_lieu_garde', nom=nom))

    def oublier_lieu(self):
        k = self.c_lieux.currentData()
        if k is not None and 0 <= k < len(self.lieux):
            del self.lieux[k]
            self._remplir_lieux()
            memoire.memoire().signaler()

    # ------------------------------------------------------------------ relief
    def _relief_du_lieu(self):
        """Profil du lieu courant : relu dans le cache s'il existe (jamais de réseau ici) ; état affiché."""
        self.H_mnt = None
        try:
            s = self.site(False)
        except K.CoordonneeIllisible:
            s = None
        if s is not None:
            self.H_mnt = RL.lire_cache(s.lat, s.lon)
        self._etat_relief()

    def _etat_relief(self, du_cache=True):
        txt = ''
        if self.e_relief.text().strip():
            try:
                H = RL.lire_manuel(self.e_relief.text())
                h, az = H.maximum()
                txt = tr('rl_manuel_ok', n=len(H.az), h=_n(h, 0), az=_n(az, 0))
            except ValueError as ex:
                txt = tr(str(ex))
        elif self.H_mnt is not None:
            h, az = self.H_mnt.maximum()
            quand = tr('rl_du_cache' if du_cache else 'rl_telecharge', date=self.H_mnt.obtenu.replace('T', ' '))
            cle = 'rl_obtenu_tuiles' if RL.fournisseur(self.H_mnt) == 'tuiles' else 'rl_obtenu'
            txt = tr(cle, quand=quand, h=_n(h, 0), az=_n(az, 0))
        elif self.c_relief.isChecked():
            txt = tr('rl_absent')
        self.l_relief.setText(txt)

    def horizon(self):
        """(Horizon employé ou None, relief demandé mais absent ?)."""
        if not self.c_relief.isChecked():
            return None, False
        if self.e_relief.text().strip():
            try:
                return RL.lire_manuel(self.e_relief.text()), False
            except ValueError:
                return None, True
        return self.H_mnt, self.H_mnt is None

    def telecharger_relief(self):
        """Profil du terrain en tâche de fond (tuiles de terrain, quelques secondes ; repli Open-Meteo, environ 2 min) ;
        pendant le téléchargement, le bouton devient « Annuler »."""
        if self._rl_arret is not None:
            self._rl_arret.set()
            return
        try:
            s = self.site()
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        from ...core import config
        if not config.reglages().get('services_en_ligne', True):
            self.l_relief.setText(tr('rl_err_hors_ligne'))
            return
        self._rl_prog = prog = [0, '…', 'rl_en_cours_tuiles']
        self._rl_arret = arret = threading.Event()
        self.b_relief.setText(tr('dlg_annuler'))
        self._relief_progression()
        self._rl_minuteur.start()

        def progression(k, n):
            prog[0], prog[1] = k, n
            if prog[2] == 'rl_bascule':
                prog[2] = 'rl_en_cours'

        def bascule():
            prog[:] = [0, len(RL.urls(s.lat, s.lon)), 'rl_bascule']

        def travail():
            return RL.obtenir(s.lat, s.lon, progression=progression, arret=arret, bascule=bascule)
        t = Tache(travail, parent=self)
        t.quand_fini(lambda r, s=s: self._relief_recu(s, r))
        t.quand_erreur(lambda texte: self._relief_echec(texte))
        self._taches.append(t)
        t.start()

    def _relief_progression(self):
        if not self._rl_prog or self._rl_arret is None or self._rl_arret.is_set():
            return
        k, n, cle = self._rl_prog
        if cle == 'rl_en_cours':                           # Open-Meteo : la requête en cours
            k = min(k + 1, n)
        self.l_relief.setText(tr(cle, k=k, n=n))

    def _relief_fin(self):
        self._rl_minuteur.stop()
        self._rl_prog = self._rl_arret = None
        self.b_relief.setText(tr('rl_mnt'))

    def _relief_recu(self, s, r):
        self._relief_fin()
        try:
            ici = self.site(False)
        except K.CoordonneeIllisible:
            ici = None
        if ici is None or RL.cle_lieu(ici.lat, ici.lon) != RL.cle_lieu(s.lat, s.lon):
            return self._relief_du_lieu()
        self.H_mnt = r[0]
        self.c_relief.setChecked(True)
        self._etat_relief(du_cache=r[1])
        if self.N is not None:
            self.calculer_nuit()

    def _relief_echec(self, texte):
        self._relief_fin()
        m = re.search(r"ReliefIndisponible: (rl_err_\w+)", texte)
        cle = m.group(1) if m else 'rl_err_reseau'
        self.l_relief.setText(tr(cle, detail=texte.strip().splitlines()[-1][:100] if texte.strip() else ''))

    def _t(self, x: D.datetime, fmt: str) -> str:
        x = x.astimezone() if self.c_locale.isChecked() else x.astimezone(UTC)
        s = x.strftime(fmt)
        return s if self.c_locale.isChecked() or '%H' not in fmt else s + ' UTC'

    def _heure(self, x: D.datetime) -> str:
        return self._t(x, '%H:%M')

    def _rafraichir(self):
        self.calendrier()
        if self.N is not None:
            self._montrer_nuit()
        self._remplir_campagne()

    def _probleme(self, ex):
        self.l_etat.setText(tr(ex.cle, **ex.valeurs))

    # ------------------------------------------------------------------ calendrier
    def calendrier(self):
        try:
            s = self.site(False)
        except K.CoordonneeIllisible:
            s = None
        self.cal = M.calendrier(self.s_annee.value(), s)
        lignes = []
        for e in self.cal:
            if e['note_zhr'] == 'var':
                z = tr('mt_zhr_var')
            elif e['note_zhr'] == '+':
                z = tr('mt_zhr_plus', z='%d' % e['zhr'])
            else:
                z = '%g' % e['zhr']
            culm = '—'
            if 'culmination' in e:
                culm = '%s°' % _n(e['culmination'], 0) if e['culmination'] > 0 else tr('mt_jamais')
            lignes.append(('%s (%s)' % (_nom(e), e['code']),
                           '%s – %s' % (self._t(e['debut'], '%d/%m'), self._t(e['fin'], '%d/%m')),
                           self._t(e['max'], '%d/%m %H:%M') if e['max'] else '—', z, _n(e['r'], 1), '%d' % e['v'],
                           '%s°, %s°' % (_n(e['alpha'], 0), _n(round(e['delta']) or 0.0, 0)), culm,
                           '%d %%' % round(100 * e['lune']) if 'lune' in e else '—'))
        _remplir(self.t_cal, lignes, droite=(3, 4, 5, 7, 8))

    def voir_nuit_du_max(self):
        i = self.t_cal.currentRow()
        if not (0 <= i < len(self.cal)) or not self.cal[i]['max']:
            return
        e = self.cal[i]
        t = e['max'].astimezone()
        # la nuit « du soir » : un maximum le matin appartient à la nuit de la veille
        jour = (t - D.timedelta(hours=12)).date()
        self.e_nuit.setText(jour.isoformat())
        self.c_pluie.setCurrentIndex(self.c_pluie.findData(e['code']))
        self.onglets.setCurrentIndex(1)
        self.calculer_nuit()

    # ------------------------------------------------------------------ une nuit
    def calculer_nuit(self):
        try:
            s, jour = self.site(), lire_date(self.e_nuit.text())
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        code = self.c_pluie.currentData()
        force = {code: self.s_zhr.value()} if code and self.s_zhr.value() > 0 else None
        try:
            eviter = lire_secteurs(self.e_lueurs.text())
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        H, self.relief_absent = self.horizon()
        self.N = M.nuit(s, jour, self.s_lm.value(), self.s_f.value(), codes=[code] if code else None,
                        zhr_force=force, horizon=H)
        if code:                                       # les autres radiants actifs, pour ne pas les aligner
            lam = M.longitude_solaire(M.jj_de(self.N.instant(len(self.N.soleil) // 2)))
            autres = [p.code for p in M.pluies() if p.code != code and M.actif(p.code, lam)]
        else:
            autres = None
        self.autres = autres
        self.blocs = M.champs_nuit(self.N, None, eviter=eviter, autres=autres) if self.N.pluies else []
        self.horaire = M.tableau_horaire(self.N, None, self.blocs) if self.N.pluies else []
        for b in (self.b_hcsv, self.b_hhtml):
            b.setEnabled(bool(self.horaire))
        self.l_etat.setText('')
        self.meteo_nuit = None
        self._montrer_nuit()
        if self.c_meteo.isChecked() and self.N.nuit:
            heures = MT.heures_nuit(self.N.instant(self.N.nuit[0]), self.N.instant(self.N.nuit[1]))
            if heures:
                self.l_etat.setText(tr('wx_nuit_en_cours'))
                t = Tache(MT.nuit, s, heures, parent=self)
                N = self.N
                t.quand_fini(lambda r, N=N, heures=heures: self._meteo_nuit(N, heures, r))
                t.quand_erreur(lambda e: self.l_etat.setText(tr('wx_etat_indisponible')))
                self._taches.append(t)
                t.start()

    def _meteo_nuit(self, N, heures, r):
        if N is not self.N:                                  # une autre nuit a été demandée entre-temps
            return
        ms, info = r
        q = info.get('obtenue')
        self.meteo_nuit = (heures, ms, self._t(q, '%d/%m/%Y %H:%M') if q else '')
        self.l_etat.setText(MT.etat(info, self.meteo_nuit[2]))
        self._montrer_nuit()

    def _montrer_nuit(self):
        self.graphe.montrer(self.N, lambda x: x.astimezone() if self.c_locale.isChecked() else x.astimezone(UTC))
        self.d_nuit.setHtml(html_nuit(self.N, self._t, self._heure, self.meteo_nuit, self.blocs, self.horaire,
                                      getattr(self, 'relief_absent', False), getattr(self, 'autres', None)))

    def exporter_horaire(self):
        if not self.horaire:
            return
        ch, _ = fichiers.choisir_enregistrement(self, tr('mt_exporter_nuit'), 'meteores_nuit_%s.csv' %
                                                self.N.debut.strftime('%Y-%m-%d'), 'CSV (*.csv)')
        if ch:
            with open(ch, 'w', encoding='utf-8-sig', newline='') as fh:
                fh.write(M.csv_horaire(self.horaire, self.blocs, self.c_locale.isChecked()))
            self.l_etat.setText(tr('mt_exporte', chemin=ch))

    def page_nuit(self) -> str:
        """La nuit en page HTML autonome (imprimable, lisible hors ligne sur un téléphone)."""
        s = self.site(False)
        titre = tr('mt_page_titre', date=self._t(self.N.debut, '%d/%m/%Y'), lieu=s.nom if s and s.nom else '')
        corps = html_nuit(self.N, self._t, self._heure, self.meteo_nuit, self.blocs, self.horaire,
                          getattr(self, 'relief_absent', False), getattr(self, 'autres', None))
        return ('<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" '
                'content="width=device-width, initial-scale=1"><title>%s</title><style>body{font-family:sans-serif;'
                'max-width:60em;margin:auto;padding:0.5em}table{border-collapse:collapse;font-size:0.9em}'
                'td,th{border:1px solid #888;padding:2px 4px}</style></head><body><h2>%s</h2>%s</body></html>\n') % (
                    langue(), html.escape(titre), html.escape(titre), corps)

    def exporter_page(self):
        if self.N is None:
            return
        ch, _ = fichiers.choisir_enregistrement(self, tr('mt_imprimer_nuit'), 'meteores_nuit_%s.html' %
                                                self.N.debut.strftime('%Y-%m-%d'), 'HTML (*.html)')
        if ch:
            with open(ch, 'w', encoding='utf-8') as fh:
                fh.write(self.page_nuit())
            self.l_etat.setText(tr('mt_exporte', chemin=ch))

    # ------------------------------------------------------------------ campagne
    def _periode(self):
        du = lire_date(self.e_du.text()) if self.e_du.text().strip() else D.date.today()
        if self.e_au.text().strip():
            au = lire_date(self.e_au.text())
        else:
            au = D.date(du.year + (1 if (du.month, du.day) > (8, 31) else 0), 8, 31)
        return du, au

    def chercher(self):
        try:
            s = self.site()
            du, au = self._periode()
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        self.b_camp.setEnabled(False)
        self.l_etat.setText(tr('mt_en_cours'))
        t = Tache(M.campagne, s, du, au, self.s_lm.value(), self.s_f.value(), self.s_min.value(), parent=self)
        t.quand_fini(lambda r, du=du, au=au, s=s: self._campagne(r, du, au, s))
        t.quand_erreur(lambda texte: (self.b_camp.setEnabled(True), self.l_etat.setText(texte[:300])))
        self._taches.append(t)
        t.start()

    def _campagne(self, r, du, au, s):
        self.b_camp.setEnabled(True)
        self.camp, self.camp_site = r, s
        for b in (self.b_ics, self.b_csv):
            b.setEnabled(bool(r))
        self._remplir_campagne()
        self.l_etat.setText(tr('mt_c_fini', n=len({x['nuit'] for x in r}), debut=du.strftime('%d/%m/%Y'),
                               fin=au.strftime('%d/%m/%Y')) if r else tr('mt_c_aucun'))

    def _remplir_campagne(self):
        lignes = [(x['nuit'].strftime('%d/%m/%Y'), '%s (%s)' % (_nom(x), x['code']), _n(x['attendu'], 0),
                   _n(x['heures'], 1), self._heure(x['meilleur']), _n(x['taux_max'], 0), '%s°' % _n(x['h_radiant'], 0),
                   '%d %%' % round(100 * x['lune']), '%d' % x['note']) for x in self.camp]
        _remplir(self.t_camp, lignes, droite=(2, 3, 5, 6, 7, 8))

    def _voir_nuit_campagne(self, i, *_):
        if 0 <= i < len(self.camp):
            x = self.camp[i]
            self.e_nuit.setText(x['nuit'].isoformat())
            self.c_pluie.setCurrentIndex(self.c_pluie.findData(x['code']))
            self.onglets.setCurrentIndex(1)
            self.calculer_nuit()

    def exporter_ics(self):
        if not self.camp:
            return
        ch, _ = fichiers.choisir_enregistrement(self, tr('mt_ics'), 'meteores_nuits.ics', 'iCalendar (*.ics)')
        if ch:
            with open(ch, 'w', encoding='utf-8', newline='') as fh:
                fh.write(M.ics(self.camp, self.camp_site.nom))
            self.l_etat.setText(tr('mt_exporte', chemin=ch))

    def exporter_csv(self):
        if not self.camp:
            return
        ch, _ = fichiers.choisir_enregistrement(self, tr('mt_csv'), 'meteores_nuits.csv', 'CSV (*.csv)')
        if ch:
            with open(ch, 'w', encoding='utf-8-sig', newline='') as fh:
                fh.write(M.csv(self.camp, self.c_locale.isChecked()))
            self.l_etat.setText(tr('mt_exporte', chemin=ch))

    # ------------------------------------------------------------------ réduction
    def _r_de_la_pluie(self, *_):
        code = self.c_rpluie.currentData()
        if code:
            self.s_r.setValue(M.pluie(code).r)

    def reduire(self):
        try:
            s = self.site()
            t0 = lire_instant(self.e_rdeb.text(), self.c_locale.isChecked())
            t1 = lire_instant(self.e_rfin.text(), self.c_locale.isChecked())
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        code = self.c_rpluie.currentData()
        t_eff = ((t1 - t0).total_seconds() / 60.0 - self.s_pause.value()) / 60.0
        h = M.hauteur_radiant(s, code, t0 + (t1 - t0) / 2)
        try:
            r = M.reduction(self.s_n.value(), t_eff, self.s_lm.value(), self.s_f.value(), self.s_r.value(), h)
        except ValueError as ex:
            self.l_zhr.setText(tr(str(ex)))
            return
        if r['zhr'] is None:
            txt = tr('mt_r_couche')
        else:
            fa = r['facteurs']
            txt = tr('mt_r_resultat', z=_n(r['zhr'], 1), e=_n(r['err'], 1), t=_n(t_eff, 2), h=_n(h, 1))
            txt += '<br>' + tr('mt_r_facteurs', t=_n(fa['temps'], 2), f=_n(fa['champ'], 2), lm=_n(fa['lm'], 2),
                               h=_n(fa['hauteur'], 2))
        for a in r['alertes']:
            txt += '<br><b>%s</b>' % html.escape(tr(a))
        self.l_zhr.setText(txt)
        self.l_etat.setText('')

    def estimer_r(self):
        try:
            c = lire_magnitudes(self.e_mags.text())
        except K.CoordonneeIllisible as ex:
            self.l_r.setText(tr(ex.cle))
            return
        r = M.indice_population(c, self.s_lm.value())
        if r['r'] is None:
            self.l_r.setText(tr('mt_r_indice_aucun'))
            return
        self.l_r.setText(tr('mt_r_indice', r=_n(r['r'], 2),
                            liste=', '.join('%s' % _n(x, 2) for _, x in r['rapports'])))
        self.s_r.setValue(round(r['r'], 2))

    # ------------------------------------------------------------------ magnitude limite par comptage
    def lm_par_comptage(self):
        try:
            mesures = lire_comptages_lm(self.e_lmc.text())
            r = M.lm_determination(mesures)
        except K.CoordonneeIllisible as ex:
            self.l_lmc.setText(html.escape(tr(ex.cle)))
            return
        except ValueError as ex:
            self.l_lmc.setText(html.escape(tr(str(ex))))
            return
        liste_ = ', '.join(tr('mt_lm_valeur', c=v['champ'], n=v['n'], lm=_n(v['lm'], 2)) +
                           ('' if v['garde'] else tr('mt_lm_ecartee')) for v in r['valeurs'])
        txt = tr('mt_lm_resultat', lm=_n(r['lm'], 2), liste=html.escape(liste_))
        for a in r['alertes']:
            txt += '<br>' + html.escape(tr(a))
        txt += '<br>' + html.escape(self._champs_visibles_texte())
        self.l_lmc.setText(txt)
        self.s_lm.setValue(round(r['lm'], 2))

    def _champs_visibles_texte(self) -> str:
        """Champs LM à plus de 40° au début de l'intervalle de réduction (sinon maintenant)."""
        try:
            s = self.site()
            t = lire_instant(self.e_rdeb.text(), self.c_locale.isChecked()) if self.e_rdeb.text().strip() else \
                D.datetime.now(UTC)
        except K.CoordonneeIllisible:
            return ''
        v = M.champs_lm_a(s, t, self.s_lm.value())
        if not v:
            return tr('mt_lm_aucun_visible', h=self._t(t, '%d/%m %H:%M'))
        return tr('mt_lm_visibles', h=self._t(t, '%d/%m %H:%M'),
                  liste=', '.join('%d (%s°)' % (n, _n(h, 0)) for n, h in v))

    # ------------------------------------------------------------------ séance IMO
    def _remplir_seance(self):
        _remplir(self.t_seance, [(str(x.get('heure', '')), str(x.get('pause', '')), str(x.get('nuages', '')),
                                  str(x.get('lm', '')), str(x.get('comptes', '')), str(x.get('mags', '')))
                                 for x in self.seance])
        self.t_seance.scrollToBottom()

    def ajouter_repere(self):
        h = self.e_s['heure'].text().strip()
        try:
            if not re.fullmatch(r'\d{1,2}[:h]\d{2}', h) or int(re.split('[:h]', h)[0]) > 23:
                raise K.CoordonneeIllisible('mt_s_err_heure', texte=h)
            for cle in ('pause', 'nuages', 'lm'):
                t = self.e_s[cle].text().strip().replace(',', '.')
                if t:
                    float(t)
            lire_comptes(self.e_s['comptes'].text())
            lire_mags_seance(self.e_s['mags'].text())
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        except ValueError:
            return self._probleme(K.CoordonneeIllisible('mt_s_err_saisie', texte=self.e_s['lm'].text()))
        self.seance.append({'heure': h.replace('h', ':'), **{c: self.e_s[c].text().strip()
                                                             for c in ('pause', 'nuages', 'lm', 'comptes', 'mags')}})
        for c in ('heure', 'pause', 'nuages', 'comptes', 'mags'):
            self.e_s[c].clear()
        self._remplir_seance()
        memoire.memoire().signaler()
        self.l_etat.setText('')

    def retirer_repere(self):
        if self.seance:
            self.seance.pop()
            self._remplir_seance()
            memoire.memoire().signaler()

    def vider_seance(self):
        self.seance = []
        self._remplir_seance()
        self.d_seance.clear()
        self.b_s_csv.setEnabled(False)
        memoire.memoire().signaler()

    def reperes(self):
        """Les repères de la séance en instants UTC : la date est celle de la nuit (onglet « Une nuit ») ; une heure
        avant midi appartient au lendemain matin."""
        jour = lire_date(self.e_nuit.text())
        out = []
        for x in self.seance:
            hh, mm = (int(v) for v in x['heure'].split(':'))
            j = jour + D.timedelta(days=1 if hh < 12 else 0)
            t = D.datetime(j.year, j.month, j.day, hh, mm)
            t = t.astimezone() if self.c_locale.isChecked() else t.replace(tzinfo=UTC)
            f = lambda c: float(x[c].replace(',', '.')) if x.get(c) else None
            out.append(M.Repere(t.astimezone(UTC), f('pause') or 0.0, f('nuages') or 0.0, f('lm'),
                                lire_comptes(x.get('comptes', '')), lire_mags_seance(x.get('mags', ''))))
        return out

    def calculer_seance(self):
        try:
            s = self.site()
            R_ = self.reperes()
        except K.CoordonneeIllisible as ex:
            return self._probleme(ex)
        if len(R_) < 2:
            self.d_seance.setHtml('<p>%s</p>' % html.escape(tr('mt_s_peu')))
            return
        codes = []
        for r in R_:
            codes += [c for c in r.comptes if c not in codes]
        principal = self.c_pluie.currentData() or next((c for c in codes if c != 'SPO'), None)
        codes = [c for c in codes if c in {p.code for p in M.pluies()} or c == 'SPO']
        if principal and principal not in codes:
            codes.insert(0, principal)
        codes.sort(key=lambda c: (c == 'SPO', c != principal))
        self.seance_codes = codes
        self.intervalles = M.seance_imo(s, R_, codes, principal, self.blocs or None)
        e = html.escape
        cols = tr('mt_s_col_intervalles').split(';')
        L = ['<table border="1" cellspacing="0" cellpadding="3"><tr>' + ''.join('<th>%s</th>' % e(c) for c in cols) +
             '</tr>']
        for x in self.intervalles:
            pr = x['pluies'].get(principal) if principal else None
            al = [tr(a) for a in x['alertes']]
            al += [tr('mt_s_alerte_mags') + ' (%s)' % c for c, y in x['pluies'].items() if not y['mags_ok']]
            ch = '%d°, %+d°' % (round(x['champ'][0] / 10) * 10 % 360, round(x['champ'][1] / 10) * 10) if x['champ'] else '—'
            L.append('<tr><td>%s–%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                     '<td>%s</td></tr>' % (
                         x['debut'].strftime('%H:%M'), x['fin'].strftime('%H:%M'), _n(x['t_eff'], 3), _n(x['f'], 2),
                         _n(x['lm'], 2), ch, ' '.join('%s %d' % (c, y['n']) for c, y in x['pluies'].items()),
                         _n(pr['h'], 0) + '°' if pr and pr['h'] is not None else '—',
                         ((_n(pr['zhr'], 0) + ' ± ' + _n(pr['err'], 0)) if pr and pr['zhr'] is not None and pr['err']
                          else '—') + ('<br><b>%s</b>' % e(' ; '.join(al)) if al else '')))
        L.append('</table><p><small>%s</small></p>' % e(tr('mt_s_regle')))
        self.d_seance.setHtml('\n'.join(L))
        self.b_s_csv.setEnabled(bool(self.intervalles))

    def exporter_seance(self):
        if not self.intervalles:
            return
        ch, _ = fichiers.choisir_enregistrement(self, tr('mt_s_exporter'), 'seance_imo.csv', 'CSV (*.csv)')
        if ch:
            with open(ch, 'w', encoding='utf-8-sig', newline='') as fh:
                fh.write(M.texte_imo(self.site(), self.intervalles, self.seance_codes, self.e_obs.text().strip()))
            self.l_etat.setText(tr('mt_exporte', chemin=ch))

    def aide_html(self) -> str:
        return tr('mt_aide_html')


_ = (QColor, QPen)

"""Simulation numérique : pas de temps et stabilité.  Deux montages : (1) une orbite de Kepler ou un oscillateur intégrés
à pas fixe par Euler explicite, Euler symplectique, saute-mouton (leapfrog) et Runge-Kutta 4 : trajectoires comparées à
la solution exacte, dérive de l'énergie au fil du temps, erreur après une période selon le pas (pentes 1, 2 et 4),
instabilité de l'oscillateur au-delà de h = 2 ; (2) l'advection d'un profil sur une grille périodique : schémas décentré
amont, Lax-Friedrichs, Lax-Wendroff et centré (FTCS), condition de Courant C = c Δt/Δx ≤ 1, facteur d'amplification
de von Neumann, coût d'une simulation selon la résolution (N⁴ en trois dimensions).  Calculs : ``simulation_num.py``."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF

from ....core.i18n import tr
from .. import dessin
from .. import simulation_num as S
from ..base import Animation, nombre
from ..graphe import Axes
from .microlentille import sci
from .spectrographe import axes_egales

MONTAGES = ('orbite', 'advection')
COULEURS = {'euler': 'accent3', 'symplectique': 'accent1', 'leapfrog': 'accent2', 'rk4': 'meridien'}
COULEURS_ADV = {'amont': 'accent1', 'lax_friedrichs': 'accent2', 'lax_wendroff': 'meridien', 'ftcs': 'accent3'}
DUREE = 10.0            # secondes réelles pour parcourir toute la simulation, à la vitesse ×1
ATTENTE = 0.1
TRAVERSEES = 1.0        # advection : l'onde fait un tour de la boîte
N_TRACE = 400           # points tracés au plus par courbe
DIMENSIONS = (1, 2, 3)
COULEURS_DIM = ('accent1', 'accent2', 'meridien')
INTERLIGNE = 17.0


def legende(p, x: float, y: float, texte: str, couleurs) -> None:
    """Légende empilée : une ligne par élément (séparés par « ; »), chacune dans la couleur de sa courbe ; tient
    dans un panneau étroit (téléphone)."""
    for i, (s, cle) in enumerate(zip(texte.split(tr('anim_numericalsim_sep')), couleurs)):
        dessin.texte(p, x, y + INTERLIGNE * i, s, cle, centre=False, fond=True)


def court(x: float) -> str:
    """|ΔE/E| ou une erreur, en notation scientifique lisible."""
    if not math.isfinite(x):
        return '∞'
    if x == 0.0:
        return '0'
    return sci(x, 1) if (x < 0.01 or x >= 1000.0) else nombre(x, 3)


class SimulationNum(Animation):
    ID = 'numericalsim'
    LECTURE_AU_DEPART = True

    def construire(self):
        self.montage = self.choix('montage', [('anim_numericalsim_m_' + k, k) for k in MONTAGES], 'orbite')
        self.systeme = self.choix('systeme', [('anim_numericalsim_s_' + k, k) for k in S.SYSTEMES], 'kepler')
        self.excentricite = self.curseur('excentricite', 0.0, 0.9, 0.5, dec=2)
        self.pas_n = self.curseur('pas', 2.0, 500.0, 40.0, dec=0, log=True)
        self.periodes = self.curseur('periodes', 1.0, 10.0, 3.0, dec=0)
        self.schema = self.choix('schema', [('anim_numericalsim_a_' + k, k) for k in S.SCHEMAS_ADV], 'lax_wendroff')
        self.profil = self.choix('profil', [('anim_numericalsim_p_' + k, k) for k in S.PROFILS], 'creneau')
        self.cases = self.curseur('cases', 20.0, 400.0, 100.0, dec=0, log=True)
        self.courant = self.curseur('courant', 0.1, 1.5, 0.8, dec=2)
        self.x = 0.0
        self._cle_orbite = None
        self._orbites = {}
        self._cle_grille = None
        self._grille = {}
        self._adv = None
        self.montage.currentIndexChanged.connect(self._reglages_utiles)
        self.systeme.currentIndexChanged.connect(self._reglages_utiles)
        self._reglages_utiles()

    def m(self) -> str:
        return self.montage.currentData()

    def _reglages_utiles(self, *_):
        o = self.m() == 'orbite'
        self.systeme._boite.setEnabled(o)
        self.excentricite.setEnabled(o and self.systeme.currentData() == 'kepler')
        self.pas_n.setEnabled(o)
        self.periodes.setEnabled(o)
        for w in (self.schema._boite, self.profil._boite):
            w.setEnabled(not o)
        self.cases.setEnabled(not o)
        self.courant.setEnabled(not o)

    def reglage_change(self):
        if hasattr(self, 'courant') and self.m() == 'advection':
            self.x = 0.0                         # un réglage change : la simulation repart du début
            self._adv = None
        super().reglage_change()

    def etat_initial(self):
        self.x = 0.0
        self._adv = None

    def avancer(self, dt):
        x = self.x + dt / DUREE
        if x > 1.0 + ATTENTE:
            x = 0.0
            self._adv = None
        self.x = x

    # ------------------------------------------------------------ orbite
    def n_pas(self) -> int:
        return int(round(self.pas_n.value()))

    def e(self) -> float:
        return self.excentricite.value() if self.systeme.currentData() == 'kepler' else 0.0

    def orbites(self) -> dict:
        cle = (self.systeme.currentData(), self.e(), self.n_pas(), int(round(self.periodes.value())))
        if cle != self._cle_orbite:
            sy, e, n, k = cle
            self._orbites = {}
            for sch in S.SCHEMAS:
                tr_ = S.integrer(sy, sch, e, n, k)
                self._orbites[sch] = (tr_, S.derive_energie(sy, tr_))
            self._cle_orbite = cle
        return self._orbites

    def grille(self) -> dict:
        cle = (self.systeme.currentData(), self.e())
        if cle != self._cle_grille:
            self._grille = {sch: [(n, S.erreur_une_periode(cle[0], sch, cle[1], n)) for n in S.N_GRILLE]
                            for sch in S.SCHEMAS}
            self._cle_grille = cle
        return self._grille

    def pas_courant(self) -> int:
        """Pas atteint par l'animation."""
        n_tot = int(math.ceil(self.n_pas() * round(self.periodes.value()) - 1e-9))
        return int(round(min(1.0, self.x) * n_tot))

    # ------------------------------------------------------------ advection
    def adv(self) -> S.Advection:
        n, c = int(round(self.cases.value())), self.courant.value()
        a = self._adv
        if a is None or (a.schema, a.profil, a.n, a.c) != (self.schema.currentData(), self.profil.currentData(), n, c):
            a = self._adv = S.Advection(self.schema.currentData(), self.profil.currentData(), n, c)
        cible = int(round(min(1.0, self.x) * S.pas_pour(n, c, TRAVERSEES)))
        if cible < a.k:
            a = self._adv = S.Advection(a.schema, a.profil, n, c)
        a.avancer_jusqua(cible)
        return a

    # ------------------------------------------------------------ valeurs
    def valeurs(self):
        return self._valeurs_orbite() if self.m() == 'orbite' else self._valeurs_advection()

    def _valeurs_orbite(self):
        sy = self.systeme.currentData()
        n = self.n_pas()
        h = S.DEUX_PI / n
        o = self.orbites()
        k = self.pas_courant()
        t = k * h
        derives, ecarts = [], []
        for sch in S.SCHEMAS:
            tr_, de = o[sch]
            nom = tr('anim_numericalsim_c_' + sch)
            if k < len(tr_):
                derives.append('%s %s' % (nom, court(de[k])))
                ecarts.append('%s %s' % (nom, court(S.ecart_position(sy, self.e(), tr_[k], t))))
            else:
                derives.append(tr('anim_numericalsim_parti', s=nom, k=len(tr_) - 1))
                ecarts.append(tr('anim_numericalsim_parti', s=nom, k=len(tr_) - 1))
        if sy == 'kepler':
            sys_txt = tr('anim_numericalsim_desc_kepler', e=nombre(self.e(), 2))
        else:
            sys_txt = tr('anim_numericalsim_desc_oscillateur')
        stab = tr('anim_numericalsim_sep').join('%s |λ| = %s' % (tr('anim_numericalsim_c_' + sch), nombre(S.rayon_spectral(sch, h), 6))
                         for sch in S.SCHEMAS)
        return [(tr('anim_numericalsim_v_systeme'), sys_txt),
                (tr('anim_numericalsim_v_pas'), tr('anim_numericalsim_pas_val', h=nombre(h, 4), n=n,
                                                   t=nombre(t / S.DEUX_PI, 2), k=k)),
                (tr('anim_numericalsim_v_derive'), tr('anim_numericalsim_sep').join(derives)),
                (tr('anim_numericalsim_v_ecart'), tr('anim_numericalsim_sep').join(ecarts)),
                (tr('anim_numericalsim_v_stabilite'), tr('anim_numericalsim_stabilite', s=stab) if sy == 'oscillateur'
                 else tr('anim_numericalsim_stabilite_kepler')),
                (tr('anim_numericalsim_v_ordres'), tr('anim_numericalsim_ordres')),
                (tr('anim_numericalsim_v_hypotheses'), tr('anim_numericalsim_hypotheses_orbite'))]

    def _valeurs_advection(self):
        a = self.adv()
        n, c = a.n, a.c
        g = S.amplification_max(a.schema, c)
        etat = 'anim_numericalsim_stable' if g <= 1.0 + 1e-12 else 'anim_numericalsim_instable'
        if a.explose is not None:
            ech = tr('anim_numericalsim_explose', k=a.explose)
        else:
            ech = tr('anim_numericalsim_erreur', e=court(a.erreur()), m=court(a.maximum()),
                     q=nombre(100.0 * a.masse() / a.masse0, 2))
        ops = n * S.pas_pour(n, c, TRAVERSEES)
        return [(tr('anim_numericalsim_v_grille'), tr('anim_numericalsim_grille', n=n, dx=nombre(1.0 / n, 4),
                                                      c=nombre(c, 2), dt=nombre(c / n, 5))),
                (tr('anim_numericalsim_v_schema'), tr('anim_numericalsim_desc_' + a.schema)),
                (tr('anim_numericalsim_v_amplification'), tr(etat, g=nombre(g, 4))),
                (tr('anim_numericalsim_v_temps'), tr('anim_numericalsim_temps', t=nombre(a.t, 3), k=a.k)),
                (tr('anim_numericalsim_v_resultat'), ech),
                (tr('anim_numericalsim_v_cout'), tr('anim_numericalsim_cout', o=nombre(ops, 0),
                                                    q=sci(float(n) ** 4, 1))),
                (tr('anim_numericalsim_v_cours'), tr('anim_numericalsim_cours',
                                                     g3=nombre(S.gain_resolution(1000.0, 3), 1),
                                                     g2=nombre(S.gain_resolution(1000.0, 2), 1),
                                                     g1=nombre(S.gain_resolution(1000.0, 1), 1))),
                (tr('anim_numericalsim_v_hypotheses'), tr('anim_numericalsim_hypotheses_advection'))]

    # ------------------------------------------------------------ dessin
    def dessiner(self, p, rect):
        z = dessin.zones_principale(rect, 2)
        if self.m() == 'orbite':
            titre = 'anim_numericalsim_t_orbite' if self.systeme.currentData() == 'kepler' else 'anim_numericalsim_t_phase'
            self._trajectoires(p, dessin.cadre(p, z[0], tr(titre)))
            self._energie(p, dessin.cadre(p, z[1], tr('anim_numericalsim_t_energie')))
            self._convergence(p, dessin.cadre(p, z[2], tr('anim_numericalsim_t_convergence')))
        else:
            self._profil(p, dessin.cadre(p, z[0], tr('anim_numericalsim_t_profil')))
            self._amplification(p, dessin.cadre(p, z[1], tr('anim_numericalsim_t_amplification')))
            self._cout(p, dessin.cadre(p, z[2], tr('anim_numericalsim_t_cout')))

    @staticmethod
    def _echantillon(pts: list, n_max: int = N_TRACE) -> list:
        if len(pts) <= n_max:
            return pts
        pas = len(pts) / n_max
        return [pts[int(i * pas)] for i in range(n_max)] + [pts[-1]]

    def _trajectoires(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        sy = self.systeme.currentData()
        e = self.e()
        if sy == 'kepler':
            ax = axes_egales(r, -1.0 - e - 0.35, 1.0 - e + 0.35, -1.25, 1.25, marges=(36, 8, 8, 26)).avec(p)
            ax.fond(p, 'x', 'y')
            ex = [S.exact(sy, e, S.DEUX_PI * k / 200.0) for k in range(201)]
            ax.courbe([(s[0], s[1]) for s in ex], 'doux', 1.2, 0.8, pointille=True)
            dessin.disque(p, ax.px(0.0), ax.py(0.0), 5.0, 'soleil')
            ix, iy = 0, 1
        else:
            ax = axes_egales(r, -1.8, 1.8, -1.8, 1.8, marges=(36, 8, 8, 26)).avec(p)
            ax.fond(p, 'x', 'v')
            ax.courbe([(math.cos(S.DEUX_PI * k / 200.0), -math.sin(S.DEUX_PI * k / 200.0)) for k in range(201)], 'doux',
                      1.2, 0.8, pointille=True)
            ix, iy = 0, 2
        o = self.orbites()
        k = self.pas_courant()
        for sch in S.SCHEMAS:
            tr_ = o[sch][0][:k + 1]
            ax.courbe(self._echantillon([(s[ix], s[iy]) for s in tr_]), COULEURS[sch], 1.5)
            s = tr_[-1]
            if abs(s[ix]) < 50 and abs(s[iy]) < 50:
                X, Y = ax.px(s[ix]), ax.py(s[iy])
                if ax.r.contains(QPointF(X, Y)):
                    dessin.disque(p, X, Y, 4.0, COULEURS[sch])
        s = S.exact(sy, e, S.DEUX_PI * k / self.n_pas())
        dessin.disque(p, ax.px(s[ix]), ax.py(s[iy]), 3.0, 'texte')
        legende(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_numericalsim_legende'),
                [COULEURS[s] for s in S.SCHEMAS] + ['doux'])

    def _energie(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        o = self.orbites()
        n = self.n_pas()
        k = self.pas_courant()
        tmax = max(1.0, round(self.periodes.value()))
        ax = Axes(r, 0.0, tmax, 1e-16, 1e2, ylog=True, marges=(46, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_numericalsim_axe_t'), tr('anim_numericalsim_axe_de'))
        for sch in S.SCHEMAS:
            de = o[sch][1][:k + 1]
            pts = [(i / n, max(v, 1e-17)) for i, v in enumerate(de)]
            ax.courbe(self._echantillon(pts), COULEURS[sch], 1.5)
        ax.verticale(k / n, 'doux', 1.0)

    def _convergence(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        g = self.grille()
        ax = Axes(r, 3.0, 3000.0, 1e-12, 1e2, xlog=True, ylog=True, marges=(46, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_numericalsim_axe_n'), tr('anim_numericalsim_axe_erreur'))
        for sch in S.SCHEMAS:
            pts = [(n, min(err, 1e3)) for n, err in g[sch] if math.isfinite(err) and err > 0]
            ax.courbe(pts, COULEURS[sch], 1.6)
            ax.points(pts, COULEURS[sch], 2.2, 1.0)
        ax.verticale(self.n_pas(), 'texte', 1.0)
        dessin.texte(p, ax.r.left() + 6, ax.r.bottom() - 10, tr('anim_numericalsim_legende_pentes'), 'texte',
                     centre=False, fond=True)

    def _profil(self, p, r):
        if r.width() < 80 or r.height() < 70:
            return
        a = self.adv()
        ax = Axes(r, 0.0, 1.0, -0.6, 1.6, marges=(40, 8, 10, 30)).avec(p)
        ax.fond(p, 'x', 'u')
        ex = a.exacte()
        ax.courbe(list(zip(a.x.tolist(), ex.tolist())), 'doux', 1.4, 0.9, pointille=True)
        if a.explose is None:
            ax.courbe(list(zip(a.x.tolist(), a.u.tolist())), COULEURS_ADV[a.schema], 2.0)
            ax.points(list(zip(a.x.tolist(), a.u.tolist())) if a.n <= 120 else [], COULEURS_ADV[a.schema], 1.8, 0.9)
        else:
            dessin.texte(p, ax.r.center().x(), ax.r.center().y(), tr('anim_numericalsim_explose', k=a.explose),
                         'accent3', fond=True)
        dessin.texte(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_numericalsim_legende_profil', t=nombre(a.t, 2)),
                     'texte', centre=False, fond=True)

    def _amplification(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        sch, c = self.schema.currentData(), self.courant.value()
        gm = S.amplification_max(sch, c)
        ax = Axes(r, 0.0, math.pi, 0.0, max(1.3, min(3.0, 1.1 * gm)), marges=(40, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_numericalsim_axe_theta'), '|g|')
        ax.horizontale(1.0, 'texte', 1.0, pointille=True)
        for s in S.SCHEMAS_ADV:
            pts = [(math.pi * k / 180.0, S.amplification(s, c, math.pi * k / 180.0)) for k in range(181)]
            ax.courbe(pts, COULEURS_ADV[s], 2.2 if s == sch else 1.0, 1.0 if s == sch else 0.45)
        legende(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_numericalsim_legende_g', c=nombre(c, 2)),
                ['texte'] + [COULEURS_ADV[s] for s in S.SCHEMAS_ADV])

    def _cout(self, p, r):
        if r.width() < 80 or r.height() < 60:
            return
        n = self.cases.value()
        ax = Axes(r, 10.0, 10000.0, 1e-6, 1e12, xlog=True, ylog=True, marges=(46, 8, 10, 30)).avec(p)
        ax.fond(p, tr('anim_numericalsim_axe_cases'), tr('anim_numericalsim_axe_cout'))
        for d, cle in zip(DIMENSIONS, COULEURS_DIM):
            pts = [(10.0 ** (1 + 3 * k / 60.0), S.cout_relatif(10.0 ** (1 + 3 * k / 60.0) / 100.0, d)) for k in range(61)]
            ax.courbe(pts, cle, 1.8)
        ax.verticale(n, 'texte', 1.0)
        legende(p, ax.r.left() + 6, ax.r.top() + 12, tr('anim_numericalsim_legende_cout'), COULEURS_DIM)

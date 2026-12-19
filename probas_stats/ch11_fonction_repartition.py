"""Chapitre 11 : fonction de répartition d'une variable discrète (exercices 3.1.6 et 3.1.7)."""
from common import *
from proba import *

PIED = -1.2  # ordonnée écran de F = 0
HAUT = 3.0  # hauteur écran de F = 1
X_GAUCHE, X_DROITE = -6.3, 3.9  # étendue écran de l'axe des abscisses


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def repere(xmin, xmax):
    """Fonctions de conversion (x, F) → écran pour une zone [xmin, xmax]."""
    kx = (X_DROITE - X_GAUCHE) / (xmax - xmin)

    def fx(x):
        return X_GAUCHE + (x - xmin) * kx

    def fy(h):
        return PIED + HAUT * h

    return fx, fy


def axes_f(fx, fy, xmin, xmax):
    """Axes (abscisses, ordonnées) et lettre F."""
    axe_x = Line([fx(xmin) - 0.1, fy(0), 0], [fx(xmax) + 0.1, fy(0), 0], color=GRIS, stroke_width=3)
    axe_y = Line([fx(xmin), fy(0) - 0.1, 0], [fx(xmin), fy(1.08), 0], color=GRIS, stroke_width=3)
    nom = Tex(r"$F$", font_size=34, color=GRIS).move_to([fx(xmin) + 0.35, fy(1.08), 0])
    return VGroup(axe_x, axe_y, nom)


def escalier(fx, fy, marches, xmin, xmax, couleur=BLEU):
    """Escalier : `marches` = liste de (début, fin, hauteur), début/fin = None pour ±∞.

    Chaque marche : trait, point plein à gauche (inclus), point creux à droite (exclu).
    """
    morceaux = []
    for debut, fin, h in marches:
        x1 = fx(xmin if debut is None else debut)
        x2 = fx(xmax if fin is None else fin)
        y = fy(h)
        trait = Line([x1, y, 0], [x2, y, 0], color=couleur, stroke_width=6)
        plein = Dot([x1, y, 0], radius=0.09, color=couleur)
        creux = Circle(radius=0.09, stroke_color=couleur, stroke_width=3, fill_color=FOND, fill_opacity=1).move_to([x2, y, 0])
        if debut is None:
            plein.set_opacity(0)
        if fin is None:
            creux.set_opacity(0).set_stroke(opacity=0)
        morceaux.append(VGroup(trait, plein, creux))
        morceaux[-1].set_z_index(4)
    return VGroup(*morceaux)


def graduations_y(fx, fy, xmin, valeurs):
    """Étiquettes (Tex) de l'axe des ordonnées : liste de (hauteur, code LaTeX)."""
    return VGroup(*[Tex(t, font_size=28, color=GRIS).move_to([fx(xmin) - 0.42, fy(h), 0]) for h, t in valeurs])


def graduations_x(fx, fy, valeurs):
    return VGroup(*[Tex(t, font_size=28, color=GRIS).move_to([fx(x), fy(0) - 0.35, 0]) for x, t in valeurs])


def marqueur(fx, fy, xmin, x, h, couleur=ACCENT):
    """Pointillés : de l'axe des abscisses jusqu'à la courbe, puis jusqu'à l'axe des ordonnées."""
    vertical = DashedLine([fx(x), fy(0), 0], [fx(x), fy(h), 0], color=couleur, stroke_width=3)
    horizontal = DashedLine([fx(x), fy(h), 0], [fx(xmin), fy(h), 0], color=couleur, stroke_width=3)
    point = Dot([fx(x), fy(h), 0], radius=0.07, color=couleur)
    return VGroup(vertical, horizontal, point)


class Chapitre11(SceneProbas):
    def construct(self):
        titre = self.intro("Fonction de répartition", 11)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "Fonction de répartition (f.d.r.)",
            ACCENT,
            [
                tex(r"$F(x)=P(X\le x)$", 48),
                tex(r"$P(a<X\le b)=F(b)-F(a)$", 44),
            ],
            [
                texte("F cumule les probabilités jusqu'au point x", 26, ["cumule"]),
                texte("Pour un intervalle, on soustrait deux valeurs de F", 26, ["soustrait"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Les quatre propriétés",
            VERT,
            [
                tex(r"\textbf{1.} $\displaystyle\lim_{x\to-\infty}F(x)=0$\qquad\textbf{2.} $\displaystyle\lim_{x\to+\infty}F(x)=1$", 38, {r"\textbf{1.}": VERT, r"\textbf{2.}": VERT}),
                tex(r"\textbf{3.} $F$ est croissante\qquad\textbf{4.} $F$ est continue à droite", 38, {r"\textbf{3.}": VERT, r"\textbf{4.}": VERT}),
                tex(r"$P(X=x)=F(x)-F(x^-)$", 44, {r"F(x)-F(x^-)": ACCENT}),
            ],
            [texte("Variable discrète : F est un escalier, le saut en x vaut P(X = x)", 26, ["escalier", "saut"])],
        )

        # ── Démonstration 1 : f.d.r. donnée par morceaux (exercice 3.1.6) ──────────────
        xmin, xmax = -8, 14
        fx, fy = repere(xmin, xmax)
        axes = axes_f(fx, fy, xmin, xmax)
        ticks_x = graduations_x(fx, fy, [(-5, r"$-5$"), (0, r"$0$"), (5, r"$5$"), (9, r"$9$"), (11, r"$11$")])
        ticks_y = graduations_y(fx, fy, xmin, [(0, r"$0$"), (1 / 9, r"$\frac19$"), (1 / 3, r"$\frac13$"), (2 / 3, r"$\frac23$"), (1, r"$1$")])
        legende = self.legende("Une variable discrète X est donnée par sa f.d.r., définie par morceaux", ["f.d.r.", "morceaux"])
        self.dezoom(carte, Create(axes), FadeIn(ticks_x), FadeIn(ticks_y), FadeIn(legende))
        self.wait(2.0)

        marches = [(None, -5, 0), (-5, 5, 1 / 9), (5, 9, 1 / 3), (9, 11, 2 / 3), (11, None, 1)]
        morceaux = escalier(fx, fy, marches, xmin, xmax)
        textes = [
            r"$F(x)=0$ si $x<-5$",
            r"$F(x)=\dfrac{1}{9}$ si $-5\le x<5$",
            r"$F(x)=\dfrac{1}{3}$ si $5\le x<9$",
            r"$F(x)=\dfrac{2}{3}$ si $9\le x<11$",
            r"$F(x)=1$ si $x\ge 11$",
        ]
        detail = None
        for morceau, t in zip(morceaux, textes):
            detail = self.detail(detail, tex(t, 42))
            self.play(Create(morceau[0]), run_time=1.5)
            self.play(FadeIn(morceau[1]), FadeIn(morceau[2]), run_time=0.6)
            self.wait(2.0)
        legende = self.changer(legende, self.legende("Plein : la valeur est incluse (F continue à droite). Creux : exclue", ["Plein", "Creux"]))
        self.wait(4.0)

        # sauts → loi
        legende = self.changer(legende, self.legende("Chaque saut de F est la probabilité de la valeur où il a lieu", ["saut"]))
        sauts = [(-5, 0, 1 / 9, r"$P(X=-5)=\dfrac{1}{9}-0=\dfrac{1}{9}$", r"$P(X=-5)=\dfrac{1}{9}$"),
                 (5, 1 / 9, 1 / 3, r"$P(X=5)=\dfrac{1}{3}-\dfrac{1}{9}=\dfrac{2}{9}$", r"$P(X=5)=\dfrac{2}{9}$"),
                 (9, 1 / 3, 2 / 3, r"$P(X=9)=\dfrac{2}{3}-\dfrac{1}{3}=\dfrac{1}{3}$", r"$P(X=9)=\dfrac{1}{3}$"),
                 (11, 2 / 3, 1, r"$P(X=11)=1-\dfrac{2}{3}=\dfrac{1}{3}$", r"$P(X=11)=\dfrac{1}{3}$")]
        entete = Text("loi de X", font_size=26, weight=BOLD, color=ACCENT).move_to([5.5, 2.25, 0])
        self.play(FadeIn(entete))
        colonne = []
        for k, (x, bas, haut, calcul, ligne) in enumerate(sauts):
            saut = Line([fx(x), fy(bas), 0], [fx(x), fy(haut), 0], color=ACCENT, stroke_width=6)
            saut.set_z_index(5)
            detail = self.detail(detail, tex(calcul, 42, {r"\dfrac{1}{9}": ACCENT}))
            self.play(Create(saut), run_time=1.0)
            t = Tex(ligne, font_size=28).move_to([5.5, 1.5 - k * 0.85, 0])
            self.play(FadeIn(t, shift=LEFT * 0.2))
            colonne.append(t)
            self.wait(3.0)
        detail = self.detail(detail, tex(r"$\dfrac{1}{9}+\dfrac{2}{9}+\dfrac{3}{9}+\dfrac{3}{9}=1$", 44))
        self.wait(4.0)

        # questions
        legende = self.changer(legende, self.legende("P(X ≤ 13/2) : on lit F au point 13/2 = 6,5", ["P(X ≤ 13/2)"]))
        m1 = marqueur(fx, fy, xmin, 6.5, 1 / 3)
        self.play(Create(m1[0]), run_time=1.0)
        self.play(Create(m1[1]), FadeIn(m1[2]), run_time=1.0)
        detail = self.detail(detail, tex(r"$P\left(X\le\dfrac{13}{2}\right)=F\left(\dfrac{13}{2}\right)=\dfrac{1}{3}$", 42, {r"\dfrac{1}{3}": ACCENT}))
        self.wait(5.0)
        self.play(FadeOut(m1))

        legende = self.changer(legende, self.legende("P(X > 3/2) : le contraire de « X ≤ 3/2 »", ["P(X > 3/2)"]))
        m2 = marqueur(fx, fy, xmin, 1.5, 1 / 9)
        self.play(Create(m2[0]), run_time=1.0)
        self.play(Create(m2[1]), FadeIn(m2[2]), run_time=1.0)
        detail = self.detail(detail, tex(r"$P\left(X>\dfrac{3}{2}\right)=1-F\left(\dfrac{3}{2}\right)=1-\dfrac{1}{9}=\dfrac{8}{9}$", 40, {r"\dfrac{8}{9}": ACCENT}))
        self.wait(5.0)
        self.play(FadeOut(m2))

        legende = self.changer(legende, self.legende("Espérance : chaque valeur pèse autant que sa probabilité", ["Espérance"]))
        detail = self.detail(detail, tex(r"$E(X)=-5\times\dfrac{1}{9}+5\times\dfrac{2}{9}+9\times\dfrac{1}{3}+11\times\dfrac{1}{3}$", 38))
        self.wait(5.0)
        detail = self.detail(detail, tex(r"$E(X)=\dfrac{-5+10}{9}+\dfrac{20}{3}=\dfrac{65}{9}\approx 7{,}22$", 42, {r"7{,}22": ACCENT}))
        self.wait(6.0)
        self.vider(titre)

        # ── Démonstration 2 : conditions sur a, b, c, d (exercice 3.1.7) ───────────────
        self.parametres(titre)

        # ── À retenir ──────────────────────────────────────────────────────
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"$F(x)=P(X\le x)$", 44),
                tex(r"$P(X=x)=F(x)-F(x^-)$", 44),
            ],
            [
                texte("Loi et f.d.r. contiennent la même information", 26, ["la même information"]),
                texte("De la loi à F : on additionne. De F à la loi : on prend les sauts", 26, ["additionne", "sauts"]),
                texte("« ≤ » inclut la marche qui commence au point lui-même", 26, ["inclut"]),
            ],
        )
        self.fin()

    def parametres(self, titre):
        xmin, xmax = -1.5, 3.5
        fx, fy = repere(xmin, xmax)
        axes = axes_f(fx, fy, xmin, xmax)
        ticks_x = graduations_x(fx, fy, [(0, r"$0$"), (1, r"$1$"), (2, r"$2$")])

        def marches(a, b, c2, d):
            return [(None, 0, a), (0, 1, b), (1, 2, c2), (2, None, d)]

        def etiquettes(h, textes):
            """Étiquettes au-dessus de chaque marche (milieu de la marche)."""
            milieux = [-0.75, 0.5, 1.5, 2.75]
            groupe = VGroup()
            for m, hh, t in zip(milieux, h, textes):
                groupe.add(Tex(t, font_size=32, color=ACCENT).move_to([fx(m), fy(hh) + 0.35, 0]))
            return groupe

        h0 = [0.12, 0.3, 0.62, 0.9]  # hauteurs provisoires (inconnues)
        esc = escalier(fx, fy, marches(*h0), xmin, xmax)
        noms = etiquettes(h0, [r"$a$", r"$b$", r"$2b+c$", r"$d$"])
        legende = self.legende("Une f.d.r. discrète est un escalier : a, b, 2b + c et d sont les hauteurs des marches", ["escalier"])
        detail = self.detail(None, tex(r"$F(t)=a$ si $t<0$ ;\ $b$ si $0\le t<1$ ;\ $2b+c$ si $1\le t<2$ ;\ $d$ si $t\ge 2$", 36))
        self.play(Create(axes), FadeIn(ticks_x), FadeIn(legende))
        self.play(LaggedStart(*[FadeIn(m) for m in esc], lag_ratio=0.4), FadeIn(noms), run_time=3)
        self.wait(5.0)

        # Question 1 : conditions
        legende = self.changer(legende, self.legende("Question 1 : à quelles conditions est-ce une f.d.r. ? On applique les propriétés", ["f.d.r."]))
        h1 = [0, 0.3, 0.62, 0.9]
        self.play(Transform(esc, escalier(fx, fy, marches(*h1), xmin, xmax)),
                  Transform(noms, etiquettes(h1, [r"$a=0$", r"$b$", r"$2b+c$", r"$d$"])), run_time=2)
        detail = self.detail(detail, tex(r"limite $0$ à gauche : $a=0$", 44, {r"a=0": ACCENT}))
        self.wait(4.0)
        h2 = [0, 0.3, 0.62, 1]
        self.play(Transform(esc, escalier(fx, fy, marches(*h2), xmin, xmax)),
                  Transform(noms, etiquettes(h2, [r"$a=0$", r"$b$", r"$2b+c$", r"$d=1$"])), run_time=2)
        detail = self.detail(detail, tex(r"limite $1$ à droite : $d=1$", 44, {r"d=1": ACCENT}))
        self.wait(4.0)
        detail = self.detail(detail, tex(r"$F$ croissante : $0\le b\le 2b+c\le 1$", 44, {r"0\le b\le 2b+c\le 1": ACCENT}))
        self.wait(5.0)

        # Question 2 : lire des probabilités
        legende = self.changer(legende, self.legende("Question 2 : on lit des probabilités sur l'escalier, avec P(u < X ≤ v) = F(v) − F(u)", ["P(u < X ≤ v) = F(v) − F(u)"]))
        m3 = marqueur(fx, fy, xmin, 3, 1)
        self.play(Create(m3[0]), run_time=0.8)
        self.play(Create(m3[1]), FadeIn(m3[2]), run_time=0.8)
        detail = self.detail(detail, tex(r"$P(X\le 3)=F(3)=d=1$", 44, {r"d=1": ACCENT}))
        self.wait(4.0)
        self.play(FadeOut(m3))

        legende = self.changer(legende, self.legende("Attention : F(1) = 2b + c, car la marche [1, 2[ commence en 1 (le point plein)", ["F(1) = 2b + c"]))
        m4 = marqueur(fx, fy, xmin, 1, 0.62)
        self.play(Create(m4[0]), run_time=0.8)
        self.play(Create(m4[1]), FadeIn(m4[2]), run_time=0.8)
        detail = self.detail(detail, tex(r"$P(X>1)=1-F(1)=1-(2b+c)$", 44, {r"1-(2b+c)": ACCENT}))
        self.wait(5.0)
        self.play(FadeOut(m4))

        legende = self.changer(legende, self.legende("P(0,5 < X ≤ 1) : la valeur X = 1 est incluse, X = 0 est hors de l'intervalle", ["P(0,5 < X ≤ 1)"]))
        m5 = marqueur(fx, fy, xmin, 0.5, 0.3)
        m6 = marqueur(fx, fy, xmin, 1, 0.62)
        self.play(Create(m5), Create(m6), run_time=1.5)
        detail = self.detail(detail, tex(r"$P(0{,}5<X\le 1)=F(1)-F(0{,}5)=(2b+c)-b=b+c$", 42, {r"b+c": ACCENT}))
        self.wait(5.0)
        self.play(FadeOut(m5), FadeOut(m6))

        # Question 3 : trouver b et c
        legende = self.changer(legende, self.legende("Question 3 : avec P(X > 1) = 0,3 et P(0,5 < X ≤ 1) = 0,6, deux équations, deux inconnues", ["P(X > 1) = 0,3", "P(0,5 < X ≤ 1) = 0,6"]))
        detail = self.detail(detail, tex(r"$\begin{cases}1-(2b+c)=0{,}3\\ b+c=0{,}6\end{cases}\iff\begin{cases}2b+c=0{,}7\\ b+c=0{,}6\end{cases}$", 38))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("On soustrait les deux lignes : (2b + c) − (b + c) = 0,7 − 0,6", ["On soustrait"]))
        detail = self.detail(detail, tex(r"$b=0{,}7-0{,}6=0{,}1\qquad c=0{,}6-b=0{,}5$", 44, {r"0{,}1": ACCENT, r"0{,}5": ACCENT}))
        h3 = [0, 0.1, 0.7, 1]
        ticks_y = graduations_y(fx, fy, xmin, [(0, r"$0$"), (0.1, r"$0{,}1$"), (0.7, r"$0{,}7$"), (1, r"$1$")])
        self.play(Transform(esc, escalier(fx, fy, marches(*h3), xmin, xmax)),
                  Transform(noms, etiquettes(h3, [r"$a=0$", r"$b=0{,}1$", r"$2b+c=0{,}7$", r"$d=1$"])), FadeIn(ticks_y), run_time=2.5)
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Vérification : l'escalier monte bien, 0 → 0,1 → 0,7 → 1", ["0 → 0,1 → 0,7 → 1"]))
        self.wait(4.0)

        # Question 4 : loi, espérance, variance
        legende = self.changer(legende, self.legende("Question 4 : la loi se lit sur les sauts de l'escalier", ["sauts"]))
        saut_defs = [(0, 0, 0.1, r"$P(X=0)=0{,}1$"), (1, 0.1, 0.7, r"$P(X=1)=0{,}6$"), (2, 0.7, 1, r"$P(X=2)=0{,}3$")]
        entete = Text("loi de X", font_size=26, weight=BOLD, color=ACCENT).move_to([5.5, 2.25, 0])
        self.play(FadeIn(entete))
        for k, (x, bas, haut, ligne) in enumerate(saut_defs):
            saut = Line([fx(x), fy(bas), 0], [fx(x), fy(haut), 0], color=ACCENT, stroke_width=6)
            saut.set_z_index(5)
            self.play(Create(saut), run_time=1.0)
            self.play(FadeIn(Tex(ligne, font_size=28).move_to([5.5, 1.5 - k * 0.8, 0]), shift=LEFT * 0.2))
            self.wait(2.0)
        detail = self.detail(detail, tex(r"$0{,}1+0{,}6+0{,}3=1$", 44))
        self.wait(3.0)
        detail = self.detail(detail, tex(r"$E(X)=0\times 0{,}1+1\times 0{,}6+2\times 0{,}3=1{,}2$", 42, {r"1{,}2": ACCENT}))
        self.wait(5.0)
        detail = self.detail(detail, tex(r"$E(X^2)=0+1\times 0{,}6+4\times 0{,}3=1{,}8$", 42, {r"1{,}8": ACCENT}))
        self.wait(4.0)
        detail = self.detail(detail, tex(r"$V(X)=E(X^2)-E(X)^2=1{,}8-1{,}44=0{,}36$", 42, {r"0{,}36": ACCENT}))
        self.wait(6.0)
        self.vider(titre)

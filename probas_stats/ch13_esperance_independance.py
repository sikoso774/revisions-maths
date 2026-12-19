"""Chapitre 13 : espérance, variance, indépendance (exercice 3.1.5 : deux dés, X = rouge − noir, Y = rouge)."""
from common import *
from proba import *

CENTRE_GRILLE, C = np.array([-4.4, 0.5, 0.0]), 0.55
COULEURS = color_gradient([VIOLET, VERT, BLEU], 11)  # X = −5 … 5


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def pos_case(i, j):
    """Case (i, j) : i = dé rouge (ligne), j = dé noir (colonne), de 1 à 6."""
    return CENTRE_GRILLE + np.array([(j - 3.5) * C, (3.5 - i) * C, 0])


def grille():
    """Grille 6 × 6 : chaque case affiche X = rouge − noir. Renvoie (groupe, carrés, nombres, repères)."""
    carres, nombres = {}, {}
    for i in range(1, 7):
        for j in range(1, 7):
            x = i - j
            carres[(i, j)] = Square(C, stroke_color=COULEURS[x + 5], stroke_width=2,
                                    fill_color=teinte(COULEURS[x + 5], 0.45), fill_opacity=1).move_to(pos_case(i, j))
            nombres[(i, j)] = Text(str(x), font_size=22, weight=BOLD, color=BLANC).move_to(pos_case(i, j))
    reperes = VGroup(
        *[Text(str(k), font_size=22, color=GRIS).move_to(pos_case(1, k) + UP * 0.48) for k in range(1, 7)],
        *[Text(str(k), font_size=22, color=GRIS).move_to(pos_case(k, 1) + LEFT * 0.48) for k in range(1, 7)],
    )
    entetes = VGroup(
        Text("noir", font_size=22, color=GRIS).move_to(pos_case(1, 3.5) + UP * 0.85),
        Text("rouge", font_size=22, color=GRIS).rotate(PI / 2).move_to(pos_case(3.5, 1) + LEFT * 0.9),
    )
    groupe = VGroup(*carres.values(), *nombres.values(), reperes, entetes)
    return groupe, carres, nombres, reperes


class Chapitre13(SceneProbas):
    def construct(self):
        titre = self.intro("Espérance, variance, indépendance", 13)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "Espérance et variance",
            ACCENT,
            [
                tex(r"$E(aX+b)=a\,E(X)+b\qquad E(X+Y)=E(X)+E(Y)$", 38),
                tex(r"$V(X)=E(X^2)-E(X)^2\qquad V(aX+b)=a^2\,V(X)$", 38),
            ],
            [
                texte("L'espérance est linéaire : toujours, sans condition sur X et Y", 26, ["linéaire", "toujours"]),
                texte("La variance mesure la dispersion ; ajouter une constante ne la change pas", 26, ["dispersion"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Covariance et indépendance",
            VERT,
            [
                tex(r"$\mathrm{cov}(X,Y)=E(XY)-E(X)E(Y)$", 40),
                tex(r"$V(X+Y)=V(X)+V(Y)+2\,\mathrm{cov}(X,Y)$", 40),
                tex(r"$X\perp\!\!\!\perp Y\iff P(X=x,\,Y=y)=P(X=x)\,P(Y=y)\ \ \forall x,\forall y$", 34),
            ],
            [texte("Si X et Y sont indépendantes : cov = 0, donc V(X + Y) = V(X) + V(Y)", 26, ["indépendantes", "cov = 0"])],
        )

        # ── Démonstration 1 : loi de X = R − N (exercice 3.1.5) ─────────────────────
        legende = self.legende("Deux dés : R (rouge) et N (noir). On pose X = R − N et Y = R", ["X = R − N", "Y = R"])
        g, carres, nombres, reperes = grille()
        self.dezoom(carte, FadeIn(legende), LaggedStart(*[FadeIn(m, scale=0.7) for m in g], lag_ratio=0.01))
        self.wait(2.0)
        legende = self.changer(legende, self.legende("Chaque case affiche la valeur de X = R − N. Les 36 cases sont équiprobables", ["X = R − N"]))
        self.wait(3.0)

        base_y, cote, x0, pas_x = -1.2, 0.5, -1.3, 0.62
        legende = self.changer(legende, self.legende("On regroupe les cases qui ont la même valeur de X : X prend ses valeurs de −5 à 5", ["même valeur de X"]))
        deplacements, compteur = [], {k: 0 for k in range(-5, 6)}
        empilees = {k: [] for k in range(-5, 6)}
        for i in range(1, 7):
            for j in range(1, 7):
                k = i - j
                n = compteur[k]
                compteur[k] += 1
                cible = Square(cote, stroke_color=COULEURS[k + 5], stroke_width=2,
                               fill_color=teinte(COULEURS[k + 5], 0.45), fill_opacity=1)
                cible.move_to([x0 + (k + 5) * pas_x, base_y + cote / 2 + n * (cote + 0.02), 0])
                deplacements.append(ReplacementTransform(carres[(i, j)].copy(), cible))
                empilees[k].append(cible)
        etiquettes_k = VGroup(*[Text(str(k), font_size=22, weight=BOLD, color=COULEURS[k + 5]).move_to([x0 + (k + 5) * pas_x, base_y - 0.3, 0])
                                 for k in range(-5, 6)])
        self.play(LaggedStart(*deplacements, lag_ratio=0.04), FadeIn(etiquettes_k, shift=UP * 0.1),
                  *[m.animate.set_opacity(0.0) for m in nombres.values()], run_time=5)
        self.wait(2.0)
        effectifs = VGroup(*[Tex(f"${6 - abs(k)}$", font_size=30, color=ACCENT).move_to([x0 + (k + 5) * pas_x, base_y + (6 - abs(k)) * (cote + 0.02) + 0.25, 0])
                              for k in range(-5, 6)])
        self.play(FadeIn(effectifs, lag_ratio=0.1), run_time=2)
        detail = self.detail(None, tex(r"$P(X=k)=\dfrac{6-|k|}{36}\qquad k=-5,\dots,5$", 44))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Espérance : par linéarité, E(X) = E(R) − E(N) = 3,5 − 3,5. La loi est symétrique", ["linéarité"]))
        detail = self.detail(detail, tex(r"$E(X)=E(R)-E(N)=\dfrac{7}{2}-\dfrac{7}{2}=0$", 44, {r"=0": ACCENT}))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Variance : on la calcule avec la loi de X, puis on vérifie par la formule de la somme", ["Variance"]))
        detail = self.detail(detail, tex(r"$E(X^2)=2\cdot\dfrac{25\cdot 1+16\cdot 2+9\cdot 3+4\cdot 4+1\cdot 5}{36}=\dfrac{210}{36}=\dfrac{35}{6}=V(X)$", 34, {r"\dfrac{35}{6}": ACCENT}))
        self.wait(7.0)
        detail = self.detail(detail, tex(r"$V(R-N)=V(R)+V(N)=\dfrac{35}{12}+\dfrac{35}{12}=\dfrac{35}{6}$ car R et N sont indépendants", 36, {r"\dfrac{35}{6}": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

        # ── Démonstration 2 : X et Y sont-elles indépendantes ? ─────────────────────────
        self.independance(titre)

        # ── Démonstration 3 : covariance et variance de la somme ──────────────────────────
        self.covariance(titre)

        # ── Démonstration 4 : cov = 0 n'entraîne pas l'indépendance ─────────────────────────
        self.reciproque(titre)

        # ── À retenir ──────────────────────────────────────────────────────
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"$V(X+Y)=V(X)+V(Y)+2\,\mathrm{cov}(X,Y)$", 40),
                tex(r"$X\perp\!\!\!\perp Y\ \Longrightarrow\ \mathrm{cov}(X,Y)=0$\qquad mais pas la réciproque", 36, {r"mais pas la réciproque": ROUGE}),
            ],
            [
                texte("L'espérance est toujours linéaire ; la variance de la somme demande l'indépendance", 26, ["toujours", "indépendance"]),
                texte("Indépendance de deux variables : la règle du produit pour toutes les paires (x, y)", 26, ["toutes les paires"]),
                texte("Un seul contre-exemple suffit pour la détruire", 26, ["un seul contre-exemple"]),
            ],
        )
        self.fin()

    def independance(self, titre):
        g, carres, nombres, reperes = grille()
        legende = self.legende("Y = R est le numéro de la ligne. X et Y sont-elles indépendantes ?", ["indépendantes"])
        self.play(FadeIn(g), FadeIn(legende))
        self.wait(2.0)

        # événements A = {X = 0} et B = {Y = 1}
        legende = self.changer(legende, self.legende("D'abord deux événements : A = {X = 0} (diagonale) et B = {Y = 1} (ligne 1)", ["A = {X = 0}", "B = {Y = 1}"]))
        diag = [(i, i) for i in range(1, 7)]
        ligne = [(1, j) for j in range(1, 7)]
        self.play(*[carres[k].animate.set_stroke(VERT, width=6) for k in diag])
        self.play(*[carres[k].animate.set_stroke(BLEU, width=6) for k in ligne if k != (1, 1)])
        self.play(carres[(1, 1)].animate.set_stroke(ACCENT, width=7))
        self.play(Indicate(nombres[(1, 1)], color=ACCENT, scale_factor=1.5))
        detail = self.detail(None, tex(r"$P(A\cap B)=\dfrac{1}{36}=\dfrac{6}{36}\times\dfrac{1}{6}=P(A)\,P(B)$", 44, {r"\dfrac{1}{36}": ACCENT}))
        r1 = Tex(r"$P(A\cap B)=\dfrac{1}{36}$", font_size=36, color=VERT).move_to([3.4, 1.5, 0])
        r2 = Tex(r"$P(A)\,P(B)=\dfrac{6}{36}\cdot\dfrac{1}{6}=\dfrac{1}{36}$", font_size=36, color=VERT).move_to([3.4, 0.5, 0])
        self.play(FadeIn(r1, shift=LEFT * 0.2), FadeIn(r2, shift=LEFT * 0.2))
        legende = self.changer(legende, self.legende("Ces deux événements sont indépendants : le produit des probabilités est exact", ["indépendants"]))
        self.wait(6.0)

        # variables : toutes les paires
        for k in diag + ligne:
            carres[k].set_stroke(COULEURS[k[0] - k[1] + 5], width=2)
        legende = self.changer(legende, self.legende("Pour les variables, la règle du produit doit marcher pour TOUTES les paires (x, y)", ["TOUTES les paires"]))
        self.play(FadeOut(r1), FadeOut(r2), FadeOut(detail))
        detail = None
        self.wait(3.0)
        legende = self.changer(legende, self.legende("Prenons la paire (5, 1) : X = 5 impose R = 6 et N = 1, Y = 1 impose R = 1", ["(5, 1)"]))
        self.play(carres[(6, 1)].animate.set_stroke(ACCENT, width=7))
        self.play(*[carres[k].animate.set_stroke(BLEU, width=6) for k in ligne])
        self.wait(2.0)
        detail = self.detail(None, tex(r"$P(X=5,\,Y=1)=0\qquad P(X=5)\,P(Y=1)=\dfrac{1}{36}\cdot\dfrac{1}{6}=\dfrac{1}{216}$", 38, {r"=0": ROUGE, r"\dfrac{1}{216}": ACCENT}))
        r3 = Tex(r"$0\ne\dfrac{1}{216}$", font_size=46, color=ROUGE).move_to([3.4, 1.0, 0])
        self.play(FadeIn(r3, scale=0.7))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Un seul contre-exemple suffit : X et Y ne sont pas indépendantes", ["pas indépendantes"]))
        self.wait(6.0)
        self.vider(titre)

    def covariance(self, titre):
        legende = self.legende("La covariance le confirme : cov(X, Y) = E(XY) − E(X) E(Y), avec X = R − N et Y = R", ["cov(X, Y)"])
        detail = self.detail(None, tex(r"$E(XY)=E(R^2)-E(RN)=\dfrac{91}{6}-\dfrac{7}{2}\cdot\dfrac{7}{2}=\dfrac{91}{6}-\dfrac{49}{4}=\dfrac{35}{12}$", 36, {r"\dfrac{35}{12}": ACCENT}))
        self.play(FadeIn(legende))
        self.wait(7.0)
        detail = self.detail(detail, tex(r"$\mathrm{cov}(X,Y)=\dfrac{35}{12}-E(X)\,E(Y)=\dfrac{35}{12}-0\times\dfrac{7}{2}=\dfrac{35}{12}\ne 0$", 38, {r"\dfrac{35}{12}\ne 0": ACCENT}))
        legende = self.changer(legende, self.legende("Une covariance non nulle prouve que X et Y sont liées", ["non nulle"]))
        self.wait(7.0)
        self.play(FadeOut(detail))

        # barres : V(X) + V(Y) contre V(X + Y)
        u = 10 / 175  # une douzième de variance = 10/175 unités d'écran
        gauche = -5.0
        legende = self.changer(legende, self.legende("Variance d'une somme : sans covariance on additionnerait seulement V(X) et V(Y)", ["V(X) et V(Y)"]))

        def bande(debut, largeur, couleur, nom, y):
            r = Rectangle(width=largeur, height=0.9, stroke_color=BLANC, stroke_width=2,
                          fill_color=teinte(couleur, 0.5), fill_opacity=1).move_to([gauche + debut + largeur / 2, y, 0])
            t = Tex(nom, font_size=32).move_to(r.get_center())
            return VGroup(r, t)

        haut = VGroup(bande(0, 70 * u, BLEU, r"$V(X)=\frac{35}{6}$", 1.4), bande(70 * u, 35 * u, VERT, r"$V(Y)$", 1.4))
        titre_haut = Tex(r"$V(X)+V(Y)=\dfrac{105}{12}$", font_size=34, color=GRIS)
        titre_haut.next_to(haut, RIGHT, buff=0.3)
        self.play(FadeIn(haut, shift=RIGHT * 0.3), FadeIn(titre_haut))
        self.wait(4.0)
        legende = self.changer(legende, self.legende("Mais X et Y sont liées : il s'ajoute le terme 2 cov(X, Y), la partie « partagée »", ["2 cov(X, Y)"]))
        bas = VGroup(bande(0, 70 * u, BLEU, r"$V(X)$", -0.1), bande(70 * u, 35 * u, VERT, r"$V(Y)$", -0.1), bande(105 * u, 70 * u, VIOLET, r"$2\,\mathrm{cov}$", -0.1))
        titre_bas = Tex(r"$V(X+Y)=\dfrac{175}{12}$", font_size=34, color=ACCENT).next_to(bas, DOWN, buff=0.3)
        self.play(FadeIn(bas, shift=RIGHT * 0.3), FadeIn(titre_bas))
        detail = self.detail(None, tex(r"$V(X+Y)=\dfrac{35}{6}+\dfrac{35}{12}+2\cdot\dfrac{35}{12}=\dfrac{175}{12}$", 42, {r"\dfrac{175}{12}": ACCENT}))
        self.wait(6.0)
        detail = self.detail(detail, tex(r"$V(2R-N)=4\,V(R)+V(N)=5\times\dfrac{35}{12}=\dfrac{175}{12}$ : même résultat", 38, {r"\dfrac{175}{12}": ACCENT}))
        legende = self.changer(legende, self.legende("Contrôle direct : X + Y = 2R − N, et R, N indépendants donnent le même 175/12", ["175/12"]))
        self.wait(7.0)
        self.vider(titre)

    def reciproque(self, titre):
        legende = self.legende("L'inverse est faux : cov = 0 n'entraîne pas l'indépendance. Exemple : Y = X²", ["cov = 0", "Y = X²"])
        # petit repère : x de −2 à 2, y de 0 à 1,3
        ox, oy, kx, ky = -2.5, -1.2, 1.1, 2.4

        def p(x, y):
            return [ox + kx * x, oy + ky * y, 0]

        axe_x = Line(p(-1.8, 0), p(1.8, 0), color=GRIS, stroke_width=3)
        axe_y = Line(p(0, -0.05), p(0, 1.25), color=GRIS, stroke_width=3)
        courbe = VMobject(stroke_color=GRIS, stroke_width=3)
        courbe.set_points_as_corners([p(x, x * x) for x in np.linspace(-1.1, 1.1, 40)])
        graduations = VGroup(*[Tex(t, font_size=28, color=GRIS).move_to(np.array(p(x, 0)) + DOWN * 0.35) for x, t in [(-1, r"$-1$"), (0, r"$0$"), (1, r"$1$")]])
        points = VGroup(*[Dot(p(x, x * x), radius=0.13, color=ACCENT) for x in (-1, 0, 1)])
        self.play(Create(axe_x), Create(axe_y), FadeIn(graduations), Create(courbe), FadeIn(legende))
        self.play(FadeIn(points, lag_ratio=0.3))
        detail = self.detail(None, tex(r"$X$ vaut $-1,\ 0,\ 1$ avec la probabilité $\dfrac{1}{3}$ chacune, et $Y=X^2$", 38))
        notes = VGroup(*[Tex(t, font_size=34, color=ACCENT).move_to([3.4, y, 0]) for t, y in [
            (r"$E(X)=0$", 1.6), (r"$E(XY)=E(X^3)=\dfrac{-1+0+1}{3}=0$", 0.6)]])
        self.play(FadeIn(notes[0], shift=LEFT * 0.2))
        self.wait(4.0)
        self.play(FadeIn(notes[1], shift=LEFT * 0.2))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Donc cov(X, Y) = E(XY) − E(X) E(Y) = 0 : X et Y sont non corrélées", ["non corrélées"]))
        detail = self.detail(detail, tex(r"$\mathrm{cov}(X,Y)=0-0\times E(Y)=0$", 44, {r"=0": ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Pourtant Y est entièrement déterminée par X : elles ne sont pas indépendantes", ["pas indépendantes"]))
        detail = self.detail(detail, tex(r"$P(X=1,\,Y=0)=0\qquad P(X=1)\,P(Y=0)=\dfrac{1}{3}\cdot\dfrac{1}{3}=\dfrac{1}{9}\ne 0$", 38, {r"\dfrac{1}{9}\ne 0": ROUGE}))
        self.wait(7.0)
        legende = self.changer(legende, self.legende("Indépendantes : forcément non corrélées. Mais non corrélées ne veut pas dire indépendantes", ["non corrélées"]))
        self.wait(6.0)
        self.vider(titre)

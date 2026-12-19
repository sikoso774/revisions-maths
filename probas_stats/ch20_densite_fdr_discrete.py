"""Chapitre 20 : exercices types de contrôle, densité à paramètre (f, F, E, V, P) et f.d.r. d'une loi discrète à sauts."""
from common import *
from proba import *


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def tex_l(contenu, taille=36, cles=None, largeur=12.8):
    t = tex(contenu, taille, cles)
    if t.width > largeur:
        t.scale_to_fit_width(largeur)
    return t


# ── Partie A : densité f(x) = 2x/θ² sur [0 ; θ] (dessinée pour θ = 2) ───────────────
def gxf(v):
    return -5.7 + 1.8 * v


def gxF(v):
    return 1.3 + 1.8 * v


def gy(h):
    return -1.0 + 2.0 * h


def pf(v, h):
    return [gxf(v), gy(h), 0]


def pF(v, h):
    return [gxF(v), gy(h), 0]


def axes_graphique(gx, etiquette, y_tick, x_ticks):
    """Axes d'un des deux graphiques (v de −0,4 à 2,5) avec graduations 0, θ/2, θ."""
    g = VGroup(Line([gx(-0.4), gy(0), 0], [gx(2.5), gy(0), 0], color=GRIS, stroke_width=3),
               Line([gx(0), gy(0), 0], [gx(0), gy(1.25), 0], color=GRIS, stroke_width=3))
    for v, lab in x_ticks:
        g.add(tex(lab, 26, couleur=GRIS).move_to([gx(v), gy(0) - 0.32, 0]))
    g.add(tex(y_tick, 26, couleur=GRIS).move_to([gx(0) - 0.42, gy(1), 0]))
    g.add(Text(etiquette, font_size=22, color=GRIS).move_to([gx(0.45), gy(1.2), 0]))
    return g


# ── Partie B : f.d.r. en escalier ───────────────────────────────────────
SAUTS = [(-1, 1 / 4), (1, 5 / 8), (2, 7 / 8), (6, 1.0)]  # (valeur, F après le saut)


def hx(v):
    return -4.0 + (v + 2) * 8 / 9


def hy(F):
    return -1.2 + 2.2 * F


class Chapitre20(SceneProbas):
    def construct(self):
        titre = self.intro("Contrôle : densité et f.d.r. discrète", 20)

        # ── Théorie ───────────────────────────────────────────────────────
        carte = self.carte(
            "Les quatre outils d'une variable continue",
            ACCENT,
            [
                tex_l(r"$f\ge 0\quad\text{et}\quad\displaystyle\int_{-\infty}^{+\infty}f(x)\,dx=1$", 38, {r"=1": ACCENT}),
                tex_l(r"$F(x)=\displaystyle\int_{-\infty}^{x}f(t)\,dt\qquad P(a<X\le b)=F(b)-F(a)$", 36),
                tex_l(r"$E(X)=\displaystyle\int x\,f(x)\,dx\qquad V(X)=E(X^2)-E(X)^2$", 36),
            ],
            [
                texte("La probabilité est l'aire sous la courbe de f ; on découpe l'intégrale selon les morceaux de f", 26, ["aire sous la courbe", "morceaux"]),
                texte("Pour une loi continue, P(X < a) et P(X ≤ a) sont égales : un point n'a pas d'aire", 26, ["un point n'a pas d'aire"]),
            ],
        )

        # ── A. Une densité à paramètre ──────────────────────────────────
        axes_f = axes_graphique(gxf, "densité f", r"$\dfrac{2}{\theta}$", [(0, r"$0$"), (1, r"$\theta/2$"), (2, r"$\theta$")])
        trait_f = VGroup(Line(pf(-0.4, 0), pf(0, 0), color=BLEU, stroke_width=5),
                         Line(pf(0, 0), pf(2, 1), color=BLEU, stroke_width=5),
                         Line(pf(2, 1), pf(2, 0), color=BLEU, stroke_width=3),
                         Line(pf(2, 0), pf(2.5, 0), color=BLEU, stroke_width=5))
        formule_f = tex_l(r"$f(x)=\dfrac{2x}{\theta^2}\ \text{ si } x\in[0\,;\,\theta],\ \ 0\text{ sinon}\qquad(\theta>0)$", 34, {r"\dfrac{2x}{\theta^2}": BLEU})
        formule_f.move_to([0, 2.2, 0])
        legende = self.legende("Un exemple : f(x) = 2x / θ² sur [0 ; θ] et 0 ailleurs, avec θ > 0 quelconque", ["f(x) = 2x / θ²", "θ > 0"])
        self.dezoom(carte, FadeIn(legende), FadeIn(axes_f), Create(trait_f), FadeIn(formule_f))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("Étape 1 : f ≥ 0 sur [0 ; θ], et l'aire totale doit valoir 1 : le triangle sous la courbe", ["f ≥ 0", "aire totale", "1"]))
        triangle = Polygon(pf(0, 0), pf(2, 0), pf(2, 1), stroke_width=0, fill_color=teinte(ACCENT, 0.6), fill_opacity=0.6)
        self.play(FadeIn(triangle), run_time=1.5)
        detail = self.detail(None, tex_l(r"$\displaystyle\int_0^\theta \dfrac{2x}{\theta^2}\,dx=\dfrac{2}{\theta^2}\cdot\dfrac{\theta^2}{2}=1$", 40, {r"=1": ACCENT}))
        self.wait(5.0)
        detail = self.detail(detail, tex_l(r"$\text{ou, avec le triangle :}\quad \dfrac12\times\theta\times\dfrac2\theta=1$", 40, {r"=1": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Étape 2 : F(x) est l'aire à gauche de x ; elle monte de 0 à 1 quand x parcourt [0 ; θ]", ["F(x)", "aire à gauche de x"]))
        self.play(FadeOut(triangle), FadeOut(detail))
        axes_F = axes_graphique(gxF, "f.d.r. F", r"$1$", [(0, r"$0$"), (1, r"$\theta/2$"), (2, r"$\theta$")])
        self.play(FadeIn(axes_F), run_time=1.2)
        t = ValueTracker(0.01)
        aire = always_redraw(lambda: Polygon(pf(0, 0), pf(t.get_value(), 0), pf(t.get_value(), t.get_value() / 2),
                                             stroke_width=0, fill_color=teinte(ACCENT, 0.6), fill_opacity=0.6))
        partielle = always_redraw(lambda: VMobject(color=ACCENT, stroke_width=5).set_points_as_corners(
            [pF(v, v * v / 4) for v in np.linspace(0, t.get_value(), 40)]))
        pastille = always_redraw(lambda: Dot(pF(t.get_value(), t.get_value() ** 2 / 4), radius=0.09, color=ACCENT))
        self.add(aire, partielle, pastille)
        self.play(t.animate.set_value(2.0), run_time=6, rate_func=linear)
        aire.clear_updaters(); partielle.clear_updaters(); pastille.clear_updaters()
        suite_F = VGroup(Line(pF(-0.4, 0), pF(0, 0), color=ACCENT, stroke_width=5), Line(pF(2, 1), pF(2.5, 1), color=ACCENT, stroke_width=5))
        self.play(Create(suite_F))
        detail = self.detail(None, tex_l(r"$F(x)=0\ (x<0)\qquad F(x)=\displaystyle\int_0^x\dfrac{2t}{\theta^2}\,dt=\dfrac{x^2}{\theta^2}\ (0\le x\le\theta)\qquad F(x)=1\ (x>\theta)$", 32, {r"\dfrac{x^2}{\theta^2}": ACCENT}))
        self.wait(7.0)

        legende = self.changer(legende, self.legende("Étape 3 : E(X) est le point d'équilibre de la courbe : ici aux deux tiers de la base", ["E(X)", "point d'équilibre"]))
        self.play(FadeOut(aire), FadeOut(partielle), FadeOut(pastille), FadeOut(suite_F), FadeOut(axes_F))
        marque = Arrow([gxf(4 / 3), 1.25, 0], [gxf(4 / 3), 0.55, 0], buff=0, color=VERT, stroke_width=5, max_tip_length_to_length_ratio=0.3)
        lab_e = tex(r"$E(X)=\frac{2\theta}{3}$", 26, couleur=VERT).move_to([gxf(4 / 3), 1.58, 0])
        self.play(GrowArrow(marque), FadeIn(lab_e))
        detail = self.detail(detail, tex_l(r"$E(X)=\displaystyle\int_0^\theta x\,\dfrac{2x}{\theta^2}\,dx=\dfrac{2}{\theta^2}\cdot\dfrac{\theta^3}{3}=\dfrac{2\theta}{3}$", 40, {r"\dfrac{2\theta}{3}": VERT}))
        self.wait(7.0)

        legende = self.changer(legende, self.legende("Étape 4 : V(X) = E(X²) − E(X)² ; on calcule d'abord E(X²) avec la même densité", ["V(X)", "E(X²)"]))
        self.play(FadeOut(marque), FadeOut(lab_e))
        detail = self.detail(detail, tex_l(r"$E(X^2)=\displaystyle\int_0^\theta x^2\,\dfrac{2x}{\theta^2}\,dx=\dfrac{2}{\theta^2}\cdot\dfrac{\theta^4}{4}=\dfrac{\theta^2}{2}$", 40, {r"\dfrac{\theta^2}{2}": ACCENT}))
        self.wait(6.0)
        detail = self.detail(detail, tex_l(r"$V(X)=\dfrac{\theta^2}{2}-\Big(\dfrac{2\theta}{3}\Big)^2=\dfrac{\theta^2}{2}-\dfrac{4\theta^2}{9}=\dfrac{\theta^2}{18}$", 40, {r"\dfrac{\theta^2}{18}": ACCENT}))
        self.wait(7.0)

        legende = self.changer(legende, self.legende("Étape 5 : P(X < θ/2) = F(θ/2) : l'aire à gauche de θ/2, soit le quart du triangle", ["P(X < θ/2)", "quart"]))
        quart = Polygon(pf(0, 0), pf(1, 0), pf(1, 0.5), stroke_width=0, fill_color=teinte(ACCENT, 0.6), fill_opacity=0.6)
        coupe = DashedLine(pf(1, 0), pf(1, 0.5), color=ACCENT, stroke_width=3)
        self.play(FadeIn(quart), Create(coupe), run_time=1.5)
        detail = self.detail(detail, tex_l(r"$P\Big(X<\dfrac\theta2\Big)=F\Big(\dfrac\theta2\Big)=\dfrac{(\theta/2)^2}{\theta^2}=\dfrac14$", 40, {r"\dfrac14": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

        # ── B. Une f.d.r. discrète à sauts ───────────────────────────────
        axe = Line([hx(-2.3), hy(0), 0], [hx(7.2), hy(0), 0], color=GRIS, stroke_width=3)
        axe_y = Line([hx(-2.0), hy(0), 0], [hx(-2.0), hy(1.12), 0], color=GRIS, stroke_width=3)
        graduations = VGroup(*[tex(rf"${v}$", 24, couleur=GRIS).move_to([hx(v), hy(0) - 0.3, 0]) for v in (-1, 1, 2, 6)])
        niveaux = VGroup(*[tex(lab, 24, couleur=GRIS).move_to([hx(-2.0) - 0.45, hy(F), 0])
                           for F, lab in ((1 / 4, r"$1/4$"), (5 / 8, r"$5/8$"), (7 / 8, r"$7/8$"))])
        un = tex(r"$1$", 24, couleur=GRIS).move_to([hx(7) + 0.3, hy(1.0), 0])
        nom_F = tex(r"$F$", 28, couleur=GRIS).move_to([hx(-2.0) + 0.3, hy(1.12), 0])
        legende = self.legende("Une loi discrète a une f.d.r. en escalier : elle ne bouge qu'aux valeurs que X peut prendre", ["en escalier"])
        self.play(FadeIn(legende), Create(axe), Create(axe_y), FadeIn(graduations), FadeIn(niveaux), FadeIn(un), FadeIn(nom_F), run_time=2)
        paliers = [(-2.0, -1, 0.0), (-1, 1, 1 / 4), (1, 2, 5 / 8), (2, 6, 7 / 8), (6, 7, 1.0)]
        escalier = VGroup()
        for a, b, F in paliers:
            segment = Line([hx(a), hy(F), 0], [hx(b), hy(F), 0], color=BLEU, stroke_width=5)
            gauche = Dot([hx(a), hy(F), 0], radius=0.07, color=BLEU) if a > -2 else VGroup()
            droite = Circle(radius=0.07, stroke_color=BLEU, stroke_width=3, fill_color=FOND, fill_opacity=1).move_to([hx(b), hy(F), 0]) if b < 7 else VGroup()
            escalier.add(VGroup(segment, gauche, droite))
        self.play(LaggedStart(*[Create(p) for p in escalier], lag_ratio=0.5), run_time=5)
        self.wait(3.0)

        legende = self.changer(legende, self.legende("Chaque saut de F est une probabilité ponctuelle : P(X = k) est la hauteur du saut en k", ["saut", "P(X = k)"]))
        valeurs_k = [-1, 1, 2, 6]
        probas = [(1, 4), (3, 8), (2, 8), (1, 8)]  # fractions sur 8 : 2/8, 3/8, 2/8, 1/8
        probas_aff = [r"\dfrac14", r"\dfrac38", r"\dfrac14", r"\dfrac18"]
        fleches = VGroup()
        for k, (prev, nxt) in zip(valeurs_k, [(0, 1 / 4), (1 / 4, 5 / 8), (5 / 8, 7 / 8), (7 / 8, 1.0)]):
            fleches.add(Arrow([hx(k), hy(prev), 0], [hx(k), hy(nxt), 0], buff=0.02, color=ACCENT, stroke_width=5, max_tip_length_to_length_ratio=0.25))
        self.play(LaggedStart(*[GrowArrow(f) for f in fleches], lag_ratio=0.4), run_time=3)
        # tableau de la loi, en haut
        lab_k = tex(r"$k$", 28, couleur=GRIS).move_to([-5.7, 2.25, 0])
        lab_p = tex(r"$P(X=k)$", 28, couleur=GRIS).move_to([-5.45, 1.6, 0])
        ligne_k = VGroup(*[tex(rf"${k}$", 30).move_to([hx(k), 2.25, 0]) for k in valeurs_k])
        ligne_p = VGroup(*[tex(rf"${p}$", 30, couleur=ACCENT).move_to([hx(k), 1.6, 0]) for k, p in zip(valeurs_k, probas_aff)])
        self.play(FadeIn(lab_k), FadeIn(lab_p), FadeIn(ligne_k), FadeIn(ligne_p, lag_ratio=0.3), run_time=2.5)
        detail = self.detail(None, tex_l(r"$P(X=1)=F(1)-F(1^-)=\dfrac58-\dfrac14=\dfrac38$", 42, {r"\dfrac38": ACCENT}))
        self.wait(6.0)

        def surligner(indices, couleur=VERT):
            cadre = SurroundingRectangle(VGroup(*[ligne_k[i] for i in indices], *[ligne_p[i] for i in indices]), color=couleur, buff=0.15, stroke_width=3)
            self.play(Create(cadre), run_time=1.0)
            return cadre

        legende = self.changer(legende, self.legende("P(X = 2) se lit directement sur le saut en 2", ["P(X = 2)"]))
        cadre = surligner([2])
        detail = self.detail(detail, tex_l(r"$P(X=2)=\dfrac14$", 46, {r"\dfrac14": ACCENT}))
        self.wait(4.0)
        self.play(FadeOut(cadre))

        legende = self.changer(legende, self.legende("P(X ≥ 6) : seule la valeur 6 est au-dessus ou égale à 6", ["P(X ≥ 6)"]))
        cadre = surligner([3])
        detail = self.detail(detail, tex_l(r"$P(X\ge 6)=P(X=6)=\dfrac18$", 46, {r"\dfrac18": ACCENT}))
        self.wait(4.0)
        self.play(FadeOut(cadre))

        legende = self.changer(legende, self.legende("P(−1 < X < 6) : les bornes −1 et 6 sont exclues, donc on garde seulement 1 et 2", ["exclues", "1 et 2"]))
        cadre = surligner([1, 2])
        detail = self.detail(detail, tex_l(r"$P(-1<X<6)=P(X=1)+P(X=2)=\dfrac38+\dfrac14=\dfrac58$", 42, {r"\dfrac58": ACCENT}))
        self.wait(6.0)
        self.play(FadeOut(cadre))

        legende = self.changer(legende, self.legende("Attention à l'inégalité : X < 1 exclut le saut en 1, X ≤ 1 l'inclut", ["X < 1", "X ≤ 1"]))
        cadre = surligner([0])
        detail = self.detail(detail, tex_l(r"$P(X<1)=P(X=-1)=\dfrac14\qquad P(X\le 1)=F(1)=\dfrac58$", 42, {r"\dfrac14": ACCENT, r"\dfrac58": VERT}))
        self.wait(6.0)
        self.play(FadeOut(cadre))

        legende = self.changer(legende, self.legende("E(X) = somme des valeurs multipliées par leur probabilité", ["E(X)"]))
        detail = self.detail(detail, tex_l(r"$E(X)=\dfrac{(-1)\times 2+1\times 3+2\times 2+6\times 1}{8}=\dfrac{11}{8}=1{,}375$", 40, {r"1{,}375": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

        # ── À retenir ─────────────────────────────────────────────────────
        entete = Text("À retenir", font_size=38, weight=BOLD, color=ROUGE).move_to(UP * 2.25)
        lignes = VGroup(
            texte("Densité : f ≥ 0 et aire totale 1 ; cela permet de trouver une constante", 28, ["aire totale 1"]),
            texte("F est l'aire à gauche de x : on intègre morceau par morceau (0, puis une formule, puis 1)", 28, ["morceau par morceau"]),
            texte("E(X) = ∫ x f(x) dx et V(X) = E(X²) − E(X)²", 28, ["E(X²) − E(X)²"]),
            texte("Loi continue : P(X < a) = P(X ≤ a) = F(a)", 28, ["P(X < a) = P(X ≤ a)"]),
            texte("Loi discrète : chaque saut de F est une probabilité ponctuelle P(X = k)", 28, ["saut de F"]),
            texte("Bornes exclues ou incluses : on ne garde que les valeurs possibles de X", 28, ["exclues ou incluses"]),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        if lignes.width > 12.5:
            lignes.scale_to_fit_width(12.5)
        lignes.next_to(entete, DOWN, buff=0.5).set_x(0)
        self.play(FadeIn(entete, shift=DOWN * 0.2))
        for ligne in lignes:
            self.play(FadeIn(ligne, shift=UP * 0.2))
            self.wait(2.5)
        self.wait(3.0)
        self.fin()

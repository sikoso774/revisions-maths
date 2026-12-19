"""Chapitre 12 : variable continue et densité (exercices 3.1.8 et 3.1.9)."""
from common import *
from proba import *

BASE = -1.0  # ordonnée écran de l'axe des abscisses


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def panneau(gauche, droite, xmin, xmax, echelle):
    """Conversion (x, valeur) → écran pour un panneau qui occupe [gauche, droite] à l'écran."""
    k = (droite - gauche) / (xmax - xmin)

    def fx(x):
        return gauche + (x - xmin) * k

    def fy(v):
        return BASE + echelle * v

    return fx, fy


def axes_p(fx, fy, xmin, xmax, haut, nom):
    axe_x = Line([fx(xmin), fy(0), 0], [fx(xmax), fy(0), 0], color=GRIS, stroke_width=3)
    axe_y = Line([fx(xmin) + 0.2, fy(0) - 0.1, 0], [fx(xmin) + 0.2, fy(haut), 0], color=GRIS, stroke_width=3)
    lettre = Tex(nom, font_size=34, color=GRIS).move_to([fx(xmin) + 0.55, fy(haut), 0])
    return VGroup(axe_x, axe_y, lettre)


def graduations_x(fx, valeurs):
    return VGroup(*[Tex(t, font_size=28, color=GRIS).move_to([fx(x), BASE - 0.35, 0]) for x, t in valeurs])


def aire(fx, fy, f, a, b, couleur=ACCENT, force=0.5, n=40):
    """Aire sous la courbe de f entre a et b (polygone)."""
    xs = np.linspace(a, b, n)
    points = [[fx(a), fy(0), 0]] + [[fx(x), fy(f(x)), 0] for x in xs] + [[fx(b), fy(0), 0]]
    return Polygon(*points, stroke_width=0, fill_color=teinte(couleur, force), fill_opacity=1)


def courbe(fx, fy, f, a, b, couleur=BLEU, n=60):
    xs = np.linspace(a, b, n)
    c = VMobject(stroke_color=couleur, stroke_width=6)
    c.set_points_as_corners([[fx(x), fy(f(x)), 0] for x in xs])
    return c


class Chapitre12(SceneProbas):
    def construct(self):
        titre = self.intro("Variable continue et densité", 12)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "La densité d'une variable continue",
            ACCENT,
            [
                tex(r"$f\ge 0\qquad\text{et}\qquad\displaystyle\int_{\mathbb R}f(x)\,dx=1$", 42),
                tex(r"$P(a<X\le b)=\displaystyle\int_a^b f(x)\,dx$", 42),
            ],
            [
                texte("Une probabilité est une aire sous la courbe de la densité f", 26, ["aire"]),
                texte("Pour une variable continue, P(X = x) = 0 : un point n'a pas d'aire", 26, ["P(X = x) = 0"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Fonction de répartition et moments",
            VERT,
            [
                tex(r"$F(x)=\displaystyle\int_{-\infty}^x f(t)\,dt\qquad F'(x)=f(x)$", 42),
                tex(r"$E(X)=\displaystyle\int_{\mathbb R}x\,f(x)\,dx\qquad V(X)=E(X^2)-E(X)^2$", 40),
            ],
            [
                texte("F est l'aire accumulée à gauche de x ; f est la pente de F", 26, ["aire accumulée", "pente"]),
                texte("Comme en discret, on remplace la somme par une intégrale", 26, ["intégrale"]),
            ],
        )

        # ── Démonstration 1 : densité 1/3 sur [0, 3] (exercice 3.1.8) ───────────────
        xmin, xmax = -0.7, 3.7
        fx, fy = panneau(-6.3, -0.9, xmin, xmax, 6.0)
        f1 = lambda x: 1 / 3
        axes = axes_p(fx, fy, xmin, xmax, 0.5, r"$f$")
        ticks = graduations_x(fx, [(0, r"$0$"), (1, r"$1$"), (2, r"$2$"), (3, r"$3$")])
        tick_y = Tex(r"$\frac13$", font_size=30, color=GRIS).move_to([fx(xmin) - 0.05, fy(1 / 3), 0])
        legende = self.legende("Une variable continue X de densité f(x) = 1/3 sur [0, 3], et 0 ailleurs", ["f(x) = 1/3"])
        self.dezoom(carte, Create(axes), FadeIn(ticks), FadeIn(tick_y), FadeIn(legende))
        self.wait(1.5)

        rect = Polygon([fx(0), fy(0), 0], [fx(0), fy(1 / 3), 0], [fx(3), fy(1 / 3), 0], [fx(3), fy(0), 0],
                       stroke_color=BLEU, stroke_width=6, fill_color=teinte(BLEU, 0.35), fill_opacity=1)
        self.play(Create(rect), run_time=2.5)
        detail = self.detail(None, tex(r"$f\ge 0$ : la courbe ne passe jamais sous l'axe", 42))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("L'aire totale sous la densité doit valoir 1", ["aire totale", "1"]))
        largeur = Tex(r"$3$", font_size=34, color=ACCENT).move_to([fx(1.5), fy(1 / 3) + 0.35, 0])
        hauteur = Tex(r"$\frac13$", font_size=34, color=ACCENT).move_to([fx(3) + 0.35, fy(1 / 6), 0])
        self.play(rect.animate.set_fill(teinte(ACCENT, 0.5), opacity=1), FadeIn(largeur), FadeIn(hauteur))
        detail = self.detail(detail, tex(r"$\displaystyle\int_0^3\dfrac{1}{3}\,dx=3\times\dfrac{1}{3}=1$", 44, {r"=1": ACCENT}))
        notes = []
        n1 = Tex(r"aire totale $=1$", font_size=42, color=ACCENT).move_to([3.9, 1.2, 0])
        self.play(FadeIn(n1, shift=LEFT * 0.2))
        notes.append(n1)
        self.wait(5.0)
        self.play(rect.animate.set_fill(teinte(BLEU, 0.35), opacity=1), FadeOut(largeur), FadeOut(hauteur))

        legende = self.changer(legende, self.legende("Une probabilité est une aire : P(1 < X ≤ 2) est l'aire entre 1 et 2", ["aire"]))
        zone = aire(fx, fy, f1, 1, 2, VERT, 0.7)
        self.play(FadeIn(zone))
        detail = self.detail(detail, tex(r"$P(1<X\le 2)=\displaystyle\int_1^2\dfrac{1}{3}\,dx=\dfrac{1}{3}$", 44, {r"\dfrac{1}{3}": ACCENT}))
        n2 = Tex(r"$P(1<X\le 2)=\dfrac13$", font_size=42, color=VERT).move_to([3.9, 0.3, 0])
        self.play(FadeIn(n2, shift=LEFT * 0.2))
        notes.append(n2)
        self.wait(5.0)
        self.play(FadeOut(zone))

        legende = self.changer(legende, self.legende("Un seul point : une tranche de largeur ε a pour aire ε/3, qui tend vers 0", ["ε/3"]))
        eps = ValueTracker(0.7)
        tranche = always_redraw(lambda: Polygon(
            [fx(1.5), fy(0), 0], [fx(1.5), fy(1 / 3), 0], [fx(1.5 + eps.get_value()), fy(1 / 3), 0], [fx(1.5 + eps.get_value()), fy(0), 0],
            stroke_width=0, fill_color=teinte(ROUGE, 0.8), fill_opacity=1))
        self.add(tranche)
        detail = self.detail(detail, tex(r"$P(x<X\le x+\varepsilon)=\dfrac{\varepsilon}{3}\ \xrightarrow[\varepsilon\to 0]{}\ 0$", 44))
        self.play(eps.animate.set_value(0.02), run_time=5, rate_func=smooth)
        n3 = Tex(r"$P(X=x)=0$", font_size=42, color=ROUGE).move_to([3.9, -0.6, 0])
        self.play(FadeIn(n3, shift=LEFT * 0.2))
        notes.append(n3)
        self.wait(4.0)
        tranche.clear_updaters()
        self.play(FadeOut(tranche))

        # fonction de répartition : balayage
        legende = self.changer(legende, self.legende("La f.d.r. F(x) est l'aire accumulée à gauche de x : on fait avancer x", ["F(x)", "aire accumulée"]))
        self.play(*[FadeOut(n) for n in notes])
        gx, gy = panneau(1.0, 6.4, xmin, xmax, 3.0)
        axes_F = axes_p(gx, gy, xmin, xmax, 1.1, r"$F$")
        ticks_F = graduations_x(gx, [(0, r"$0$"), (1, r"$1$"), (2, r"$2$"), (3, r"$3$")])
        tick_F = Tex(r"$1$", font_size=30, color=GRIS).move_to([gx(xmin) - 0.05, gy(1), 0])
        self.play(Create(axes_F), FadeIn(ticks_F), FadeIn(tick_F))
        t = ValueTracker(0.0)
        zone_t = always_redraw(lambda: aire(fx, fy, f1, 0, max(t.get_value(), 0.001), ACCENT, 0.6, n=3))
        trace = always_redraw(lambda: courbe(gx, gy, lambda x: x / 3, 0, max(t.get_value(), 0.001), ACCENT, n=20))
        point = always_redraw(lambda: Dot([gx(t.get_value()), gy(t.get_value() / 3), 0], radius=0.1, color=ACCENT))
        self.add(zone_t, trace, point)
        detail = self.detail(detail, tex(r"$F(x)=\displaystyle\int_0^x\dfrac{1}{3}\,dt=\dfrac{x}{3}$ pour $0\le x\le 3$", 44, {r"\dfrac{x}{3}": ACCENT}))
        self.play(t.animate.set_value(3.0), run_time=7, rate_func=linear)
        self.wait(2.0)
        plat = Line([gx(3), gy(1), 0], [gx(xmax), gy(1), 0], color=ACCENT, stroke_width=6)
        avant = Line([gx(xmin), gy(0), 0], [gx(0), gy(0), 0], color=ACCENT, stroke_width=6)
        self.play(Create(plat), Create(avant))
        legende = self.changer(legende, self.legende("F vaut 0, puis x/3 entre 0 et 3, puis 1 : le chapitre 11, version continue", ["version continue"]))
        detail = self.detail(detail, tex(r"$F(2)-F(1)=\dfrac{2}{3}-\dfrac{1}{3}=\dfrac{1}{3}=P(1<X\le 2)$", 42, {r"\dfrac{1}{3}=P(1<X\le 2)": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("Et la pente de F ? Elle vaut 1/3 : c'est la densité (F' = f)", ["F' = f"]))
        detail = self.detail(detail, tex(r"$F'(x)=\dfrac{1}{3}=f(x)$", 46, {r"\dfrac{1}{3}": ACCENT}))
        self.wait(5.0)
        for m in (zone_t, trace, point):
            m.clear_updaters()
        self.vider(titre)

        # moments de la loi uniforme
        self.moments_uniforme(titre)

        # ── Démonstration 2 : densité 2x/θ² (exercice 3.1.9) ───────────────────────────
        self.triangle(titre)

        # ── À retenir ──────────────────────────────────────────────────────
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"$P(a<X\le b)=\displaystyle\int_a^b f(x)\,dx$", 42),
                tex(r"$F'=f\qquad P(X=x)=0$", 44),
            ],
            [
                texte("Continu : une probabilité est une aire, jamais la valeur de f", 26, ["aire"]),
                texte("f peut dépasser 1 : seule l'aire totale doit valoir 1", 26, ["aire totale"]),
                texte("Espérance et variance : mêmes formules qu'en discret, avec ∫ à la place de Σ", 26, ["∫", "Σ"]),
            ],
        )
        self.fin()

    def moments_uniforme(self, titre):
        """Espérance et variance de la densité 1/3 sur [0, 3] (suite de l'exercice 3.1.8)."""
        xmin, xmax = -0.7, 3.7
        fx, fy = panneau(-6.3, -0.9, xmin, xmax, 6.0)
        f1 = lambda x: 1 / 3
        axes = axes_p(fx, fy, xmin, xmax, 0.5, r"$f$")
        ticks = graduations_x(fx, [(0, r"$0$"), (1, r"$1$"), (2, r"$2$"), (3, r"$3$")])
        rect = Polygon([fx(0), fy(0), 0], [fx(0), fy(1 / 3), 0], [fx(3), fy(1 / 3), 0], [fx(3), fy(0), 0],
                       stroke_color=BLEU, stroke_width=6, fill_color=teinte(BLEU, 0.35), fill_opacity=1)
        legende = self.legende("Espérance : le point d'équilibre de la densité, comme un solide posé sur une pointe", ["point d'équilibre"])
        self.play(Create(axes), FadeIn(ticks), Create(rect), FadeIn(legende))
        pointe = Triangle(color=ACCENT, fill_opacity=1).scale(0.25).move_to([fx(1.5), fy(0) + 0.25, 0])
        nom = Tex(r"$E(X)$", font_size=34, color=ACCENT).next_to(pointe, UP, buff=0.1)
        self.play(FadeIn(pointe, shift=UP * 0.3), FadeIn(nom))
        detail = self.detail(None, tex(r"$E(X)=\displaystyle\int_0^3 x\cdot\dfrac{1}{3}\,dx=\dfrac{1}{3}\cdot\dfrac{9}{2}=\dfrac{3}{2}$", 42, {r"\dfrac{3}{2}": ACCENT}))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Variance : V(X) = E(X²) − E(X)², comme pour une variable discrète", ["V(X) = E(X²) − E(X)²"]))
        detail = self.detail(detail, tex(r"$E(X^2)=\displaystyle\int_0^3\dfrac{x^2}{3}\,dx=\dfrac{27}{9}=3$", 44))
        self.wait(5.0)
        detail = self.detail(detail, tex(r"$V(X)=3-\left(\dfrac{3}{2}\right)^2=3-\dfrac{9}{4}=\dfrac{3}{4}$", 44, {r"\dfrac{3}{4}": ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("On retrouve les formules de la loi uniforme sur [a, b] : milieu et (b − a)²/12", ["loi uniforme"]))
        detail = self.detail(detail, tex(r"$\dfrac{a+b}{2}=\dfrac{3}{2}\qquad\dfrac{(b-a)^2}{12}=\dfrac{9}{12}=\dfrac{3}{4}$", 44))
        self.wait(6.0)
        self.vider(titre)

    def triangle(self, titre):
        """Exercice 3.1.9 : densité 2x/θ² sur [0, θ] (on dessine pour θ = 1, les abscisses sont en unités de θ)."""
        xmin, xmax = -0.15, 1.2
        fx, fy = panneau(-6.3, -0.4, xmin, xmax, 1.3)  # f(θ) = 2/θ s'affiche avec la hauteur 2,6
        f = lambda x: 2 * x
        axes = axes_p(fx, fy, xmin, xmax, 2.15, r"$f$")
        ticks = graduations_x(fx, [(0, r"$0$"), (0.25, r"$\frac{\theta}{4}$"), (1, r"$\theta$")])
        legende = self.legende("Densité f(x) = 2x/θ² sur [0, θ], où θ est un paramètre positif", ["2x/θ²", "paramètre"])
        courbe_f = courbe(fx, fy, f, 0, 1, BLEU, 30)
        tri = aire(fx, fy, f, 0, 1, BLEU, 0.35, n=30)
        tri.set_stroke(width=0)
        self.play(Create(axes), FadeIn(ticks), FadeIn(legende))
        self.play(Create(courbe_f), FadeIn(tri), run_time=2.5)
        sommet = Tex(r"$\dfrac{2}{\theta}$", font_size=32, color=GRIS).move_to([fx(1) + 0.5, fy(2), 0])
        self.play(FadeIn(sommet))
        detail = self.detail(None, tex(r"$f(x)=\dfrac{2x}{\theta^2}$ croît : les grandes valeurs sont plus probables", 38))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("C'est bien une densité : le triangle a pour aire 1", ["aire 1"]))
        detail = self.detail(detail, tex(r"$\dfrac{1}{2}\times\theta\times\dfrac{2}{\theta}=1$", 46, {r"=1": ACCENT}))
        n1 = Tex(r"aire $=1$", font_size=42, color=ACCENT).move_to([3.5, 1.4, 0])
        self.play(tri.animate.set_fill(teinte(ACCENT, 0.5), opacity=1), FadeIn(n1, shift=LEFT * 0.2))
        self.wait(5.0)
        self.play(tri.animate.set_fill(teinte(BLEU, 0.35), opacity=1))

        legende = self.changer(legende, self.legende("Espérance : le point d'équilibre est plus proche de θ que du milieu θ/2", ["point d'équilibre"]))
        pointe = Triangle(color=ACCENT, fill_opacity=1).scale(0.25).move_to([fx(2 / 3), fy(0) + 0.25, 0])
        milieu = Line([fx(0.5), fy(0), 0], [fx(0.5), fy(1), 0], color=GRIS, stroke_width=3)
        nom = Tex(r"$E(X)$", font_size=32, color=ACCENT).next_to(pointe, UP, buff=0.1)
        self.play(FadeIn(pointe, shift=UP * 0.3), FadeIn(nom))
        detail = self.detail(detail, tex(r"$E(X)=\displaystyle\int_0^\theta x\cdot\dfrac{2x}{\theta^2}\,dx=\dfrac{2}{\theta^2}\cdot\dfrac{\theta^3}{3}=\dfrac{2\theta}{3}$", 38, {r"\dfrac{2\theta}{3}": ACCENT}))
        n2 = Tex(r"$E(X)=\dfrac{2\theta}{3}$", font_size=42, color=ACCENT).move_to([3.5, 0.3, 0])
        self.play(FadeIn(n2, shift=LEFT * 0.2))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("Variance : on calcule E(X²), puis on soustrait E(X)²", ["E(X²)"]))
        detail = self.detail(detail, tex(r"$E(X^2)=\displaystyle\int_0^\theta x^2\cdot\dfrac{2x}{\theta^2}\,dx=\dfrac{2}{\theta^2}\cdot\dfrac{\theta^4}{4}=\dfrac{\theta^2}{2}$", 38, {r"\dfrac{\theta^2}{2}": ACCENT}))
        self.wait(6.0)
        detail = self.detail(detail, tex(r"$V(X)=\dfrac{\theta^2}{2}-\dfrac{4\theta^2}{9}=\dfrac{\theta^2}{18}$", 44, {r"\dfrac{\theta^2}{18}": ACCENT}))
        n3 = Tex(r"$V(X)=\dfrac{\theta^2}{18}$", font_size=42, color=ACCENT).move_to([3.5, -0.9, 0])
        self.play(FadeIn(n3, shift=LEFT * 0.2))
        self.wait(6.0)
        self.play(FadeOut(n1), FadeOut(n2), FadeOut(n3), FadeOut(pointe), FadeOut(nom))

        legende = self.changer(legende, self.legende("P(X < θ/4) : l'aire du petit triangle à gauche de θ/4", ["P(X < θ/4)"]))
        petit = aire(fx, fy, f, 0, 0.25, VERT, 0.8, n=10)
        self.play(FadeIn(petit))
        trait = DashedLine([fx(0.25), fy(0), 0], [fx(0.25), fy(f(0.25)), 0], color=VERT, stroke_width=3)
        self.play(Create(trait))
        detail = self.detail(detail, tex(r"$F(x)=\displaystyle\int_0^x\dfrac{2t}{\theta^2}\,dt=\dfrac{x^2}{\theta^2}$", 44, {r"\dfrac{x^2}{\theta^2}": ACCENT}))
        self.wait(5.0)
        detail = self.detail(detail, tex(r"$P\left(X<\dfrac{\theta}{4}\right)=F\left(\dfrac{\theta}{4}\right)=\dfrac{(\theta/4)^2}{\theta^2}=\dfrac{1}{16}$", 42, {r"\dfrac{1}{16}": ACCENT}))
        n4 = Tex(r"$\dfrac{1}{16}$", font_size=40, color=VERT).move_to([3.5, 0.5, 0])
        self.play(FadeIn(n4, shift=LEFT * 0.2))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Un triangle 4 fois plus petit dans chaque direction a une aire 16 fois plus petite", ["16 fois plus petite"]))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Le résultat ne dépend pas de θ : θ n'est qu'une échelle", ["ne dépend pas de θ"]))
        self.wait(5.0)
        self.vider(titre)

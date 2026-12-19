"""Chapitre 15 : lois continues usuelles (exercices 3.2.4 à 3.2.7 : uniforme, exponentielle, normale, commandes R)."""
from common import *
from proba import *
from math import comb, exp, factorial, sqrt

GRAINE = 2026  # simulation Python (le code R du cours est affiché, mais les valeurs viennent de Python)
BASE = -1.0  # ordonnée écran de l'axe des abscisses


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def virgule(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def tex_l(contenu, taille=36, cles=None):
    """Formule LaTeX qui reste toujours dans le cadre."""
    t = tex(contenu, taille, cles)
    if t.width > 12.8:
        t.scale_to_fit_width(12.8)
    return t


def panneau(gauche, droite, xmin, xmax, echelle):
    """Conversion (x, valeur) → écran pour un panneau qui occupe [gauche, droite] à l'écran."""
    k = (droite - gauche) / (xmax - xmin)
    return (lambda x: gauche + (x - xmin) * k), (lambda v: BASE + echelle * v)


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


def courbe(fx, fy, f, a, b, couleur=BLEU, n=60, largeur=6):
    xs = np.linspace(a, b, n)
    c = VMobject(stroke_color=couleur, stroke_width=largeur)
    c.set_points_as_corners([[fx(x), fy(f(x)), 0] for x in xs])
    return c


def densite_normale(x, m, s):
    return exp(-((x - m) ** 2) / (2 * s * s)) / (s * sqrt(2 * np.pi))


def poisson(lam, k):
    return exp(-lam) * lam ** k / factorial(k)


def icone(genre, couleur):
    """Petit schéma (1,3 × 0,7) de la forme d'une loi, centré sur l'origine."""
    L, H = 1.3, 0.7
    g = VGroup(Line([-L / 2, -H / 2, 0], [L / 2, -H / 2, 0], color=GRIS, stroke_width=2))
    if genre in ("binomiale", "poisson"):
        vals = [comb(6, k) / 64 for k in range(7)] if genre == "binomiale" else [poisson(1.5, k) for k in range(7)]
        m = max(vals)
        for k, v in enumerate(vals):
            h = max(v / m * H, 0.02)
            g.add(Rectangle(width=0.14, height=h, stroke_width=1, stroke_color=couleur, fill_color=teinte(couleur, 0.7), fill_opacity=1)
                  .move_to([-L / 2 + 0.09 + k * 0.187, -H / 2 + h / 2, 0]))
    elif genre == "uniforme":
        g.add(Rectangle(width=L * 0.8, height=H * 0.6, stroke_color=couleur, stroke_width=2, fill_color=teinte(couleur, 0.5), fill_opacity=1)
              .move_to([0, -H / 2 + H * 0.3, 0]))
    else:
        f = (lambda x: exp(-1.3 * x)) if genre == "exponentielle" else (lambda x: densite_normale(x, 0, 1) / 0.3989)
        a, b = (0, 3) if genre == "exponentielle" else (-2.6, 2.6)
        c = VMobject(stroke_color=couleur, stroke_width=4)
        c.set_points_as_corners([[-L / 2 + (x - a) / (b - a) * L, -H / 2 + f(x) * H, 0] for x in np.linspace(a, b, 40)])
        g.add(c)
    return g


class Chapitre15(SceneProbas):
    def construct(self):
        titre = self.intro("Lois continues usuelles", 15)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "Uniforme et exponentielle",
            ACCENT,
            [
                tex_l(r"$\mathcal U([a,b]):\quad f=\dfrac{1}{b-a}\ \text{sur }[a,b]\qquad E(X)=\dfrac{a+b}{2}\qquad V(X)=\dfrac{(b-a)^2}{12}$", 34),
                tex_l(r"$\mathcal E(\lambda):\quad f(x)=\lambda e^{-\lambda x}\qquad F(x)=1-e^{-\lambda x}\qquad E(X)=\dfrac1\lambda\qquad V(X)=\dfrac1{\lambda^2}$", 34),
            ],
            [
                texte("Uniforme : tout se vaut sur l'intervalle, une probabilité est une longueur", 26, ["longueur"]),
                texte("Exponentielle : temps d'attente, durée de vie, sans vieillissement", 26, ["sans vieillissement"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "La loi normale",
            VERT,
            [
                tex_l(r"$\mathcal N(m,\sigma^2):\quad f(x)=\dfrac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{(x-m)^2}{2\sigma^2}}$", 40),
                tex_l(r"$E(X)=m\qquad V(X)=\sigma^2$", 40),
            ],
            [
                texte("Une courbe en cloche, symétrique autour de la moyenne m", 26, ["symétrique"]),
                texte("Pas de formule simple pour F : on utilise R (pnorm, qnorm)", 26, ["pnorm", "qnorm"]),
            ],
        )

        # ── Démonstration 1 : uniforme U([1, 6]) (exercice 3.2.4) ───────────────────────
        xmin, xmax = -0.5, 7.5
        fx, fy = panneau(-6.3, 1.6, xmin, xmax, 10.0)
        f1 = lambda x: 1 / 5
        axes = axes_p(fx, fy, xmin, xmax, 0.3, r"$f$")
        ticks = graduations_x(fx, [(k, f"${k}$") for k in range(0, 8)])
        tick_y = Tex(r"$\frac15$", font_size=30, color=GRIS).move_to([fx(xmin) - 0.05, fy(1 / 5), 0])
        legende = self.legende("Temps d'attente X : loi uniforme sur [1, 6] minutes, donc densité 1/5", ["uniforme", "1/5"])
        self.dezoom(carte, Create(axes), FadeIn(ticks), FadeIn(tick_y), FadeIn(legende))
        rect = Polygon([fx(1), fy(0), 0], [fx(1), fy(1 / 5), 0], [fx(6), fy(1 / 5), 0], [fx(6), fy(0), 0],
                       stroke_color=BLEU, stroke_width=6, fill_color=teinte(BLEU, 0.35), fill_opacity=1)
        self.play(Create(rect), run_time=2.5)
        detail = self.detail(None, tex_l(r"Aire totale : $5\times\dfrac15=1$", 44, {r"=1": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("(1) Attendre au moins 4 minutes : l'aire entre 4 et 6, sur l'aire totale", ["au moins 4 minutes"]))
        zone = aire(fx, fy, f1, 4, 6, VERT, 0.7)
        self.play(FadeIn(zone))
        n1 = Tex(r"$P(X\ge 4)=\dfrac{2}{5}$", font_size=42, color=VERT).move_to([4.4, 0.7, 0])
        self.play(FadeIn(n1, shift=LEFT * 0.2))
        detail = self.detail(detail, tex_l(r"$P(X\ge 4)=1-F(4)=1-\dfrac{4-1}{5}=\dfrac{6-4}{5}=\dfrac25=0{,}4$", 42, {r"0{,}4": ACCENT}))
        self.wait(7.0)
        legende = self.changer(legende, self.legende("Uniforme : probabilité = longueur de [4, 6] divisée par la longueur totale", ["longueur"]))
        detail = self.detail(detail, Text("1 - punif(4, 1, 6)   →   0.4", font=POLICE, font_size=30, color=GRIS))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("(2) Temps d'attente moyen : le point d'équilibre, c'est le milieu de l'intervalle", ["milieu"]))
        self.play(zone.animate.set_fill(teinte(BLEU, 0.35), opacity=1), FadeOut(n1))
        pointe = Triangle(color=ACCENT, fill_opacity=1).scale(0.25).move_to([fx(3.5), fy(0) + 0.25, 0])
        nom = Tex(r"$E(X)$", font_size=34, color=ACCENT).next_to(pointe, UP, buff=0.1)
        self.play(FadeIn(pointe, shift=UP * 0.3), FadeIn(nom))
        detail = self.detail(detail, tex_l(r"$E(X)=\dfrac{a+b}{2}=\dfrac{1+6}{2}=3{,}5$ minutes", 44, {r"3{,}5": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

        # ── Démonstration 2 : exponentielle sans mémoire (exercice 3.2.5) ──────────────────
        self.exponentielle(titre)

        # ── Démonstration 3 : la normale ────────────────────────────────────────────────
        self.normale(titre)

        # ── Démonstration 4 : runif (exercice 3.2.6) ──────────────────────────────────────
        self.runif(titre)

        # ── Démonstration 5 : sorties de commandes R (exercice 3.2.7) ───────────────────────
        self.commandes(titre)

        # ── Quelle loi choisir ? ───────────────────────────────────────────────────────
        self.choisir(titre)

        # ── À retenir ──────────────────────────────────────────────────────
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex_l(r"$\mathcal U([a,b]):\ E=\dfrac{a+b}{2}\qquad \mathcal E(\lambda):\ E=\dfrac1\lambda,\ R(t)=e^{-\lambda t}$", 38),
                tex_l(r"$\mathcal N(m,\sigma^2):\ E=m,\ V=\sigma^2\qquad P(X\le m)=\dfrac12$", 38),
            ],
            [
                texte("Uniforme : longueur sur longueur totale ; exponentielle : le passé ne compte pas", 24, ["longueur", "le passé ne compte pas"]),
                texte("Normale : cloche symétrique autour de m, l'écart-type σ règle la largeur", 24, ["σ"]),
                texte("En R : punif, pexp, pnorm donnent P(X ≤ q) ; qnorm fait le chemin inverse", 24, ["En R"]),
            ],
        )
        self.fin()

    # ──────────────────────────────────────────────────────────────────────────
    def exponentielle(self, titre):
        lam, t1 = 0.5, 2.0
        R = lambda t: exp(-lam * t)
        xmin, xmax = -0.5, 8.5
        fx, fy = panneau(-6.4, 0.2, xmin, xmax, 2.8)
        axes = axes_p(fx, fy, xmin, xmax, 1.0, r"$R$")
        ticks = graduations_x(fx, [(k, f"${k}$") for k in (0, 2, 4, 6, 8)])
        tick_y = Tex(r"$1$", font_size=30, color=GRIS).move_to([fx(xmin) - 0.05, fy(1), 0])
        legende = self.legende("Durée de vie X de loi exponentielle E(0,5) : fonction de survie R(t) = P(X > t)", ["E(0,5)", "R(t) = P(X > t)"], taille=28)
        c_orig = courbe(fx, fy, R, 0, 8, BLEU, n=80)
        self.play(FadeIn(legende), Create(axes), FadeIn(ticks), FadeIn(tick_y), run_time=1.5)
        self.play(Create(c_orig), run_time=3)
        detail = self.detail(None, tex_l(r"$R(t)=P(X>t)=e^{-\lambda t}$ avec $\lambda=0{,}5$", 44, {r"e^{-\lambda t}": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Le composant a déjà fonctionné jusqu'à t₁ = 2 : on ne regarde que la suite de la courbe", ["déjà fonctionné", "la suite"], taille=28))
        ligne = DashedLine([fx(t1), fy(0), 0], [fx(t1), fy(1) + 0.1, 0], color=ACCENT, stroke_width=3)
        etiq_t1 = Tex(r"$t_1$", font_size=34, color=ACCENT).move_to([fx(t1), fy(1) + 0.4, 0])
        seg = courbe(fx, fy, R, t1, 8, ACCENT, n=60)
        self.play(Create(ligne), FadeIn(etiq_t1), c_orig.animate.set_stroke(opacity=0.35))
        self.play(Create(seg), run_time=2)
        detail = self.detail(detail, tex_l(r"$P(X>t_1+s\mid X>t_1)=\dfrac{R(t_1+s)}{R(t_1)}$", 44))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("On renormalise : on divise par R(t₁) pour que la probabilité totale redevienne 1", ["divise par R(t₁)"], taille=28))
        etape1 = courbe(fx, fy, lambda t: R(t) / R(t1), t1, 8, ACCENT, n=60)
        n1 = Tex(r"on divise par $R(t_1)$", font_size=36, color=ACCENT).move_to([4.0, 1.0, 0])
        self.play(Transform(seg, etape1), FadeIn(n1, shift=LEFT * 0.2), run_time=3)
        self.wait(2.0)
        detail = self.detail(detail, tex_l(r"$\dfrac{R(t_1+s)}{R(t_1)}=\dfrac{e^{-\lambda(t_1+s)}}{e^{-\lambda t_1}}=e^{-\lambda s}=R(s)$", 44, {r"R(s)": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("On recale l'origine en t₁ : la courbe retombe exactement sur celle d'un composant neuf", ["exactement", "composant neuf"], taille=28))
        n2 = Tex(r"on décale de $t_1$", font_size=36, color=ACCENT).move_to([4.0, 0.2, 0])
        self.play(seg.animate.shift(LEFT * (fx(t1) - fx(0))), FadeOut(ligne), FadeOut(etiq_t1), FadeIn(n2, shift=LEFT * 0.2),
                  c_orig.animate.set_stroke(opacity=1), run_time=3)
        self.wait(1.0)
        self.play(Indicate(seg, color=ACCENT, scale_factor=1.0), run_time=1.5)
        n3 = texte("même courbe :\nle passé ne compte pas", 28, ["le passé ne compte pas"]).move_to([4.0, -0.8, 0])
        self.play(FadeIn(n3, shift=LEFT * 0.2))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Absence de mémoire : un composant déjà usé a les mêmes chances de tenir qu'un neuf", ["Absence de mémoire"], taille=28))
        detail = self.detail(detail, tex_l(r"$P(t_1<X\le t_2\mid X>t_1)=1-e^{-\lambda(t_2-t_1)}=P(X\le t_2-t_1)$", 42, {r"P(X\le t_2-t_1)": ACCENT}))
        self.wait(8.0)
        self.vider(titre)

    # ──────────────────────────────────────────────────────────────────────────
    def normale(self, titre):
        xmin, xmax = -5.0, 5.0
        fx, fy = panneau(-6.0, 6.0, xmin, xmax, 5.0)
        axes = axes_p(fx, fy, xmin, xmax, 0.6, r"$f$")
        ticks = graduations_x(fx, [(k, f"${k}$") for k in range(-4, 5)])
        m, s = ValueTracker(0.0), ValueTracker(1.0)
        courbe_t = always_redraw(lambda: courbe(fx, fy, lambda x: densite_normale(x, m.get_value(), s.get_value()), xmin, xmax, BLEU, n=100))
        zone = always_redraw(lambda: aire(fx, fy, lambda x: densite_normale(x, m.get_value(), s.get_value()), xmin, xmax, BLEU, 0.35, n=100))
        etiquette = Tex(r"$\mathcal N(0\,;\,1)$", font_size=40, color=ACCENT).move_to([4.9, 2.2, 0])
        legende = self.legende("La loi normale N(m, σ²) : une courbe en cloche centrée sur la moyenne m", ["N(m, σ²)", "moyenne m"])
        self.play(FadeIn(legende), Create(axes), FadeIn(ticks), FadeIn(etiquette), run_time=1.5)
        self.add(zone, courbe_t)
        self.wait(2.0)
        detail = self.detail(None, tex_l(r"$f(x)=\dfrac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{(x-m)^2}{2\sigma^2}}$ : ici $m=0$ et $\sigma=1$", 42))
        self.wait(5.0)

        def etiquette_vers(texte_tex):
            nouvelle = Tex(texte_tex, font_size=40, color=ACCENT).move_to([4.9, 2.2, 0])
            return Transform(etiquette, nouvelle)

        legende = self.changer(legende, self.legende("La moyenne m déplace la cloche : elle reste la même, elle glisse", ["moyenne m", "glisse"]))
        self.play(m.animate.set_value(1.5), etiquette_vers(r"$\mathcal N(1{,}5\,;\,1)$"), run_time=3)
        self.wait(2.0)
        self.play(m.animate.set_value(0.0), etiquette_vers(r"$\mathcal N(0\,;\,1)$"), run_time=2)
        legende = self.changer(legende, self.legende("L'écart-type σ règle la largeur : plus σ est grand, plus la cloche est aplatie", ["σ", "aplatie"]))
        self.play(s.animate.set_value(2.0), etiquette_vers(r"$\mathcal N(0\,;\,4)$"), run_time=3)
        detail = self.detail(detail, tex_l(r"$\sigma=2$ donc $V(X)=\sigma^2=4$ : la cloche est plus large", 42, {r"\sigma=2": ACCENT}))
        self.wait(4.0)
        self.play(s.animate.set_value(0.8), etiquette_vers(r"$\mathcal N(0\,;\,0{,}64)$"), run_time=3)
        detail = self.detail(detail, tex_l(r"$\sigma=0{,}8$ : plus étroite, donc plus haute, car l'aire totale reste égale à $1$", 42, {r"1": ACCENT}))
        self.wait(5.0)
        self.play(s.animate.set_value(1.0), etiquette_vers(r"$\mathcal N(0\,;\,1)$"), run_time=2)
        courbe_t.clear_updaters()
        zone.clear_updaters()

        legende = self.changer(legende, self.legende("Symétrique autour de m : la moitié de l'aire est à gauche de m", ["Symétrique", "moitié"]))
        moitie = aire(fx, fy, lambda x: densite_normale(x, 0, 1), xmin, 0, ACCENT, 0.6, n=60)
        self.play(FadeIn(moitie))
        detail = self.detail(detail, tex_l(r"$P(X\le m)=\dfrac12$ : en R, pnorm(0) = 0.5 et qnorm(0.5) = 0", 42, {r"\dfrac12": ACCENT}))
        self.wait(7.0)
        self.play(FadeOut(moitie))

        legende = self.changer(legende, self.legende("Deux repères à connaître : environ 68 % de l'aire à moins de σ de la moyenne…", ["68 %"]))
        un = aire(fx, fy, lambda x: densite_normale(x, 0, 1), -1, 1, VERT, 0.7, n=40)
        self.play(FadeIn(un))
        detail = self.detail(detail, tex_l(r"$P(m-\sigma\le X\le m+\sigma)\approx 0{,}68$", 44, {r"0{,}68": ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("… et environ 95 % à moins de 2σ", ["95 %"]))
        deux = aire(fx, fy, lambda x: densite_normale(x, 0, 1), -2, 2, VERT, 0.45, n=60)
        self.play(FadeIn(deux), FadeOut(un))
        self.play(FadeIn(un))
        detail = self.detail(detail, tex_l(r"$P(m-2\sigma\le X\le m+2\sigma)\approx 0{,}95$", 44, {r"0{,}95": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

    # ──────────────────────────────────────────────────────────────────────────
    def runif(self, titre):
        rng = np.random.RandomState(GRAINE)
        u = rng.uniform(size=10000)
        code = bloc_code(
            [(0, "set.seed(15)"), (0, "u = runif(10000)"), (0, "hist(u, freq = F)"),
             (0, "punif(u) == u"), (0, "dunif(u) == 1"), (0, "var(u)")],
            "Code R du cours", {"runif": ACCENT, "punif": ACCENT, "dunif": ACCENT, "var": VERT, "set.seed": VERT}, taille=26,
        )
        legende = self.legende("runif simule la loi uniforme ; set.seed fixe l'amorce pour rejouer la même simulation", ["runif", "set.seed"], taille=28)
        self.play(FadeIn(code, shift=UP * 0.2), FadeIn(legende))
        self.wait(5.0)
        note = texte("Valeurs simulées en Python\n(graine fixe) : le code R\nest donné pour référence", 20, couleur=GRIS)
        self.play(code.animate.scale(0.6).to_corner(UL, buff=0.4).shift(DOWN * 0.7), run_time=1.5)
        note.next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
        self.play(FadeIn(note))

        x_g, pas, echelle = 1.3, 0.55, 1.6

        def barres(n):
            comptes, _ = np.histogram(u[:n], bins=10, range=(0, 1))
            densites = comptes / (n * 0.1)
            g = VGroup()
            for k, d in enumerate(densites):
                h = max(float(d) * echelle, 0.012)
                g.add(Rectangle(width=pas * 0.92, height=h, stroke_color=BLEU, stroke_width=2,
                                fill_color=teinte(BLEU, 0.6), fill_opacity=1).move_to([x_g + k * pas, BASE + h / 2, 0]))
            return g

        axe = Line([x_g - pas / 2 - 0.2, BASE, 0], [x_g + 9 * pas + pas / 2 + 0.2, BASE, 0], color=GRIS, stroke_width=3)
        grad = VGroup(*[Tex(t, font_size=26, color=GRIS).move_to([x_g - pas / 2 + p * 10 * pas, BASE - 0.3, 0])
                        for t, p in [("$0$", 0.0), ("$0{,}5$", 0.5), ("$1$", 1.0)]])
        theo = DashedLine([x_g - pas / 2, BASE + echelle, 0], [x_g + 9 * pas + pas / 2, BASE + echelle, 0], color=ACCENT, stroke_width=3)
        etiq_theo = Tex(r"$f=1$", font_size=30, color=ACCENT).move_to([0.3, BASE + echelle, 0])
        obs = barres(100)
        etiq_n = Tex(r"$n=100$", font_size=40, color=ACCENT).move_to([4.2, 2.3, 0])
        self.play(Create(axe), FadeIn(grad), FadeIn(obs, lag_ratio=0.1), FadeIn(etiq_n), run_time=2.5)
        legende = self.changer(legende, self.legende("Histogramme des valeurs simulées : en pointillés la densité f = 1 de U([0, 1])", ["f = 1"], taille=28))
        self.play(Create(theo), FadeIn(etiq_theo))
        detail = self.detail(None, "Avec 100 valeurs, l'histogramme est encore irrégulier")
        self.wait(5.0)
        nouveau = barres(10000)
        nouvelle_etiq = Tex(r"$n=10\,000$", font_size=40, color=ACCENT).move_to([4.2, 2.3, 0])
        self.play(Transform(obs, nouveau), Transform(etiq_n, nouvelle_etiq), run_time=2.5)
        legende = self.changer(legende, self.legende("Avec 10 000 valeurs, on voit presque la densité plate", ["10 000"], taille=28))
        self.wait(4.0)
        detail = self.detail(detail, "Sur [0, 1] : F(u) = u et f(u) = 1, donc punif(u) == u et dunif(u) == 1 sont toujours vraies", ["F(u) = u", "f(u) = 1"])
        self.wait(7.0)
        v = float(np.var(u, ddof=1))
        legende = self.changer(legende, self.legende("Variance de runif(10000) : on la prédit avec la formule (b − a)² / 12", ["(b − a)² / 12"], taille=28))
        detail = self.detail(detail, tex_l(rf"$V(X)=\dfrac{{(1-0)^2}}{{12}}=\dfrac1{{12}}\approx 0{{,}}0833$ ; simulée : $\approx {virgule(v, 4).replace(',', '{,}')}$", 42, {r"0{,}0833": ACCENT}))
        self.wait(7.0)
        self.vider(titre)

    # ──────────────────────────────────────────────────────────────────────────
    def commandes(self, titre):
        lignes = [
            ("a)", "seq(2, 8, 2)/(1:4)", "2 2 2 2", "(2,4,6,8) / (1,2,3,4), terme à terme"),
            ("b)", "(10:12)/rep(2, 3)", "5 5.5 6", "(10, 11, 12) / (2, 2, 2)"),
            ("c)", "pnorm(0)", "0.5", "N(0 ; 1) symétrique : P(X ≤ 0) = 1/2"),
            ("d)", "pnorm(18, mean = 18)", "0.5", "18 est la moyenne : P(X ≤ m) = 1/2"),
            ("e)", "qnorm(0.5)", "0", "quantile à 50 % = médiane, ici 0"),
            ("f)", "qnorm(0.5, mean = 20)", "20", "médiane de N(20 ; 1)"),
            ("g)", "dbinom(1, 1, 0.6)", "0.6", "P(X = 1) pour B(1 ; 0,6) : c'est p"),
            ("h)", "dgeom(0, 0.6)", "0.6", "P(X = 0) = p : succès direct"),
            ("i)", "dpois(3, 3)", "0.2240418", "e^(-3) × 3³/3! = 4,5 e^(-3)"),
            ("j)", "sum(dbinom(0:2, 2, 0.6))", "1", "toute la loi de B(2 ; 0,6)"),
        ]
        legende = self.legende("Quelles sont les sorties de ces commandes R ? Deux réflexes : le préfixe et les arguments", ["préfixe", "arguments"], taille=28)
        self.play(FadeIn(legende))
        for page in range(2):
            entetes = VGroup(
                Text("commande", font_size=22, color=GRIS).move_to([-5.2, 2.3, 0]),
                Text("sortie", font_size=22, color=GRIS).move_to([-0.6, 2.3, 0]),
                Text("pourquoi", font_size=22, color=GRIS).move_to([3.7, 2.3, 0]),
            )
            trait = Line([-6.7, 2.0, 0], [6.9, 2.0, 0], color=GRIS, stroke_width=2)
            self.play(FadeIn(entetes), Create(trait), run_time=1.0)
            tout = VGroup(entetes, trait)
            for i, (lettre, cmd, sortie, raison) in enumerate(lignes[page * 5:(page + 1) * 5]):
                y = 1.35 - i * 0.72
                c = Text(f"{lettre} {cmd}", font=POLICE, font_size=24,
                         t2c={"pnorm": ACCENT, "qnorm": ACCENT, "dbinom": ACCENT, "dgeom": ACCENT, "dpois": ACCENT}).move_to([-6.7, y, 0], aligned_edge=LEFT)
                o = Text(sortie, font=POLICE, font_size=26, color=VERT, weight=BOLD).move_to([-1.3, y, 0], aligned_edge=LEFT)
                r = Text(raison, font_size=22, color=GRIS).move_to([1.0, y, 0], aligned_edge=LEFT)
                self.play(FadeIn(c, shift=RIGHT * 0.2), run_time=0.8)
                self.wait(1.8)
                self.play(FadeIn(o, shift=RIGHT * 0.2), run_time=0.8)
                self.wait(1.0)
                self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.8)
                self.wait(1.5)
                tout.add(c, o, r)
            if page == 0:
                self.wait(2.0)
                self.play(FadeOut(tout), run_time=1.0)
            else:
                self.wait(3.0)
        detail = self.detail(None, "Pour dbinom(k, size, prob) : k est le nombre de succès, size le nombre d'essais")
        self.wait(6.0)
        self.vider(titre)

    # ──────────────────────────────────────────────────────────────────────────
    def choisir(self, titre):
        lignes = [
            ("binomiale", BLEU, "nombre de succès sur n essais indépendants"),
            ("Poisson", VERT, "événements rares sur une durée"),
            ("exponentielle", ROUGE, "temps d'attente sans mémoire"),
            ("uniforme", ACCENT, "tout se vaut sur l'intervalle"),
            ("normale", VIOLET, "valeurs symétriques autour d'une moyenne"),
        ]
        legende = self.legende("Quelle loi choisir ? On part de la situation décrite par l'énoncé", ["Quelle loi choisir ?"])
        self.play(FadeIn(legende))
        for i, (nom, couleur, situation) in enumerate(lignes):
            y = 1.9 - i * 0.9
            ico = icone(nom.lower(), couleur).move_to([-6.2, y, 0])
            n = Text(nom, font_size=28, weight=BOLD, color=couleur).move_to([-5.3, y, 0], aligned_edge=LEFT)
            s = Text(situation, font_size=26, color=TEXTE).move_to([-1.7, y, 0], aligned_edge=LEFT)
            fleche = Tex(r"$\leftarrow$", font_size=34, color=GRIS).move_to([-2.0, y, 0])
            self.play(FadeIn(s, shift=LEFT * 0.2), run_time=0.8)
            self.wait(1.0)
            self.play(FadeIn(fleche), FadeIn(n, shift=LEFT * 0.2), FadeIn(ico), run_time=0.8)
            self.wait(2.0)
        self.wait(3.0)
        self.vider(titre)

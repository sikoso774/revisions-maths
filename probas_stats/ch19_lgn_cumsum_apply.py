"""Chapitre 19 : loi des grands nombres, cumsum et apply (moyennes successives, moyenne par ligne d'une matrice)."""
from common import *
from proba import *
from math import sqrt

GRAINE = 2026  # simulations Python (le code R est seulement affiché)
N = 1000


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def tex_l(contenu, taille=36, cles=None, largeur=12.8):
    t = tex(contenu, taille, cles)
    if t.width > largeur:
        t.scale_to_fit_width(largeur)
    return t


def code_r(lignes, cles, taille=22, largeur_max=5.3, centre=(-3.9, 1.4)):
    bloc = bloc_code([(0, ligne) for ligne in lignes], "Programme R", cles, taille)
    if bloc.width > largeur_max:
        bloc.scale_to_fit_width(largeur_max)
    return bloc.move_to([centre[0], centre[1], 0])


def repere(ymin, ymax, graduations, x0=0.5, larg=5.7, y0=-1.0, haut=3.3):
    """Axes d'une courbe y_k pour k = 0 … 1000 ; renvoie (groupe, gx, gy)."""
    def gx(k):
        return x0 + larg * k / N

    def gy(v):
        return y0 + haut * (v - ymin) / (ymax - ymin)

    groupe = VGroup(Line([gx(0), y0, 0], [gx(N), y0, 0], color=GRIS, stroke_width=3),
                    Line([gx(0), y0, 0], [gx(0), y0 + haut, 0], color=GRIS, stroke_width=3))
    for k in (0, 500, 1000):
        groupe.add(Text(str(k), font_size=18, color=GRIS).move_to([gx(k), y0 - 0.28, 0]))
    for v in graduations:
        groupe.add(Text(str(v), font_size=18, color=GRIS).move_to([gx(0) - 0.25, gy(v), 0]))
    groupe.add(tex(r"$k$", 26, couleur=GRIS).move_to([gx(N) + 0.3, y0 - 0.05, 0]))
    return groupe, gx, gy


def courbe(gx, gy, valeurs, couleur, largeur=3):
    c = VMobject(color=couleur, stroke_width=largeur)
    c.set_points_as_corners([[gx(k + 1), gy(v), 0] for k, v in enumerate(valeurs)])
    return c


class Chapitre19(SceneProbas):
    def construct(self):
        titre = self.intro("LGN, cumsum et apply", 19)

        # ── Théorie ───────────────────────────────────────────────────────
        carte = self.carte(
            "La moyenne finit par coller à l'espérance",
            ACCENT,
            [
                tex_l(r"$\bar X_n=\dfrac1n\sum_{i=1}^n X_i\ \longrightarrow\ E(X)$ quand $n$ grandit (loi des grands nombres)", 36, {r"E(X)": ACCENT}),
                tex_l(r"$E(\bar X_n)=m\qquad V(\bar X_n)=\dfrac{\sigma^2}{n}$", 40, {r"\dfrac{\sigma^2}{n}": ACCENT}),
                tex_l(r"$\texttt{y = cumsum(x)/(1:n)}\ :\ y_k$ est la moyenne des $k$ premières valeurs", 36, {r"\texttt{y = cumsum(x)/(1:n)}": BLEU}),
            ],
            [
                texte("y[n] est la moyenne de toutes les valeurs : c'est donc à peu près E(X)", 26, ["y[n]", "E(X)"]),
                texte("apply(mx, 1, mean) : moyenne de chaque ligne ; sa variance vaut σ² divisé par le nombre de colonnes", 26, ["apply(mx, 1, mean)", "nombre de colonnes"]),
            ],
        )

        # ── Exemple 1 : cumsum sur un petit vecteur ──────────────────────
        xs = [-1.5, -0.3, 0.9, 2.1, 3.3]
        ys = [1.5, 0.5, -0.5]
        noms = ["x = c(3, 1, 0, 2, 4)", "cumsum(x)", "cumsum(x)/(1:5)"]
        etiq = VGroup(*[Text(nom, font=POLICE, font_size=22, color=BLANC).move_to([-6.3, y, 0], aligned_edge=LEFT) for nom, y in zip(noms, ys)])

        def ligne_valeurs(valeurs, y, couleur):
            groupe = VGroup()
            for x, v in zip(xs, valeurs):
                cadre = Rectangle(width=1.1, height=0.7, stroke_color=couleur, stroke_width=3,
                                  fill_color=teinte(couleur, 0.3), fill_opacity=1).move_to([x, y, 0])
                groupe.add(VGroup(cadre, Text(v, font_size=28, color=BLANC).move_to(cadre)))
            return groupe

        ligne1 = ligne_valeurs(["3", "1", "0", "2", "4"], ys[0], BLEU)
        ligne2 = ligne_valeurs(["3", "4", "4", "6", "10"], ys[1], VERT)
        ligne3 = ligne_valeurs(["3", "2", "1,33", "1,5", "2"], ys[2], ACCENT)
        legende = self.legende("x est un petit vecteur de 5 valeurs : calculons y = cumsum(x)/(1:5)", ["cumsum(x)/(1:5)"])
        self.dezoom(carte, FadeIn(etiq[0]), FadeIn(ligne1), FadeIn(legende))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("cumsum(x) : la somme cumulée, on ajoute une valeur de plus à chaque case", ["cumsum(x)", "somme cumulée"]))
        self.play(FadeIn(etiq[1]), FadeIn(ligne2, lag_ratio=0.25), run_time=3)
        detail = self.detail(None, tex_l(r"$3,\ \ 3+1=4,\ \ 4+0=4,\ \ 4+2=6,\ \ 6+4=10$", 40))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("On divise chaque somme par 1:5, le nombre de valeurs additionnées : ce sont les moyennes successives", ["1:5", "moyennes successives"]))
        self.play(FadeIn(etiq[2]), FadeIn(ligne3, lag_ratio=0.25), run_time=3)
        detail = self.detail(detail, tex_l(r"$\dfrac{3}{1},\ \ \dfrac{4}{2},\ \ \dfrac{4}{3},\ \ \dfrac{6}{4},\ \ \dfrac{10}{5}$", 40))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Le dernier terme y[5] est la moyenne de tout le vecteur", ["y[5]", "moyenne de tout le vecteur"]))
        self.play(Indicate(ligne3[4], color=ACCENT, scale_factor=1.15))
        detail = self.detail(detail, tex_l(r"$\texttt{y[5]}=\dfrac{10}{5}=2=\texttt{mean(x)}$", 44, {r"=2": ACCENT}))
        self.wait(5.0)
        self.vider(titre)

        # ── Exemple 2 : la courbe de la LGN (dé à six faces) ─────────────
        rng = np.random.default_rng(GRAINE)
        des = rng.integers(1, 7, N)
        y_des = np.cumsum(des) / np.arange(1, N + 1)
        sigma = sqrt(35 / 12)  # écart-type d'un dé équilibré
        code = code_r(["n = 1000", "x = sample(1:6, n, replace = T)", "y = cumsum(x)/(1:n)", "plot(y, type = \"l\")"],
                      {"sample": BLEU, "cumsum": ACCENT})
        axes1, gx, gy = repere(1, 6, [2, 3.5, 5])
        moyenne = DashedLine([gx(0), gy(3.5), 0], [gx(N), gy(3.5), 0], color=ACCENT, stroke_width=3)
        lab_e = tex(r"$E(X)=3{,}5$", 26, couleur=ACCENT).move_to([gx(N) - 0.6, gy(3.5) + 0.3, 0])
        trace = courbe(gx, gy, y_des, BLEU)
        legende = self.legende("x : 1000 lancers d'un dé ; y_k est la moyenne des k premiers lancers", ["1000 lancers", "moyenne des k premiers lancers"])
        self.play(FadeIn(code), FadeIn(legende), FadeIn(axes1), run_time=2)
        self.play(Create(moyenne), FadeIn(lab_e))
        self.play(Create(trace, rate_func=linear), run_time=7)
        self.wait(2.0)

        legende = self.changer(legende, self.legende("La courbe se resserre autour de E(X) = 3,5 : l'écart typique diminue comme 1 / √k", ["E(X) = 3,5", "1 / √k"]))
        ks = np.arange(4, N + 1)
        haut_env = VMobject(color=GRIS, stroke_width=2).set_points_as_corners([[gx(k), gy(3.5 + 2 * sigma / sqrt(k)), 0] for k in ks])
        bas_env = VMobject(color=GRIS, stroke_width=2).set_points_as_corners([[gx(k), gy(3.5 - 2 * sigma / sqrt(k)), 0] for k in ks])
        self.play(Create(haut_env), Create(bas_env), run_time=3)
        detail = self.detail(None, tex_l(r"$\bar X_k\approx 3{,}5\ \pm\ \dfrac{2\sigma}{\sqrt{k}}\qquad V(\bar X_k)=\dfrac{\sigma^2}{k}$", 40, {r"\dfrac{\sigma^2}{k}": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("y[n] est la dernière valeur de la courbe : à peu près E(X) = 3,5", ["y[n]", "E(X) = 3,5"]))
        detail = self.detail(detail, tex_l(r"$\texttt{y[n]}\approx E(X)=\dfrac{1+2+3+4+5+6}{6}=\dfrac72=3{,}5$", 40, {r"3{,}5": ACCENT}))
        self.wait(6.0)

        # même programme avec la loi de Cauchy : pas d'espérance, pas de LGN
        cauchy = np.random.default_rng(3).standard_cauchy(N)
        y_cau = np.cumsum(cauchy) / np.arange(1, N + 1)
        axes2, gx2, gy2 = repere(-3, 11, [0, 5, 10])
        zero = DashedLine([gx2(0), gy2(0), 0], [gx2(N), gy2(0), 0], color=GRIS, stroke_width=2)
        trace2 = courbe(gx2, gy2, y_cau, ROUGE)
        legende = self.changer(legende, self.legende("Avec rcauchy à la place de sample : pas d'espérance, donc pas de loi des grands nombres", ["rcauchy", "pas de loi des grands nombres"]))
        code2 = code_r(["n = 1000", "x = rcauchy(n)", "y = cumsum(x)/(1:n)", "plot(y, type = \"l\")"], {"rcauchy": ROUGE, "cumsum": ACCENT})
        self.play(FadeOut(trace), FadeOut(moyenne), FadeOut(lab_e), FadeOut(haut_env), FadeOut(bas_env), FadeOut(axes1), FadeOut(code),
                  FadeIn(axes2), FadeIn(zero), FadeIn(code2), FadeOut(detail), run_time=1.5)
        self.play(Create(trace2, rate_func=linear), run_time=7)
        detail = self.detail(None, "La courbe ne se stabilise jamais : un seul tirage énorme suffit à la faire sauter", ["ne se stabilise jamais"])
        self.wait(6.0)
        self.vider(titre)

        # ── Exemple 3 : matrix et apply ──────────────────────────────────
        code = code_r(["n = 1000", "x = rnorm(n, mean = 10, sd = 2)", "mx = matrix(x, nrow = 40)", "z = apply(mx, 1, mean)"],
                      {"rnorm": BLEU, "matrix": VERT, "apply": ACCENT}, 22, 4.9, (-4.15, 1.4))
        colonnes = [-0.1, 1.2, 2.5, 3.5, 4.5]
        lignes_y = [1.85, 1.15, 0.45, -0.15, -0.85]
        contenu = [
            [r"x_{1}", r"x_{41}", r"x_{81}", r"\cdots", r"x_{961}"],
            [r"x_{2}", r"x_{42}", r"x_{82}", r"\cdots", r"x_{962}"],
            [r"x_{3}", r"x_{43}", r"x_{83}", r"\cdots", r"x_{963}"],
            [r"\vdots", r"\vdots", r"\vdots", r"", r"\vdots"],
            [r"x_{40}", r"x_{80}", r"x_{120}", r"\cdots", r"x_{1000}"],
        ]
        cellules = VGroup()
        grille = []
        for i, ligne in enumerate(contenu):
            rang = []
            for j, valeur in enumerate(ligne):
                if valeur == "":
                    rang.append(None)
                    continue
                t = tex(rf"${valeur}$", 28, couleur=BLANC).move_to([colonnes[j], lignes_y[i], 0])
                cellules.add(t)
                rang.append(t)
            grille.append(rang)
        crochet_g = tex(r"$\Bigg[$", 90, couleur=GRIS).move_to([-0.95, 0.5, 0]).scale_to_fit_height(3.4)
        crochet_d = tex(r"$\Bigg]$", 90, couleur=GRIS).move_to([5.2, 0.5, 0]).scale_to_fit_height(3.4)
        dims = texte("40 lignes × 25 colonnes, remplie colonne par colonne", 24, ["40 lignes", "25 colonnes", "colonne par colonne"])
        dims.scale_to_fit_width(6.5).move_to([2.2, -1.5, 0])
        legende = self.legende("x : 1000 valeurs d'une loi normale d'écart-type 2 ; la matrice les range colonne par colonne", ["colonne par colonne"])
        self.play(FadeIn(code), FadeIn(legende), run_time=1.5)
        self.play(FadeIn(crochet_g), FadeIn(crochet_d), run_time=0.8)
        # remplissage colonne par colonne
        for j in range(5):
            colonne = [grille[i][j] for i in range(5) if grille[i][j] is not None]
            self.play(*[FadeIn(c, shift=DOWN * 0.15) for c in colonne], run_time=1.2)
        self.play(FadeIn(dims))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("apply(mx, 1, mean) : la moyenne de chaque ligne, donc 40 valeurs z, chacune moyenne de 25 valeurs", ["apply(mx, 1, mean)", "chaque ligne", "25 valeurs"]))
        cadre_ligne = SurroundingRectangle(VGroup(*[c for c in grille[0] if c is not None]), color=ACCENT, buff=0.12, stroke_width=3)
        fleche = Arrow([5.25, 1.85, 0], [5.75, 1.85, 0], buff=0, color=ACCENT, stroke_width=4, max_tip_length_to_length_ratio=0.5)
        z1 = tex(r"$z_1$", 30, couleur=ACCENT).move_to([6.0, 1.85, 0])
        self.play(Create(cadre_ligne), run_time=1.2)
        self.play(GrowArrow(fleche), FadeIn(z1))
        self.wait(3.0)
        detail = self.detail(None, tex_l(r"$z_1=\dfrac{x_1+x_{41}+x_{81}+\dots+x_{961}}{25}$", 38, {r"25": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("z est une moyenne de 25 valeurs : sa variance est σ² divisé par 25, et sa moyenne reste 10", ["σ² divisé par 25"]))
        detail = self.detail(detail, tex_l(r"$\texttt{var(z)}\approx V(\bar X_{25})=\dfrac{\sigma^2}{25}=\dfrac{2^2}{25}=0{,}16$", 40, {r"0{,}16": ACCENT}))
        self.wait(6.0)
        detail = self.detail(detail, tex_l(r"$\texttt{mean(z)}\approx E(\bar X_{25})=10$", 42, {r"=10": ACCENT}))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Avec apply(mx, 2, mean), on moyenne les colonnes : 25 valeurs z de 40 valeurs chacune", ["apply(mx, 2, mean)", "colonnes"]))
        self.play(FadeOut(cadre_ligne), FadeOut(fleche), FadeOut(z1))
        cadre_col = SurroundingRectangle(VGroup(*[grille[i][0] for i in (0, 1, 2, 4)]), color=VERT, buff=0.12, stroke_width=3)
        self.play(Create(cadre_col), run_time=1.2)
        detail = self.detail(detail, tex_l(r"$\texttt{var(apply(mx, 2, mean))}\approx\dfrac{\sigma^2}{40}=\dfrac{4}{40}=0{,}1$", 40, {r"0{,}1": VERT}))
        self.wait(7.0)
        self.vider(titre)

        # ── À retenir ─────────────────────────────────────────────────────
        entete = Text("À retenir", font_size=38, weight=BOLD, color=ROUGE).move_to(UP * 2.25)
        lignes = VGroup(
            texte("cumsum(x)/(1:n) : les moyennes successives ; y[n] ≈ E(X) par la loi des grands nombres", 28, ["y[n] ≈ E(X)"]),
            texte("mean(x) ≈ E(X) et var(x) ≈ V(X), toujours par la loi des grands nombres", 28, ["mean(x)", "var(x)"]),
            texte("Sans espérance (loi de Cauchy), la moyenne ne se stabilise pas", 28, ["Cauchy"]),
            texte("matrix(x, nrow = 40) se remplit colonne par colonne ; apply(mx, 1, mean) moyenne chaque ligne", 28, ["colonne par colonne", "chaque ligne"]),
            texte("var(z) ≈ σ² divisé par le nombre de valeurs moyennées (ici les colonnes : 25)", 28, ["σ² divisé par"]),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.34)
        if lignes.width > 12.5:
            lignes.scale_to_fit_width(12.5)
        lignes.next_to(entete, DOWN, buff=0.5).set_x(0)
        self.play(FadeIn(entete, shift=DOWN * 0.2))
        for ligne in lignes:
            self.play(FadeIn(ligne, shift=UP * 0.2))
            self.wait(2.5)
        self.wait(3.0)
        self.fin()

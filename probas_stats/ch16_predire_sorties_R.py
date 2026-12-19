"""Chapitre 16 : prédire la sortie d'une commande R (méthode en trois temps : loi, traduction, multiplication par n)."""
from common import *
from proba import *
from math import exp, pi, sqrt

BASE = -1.0  # ordonnée écran de l'axe des diagrammes


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def tex_l(contenu, taille=36, cles=None):
    """Formule LaTeX qui reste toujours dans le cadre."""
    t = tex(contenu, taille, cles)
    if t.width > 12.8:
        t.scale_to_fit_width(12.8)
    return t


def code_r(lignes, cles, taille=22, largeur_max=5.3, centre=(-3.6, 0.9)):
    """Petit programme R affiché à gauche de l'écran."""
    bloc = bloc_code([(0, ligne) for ligne in lignes], "Programme R", cles, taille)
    if bloc.width > largeur_max:
        bloc.scale_to_fit_width(largeur_max)
    return bloc.move_to([centre[0], centre[1], 0])


def densite_normale(v, m=6.0, s=0.8):
    return exp(-((v - m) ** 2) / (2 * s * s)) / (s * sqrt(2 * pi))


LOIS = [
    ("runif(n, a, b)", r"$\mathcal U([a\,;\,b])$"),
    ("sample(valeurs, n, replace = T)", r"uniforme sur les valeurs"),
    ("rnorm(n, mean = m, sd = s)", r"$\mathcal N(m\,;\,s^2)$"),
    ("rbinom(n, N, p)", r"$\mathcal B(N\,;\,p)$"),
    ("rpois(n, lambda)", r"$\mathcal P(\lambda)$"),
    ("rexp(n, lambda)", r"$\mathcal E(\lambda)$"),
    ("rgeom(n, p)", r"$\mathcal G(p)$, elle commence à $0$"),
]


class Chapitre16(SceneProbas):
    def construct(self):
        titre = self.intro("Prédire la sortie d'une commande R", 16)

        # ── Étape 1 : reconnaître la loi ──────────────────────────────────
        entete = Text("Étape 1 : reconnaître la loi", font_size=36, weight=BOLD, color=BLEU).move_to(UP * 2.35)
        self.play(FadeIn(entete, shift=DOWN * 0.2))
        lignes = VGroup()
        for i, (commande, loi) in enumerate(LOIS):
            y = 1.65 - i * 0.55
            gauche = Text(commande, font=POLICE, font_size=24, color=BLANC)
            gauche.move_to([-6.3, y, 0], aligned_edge=LEFT)
            fleche = tex(r"$\to$", 30, couleur=GRIS).move_to([-0.35, y, 0])
            droite = tex(loi, 30, {r"commence à": ACCENT})
            droite.move_to([0.2, y, 0], aligned_edge=LEFT)
            ligne = VGroup(gauche, fleche, droite)
            lignes.add(ligne)
            self.play(FadeIn(ligne, shift=RIGHT * 0.2), run_time=0.8)
            self.wait(1.4)
        note = self.detail(None, "Le tableau des lois est fourni au partiel : il faut surtout reconnaître la loi derrière la commande", ["reconnaître la loi"])
        self.wait(4.0)
        self.play(FadeOut(entete), FadeOut(lignes), FadeOut(note))

        # ── Étape 2 : traduire la commande ───────────────────────────────
        carte = self.carte(
            "Étape 2 : traduire la commande",
            VERT,
            [
                tex_l(r"$\texttt{sum(cond)} \approx n \times P(\text{cond})$", 38, {r"\texttt{sum(cond)}": BLEU}),
                tex_l(r"$\texttt{sum(cond)/n} \approx P(\text{cond})$", 38, {r"\texttt{sum(cond)/n}": BLEU}),
                tex_l(r"$\texttt{mean(x)} \approx E(X)\qquad \texttt{var(x)} \approx V(X)$", 38,
                      {r"\texttt{mean(x)}": BLEU, r"\texttt{var(x)}": BLEU}),
                tex_l(r"$\texttt{table(x)/n} \approx P(X=k)\ \text{ pour chaque valeur } k$", 38, {r"\texttt{table(x)/n}": BLEU}),
            ],
            [
                texte("sum compte les TRUE : c'est un nombre de valeurs, donc on multiplie par n", 26, ["TRUE", "multiplie par n"]),
                texte("sum(table(x)) vaut exactement n : c'est la somme des effectifs, sans hasard", 26, ["exactement n"]),
            ],
        )

        # ── Étape 3, exemple 1 : compter les valeurs qui vérifient une condition ─────────
        X0, L = -1.2, 7.2

        def px(v):
            return X0 + L * v / 4

        code = code_r(["n = 1000", "x = runif(n, 0, 4)", "sum(x >= 3)"], {"runif": BLEU, "sum": ACCENT})
        legende = self.legende("Étape 1 : x vient de runif(n, 0, 4), donc X suit la loi uniforme sur [0 ; 4]", ["runif(n, 0, 4)", "uniforme"])
        titre1 = tex_l(r"$X\sim\mathcal U([0\,;\,4])$", 38).move_to([X0 + L / 2, 2.35, 0])
        bar1 = Rectangle(width=L, height=0.7, stroke_color=BLEU, stroke_width=3,
                         fill_color=teinte(BLEU, 0.35), fill_opacity=1).move_to([X0 + L / 2, 1.7, 0])
        gradu1 = VGroup(*[Text(str(v), font_size=22, color=GRIS).move_to([px(v), 1.1, 0]) for v in (0, 4)])
        self.dezoom(carte, FadeIn(code), FadeIn(legende))
        self.play(FadeIn(titre1), Create(bar1), FadeIn(gradu1), run_time=2)
        self.wait(3.0)

        legende = self.changer(legende, self.legende("Étape 2 : P(X ≥ 3) est la longueur du segment favorable divisée par la longueur totale", ["P(X ≥ 3)", "longueur"]))
        vert = Rectangle(width=L / 4, height=0.7, stroke_color=VERT, stroke_width=3,
                         fill_color=teinte(VERT, 0.55), fill_opacity=1).move_to([px(3.5), 1.7, 0])
        trois = Text("3", font_size=22, color=VERT).move_to([px(3), 1.1, 0])
        self.play(FadeIn(vert), FadeIn(trois), run_time=1.5)
        proba = tex_l(r"$P(X\ge 3)=\dfrac{4-3}{4-0}=\dfrac14$", 34, {r"\dfrac14": ACCENT}).move_to([X0 + L / 2, 0.45, 0])
        self.play(Write(proba), run_time=2)
        self.wait(3.5)

        legende = self.changer(legende, self.legende("Étape 3 : sum compte les TRUE parmi les n = 1000 valeurs de x, donc on multiplie par n", ["TRUE", "multiplie par n"]))
        titre2 = texte("les 1000 valeurs de x : TRUE si x ≥ 3, FALSE sinon", 24, ["TRUE", "FALSE"])
        titre2.scale_to_fit_width(7.0)
        titre2.move_to([X0 + L / 2, -0.35, 0])
        faux = Rectangle(width=L * 0.75, height=0.5, stroke_color=GRIS, stroke_width=3,
                         fill_color=teinte(GRIS, 0.3), fill_opacity=1).move_to([X0 + L * 0.375, -0.95, 0])
        vrai = Rectangle(width=L * 0.25, height=0.5, stroke_color=VERT, stroke_width=3,
                         fill_color=teinte(VERT, 0.55), fill_opacity=1).move_to([X0 + L * 0.875, -0.95, 0])
        eff_faux = Text("750 FALSE", font_size=22, color=GRIS).move_to([X0 + L * 0.375, -1.5, 0])
        eff_vrai = Text("250 TRUE", font_size=22, color=VERT).move_to([X0 + L * 0.875, -1.5, 0])
        self.play(FadeIn(titre2), Create(faux), Create(vrai), run_time=2)
        self.play(FadeIn(eff_faux), FadeIn(eff_vrai))
        detail = self.detail(None, tex_l(r"$\texttt{sum(x >= 3)} \approx n\,P(X\ge 3)=1000\times\dfrac14=250$", 40, {r"250": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Avec « /n », on ne multiplie plus : on obtient directement la probabilité", ["/n", "probabilité"]))
        detail = self.detail(detail, tex_l(r"$\texttt{sum(x >= 3)/n} \approx P(X\ge 3)=\dfrac14=0{,}25$", 40, {r"0{,}25": ACCENT}))
        self.wait(5.5)
        self.vider(titre)

        # ── Étape 3, exemple 2 : moyenne et variance d'une normale ───────────
        def gx(v):
            return 3.4 + (v - 6) * 1.3

        base = -0.9
        code = code_r(["n = 1000", "x = rnorm(n, mean = 6, sd = 0.8)", "mean(x)", "var(x)"],
                      {"rnorm": BLEU, "mean(x)": ACCENT, "var(x)": ACCENT}, 22, 5.4, (-3.5, 0.9))
        legende = self.legende("rnorm(n, mean = 6, sd = 0.8) : loi normale d'espérance 6 et d'écart-type 0,8", ["rnorm(n, mean = 6, sd = 0.8)", "écart-type"])
        axe = Line([gx(3.8), base, 0], [gx(8.2), base, 0], color=GRIS, stroke_width=3)
        grad = VGroup(*[Text(str(v), font_size=20, color=GRIS).move_to([gx(v), base - 0.3, 0]) for v in range(4, 9)])
        courbe = VMobject(color=BLEU, stroke_width=4)
        courbe.set_points_as_corners([[gx(v), base + 5 * densite_normale(v), 0] for v in np.linspace(4, 8, 200)])
        self.play(FadeIn(code), FadeIn(legende))
        self.play(Create(axe), FadeIn(grad), Create(courbe, rate_func=linear), run_time=3)
        self.wait(2.0)

        legende = self.changer(legende, self.legende("mean(x) donne à peu près l'espérance : la loi des grands nombres", ["mean(x)", "espérance"]))
        milieu = DashedLine([gx(6), base, 0], [gx(6), base + 2.65, 0], color=ACCENT, stroke_width=3)
        lab_m = tex(r"$m=6$", 30, couleur=ACCENT).move_to([gx(6), base + 2.95, 0])
        self.play(Create(milieu), FadeIn(lab_m))
        detail = self.detail(None, tex_l(r"$\texttt{mean(x)} \approx E(X)=6$", 42, {r"6": ACCENT}))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("sd est l'écart-type : la variance est son carré, attention au piège", ["écart-type", "carré"]))
        sd_fleche = Arrow([gx(6), base + 0.9, 0], [gx(6.8), base + 0.9, 0], buff=0, color=VERT, stroke_width=5, max_tip_length_to_length_ratio=0.3)
        sd_lab = texte("sd = 0,8", 20, couleur=VERT).move_to([gx(6.5), base + 0.5, 0])
        self.play(GrowArrow(sd_fleche), FadeIn(sd_lab))
        self.wait(2.0)
        detail = self.detail(detail, tex_l(r"$\texttt{var(x)} \approx V(X)=0{,}8^2=0{,}64\quad(\text{et non }0{,}8)$", 40,
                                           {r"0{,}64": ACCENT, r"(\text{et non }0{,}8)": ROUGE}))
        self.wait(6.0)
        self.vider(titre)

        # ── Étape 3, exemple 3 : table() sur une loi discrète ────────────────
        code = code_r(["n = 1000", "d = sample(1:4, n, replace = T)", "table(d)", "sum(table(d))", "table(d)/n"],
                      {"sample": BLEU, "table(d)/n": ACCENT, "sum": ACCENT}, 22, 5.4, (-3.5, 0.9))
        legende = self.legende("sample(1:4, n, replace = T) : chaque valeur de 1 à 4 a la probabilité 1/4", ["sample(1:4, n, replace = T)", "1/4"])
        xs = [0.9, 2.4, 3.9, 5.4]
        barres = VGroup(*[Rectangle(width=1.0, height=2.0, stroke_color=BLEU, stroke_width=3,
                                    fill_color=teinte(BLEU, 0.5), fill_opacity=1).move_to([x, BASE + 1.0, 0]) for x in xs])
        valeurs = VGroup(*[Text(str(k), font_size=22, color=GRIS).move_to([x, BASE - 0.3, 0]) for k, x in zip(range(1, 5), xs)])
        axe = Line([0.2, BASE, 0], [6.1, BASE, 0], color=GRIS, stroke_width=3)
        quarts = VGroup(*[tex(r"$\dfrac14$", 32, couleur=BLEU).move_to([x, BASE + 2.55, 0]) for x in xs])
        self.play(FadeIn(code), FadeIn(legende))
        self.play(Create(axe), FadeIn(valeurs), FadeIn(barres, lag_ratio=0.2), run_time=2.5)
        self.play(FadeIn(quarts))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("table(d) compte chaque valeur : environ n × 1/4 = 250 fois chacune", ["table(d)", "250"]))
        effectifs = VGroup(*[Text("≈ 250", font_size=26, color=ACCENT).move_to([x, BASE + 2.55, 0]) for x in xs])
        self.play(*[ReplacementTransform(a, b) for a, b in zip(quarts, effectifs)])
        detail = self.detail(None, tex_l(r"$\texttt{table(d)} \approx n\times P(X=k)=1000\times\dfrac14=250\ \text{ pour chaque } k$", 38, {r"250": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("sum(table(d)) additionne les effectifs : exactement 1000, aucune approximation", ["exactement 1000"]))
        detail = self.detail(detail, tex_l(r"$\texttt{sum(table(d))} = 1000$", 44, {r"= 1000": VERT}))
        self.play(*[Indicate(e, color=VERT) for e in effectifs])
        self.wait(5.0)

        legende = self.changer(legende, self.legende("table(d)/n donne les fréquences : environ 1/4 = 0,25 pour chaque valeur", ["table(d)/n", "0,25"]))
        freqs = VGroup(*[Text("≈ 0,25", font_size=26, color=ACCENT).move_to([x, BASE + 2.55, 0]) for x in xs])
        self.play(*[ReplacementTransform(a, b) for a, b in zip(effectifs, freqs)])
        detail = self.detail(detail, tex_l(r"$\texttt{table(d)/n} \approx P(X=k)=0{,}25$", 44, {r"0{,}25": ACCENT}))
        self.wait(5.5)
        self.vider(titre)

        # ── Étape 3, exemple 4 : loi géométrique (elle commence à 0) ─────────
        p, n_val = 0.25, 800
        x0, pas, echelle = 0.4, 0.68, 6.5
        code = code_r(["n = 800", "g = rgeom(n, 0.25)", "mean(g)", "var(g)", "sum(g <= 1)"],
                      {"rgeom": BLEU, "mean(g)": ACCENT, "var(g)": ACCENT, "sum": ACCENT}, 22, 5.0, (-4.0, 0.9))
        legende = self.legende("rgeom(n, 0.25) : nombre d'échecs avant le premier succès, la loi commence à 0", ["rgeom(n, 0.25)", "commence à 0"])
        probas = [p * (1 - p) ** k for k in range(9)]
        barres = VGroup(*[Rectangle(width=0.5, height=pk * echelle, stroke_color=VERT, stroke_width=3,
                                    fill_color=teinte(VERT, 0.5), fill_opacity=1).move_to([x0 + k * pas, BASE + pk * echelle / 2, 0])
                          for k, pk in enumerate(probas)])
        axe = Line([x0 - 0.4, BASE, 0], [x0 + 8 * pas + 0.4, BASE, 0], color=GRIS, stroke_width=3)
        grad = VGroup(*[Text(str(k), font_size=20, color=GRIS).move_to([x0 + k * pas, BASE - 0.3, 0]) for k in range(9)])
        vals = VGroup(*[Text(f"{probas[k]:.4f}".rstrip("0").replace(".", ","), font_size=16, color=GRIS).next_to(barres[k], UP, buff=0.08)
                        for k in range(2)])
        self.play(FadeIn(code), FadeIn(legende))
        self.play(Create(axe), FadeIn(grad), FadeIn(barres, lag_ratio=0.1), run_time=3)
        self.play(FadeIn(vals))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("mean(g) ≈ E(G) = (1 − p) / p : ce n'est pas 1 / p, car la loi commence à 0", ["(1 − p) / p", "commence à 0"]))
        marque = Arrow([x0 + 3 * pas, 2.1, 0], [x0 + 3 * pas, 1.45, 0], buff=0, color=ACCENT, stroke_width=5, max_tip_length_to_length_ratio=0.35)
        lab_e = Text("E = 3", font_size=24, color=ACCENT).move_to([x0 + 3 * pas, 2.4, 0])
        faux = Text("1 / p = 4 : faux", font_size=22, color=ROUGE).move_to([x0 + 5.6 * pas, 0.9, 0])
        self.play(GrowArrow(marque), FadeIn(lab_e))
        detail = self.detail(None, tex_l(r"$\texttt{mean(g)} \approx \dfrac{1-p}{p}=\dfrac{0{,}75}{0{,}25}=3$", 40, {r"=3": ACCENT}))
        self.wait(3.0)
        self.play(FadeIn(faux))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("var(g) ≈ V(G) = (1 − p) / p², toujours avec la formule du tableau", ["V(G)"]))
        detail = self.detail(detail, tex_l(r"$\texttt{var(g)} \approx \dfrac{1-p}{p^2}=\dfrac{0{,}75}{0{,}0625}=12$", 40, {r"=12": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("sum(g <= 1) compte g = 0 ou g = 1 : on additionne les deux premiers bâtons, puis × n", ["g = 0", "g = 1", "× n"]))
        self.play(*[barres[k].animate.set_opacity(0.3) for k in range(2, 9)],                   *[barres[k].animate.set_stroke(ACCENT, width=4).set_fill(teinte(ACCENT, 0.6), 1) for k in (0, 1)],
                  *[vals[k].animate.set_color(ACCENT) for k in (0, 1)])
        detail = self.detail(detail, tex_l(r"$F(1)=P(G=0)+P(G=1)=0{,}25+0{,}1875=0{,}4375$", 40, {r"0{,}4375": ACCENT}))
        self.wait(4.0)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(g <= 1)} \approx n\,F(1)=800\times 0{,}4375=350$", 40, {r"350": ACCENT}))
        self.wait(6.0)
        self.vider(titre)

        # ── Les pièges ────────────────────────────────────────────────────
        entete = Text("Les pièges à retenir", font_size=38, weight=BOLD, color=ROUGE).move_to(UP * 2.25)
        pieges = VGroup(
            texte("sum sans « /n » : on compte, donc on multiplie par n", 28, ["sum sans « /n »", "multiplie par n"]),
            texte("rnorm(…, sd = 0.8) : sd est l'écart-type, la variance vaut 0,64", 28, ["écart-type", "0,64"]),
            texte("rgeom commence à 0 : E = (1 − p) / p, pas 1 / p", 28, ["commence à 0"]),
            texte("Deux lois continues : P(b == c) = 0, donc sum(b == c) vaut 0", 28, ["P(b == c) = 0"]),
            texte("sum(table(x)) vaut exactement n, sans hasard", 28, ["exactement n"]),
            texte("Au partiel, on répond la valeur théorique, pas un tirage", 28, ["valeur théorique"]),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        if pieges.width > 12.5:
            pieges.scale_to_fit_width(12.5)
        pieges.next_to(entete, DOWN, buff=0.5).set_x(0)
        self.play(FadeIn(entete, shift=DOWN * 0.2))
        for ligne in pieges:
            self.play(FadeIn(ligne, shift=UP * 0.2))
            self.wait(2.5)
        self.wait(3.0)
        self.fin()

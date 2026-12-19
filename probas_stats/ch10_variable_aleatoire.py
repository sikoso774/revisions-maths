"""Chapitre 10 : variable aléatoire et loi (exercices 3.1.1 à 3.1.4 : somme de deux dés, parité, partition, livres)."""
from common import *
from proba import *

GRAINE = 2026  # simulation Python (le code R du cours est affiché, mais les valeurs viennent de Python)
LOI_S = [(k - 1 if k <= 7 else 13 - k) for k in range(2, 13)]  # nombre de couples de somme k, k = 2..12


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def simulation():
    """Fréquences observées de la somme de deux dés pour n = 100, 1000, 10000 (mêmes tirages, premiers n)."""
    rng = np.random.RandomState(GRAINE)
    s = rng.randint(1, 7, 10000) + rng.randint(1, 7, 10000)
    return {n: np.array([(s[:n] == v).mean() for v in range(2, 13)]) for n in (100, 1000, 10000)}


class Chapitre10(SceneProbas):
    def construct(self):
        titre = self.intro("Variable aléatoire et loi", 10)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "Variable aléatoire",
            ACCENT,
            [
                tex(r"$X:\Omega\longrightarrow E$", 46, {r"X": ACCENT}),
                tex(r"$P_X(A)=P(X\in A)=P\big(\{\omega\mid X(\omega)\in A\}\big)$", 40),
            ],
            [
                texte("Une variable aléatoire associe une valeur au résultat de l'expérience", 26, ["variable aléatoire"]),
                texte("Sa loi « transporte » la probabilité de Ω vers l'ensemble des valeurs", 26, ["loi"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Variable discrète",
            VERT,
            [tex(r"$\sum_i P(X=x_i)=1$", 46)],
            [
                texte("Valeurs en nombre fini ou dénombrable : des masses ponctuelles", 26, ["masses ponctuelles"]),
                texte("On la représente par un diagramme en bâtons", 26, ["diagramme en bâtons"]),
                texte("(les variables continues, avec une densité, viennent au chapitre 12)", 24, couleur=GRIS),
            ],
        )

        # ── Démonstration 1 : la somme de deux dés (exercice 3.1.1) ────────────
        legende = self.legende("On lance deux dés : S est la somme des deux faces", ["S", "somme"])
        centre_grille, c = np.array([-4.4, 0.5, 0.0]), 0.55
        couleurs = color_gradient([BLEU, VERT, VIOLET], 11)

        def pos_case(i, j):  # i = ligne (1er dé), j = colonne (2e dé), 1..6
            return centre_grille + np.array([(j - 3.5) * c, (3.5 - i) * c, 0])

        cases, carres, nombres = [], {}, {}
        for i in range(1, 7):
            for j in range(1, 7):
                s = i + j
                carre = Square(c, stroke_color=couleurs[s - 2], stroke_width=2,
                               fill_color=teinte(couleurs[s - 2], 0.45), fill_opacity=1).move_to(pos_case(i, j))
                nombre = Text(str(s), font_size=22, weight=BOLD, color=BLANC).move_to(pos_case(i, j))
                carres[(i, j)], nombres[(i, j)] = carre, nombre
                cases.append(VGroup(carre, nombre))
        reperes = VGroup(
            *[Text(str(k), font_size=22, color=GRIS).move_to(pos_case(1, k) + UP * 0.48) for k in range(1, 7)],
            *[Text(str(k), font_size=22, color=GRIS).move_to(pos_case(k, 1) + LEFT * 0.48) for k in range(1, 7)],
        )
        self.dezoom(carte, FadeIn(legende), LaggedStart(*[FadeIn(g, scale=0.7) for g in cases], lag_ratio=0.03), FadeIn(reperes))
        self.wait(2.0)
        legende = self.changer(legende, self.legende("Ligne : premier dé. Colonne : deuxième dé. Chaque case affiche la somme", ["Ligne", "Colonne"]))
        self.wait(3.0)

        legende = self.changer(legende, self.legende("Combien de cases donnent S = 5 ? On les repère…", ["S = 5"]))
        cinq = [(1, 4), (2, 3), (3, 2), (4, 1)]
        self.play(*[carres[k].animate.set_stroke(ACCENT, width=5) for k in cinq])
        self.play(*[Indicate(nombres[k], color=ACCENT, scale_factor=1.4) for k in cinq])
        detail = self.detail(None, tex(r"$P(S=5)=P\big(\{(1,4),(2,3),(3,2),(4,1)\}\big)=\dfrac{4}{36}$", 40, {r"\dfrac{4}{36}": ACCENT}))
        self.wait(5.0)
        self.play(*[carres[k].animate.set_stroke(couleurs[3], width=2) for k in cinq])

        # regroupement en colonnes : le diagramme en bâtons de la loi
        base_y, cote, x0, pas_x = -1.2, 0.5, -1.3, 0.62
        legende = self.changer(legende, self.legende("On regroupe les cases qui ont la même somme : chaque colonne est un bâton de la loi", ["même somme", "bâton"]))
        deplacements, empilees, compteur = [], {s: [] for s in range(2, 13)}, {s: 0 for s in range(2, 13)}
        for s in range(2, 13):
            for (i, j) in [(i, s - i) for i in range(1, 7) if 1 <= s - i <= 6]:
                k = compteur[s]
                compteur[s] += 1
                cible = Square(cote, stroke_color=couleurs[s - 2], stroke_width=2,
                               fill_color=teinte(couleurs[s - 2], 0.45), fill_opacity=1)
                cible.move_to([x0 + (s - 2) * pas_x, base_y + cote / 2 + k * (cote + 0.02), 0])
                deplacements.append(ReplacementTransform(carres[(i, j)].copy(), cible))
                empilees[s].append(cible)
        valeurs_s = VGroup(*[Text(str(s), font_size=22, weight=BOLD, color=couleurs[s - 2]).move_to([x0 + (s - 2) * pas_x, base_y - 0.3, 0])
                              for s in range(2, 13)])
        self.play(LaggedStart(*deplacements, lag_ratio=0.04), FadeIn(valeurs_s, shift=UP * 0.1),
                  *[nombres[k].animate.set_opacity(0.0) for k in nombres], run_time=5)
        self.wait(2.0)
        effectifs = VGroup(*[Tex(f"${n}$", font_size=30, color=ACCENT).move_to([x0 + (s - 2) * pas_x, base_y + n * (cote + 0.02) + 0.25, 0])
                              for s, n in zip(range(2, 13), LOI_S)])
        legende = self.changer(legende, self.legende("36 cases de probabilité 1/36 : la loi se lit sur la hauteur des bâtons", ["36 cases", "1/36"]))
        self.play(FadeIn(effectifs, lag_ratio=0.1), run_time=2)
        detail = self.detail(detail, tex(r"$P(S=s)=\dfrac{\text{nombre de cases}}{36}\qquad 1+2+3+4+5+6+5+4+3+2+1=36$", 36))
        self.wait(5.0)
        self.play(Indicate(VGroup(*empilees[7]), color=ACCENT, scale_factor=1.05))
        legende = self.changer(legende, self.legende("Somme la plus probable : 7, avec P(S = 7) = 6/36. Extrêmes 2 et 12 : 1/36", ["6/36"]))
        self.wait(5.0)
        self.vider(titre)

        # ── Simulation (exercice 3.1.1, code R) ─────────────────────────────────
        code = bloc_code(
            [(0, "n = 100"), (0, "d1 = sample(1:6, n, replace = T)"), (0, "d2 = sample(1:6, n, replace = T)"),
             (0, "s = d1 + d2"), (0, "tab.s = table(s)"), (0, "plot(tab.s)")],
            "Code R du cours", {"sample": ACCENT, "table": ACCENT, "plot": ACCENT}, taille=26,
        )
        legende = self.legende("Et si on ne connaissait pas la loi ? On simule 100 lancers de deux dés", ["simule"])
        self.play(FadeIn(code, shift=UP * 0.2), FadeIn(legende))
        self.wait(4.0)
        note = texte("Valeurs simulées en Python\n(graine fixe) : le code R\nest donné pour référence", 20, couleur=GRIS)
        note.move_to([-3.9, -0.6, 0])

        sim = simulation()
        theorie = np.array(LOI_S) / 36
        base_y2, echelle, x_g, pas2 = -1.0, 14.0, 0.9, 0.52

        def barres(freq, couleur, rempli=True):
            groupe = VGroup()
            for k, f in enumerate(freq):
                h = max(float(f) * echelle, 0.01)
                r = Rectangle(width=0.42, height=h, stroke_color=couleur, stroke_width=2 if rempli else 3,
                              fill_color=teinte(couleur, 0.6), fill_opacity=1 if rempli else 0)
                r.move_to([x_g + k * pas2, base_y2 + h / 2, 0])
                groupe.add(r)
            return groupe

        axe = Line([x_g - 0.4, base_y2, 0], [x_g + 10 * pas2 + 0.4, base_y2, 0], color=GRIS, stroke_width=3)
        graduations = VGroup(*[Text(str(s), font_size=20, color=GRIS).move_to([x_g + (s - 2) * pas2, base_y2 - 0.3, 0]) for s in range(2, 13)])
        theo = barres(theorie, GRIS, rempli=False)
        obs = barres(sim[100], BLEU)
        etiquette_n = Tex(r"$n=100$", font_size=40, color=ACCENT).move_to([3.5, 2.0, 0])
        self.play(code.animate.scale(0.6).to_corner(UL, buff=0.4).shift(DOWN * 0.7), FadeIn(note), run_time=1.5)
        self.play(Create(axe), FadeIn(graduations), FadeIn(obs, lag_ratio=0.1), FadeIn(etiquette_n), run_time=2.5)
        self.wait(2.0)
        legende = self.changer(legende, self.legende("Bleu : fréquences observées. Contours gris : probabilités théoriques", ["observées", "théoriques"]))
        self.play(Create(theo), run_time=2)
        ecart = float(np.abs(sim[100] - theorie).max())
        detail = self.detail(None, tex(r"Les bâtons observés s'approchent de la loi sans la copier exactement", 38))
        self.wait(4.0)
        for n in (1000, 10000):
            nouveau = barres(sim[n], BLEU)
            nouvelle_etiquette = Tex(f"$n={n:,}$".replace(",", r"\,"), font_size=40, color=ACCENT).move_to([3.5, 2.0, 0])
            self.play(Transform(obs, nouveau), Transform(etiquette_n, nouvelle_etiquette), run_time=2.5)
            self.wait(3.0)
        legende = self.changer(legende, self.legende("Quand n grandit, le diagramme se stabilise : loi des grands nombres", ["loi des grands nombres"]))
        detail = self.detail(detail, tex(r"$\text{fréquence observée}\;\longrightarrow\;P(S=s)\quad\text{quand } n\to\infty$", 40))
        self.wait(6.0)
        self.vider(titre)

        # ── Démonstration 2 : la parité (exercice 3.1.2) ────────────────────────
        legende = self.legende("Une variable aléatoire n'est pas forcément un nombre : ici X = parité", ["parité"])
        disques = [disque(k, BLANC, rayon=0.36, taille=26).move_to([(k - 6) * 1.0, 1.7, 0]) for k in range(1, 12)]
        cadre_omega = univers(12.6, 1.5, [0, 1.7, 0])
        self.play(Create(cadre_omega), LaggedStart(*[FadeIn(d, scale=0.7) for d in disques], lag_ratio=0.1), FadeIn(legende), run_time=3)
        detail = self.detail(None, tex(r"$\Omega=\{1,2,\dots,11\}$, probabilité uniforme : chaque entier a la probabilité $\dfrac{1}{11}$", 36, {r"\dfrac{1}{11}": ACCENT}))
        self.wait(4.0)
        legende = self.changer(legende, self.legende("Pairs en vert, impairs en violet", ["Pairs", "impairs"]))
        anims = []
        for k, d in enumerate(disques, start=1):
            c = VERT if k % 2 == 0 else VIOLET
            anims += [d[0].animate.set_stroke(c), d[1].animate.set_color(c)]
        self.play(*anims)
        self.wait(2.0)

        legende = self.changer(legende, self.legende("On range les 11 entiers en une barre de longueur 1, un segment par entier", ["barre de longueur 1"]))
        largeur_seg, y_barre = 10 / 11, -0.45
        segments = VGroup(*[
            Rectangle(width=largeur_seg, height=0.9, stroke_color=BLANC, stroke_width=2,
                      fill_color=teinte(VERT if k % 2 == 0 else VIOLET, 0.5), fill_opacity=1)
            for k in range(1, 12)
        ])
        # les pairs sont groupés à gauche, les impairs à droite
        ordre = [k for k in range(1, 12) if k % 2 == 0] + [k for k in range(1, 12) if k % 2 == 1]
        deplacements = []
        for rang, k in enumerate(ordre):
            seg = segments[k - 1]
            seg.move_to([-5 + largeur_seg * (rang + 0.5), y_barre, 0])
            deplacements.append(FadeIn(seg, shift=DOWN * 0.3))
        self.play(LaggedStart(*deplacements, lag_ratio=0.1), run_time=2.5)
        accolade_p = Brace(VGroup(*[segments[k - 1] for k in range(2, 11, 2)]), DOWN, color=VERT, buff=0.1)
        accolade_i = Brace(VGroup(*[segments[k - 1] for k in range(1, 12, 2)]), DOWN, color=VIOLET, buff=0.1)
        nom_p = Tex(r"pair : $\{2,4,6,8,10\}$", font_size=32, color=VERT).next_to(accolade_p, DOWN, buff=0.1)
        nom_i = Tex(r"impair : $\{1,3,5,7,9,11\}$", font_size=32, color=VIOLET).next_to(accolade_i, DOWN, buff=0.1)
        self.play(GrowFromCenter(accolade_p), GrowFromCenter(accolade_i), FadeIn(nom_p), FadeIn(nom_i))
        detail = self.detail(detail, tex(r"$P(X=\text{pair})=\dfrac{5}{11}\qquad P(X=\text{impair})=\dfrac{6}{11}$", 42, {r"\dfrac{5}{11}": VERT, r"\dfrac{6}{11}": VIOLET}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Il y a plus d'impairs que de pairs : la loi n'est pas 1/2 – 1/2", ["plus d'impairs"]))
        self.wait(5.0)
        self.vider(titre)

        # ── Démonstration 3 : retrouver une loi par partition (exercice 3.1.3) ─────────
        legende = self.legende("Données : P(X = a) = 1/3 et P(X dans {b, c}) = 1/3", ["P(X = a) = 1/3", "P(X dans {b, c}) = 1/3"])
        u, y_b, h_b = 10 / 9, 0.2, 1.0  # une unité = un neuvième
        x_g3 = -5.0

        def segment(debut, taille, couleur, nom, valeur):
            """Bande de la barre de longueur 1 : `debut` et `taille` en neuvièmes."""
            r = Rectangle(width=taille * u, height=h_b, stroke_color=BLANC, stroke_width=2,
                          fill_color=teinte(couleur, 0.45), fill_opacity=1).move_to([x_g3 + (debut + taille / 2) * u, y_b, 0])
            etiquette_nom = Tex(nom, font_size=36, color=couleur).next_to(r, UP, buff=0.15)
            etiquette_val = Tex(valeur, font_size=34).move_to(r.get_center())
            return r, etiquette_nom, etiquette_val

        sa, na, va = segment(0, 3, VERT, r"$a$", r"$\dfrac{1}{3}$")
        sbc, nbc, vbc = segment(3, 3, BLEU, r"$\{b,c\}$", r"$\dfrac{1}{3}$")
        sd, nd, vd = segment(6, 3, VIOLET, r"$d$", r"$?$")
        self.play(FadeIn(legende), Create(VGroup(sa, sbc, sd)), FadeIn(VGroup(na, nbc, nd)), FadeIn(VGroup(va, vbc, vd)))
        self.wait(4.0)
        legende = self.changer(legende, self.legende("Question 1 : {a}, {b, c} et {d} forment une partition, la somme vaut 1", ["partition", "1"]))
        detail = self.detail(None, tex(r"$P(X=d)=1-\dfrac{1}{3}-\dfrac{1}{3}=\dfrac{1}{3}$", 44))
        self.play(Transform(vd, Tex(r"$\dfrac{1}{3}$", font_size=34, color=ACCENT).move_to(vd)))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Question 2 : P(X dans {c, d}) = 4/9. On sépare b et c", ["P(X dans {c, d}) = 4/9"]))
        sb, nb, vb = segment(3, 2, BLEU, r"$b$", r"$?$")
        sc, nc, vc = segment(5, 1, ACCENT, r"$c$", r"$?$")
        self.play(FadeOut(VGroup(sbc, nbc, vbc)), FadeIn(VGroup(sb, nb, vb, sc, nc, vc)))
        acc = Brace(VGroup(sc, sd), DOWN, color=ACCENT, buff=0.12)
        acc_val = Tex(r"$P(X\in\{c,d\})=\dfrac{4}{9}$", font_size=36, color=ACCENT).next_to(acc, DOWN, buff=0.1)
        self.play(GrowFromCenter(acc), FadeIn(acc_val))
        detail = self.detail(detail, tex(r"$P(X=b)=1-\dfrac{1}{3}-\dfrac{4}{9}=\dfrac{2}{9}$", 44, {r"\dfrac{2}{9}": ACCENT}))
        self.play(Transform(vb, Tex(r"$\dfrac{2}{9}$", font_size=34, color=ACCENT).move_to(vb)))
        self.wait(5.0)
        detail = self.detail(detail, tex(r"$P(X=c)=P(X\in\{b,c\})-P(X=b)=\dfrac{1}{3}-\dfrac{2}{9}=\dfrac{1}{9}$", 38, {r"\dfrac{1}{9}": ACCENT}))
        self.play(Transform(vc, Tex(r"$\dfrac{1}{9}$", font_size=30, color=ACCENT).move_to(vc)))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("Vérification : P(X = d) = 4/9 − 1/9 = 1/3, comme à la question 1", ["comme à la question 1"]))
        detail = self.detail(detail, tex(r"$\dfrac{3}{9}+\dfrac{2}{9}+\dfrac{1}{9}+\dfrac{3}{9}=1$", 44))
        self.wait(6.0)
        self.vider(titre)

        # ── Démonstration 4 : les livres achetés (exercice 3.1.4) ───────────────────
        self.livres(titre)

        # ── À retenir ──────────────────────────────────────────────────────────
        carte = self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"$P_X(A)=P(X\in A)$", 44),
                tex(r"$\sum_i P(X=x_i)=1$", 44),
            ],
            [
                texte("Sa loi dit avec quelle probabilité chaque valeur est prise", 26, ["loi"]),
                texte("Loi d'une somme : compter les cas favorables, diviser par le total", 26, ["compter", "diviser"]),
                texte("Loi inconnue : partitionner, poser les équations, la somme fait 1", 26, ["équations", "la somme fait 1"]),
            ],
        )
        self.fin()

    def livres(self, titre):
        """Exercice 3.1.4 : retrouver p0..p4 à partir de probabilités cumulées."""
        legende = self.legende("On note p_i = P(X = i) et on traduit chaque donnée en équation", ["p_i = P(X = i)", "équation"])
        equations = [
            tex(r"$p_0+p_1=P(0\le X\le 1)=0{,}6$", 32),
            tex(r"$p_1+p_2=P(1\le X\le 2)=0{,}5$", 32),
            tex(r"$p_0+p_1+p_2=P(0\le X<3)=0{,}8$", 32),
            tex(r"$p_3=P(X\ge 4)$", 32),
            tex(r"$p_4=P(X\ge 5)$", 32),
        ]
        colonne = VGroup(*equations).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([-3.3, 0.5, 0])
        self.play(FadeIn(legende), LaggedStart(*[FadeIn(e, shift=RIGHT * 0.3) for e in equations], lag_ratio=0.6), run_time=4)
        self.wait(4.0)

        base_y, echelle, x_g, pas = -1.0, 8.0, 1.5, 0.95
        axe = Line([x_g - 0.6, base_y, 0], [x_g + 5 * pas + 0.6, base_y, 0], color=GRIS, stroke_width=3)
        noms = VGroup(*[Tex(t, font_size=30, color=GRIS).move_to([x_g + k * pas, base_y - 0.35, 0]) for k, t in enumerate(["$0$", "$1$", "$2$", "$3$", "$4$", r"$\geq 5$"])])
        entete = Tex(r"$i$", font_size=30, color=GRIS).move_to([x_g - 1.0, base_y - 0.35, 0])
        self.play(Create(axe), FadeIn(noms), FadeIn(entete))

        valeurs = [0.3, 0.3, 0.2, 0.1, 0.05, 0.05]
        barres = {}

        def faire_barre(k, couleur=VERT):
            h = valeurs[k] * echelle
            r = Rectangle(width=0.6, height=h, stroke_color=couleur, stroke_width=2,
                          fill_color=teinte(couleur, 0.55), fill_opacity=1).move_to([x_g + k * pas, base_y + h / 2, 0])
            txt = Tex("$" + str(valeurs[k]).replace(".", "{,}") + "$", font_size=28, color=ACCENT).next_to(r, UP, buff=0.1)
            barres[k] = VGroup(r, txt)
            return barres[k]

        def marquer(i):
            return SurroundingRectangle(equations[i], color=ACCENT, buff=0.1, corner_radius=0.08, stroke_width=3)

        legende = self.changer(legende, self.legende("On soustrait deux équations : (3) − (1) donne p2", ["(3) − (1)", "p2"]))
        cadre = VGroup(marquer(0), marquer(2))
        self.play(Create(cadre))
        detail = self.detail(None, tex(r"$p_2=0{,}8-0{,}6=0{,}2$", 44, {r"0{,}2": ACCENT}))
        self.play(GrowFromEdge(faire_barre(2), DOWN))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Puis (2) donne p1", ["(2)", "p1"]))
        self.play(FadeOut(cadre))
        cadre = marquer(1)
        self.play(Create(cadre))
        detail = self.detail(detail, tex(r"$p_1=0{,}5-p_2=0{,}5-0{,}2=0{,}3$", 44, {r"0{,}3": ACCENT}))
        self.play(GrowFromEdge(faire_barre(1), DOWN))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Puis (1) donne p0", ["(1)", "p0"]))
        self.play(FadeOut(cadre))
        cadre = marquer(0)
        self.play(Create(cadre))
        detail = self.detail(detail, tex(r"$p_0=0{,}6-p_1=0{,}6-0{,}3=0{,}3$", 44, {r"0{,}3": ACCENT}))
        self.play(GrowFromEdge(faire_barre(0), DOWN))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Reste de la loi : P(X ≥ 3) = 1 − 0,8 = 0,2", ["P(X ≥ 3)", "0,2"]))
        self.play(FadeOut(cadre))
        detail = self.detail(detail, tex(r"$P(X\ge 3)=1-P(X\le 2)=1-0{,}8=0{,}2$", 44, {r"0{,}2": ACCENT}))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Comme P(X = 3) = P(X ≥ 4), ces 0,2 se partagent en deux parts égales", ["deux parts égales"]))
        cadre = marquer(3)
        self.play(Create(cadre))
        detail = self.detail(detail, tex(r"$P(X\ge 3)=p_3+P(X\ge 4)=2\,p_3\quad\Rightarrow\quad p_3=0{,}1$", 42, {r"0{,}1": ACCENT}))
        self.play(GrowFromEdge(faire_barre(3), DOWN))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("Même raisonnement : P(X ≥ 4) = 0,1 se partage entre p4 et P(X ≥ 5)", ["p4", "P(X ≥ 5)"]))
        self.play(FadeOut(cadre))
        cadre = marquer(4)
        self.play(Create(cadre))
        detail = self.detail(detail, tex(r"$P(X\ge 4)=p_4+P(X\ge 5)=2\,p_4\quad\Rightarrow\quad p_4=0{,}05$", 42, {r"0{,}05": ACCENT}))
        self.play(GrowFromEdge(faire_barre(4), DOWN))
        self.wait(2.0)
        self.play(GrowFromEdge(faire_barre(5, VIOLET), DOWN))
        self.wait(4.0)

        legende = self.changer(legende, self.legende("Contrôle : la somme des barres vaut 1", ["1"]))
        self.play(FadeOut(cadre))
        detail = self.detail(detail, tex(r"$0{,}3+0{,}3+0{,}2+0{,}1+0{,}05+0{,}05=1$", 44))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Piège : P(0 ≤ X < 3) s'arrête à 2. Pour une v.a. entière, P(X ≤ 2) = P(X < 3)", ["s'arrête à 2"]))
        self.wait(5.0)
        self.vider(titre)

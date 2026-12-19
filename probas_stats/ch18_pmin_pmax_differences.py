"""Chapitre 18 : pmin, pmax et différence de deux tirages discrets (tableau des cases équiprobables)."""
from common import *
from proba import *

CASE = 0.9
COLS_X = [0.4, 1.3, 2.2]
ROWS_Y = [1.5, 0.6, -0.3]


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def tex_l(contenu, taille=36, cles=None, largeur=12.8):
    t = tex(contenu, taille, cles)
    if t.width > largeur:
        t.scale_to_fit_width(largeur)
    return t


def code_r(lignes, cles, taille=22, largeur_max=5.0, centre=(-4.0, 1.4)):
    bloc = bloc_code([(0, ligne) for ligne in lignes], "Programme R", cles, taille)
    if bloc.width > largeur_max:
        bloc.scale_to_fit_width(largeur_max)
    return bloc.move_to([centre[0], centre[1], 0])


def moins(v):
    return str(v).replace("-", "−")


def table_cases(fonction, couleurs):
    """Table 3×3 des couples (d1, d2) ; colonne = d1, ligne = d2 ; chaque case affiche fonction(d1, d2)."""
    cases, nombres, par_valeur = VGroup(), VGroup(), {}
    for r, d2 in enumerate((1, 2, 3)):
        for c, d1 in enumerate((1, 2, 3)):
            v = fonction(d1, d2)
            carre = Square(CASE, stroke_color=couleurs[v], stroke_width=3, fill_color=teinte(couleurs[v], 0.45),
                           fill_opacity=1).move_to([COLS_X[c], ROWS_Y[r], 0])
            nombre = Text(moins(v), font_size=30, color=BLANC).move_to(carre)
            cases.add(carre)
            nombres.add(nombre)
            par_valeur.setdefault(v, []).append((carre, nombre))
    return cases, nombres, par_valeur


def panneau(lettre, lignes, pas):
    """Colonne de droite : pour chaque valeur, une pastille et P(X = v) = k/9 ; lignes = [(v, k, couleur)]."""
    groupe = VGroup()
    for i, (v, k, couleur) in enumerate(lignes):
        y = 1.75 - i * pas
        pastille = Square(0.26, stroke_color=couleur, stroke_width=2, fill_color=teinte(couleur, 0.6), fill_opacity=1).move_to([3.75, y, 0])
        formule = tex(rf"$P({lettre}={moins(v)})={k}/9$".replace("−", "-"), 28, couleur=BLANC)
        if formule.width > 2.3:
            formule.scale_to_fit_width(2.3)
        formule.move_to([4.05, y, 0], aligned_edge=LEFT)
        groupe.add(VGroup(pastille, formule))
    return groupe


class Chapitre18(SceneProbas):
    def construct(self):
        titre = self.intro("pmin, pmax et différence de deux tirages", 18)

        # ── Théorie ───────────────────────────────────────────────────────
        carte = self.carte(
            "Terme à terme, ou un seul nombre ?",
            ACCENT,
            [
                tex_l(r"$\texttt{pmax(x, y)}$ : le plus grand de $x_i$ et $y_i$, pour chaque $i$", 38, {r"\texttt{pmax(x, y)}": BLEU}),
                tex_l(r"$\texttt{max(x, y)}$ : un seul nombre, le plus grand de tout le vecteur", 38, {r"\texttt{max(x, y)}": ROUGE}),
                tex_l(r"$P(M=m)=\dfrac{\text{cases du tableau où }M=m}{\text{nombre de cases}}$", 38),
            ],
            [
                texte("Deux tirages indépendants : on dresse le tableau de tous les couples, chaque case est équiprobable", 26, ["équiprobable"]),
                texte("On lit la loi de la nouvelle variable en comptant les cases, puis on calcule E, V ou P", 26, ["comptant", "loi"]),
            ],
        )

        # ── Exemple 1 : pmax ─────────────────────────────────────────────
        couleurs_pos = {1: BLEU, 2: VERT, 3: ACCENT}
        code = code_r(["n = 900", "d1 = sample(1:3, n, replace = T)", "d2 = sample(1:3, n, replace = T)", "m = pmax(d1, d2)"],
                      {"sample": BLEU, "pmax": ACCENT})
        legende = self.legende("d1 et d2 : deux tirages indépendants dans {1, 2, 3} ; m = pmax(d1, d2) est le plus grand des deux", ["pmax(d1, d2)"])
        cases, nombres, par_valeur = table_cases(max, couleurs_pos)
        etiq_col = VGroup(*[Text(str(v), font_size=22, color=GRIS).move_to([COLS_X[v - 1], 2.15, 0]) for v in (1, 2, 3)])
        etiq_lig = VGroup(*[Text(str(v), font_size=22, color=GRIS).move_to([-0.35, ROWS_Y[v - 1], 0]) for v in (1, 2, 3)])
        nom_col = tex(r"$d_1$", 28, couleur=GRIS).move_to([3.1, 2.15, 0])
        nom_lig = tex(r"$d_2$", 28, couleur=GRIS).move_to([-0.35, 2.15, 0])
        self.dezoom(carte, FadeIn(code), FadeIn(legende), FadeIn(etiq_col), FadeIn(etiq_lig), FadeIn(nom_col), FadeIn(nom_lig))
        self.play(FadeIn(cases, lag_ratio=0.1), run_time=2)
        self.play(FadeIn(nombres, lag_ratio=0.1), run_time=2)
        self.wait(3.0)

        legende = self.changer(legende, self.legende("Les 9 couples (d1, d2) sont équiprobables : on compte les cases de chaque valeur de m", ["équiprobables", "compte"]))
        loi = panneau("M", [(1, 1, BLEU), (2, 3, VERT), (3, 5, ACCENT)], 0.75)
        for v, ligne in zip((1, 2, 3), loi):
            self.play(*[Indicate(c, color=couleurs_pos[v], scale_factor=1.12) for c, _ in par_valeur[v]], FadeIn(ligne), run_time=1.6)
            self.wait(0.6)
        self.wait(3.0)

        def poser(ancien, commande):
            q = Text(commande, font=POLICE, font_size=26, color=ACCENT)
            if q.width > 5.0:
                q.scale_to_fit_width(5.0)
            q.move_to([-4.0, -0.05, 0])
            self.play(*[FadeOut(m) for m in ancien], FadeIn(q), run_time=1.0)
            return [q]

        legende = self.changer(legende, self.legende("table(m)/n donne la loi de m : on retrouve les fréquences 1/9, 3/9 et 5/9", ["table(m)/n", "loi"]))
        gauche = poser([], "table(m)/n")
        detail = self.detail(None, tex_l(r"$\texttt{table(m)/n}\approx\Big(\dfrac19,\ \dfrac39,\ \dfrac59\Big)\approx(0{,}11\ ;\ 0{,}33\ ;\ 0{,}56)$", 38, {r"0{,}11": BLEU, r"0{,}33": VERT, r"0{,}56": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("mean(m) ≈ E(M) : on additionne chaque valeur multipliée par son nombre de cases, divisé par 9", ["E(M)"]))
        gauche = poser(gauche, "mean(m)")
        detail = self.detail(detail, tex_l(r"$\texttt{mean(m)}\approx E(M)=\dfrac{1\times 1+2\times 3+3\times 5}{9}=\dfrac{22}{9}\approx 2{,}44$", 38, {r"2{,}44": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("sum(m == 3) compte les cases où le maximum vaut 3 : 5 cases sur 9, puis × n", ["m == 3", "× n"]))
        gauche = poser(gauche, "sum(m == 3)")
        autres = [x for v in (1, 2) for pair in par_valeur[v] for x in pair]
        self.play(*[x.animate.set_opacity(0.25) for x in autres], run_time=1.0)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(m == 3)}\approx n\,P(M=3)=900\times\dfrac59=500$", 40, {r"500": ACCENT}))
        self.wait(6.0)
        self.play(*[x.animate.set_opacity(1) for x in autres], run_time=0.8)

        legende = self.changer(legende, self.legende("var(m) ≈ V(M) = E(M²) − E(M)² : on calcule d'abord E(M²) avec les mêmes cases", ["V(M)", "E(M²)"]))
        gauche = poser(gauche, "var(m)")
        detail = self.detail(detail, tex_l(r"$\texttt{var(m)}\approx\dfrac{1+4\times 3+9\times 5}{9}-\Big(\dfrac{22}{9}\Big)^2=\dfrac{58}{9}-\dfrac{484}{81}=\dfrac{38}{81}\approx 0{,}47$", 36, {r"0{,}47": ACCENT}))
        self.wait(7.0)

        # ── Exemple 2 : pmin, le miroir ──────────────────────────────────
        legende = self.changer(legende, self.legende("Avec pmin, c'est le plus petit : le même tableau, mais les cases se répartissent à l'envers", ["pmin", "plus petit"]))
        code2 = code_r(["n = 900", "d1 = sample(1:3, n, replace = T)", "d2 = sample(1:3, n, replace = T)", "m = pmin(d1, d2)"],
                       {"sample": BLEU, "pmin": ACCENT})
        cases2, nombres2, par_valeur2 = table_cases(min, couleurs_pos)
        loi2 = panneau("M", [(1, 5, BLEU), (2, 3, VERT), (3, 1, ACCENT)], 0.75)
        self.play(FadeOut(code), FadeIn(code2), FadeOut(cases), FadeOut(nombres), FadeOut(loi),
                  FadeIn(cases2), FadeIn(nombres2), FadeIn(loi2), run_time=2)
        gauche = poser(gauche, "sum(m == 1)")
        detail = self.detail(detail, tex_l(r"$\texttt{sum(m == 1)}\approx n\,P(M=1)=900\times\dfrac59=500$", 40, {r"500": ACCENT}))
        self.wait(5.0)
        gauche = poser(gauche, "mean(m)")
        detail = self.detail(detail, tex_l(r"$\texttt{mean(m)}\approx\dfrac{1\times 5+2\times 3+3\times 1}{9}=\dfrac{14}{9}\approx 1{,}56$", 40, {r"1{,}56": ACCENT}))
        self.wait(6.0)
        self.vider(titre)

        # ── Exemple 3 : la différence d = d1 − d2 ───────────────────────
        couleurs_diff = {-2: VIOLET, -1: BLEU, 0: VERT, 1: ACCENT, 2: ROUGE}
        code = code_r(["n = 900", "d1 = sample(1:3, n, replace = T)", "d2 = sample(1:3, n, replace = T)", "d = d1 - d2"],
                      {"sample": BLEU})
        legende = self.legende("d = d1 − d2 : la différence prend les valeurs de −2 à 2, avec les mêmes 9 cases équiprobables", ["d = d1 − d2", "équiprobables"])
        cases, nombres, par_valeur = table_cases(lambda a, b: a - b, couleurs_diff)
        loi = panneau("D", [(v, k, couleurs_diff[v]) for v, k in ((-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1))], 0.5)
        self.play(FadeIn(code), FadeIn(legende), FadeIn(etiq_col), FadeIn(etiq_lig), FadeIn(nom_col), FadeIn(nom_lig), run_time=1.5)
        self.play(FadeIn(cases, lag_ratio=0.1), FadeIn(nombres, lag_ratio=0.1), run_time=2.5)
        self.play(FadeIn(loi, lag_ratio=0.2), run_time=2)
        self.wait(4.0)

        legende = self.changer(legende, self.legende("mean(d) ≈ E(d1) − E(d2) = 2 − 2 : la moyenne se calcule sans tableau", ["E(d1) − E(d2)"]))
        gauche = poser([], "mean(d)")
        detail = self.detail(None, tex_l(r"$\texttt{mean(d)}\approx E(d_1)-E(d_2)=2-2=0$", 42, {r"=0": ACCENT}))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("d == 0 correspond à la diagonale : 3 cases sur 9", ["d == 0", "diagonale"]))
        gauche = poser(gauche, "sum(d == 0)/n")
        autres = [x for v in (-2, -1, 1, 2) for pair in par_valeur[v] for x in pair]
        self.play(*[x.animate.set_opacity(0.25) for x in autres], run_time=1.0)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(d == 0)/n}\approx P(D=0)=\dfrac39=\dfrac13\approx 0{,}33$", 40, {r"0{,}33": ACCENT}))
        self.wait(6.0)
        self.play(*[x.animate.set_opacity(1) for x in autres], run_time=0.8)

        legende = self.changer(legende, self.legende("var(d) : les variances s'ajoutent, même pour une différence, car d1 et d2 sont indépendantes", ["s'ajoutent", "indépendantes"]))
        gauche = poser(gauche, "var(d)")
        detail = self.detail(detail, tex_l(r"$\texttt{var(d)}\approx V(d_1)+V(d_2)=\dfrac23+\dfrac23=\dfrac43\approx 1{,}33$", 40, {r"1{,}33": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("sum(table(d)) additionne les effectifs : exactement 900, sans approximation", ["exactement 900"]))
        gauche = poser(gauche, "sum(table(d))")
        detail = self.detail(detail, tex_l(r"$\texttt{sum(table(d))}=900$", 44, {r"=900": VERT}))
        self.wait(5.0)
        self.vider(titre)

        # ── Pièges ────────────────────────────────────────────────────────
        entete = Text("À retenir", font_size=38, weight=BOLD, color=ROUGE).move_to(UP * 2.25)
        lignes = VGroup(
            texte("pmin et pmax travaillent terme à terme ; min et max rendent un seul nombre", 28, ["terme à terme", "un seul nombre"]),
            texte("Dresser le tableau des cases équiprobables avant de répondre", 28, ["tableau des cases"]),
            texte("E(d1 − d2) = E(d1) − E(d2) : la moyenne ne demande pas de tableau", 28, ["E(d1) − E(d2)"]),
            texte("V(d1 − d2) = V(d1) + V(d2) si les tirages sont indépendants : on ajoute", 28, ["V(d1) + V(d2)", "on ajoute"]),
            texte("table(x) compte, table(x)/n donne la loi, sum(table(x)) vaut exactement n", 28, ["exactement n"]),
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

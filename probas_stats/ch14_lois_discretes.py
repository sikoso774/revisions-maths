"""Chapitre 14 : lois discrètes usuelles (exercices 3.2.1 à 3.2.3 : binomiale, Poisson, géométrique, simulation)."""
from common import *
from proba import *
from math import comb, exp, factorial

GRAINE = 2026  # simulation Python (le code R du cours est affiché, mais les valeurs viennent de Python)
BASE = -1.0  # ordonnée écran de l'axe des abscisses des diagrammes en bâtons
PROB, TAILLE, LAMBDA = 0.6, 10, 3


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


def poisson(lam, k):
    return exp(-lam) * lam ** k / factorial(k)


def binomiale(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def batons(valeurs, x0, pas, echelle, largeur, couleur, rempli=True):
    """Diagramme en bâtons : un rectangle par valeur (centré sur x0 + k·pas)."""
    groupe = VGroup()
    for k, v in enumerate(valeurs):
        h = max(float(v) * echelle, 0.012)
        r = Rectangle(width=largeur, height=h, stroke_color=couleur, stroke_width=2 if rempli else 3,
                      fill_color=teinte(couleur, 0.6), fill_opacity=1 if rempli else 0)
        r.move_to([x0 + k * pas, BASE + h / 2, 0])
        groupe.add(r)
    return groupe


def axe_batons(x0, pas, n, depart=0):
    """Axe horizontal + graduations k = depart … depart + n − 1."""
    axe = Line([x0 - pas * 0.6, BASE, 0], [x0 + (n - 1) * pas + pas * 0.6, BASE, 0], color=GRIS, stroke_width=3)
    grad = VGroup(*[Text(str(depart + k), font_size=22, color=GRIS).move_to([x0 + k * pas, BASE - 0.3, 0]) for k in range(n)])
    return axe, grad


def valeurs_au_dessus(textes, barres, couleur=GRIS, taille=22):
    return VGroup(*[Text(t, font_size=taille, color=couleur).next_to(b, UP, buff=0.08) for t, b in zip(textes, barres)])


def suite(types, centre_gauche, rayon=0.14, pas=0.34):
    """Une ligne de disques : 'P' = pile (vert), 'F' = face (rouge), 'E' = échec (rouge), 'S' = succès (vert)."""
    couleurs = {"P": VERT, "S": VERT, "F": ROUGE, "E": ROUGE}
    ds = VGroup(*[Circle(radius=rayon, stroke_color=couleurs[t], stroke_width=2,
                         fill_color=teinte(couleurs[t], 0.7), fill_opacity=1) for t in types])
    for i, d in enumerate(ds):
        d.move_to(centre_gauche + RIGHT * i * pas)
    return ds


class Chapitre14(SceneProbas):
    def construct(self):
        titre = self.intro("Lois discrètes usuelles", 14)

        # ── Théorie ────────────────────────────────────────────────────────
        carte = self.carte(
            "Bernoulli et binomiale",
            ACCENT,
            [
                tex_l(r"$\mathcal B(p):\quad P(X=1)=p\qquad E(X)=p\qquad V(X)=p(1-p)$", 38),
                tex_l(r"$\mathcal B(n,p):\quad P(X=k)=\dbinom{n}{k}\,p^k\,(1-p)^{n-k}\quad k=0,\dots,n$", 38),
                tex_l(r"$E(X)=np\qquad V(X)=np(1-p)$", 38),
            ],
            [
                texte("Binomiale : nombre de succès sur n essais indépendants de même probabilité p", 26, ["nombre de succès", "indépendants"]),
                texte("C'est la somme de n variables de Bernoulli indépendantes", 26, ["somme"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Géométrique et Poisson",
            VERT,
            [
                tex_l(r"$\mathcal G(p):\quad P(X=k)=(1-p)^k\,p\qquad E(X)=\dfrac{1-p}{p}\qquad V(X)=\dfrac{1-p}{p^2}$", 36),
                tex_l(r"$\mathcal P(\lambda):\quad P(X=k)=e^{-\lambda}\,\dfrac{\lambda^k}{k!}\qquad E(X)=V(X)=\lambda$", 36),
            ],
            [
                texte("Géométrique : nombre d'échecs avant le premier succès (elle commence à 0)", 26, ["échecs", "commence à 0"]),
                texte("Poisson : événements rares sur une durée ; elle approche B(n, p) si n est grand", 26, ["événements rares"]),
            ],
        )

        # ── Démonstration 1 : au moins 9 piles sur 10 lancers (exercice 3.2.1) ─────────────
        x0, pas, echelle = 0.5, 0.58, 2.6 / 252
        legende = self.legende("Dix lancers de pièce : X = nombre de piles, donc X suit B(10 ; 1/2)", ["B(10 ; 1/2)"])
        axe, grad = axe_batons(x0, pas, 11)
        barres = batons([comb(10, k) for k in range(11)], x0, pas, echelle, 0.46, BLEU)
        effectifs = valeurs_au_dessus([str(comb(10, k)) for k in range(11)], barres, taille=20)
        self.dezoom(carte, FadeIn(legende))
        self.play(Create(axe), FadeIn(grad), FadeIn(barres, lag_ratio=0.12), run_time=3)
        self.play(FadeIn(effectifs, lag_ratio=0.08), run_time=2)
        detail = self.detail(None, tex_l(r"$P(X=k)=\dbinom{10}{k}\Big(\dfrac12\Big)^{10}=\dfrac{\text{hauteur du bâton}}{1024}$", 40))
        self.wait(5.0)

        legende = self.changer(legende, self.legende("« Au moins neuf piles » : X = 9 ou X = 10, deux cas disjoints", ["X = 9", "X = 10"]))
        self.play(*[barres[k].animate.set_opacity(0.3) for k in range(9)], *[effectifs[k].animate.set_opacity(0.3) for k in range(9)],
                  *[barres[k].animate.set_stroke(ACCENT, width=4).set_fill(teinte(ACCENT, 0.6), 1) for k in (9, 10)],
                  *[effectifs[k].animate.set_color(ACCENT) for k in (9, 10)])
        self.wait(2.0)
        detail = self.detail(detail, tex_l(r"$P(X\ge 9)=\dfrac{10+1}{1024}=\dfrac{11}{1024}\approx 0{,}0107$", 44, {r"0{,}0107": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("Les 11 suites de 10 lancers qui contiennent au moins 9 piles", ["11 suites", "9 piles"]))
        lignes = VGroup()
        for r in range(11):
            types = ["P"] * 10
            if r > 0:
                types[r - 1] = "F"
            lignes.add(suite(types, np.array([-6.5, 2.05 - r * 0.34, 0])))
        notes = VGroup(
            texte("toutes\nles piles", 20, couleur=GRIS).move_to([-1.9, 2.05, 0]),
            texte("une seule face :\n10 places possibles", 20, ["10 places"]).move_to([-1.7, 0.4, 0]),
        )
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in lignes], lag_ratio=0.2), run_time=4.5)
        self.play(FadeIn(notes))
        detail = self.detail(detail, tex_l(r"$C_{10}^{9}=10$ suites avec une face, plus la suite tout-pile : $11$ sur $2^{10}=1024$", 38, {r"11": ACCENT}))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Environ 1 chance sur 93 : un événement plutôt rare", ["1 chance sur 93"]))
        detail = self.detail(detail, Text("1 - pbinom(8, 10, 0.5)   →   0.01074219", font=POLICE, font_size=30, color=GRIS))
        self.wait(5.0)
        self.vider(titre)

        # ── Démonstration 2 : Poisson, réclamations par jour (exercice 3.2.2) ───────────
        x0, pas, echelle = -4.5, 0.9, 11.0
        valeurs = [poisson(LAMBDA, k) for k in range(11)]
        legende = self.legende("En moyenne 3 réclamations par jour : X suit une loi de Poisson P(3)", ["P(3)"])
        axe, grad = axe_batons(x0, pas, 11)
        barres = batons(valeurs, x0, pas, echelle, 0.7, BLEU)
        probas = valeurs_au_dessus([virgule(v) for v in valeurs], barres, taille=22)
        suite_k = Text("…", font_size=30, color=GRIS).move_to([x0 + 10 * pas + 0.75, BASE + 0.2, 0])
        self.play(FadeIn(legende), Create(axe), FadeIn(grad), FadeIn(barres, lag_ratio=0.1), run_time=3)
        self.play(FadeIn(probas, lag_ratio=0.08), FadeIn(suite_k), run_time=2)
        detail = self.detail(None, tex_l(r"$P(X=k)=e^{-3}\,\dfrac{3^k}{k!}\qquad k=0,1,2,\dots$", 44))
        self.wait(5.0)

        def mise_en_avant(indices, couleur=ACCENT):
            anims = []
            for k in range(11):
                if k in indices:
                    anims += [barres[k].animate.set_opacity(1).set_stroke(couleur, width=4).set_fill(teinte(couleur, 0.6), 1),
                              probas[k].animate.set_opacity(1).set_color(couleur)]
                else:
                    anims += [barres[k].animate.set_opacity(0.3).set_stroke(BLEU, width=2).set_fill(teinte(BLEU, 0.6), 1),
                              probas[k].animate.set_opacity(0.3).set_color(GRIS)]
            self.play(*anims)

        legende = self.changer(legende, self.legende("(1) Aucune réclamation : on lit le bâton k = 0", ["Aucune réclamation"]))
        mise_en_avant({0})
        detail = self.detail(detail, tex_l(r"$P(X=0)=e^{-3}\approx 0{,}0498$", 46, {r"0{,}0498": ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("(2) Exactement deux réclamations : le bâton k = 2", ["deux réclamations"]))
        mise_en_avant({2})
        detail = self.detail(detail, tex_l(r"$P(X=2)=e^{-3}\,\dfrac{3^2}{2!}=4{,}5\,e^{-3}\approx 0{,}2240$", 46, {r"0{,}2240": ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende("(3) Strictement plus de 4 : k = 5, 6, … ; on passe par le complémentaire", ["Strictement plus de 4", "complémentaire"]))
        self.play(*[barres[k].animate.set_opacity(1).set_stroke(BLEU, width=3).set_fill(teinte(BLEU, 0.6), 1) for k in range(5)],
                  *[probas[k].animate.set_opacity(1).set_color(BLEU) for k in range(5)],
                  *[barres[k].animate.set_opacity(1).set_stroke(ACCENT, width=3).set_fill(teinte(ACCENT, 0.6), 1) for k in range(5, 11)],
                  *[probas[k].animate.set_opacity(1).set_color(ACCENT) for k in range(5, 11)],
                  suite_k.animate.set_color(ACCENT))
        self.wait(3.0)
        detail = self.detail(detail, tex_l(r"$P(X>4)=1-P(X\le 4)=1-16{,}375\,e^{-3}\approx 1-0{,}8153=0{,}1847$", 42, {r"0{,}1847": ACCENT}))
        self.wait(7.0)
        legende = self.changer(legende, self.legende("Pas besoin de sommer une infinité de termes : le complémentaire suffit", ["complémentaire"]))
        detail = self.detail(detail, Text("dpois(0, 3)    dpois(2, 3)    1 - ppois(4, 3)", font=POLICE, font_size=30, color=GRIS))
        self.wait(5.0)
        self.vider(titre)

        # ── Démonstration 3 : Poisson approche la binomiale ───────────────────────────
        x0, pas, echelle = -5.0, 0.8, 10.0
        poi = [poisson(4, k) for k in range(13)]
        legende = self.legende("Binomiale avec n grand et p petit : B(n, p) ressemble à P(np). Ici np = 4", ["n grand", "p petit"])
        axe, grad = axe_batons(x0, pas, 13)
        contour = batons(poi, x0, pas, echelle, 0.64, ACCENT, rempli=False)
        cas = [(10, 0.4, "10\\,;\\,0{,}4"), (40, 0.1, "40\\,;\\,0{,}1"), (200, 0.02, "200\\,;\\,0{,}02")]
        obs = batons([binomiale(10, 0.4, k) for k in range(13)], x0, pas, echelle, 0.64, BLEU)
        etiquette = Tex(r"$\mathcal B(10\,;\,0{,}4)$", font_size=40, color=BLEU).move_to([4.6, 2.2, 0])
        self.play(FadeIn(legende), Create(axe), FadeIn(grad), FadeIn(obs, lag_ratio=0.08), FadeIn(etiquette), run_time=3)
        self.wait(2.0)
        legende = self.changer(legende, self.legende("Bleu : binomiale. Contours jaunes : Poisson P(4), la même moyenne np = 4", ["binomiale", "Poisson P(4)"]))
        self.play(Create(contour), run_time=2)
        detail = self.detail(None, tex_l(r"$n=10,\ p=0{,}4$ : les deux lois sont encore bien différentes", 38))
        self.wait(5.0)
        for n, p, nom in cas[1:]:
            nouveau = batons([binomiale(n, p, k) for k in range(13)], x0, pas, echelle, 0.64, BLEU)
            nouvelle = Tex(rf"$\mathcal B({nom})$", font_size=40, color=BLEU).move_to([4.6, 2.2, 0])
            self.play(Transform(obs, nouveau), Transform(etiquette, nouvelle), run_time=2.5)
            if n == 40:
                detail = self.detail(detail, tex_l(r"$n=40,\ p=0{,}1$ : l'écart se réduit", 38))
            else:
                detail = self.detail(detail, tex_l(r"$n=200,\ p=0{,}02$ : écart maximal entre les deux lois $\approx 0{,}002$", 38, {r"0{,}002": ACCENT}))
            self.wait(5.0)
        legende = self.changer(legende, self.legende("Théorème : si n·p tend vers λ, alors B(n, p) tend vers la loi de Poisson P(λ)", ["B(n, p)", "P(λ)"]))
        self.wait(6.0)
        self.vider(titre)

        # ── Démonstration 4 : la géométrique ─────────────────────────────────────────
        legende = self.legende("Géométrique : on répète jusqu'au premier succès ; X = nombre d'échecs avant (p = 0,6)", ["échecs avant", "premier succès"], taille=28)
        exemples = [("S", r"$0{,}6$", 0), ("ES", r"$0{,}4\times 0{,}6$", 1), ("EES", r"$0{,}4^2\times 0{,}6$", 2)]
        lignes, formules, etiq_k = VGroup(), VGroup(), VGroup()
        for i, (types, f, k) in enumerate(exemples):
            y = 1.7 - i * 0.85
            d = suite(list(types), np.array([-6.6, y, 0]), rayon=0.2, pas=0.5)
            lignes.add(d)
            formules.add(Tex(f, font_size=34, color=TEXTE).move_to([-4.15, y, 0], aligned_edge=LEFT))
            etiq_k.add(Tex(rf"$X={k}$", font_size=30, color=GRIS).move_to([-6.6, y + 0.45, 0], aligned_edge=LEFT))
        self.play(FadeIn(legende))
        for i in range(3):
            self.play(FadeIn(etiq_k[i]), LaggedStart(*[FadeIn(d, scale=0.6) for d in lignes[i]], lag_ratio=0.3), run_time=1.5)
            self.play(FadeIn(formules[i], shift=RIGHT * 0.2))
            self.wait(1.5)
        self.wait(2.0)
        x0, pas, echelle = 0.8, 0.72, 4.0
        geo = [PROB * (1 - PROB) ** k for k in range(8)]
        axe, grad = axe_batons(x0, pas, 8)
        barres = batons(geo, x0, pas, echelle, 0.56, BLEU)
        probas = valeurs_au_dessus([virgule(v, 3) for v in geo[:5]], barres[:5], taille=20)
        legende = self.changer(legende, self.legende("Chaque échec de plus multiplie la probabilité par 0,4 : les bâtons décroissent", ["multiplie", "décroissent"]))
        self.play(Create(axe), FadeIn(grad), FadeIn(barres, lag_ratio=0.12), run_time=3)
        self.play(FadeIn(probas, lag_ratio=0.08))
        detail = self.detail(None, tex_l(r"$P(X=k)=(1-p)^k\,p=0{,}4^k\times 0{,}6\qquad k=0,1,2,\dots$", 42))
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Moyenne : 0,4 / 0,6 ≈ 0,67 échec avant le succès, et non 1/p", ["0,4 / 0,6", "non 1/p"]))
        detail = self.detail(detail, tex_l(r"$E(X)=\dfrac{1-p}{p}=\dfrac{0{,}4}{0{,}6}\approx 0{,}667\qquad V(X)=\dfrac{1-p}{p^2}=\dfrac{0{,}4}{0{,}36}\approx 1{,}111$", 38, {r"0{,}667": ACCENT, r"1{,}111": ACCENT}))
        self.wait(8.0)
        self.vider(titre)

        # ── Démonstration 5 : simulation (exercice 3.2.3, code R) ────────────────────────
        code = bloc_code(
            [(0, "n = 100; size = 10; prob = 0.6; lambda = 3"),
             (0, "x.b = rbinom(n, size, prob)"), (0, "x.g = rgeom(n, prob)"), (0, "x.p = rpois(n, lambda)"),
             (0, "v.m = c(mean(x.b), mean(x.g), mean(x.p))"),
             (0, "v.e = c(size*prob, (1-prob)/prob, lambda)"),
             (0, "rbind(v.m, v.e)")],
            "Code R du cours", {"rbinom": ACCENT, "rgeom": ACCENT, "rpois": ACCENT, "mean": VERT, "rbind": VERT}, taille=24,
        )
        legende = self.legende("Simulons 100 valeurs de chaque loi et comparons aux valeurs théoriques", ["Simulons", "théoriques"])
        self.play(FadeIn(code, shift=UP * 0.2), FadeIn(legende))
        self.wait(5.0)
        note = texte("Valeurs simulées en Python\n(graine fixe) : le code R\nest donné pour référence", 20, couleur=GRIS)
        self.play(code.animate.scale(0.55).to_corner(UL, buff=0.4).shift(DOWN * 0.7), run_time=1.5)
        note.next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
        self.play(FadeIn(note))

        rng = np.random.RandomState(GRAINE)
        simul = {}
        for n in (100, 100000):
            simul[n] = [rng.binomial(TAILLE, PROB, n), rng.geometric(PROB, n) - 1, rng.poisson(LAMBDA, n)]
        theo = [(TAILLE * PROB, TAILLE * PROB * (1 - PROB)), ((1 - PROB) / PROB, (1 - PROB) / PROB ** 2), (LAMBDA, LAMBDA)]
        noms = [r"$\mathcal B(10\,;\,0{,}6)$", r"$\mathcal G(0{,}6)$", r"$\mathcal P(3)$"]

        xs_col = [-0.65, 1.2, 2.9, 4.55, 6.05]
        entetes = ["loi", "E théor.", "moyenne", "V théor.", "variance"]
        ys_lig = [1.7, 0.95, 0.25, -0.45]

        def cellule(contenu, x, y, couleur=TEXTE, taille=26):
            return Text(contenu, font_size=taille, color=couleur).move_to([x, y, 0])

        entete_t = VGroup(*[cellule(e, x, ys_lig[0], GRIS, 22) for e, x in zip(entetes, xs_col)])
        fixes = VGroup()
        for i in range(3):
            fixes.add(Tex(noms[i], font_size=28, color=TEXTE).move_to([xs_col[0], ys_lig[i + 1], 0]))
            fixes.add(cellule(virgule(theo[i][0], 3 if i == 1 else 1), xs_col[1], ys_lig[i + 1], VERT))
            fixes.add(cellule(virgule(theo[i][1], 3 if i == 1 else 1), xs_col[3], ys_lig[i + 1], VERT))

        def valeurs_sim(n):
            g = VGroup()
            for i, x in enumerate(simul[n]):
                g.add(cellule(virgule(x.mean(), 2), xs_col[2], ys_lig[i + 1], ACCENT))
                g.add(cellule(virgule(x.var(ddof=1), 2), xs_col[4], ys_lig[i + 1], ACCENT))
            return g

        trait = Line([xs_col[0] - 0.9, ys_lig[0] - 0.37, 0], [xs_col[4] + 0.8, ys_lig[0] - 0.37, 0], color=GRIS, stroke_width=2)
        etiquette_n = Tex(r"$n=100$", font_size=40, color=ACCENT).move_to([-0.2, 2.35, 0])
        sim = valeurs_sim(100)
        self.play(FadeIn(entete_t), Create(trait), FadeIn(fixes, lag_ratio=0.1), FadeIn(etiquette_n), run_time=3)
        legende = self.changer(legende, self.legende("En vert, les valeurs théoriques ; en jaune, ce que donne la simulation", ["vert", "jaune"]))
        self.play(FadeIn(sim, lag_ratio=0.1), run_time=2.5)
        detail = self.detail(None, "Proches des valeurs théoriques, mais pas identiques : fluctuation d'échantillonnage", ["fluctuation"])
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Avec plus de valeurs, la simulation colle à la théorie (loi des grands nombres)", ["loi des grands nombres"]))
        nouveau = valeurs_sim(100000)
        nouvelle_etiquette = Tex(r"$n=100\,000$", font_size=40, color=ACCENT).move_to([-0.2, 2.35, 0])
        self.play(Transform(sim, nouveau), Transform(etiquette_n, nouvelle_etiquette), run_time=2.5)
        detail = self.detail(detail, tex_l(r"Pour la géométrique : $\dfrac{1-p}{p}$ échecs avant le succès, pas $\dfrac1p$", 38, {r"pas": ROUGE}))
        self.wait(7.0)
        self.vider(titre)

        # ── À retenir ──────────────────────────────────────────────────────
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex_l(r"$\mathcal B(n,p):\ E=np,\ V=np(1-p)\qquad \mathcal P(\lambda):\ E=V=\lambda$", 40),
                tex_l(r"$\mathcal G(p):\ E=\dfrac{1-p}{p}\qquad \mathcal B(n,p)\approx\mathcal P(np)\ \text{si } n \text{ grand, } p \text{ petit}$", 38),
            ],
            [
                texte("Succès parmi n essais indépendants : binomiale ; événements rares sur une durée : Poisson", 24, ["binomiale", "Poisson"]),
                texte("Géométrique : échecs avant le premier succès, elle commence à 0", 24, ["commence à 0"]),
                texte("En R : d (probabilité P(X = k)), p (répartition), q (quantile), r (simulation)", 24, ["En R"]),
            ],
        )
        self.fin()

"""Chapitre 22 : Dijkstra en tableau, corrigé du TD1 exercice 5 (notation de l'enseignant : labels π, ensembles P et T)."""
from algo import *

INF = float("inf")
ORDRE = ["s", 1, 2, 3, 4, 5]
# Graphe de l'exercice 5 du TD1 : (de, vers, longueur)
ARCS = [
    ("s", 1, 2), ("s", 2, 4), (1, 2, 1), (1, 3, 1), (1, 5, 4),
    (3, 5, 2), (3, 2, 1), (2, 4, 1), (4, 3, 2), (4, 5, 4),
]
LONGUEUR = {(u, v): w for u, v, w in ARCS}
POS = {
    "s": np.array([-6.5, -0.5, 0]),
    1: np.array([-5.2, 0.3, 0]), 2: np.array([-5.2, -1.6, 0]),
    3: np.array([-3.8, 0.3, 0]), 4: np.array([-3.8, -1.6, 0]),
    5: np.array([-2.4, -0.6, 0]),
}


def simuler():
    """Déroule Dijkstra avec la règle de l'enseignant (égalité : premier sommet dans l'ordre s, 1, 2, 3, 4, 5)."""
    pi = {j: LONGUEUR.get(("s", j), INF) for j in ORDRE}
    pi["s"] = 0
    pred = {j: ("s" if ("s", j) in LONGUEUR else None) for j in ORDRE}
    pred["s"] = None
    P, T = ["s"], [1, 2, 3, 4, 5]
    depart = {"pi": dict(pi), "pred": dict(pred), "P": list(P), "T": list(T)}
    iterations = []
    while T:
        k = min(T, key=lambda j: (pi[j], ORDRE.index(j)))
        egalite = [j for j in T if j != k and pi[j] == pi[k]]
        valeur_k = pi[k]
        P.append(k)
        T.remove(k)
        majs, ignores, absents = [], [], []
        for j in ORDRE:
            if (k, j) in LONGUEUR:
                if j in T:
                    ancien, terme = pi[j], pi[k] + LONGUEUR[(k, j)]
                    change = terme < ancien
                    if change:
                        pi[j], pred[j] = terme, k
                    majs.append((j, ancien, LONGUEUR[(k, j)], terme, change))
                else:
                    ignores.append(j)
        absents = [j for j in T if (k, j) not in LONGUEUR]
        iterations.append({
            "k": k, "valeur_k": valeur_k, "egalite": egalite, "pi": dict(pi), "pred": dict(pred),
            "P": list(P), "T": list(T), "majs": majs, "ignores": ignores, "absents": absents,
        })
    return depart, iterations


def tex_val(x):
    return r"\infty" if x == INF else str(x)


def tex_ensemble(nom, elements):
    if not elements:
        return Tex(rf"${nom}=\emptyset$", font_size=32)
    return Tex(r"$" + nom + r"=\{" + r",\,".join(str(e) for e in elements) + r"\}$", font_size=32)


def minimum(T, pi):
    return min(T, key=lambda j: (pi[j], ORDRE.index(j))) if T else None


class TableauDijkstra:
    """Tableau « π(·), pred(·) » : une colonne par sommet, une ligne par itération (Start, puis 1 à 5)."""

    X0 = -1.9
    LARGEUR_LABEL = 1.62
    LARGEUR = 1.03
    Y_ENTETE = 2.15
    PAS = 0.55

    def __init__(self):
        self.cellules = {}
        self.marques = VGroup()
        self.entetes = VGroup()
        for j in ORDRE:
            self.entetes.add(Text(str(j), font_size=26, weight=BOLD, color=ACCENT if j == "s" else SOMMET).move_to(self.position(None, j)))
        for r, nom in enumerate(["Start"] + [f"Itération {i}" for i in range(1, 6)]):
            t = Text(nom, font_size=19, color=TEXTE)
            t.move_to([self.X0 + 0.1, self.y(r), 0], aligned_edge=LEFT)
            self.entetes.add(t)
        largeur = self.LARGEUR_LABEL + self.LARGEUR * len(ORDRE)
        haut = self.Y_ENTETE + 0.3
        bas = self.y(5) - 0.3
        self.cadre = VGroup(Rectangle(width=largeur, height=haut - bas, stroke_color=ARETE, stroke_width=2).move_to(
            [self.X0 + largeur / 2, (haut + bas) / 2, 0]))
        for i in range(len(ORDRE) + 1):
            x = self.X0 + self.LARGEUR_LABEL + self.LARGEUR * i
            if i < len(ORDRE):
                self.cadre.add(Line([x, haut, 0], [x, bas, 0], stroke_color=ARETE, stroke_width=1))
        for r in range(6):
            y = self.y(r) + self.PAS / 2
            self.cadre.add(Line([self.X0, y, 0], [self.X0 + largeur, y, 0], stroke_color=ARETE, stroke_width=1))
        self.cadre.add(Line([self.X0 + self.LARGEUR_LABEL, haut, 0], [self.X0 + self.LARGEUR_LABEL, bas, 0], stroke_color=ARETE, stroke_width=1))

    def y(self, r):
        return self.Y_ENTETE - self.PAS * (r + 1)

    def position(self, r, j):
        x = self.X0 + self.LARGEUR_LABEL + self.LARGEUR * (ORDRE.index(j) + 0.5)
        return np.array([x, self.Y_ENTETE if r is None else self.y(r), 0])

    def cellule(self, r, j, valeur, pred, couleur):
        p = r"\emptyset" if pred is None else str(pred)
        t = Tex(rf"${tex_val(valeur)},\,{p}$", font_size=26, color=couleur)
        if t.width > self.LARGEUR - 0.2:
            t.scale_to_fit_width(self.LARGEUR - 0.2)
        t.move_to(self.position(r, j))
        self.cellules[(r, j)] = t
        return t

    def carre(self, r, j):
        c = self.cellules[(r, j)]
        return SurroundingRectangle(c, color=ROUGE, buff=0.07, stroke_width=3)

    def rond(self, r, j):
        c = self.cellules[(r, j)]
        return Ellipse(width=c.width + 0.3, height=c.height + 0.3, color=VERT, stroke_width=3).move_to(c)


class DijkstraTableau(SceneGraphes):
    # ---------- théorie ----------
    def theorie(self):
        carte = self.carte(
            "Trois types de problèmes de plus court chemin",
            SOMMET,
            [
                tex(r"\textbf{1.} un point de départ $\to$ un point d'arrivée", 38, {r"\textbf{1.}": VERT}),
                tex(r"\textbf{2.} un point de départ $\to$ tous les points d'arrivée", 38, {r"\textbf{2.}": VERT}),
                tex(r"\textbf{3.} tous les départs $\to$ toutes les arrivées", 38, {r"\textbf{3.}": VERT}),
            ],
            [
                texte("Il n'existe pas d'algorithme spécifique au type 1 : Dijkstra résout au moins le type 2", 26, ["type 2"]),
                texte("Exercice 5 : les plus courts chemins de s vers tous les autres sommets", 26, ["Exercice 5"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Les labels",
            SOMMET,
            [
                tex(r"$\pi^*(j)\leq\pi(j)$", 50, {r"\pi^*(j)": VERT}),
                tex(r"$\pi(s)=0=\pi^*(s)\qquad\pi(j)=l_{sj}\ \text{si }(s,j)\in A,\ +\infty\ \text{sinon}$", 36),
            ],
            [
                texte("π(j) est un label : une borne supérieure de la longueur d'un plus court chemin de s à j", 26, ["label"]),
                texte("π*(j) est cette vraie longueur ; on corrige les labels au fur et à mesure", 26, ["on corrige"]),
                texte("À la fin de l'algorithme, π(j) = π*(j) pour tous les sommets", 26, ["π(j) = π*(j)"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Une itération",
            VERT,
            [
                tex(r"$V=P\cup T,\quad P\cap T=\emptyset\qquad P=\{s\},\ T=V\setminus\{s\}$", 36),
                tex(r"\textbf{Étape 1} : $k$ réalise $\min_{j\in T}\pi(j)$ ; $P\leftarrow P\cup\{k\}$, $T\leftarrow T\setminus\{k\}$", 32, {r"\textbf{Étape 1}": VERT}),
                tex(r"\textbf{Étape 2} : $\forall j\in T,\ \pi(j)=\min\{\pi(j),\ \pi(k)+l_{kj}\}$", 32, {r"\textbf{Étape 2}": VIOLET}),
            ],
            [
                texte("P : sommets à label permanent, T : sommets à label temporaire", 26, ["permanent", "temporaire"]),
                texte("Si le minimum est atteint avec le second terme : pred(j) = k", 26, ["pred(j) = k"]),
                texte("Si T est vide : STOP, sinon on recommence l'étape 1", 26, ["STOP"]),
            ],
        )
        self.play(FadeOut(carte))
        return self.carte(
            "Lire le tableau",
            ACCENT,
            [
                tex(r"carré rouge $\;\Longrightarrow\;\pi(j)=\pi^*(j)$ : label permanent", 38, {"carré rouge": ROUGE}),
                tex(r"rond vert $\;\Longrightarrow\;$ plus petit label de $T$ : le prochain sommet permanent", 38, {"rond vert": VERT}),
            ],
            [
                texte("Chaque case contient le label π et le prédécesseur pred", 26, ["prédécesseur"]),
                texte("Une ligne par itération : on recopie la ligne précédente, puis on corrige", 26, ["Une ligne par itération"]),
            ],
        )

    # ---------- dessin du graphe ----------
    def dessiner_graphe(self):
        droits = [(u, v) for u, v, _ in ARCS if (u, v) != (1, 5)]
        g = creer_graphe(ORDRE, droits, POS, orientee=True, rayon=0.3)
        arcs = {k: arete(g, *k) for k in droits}
        arcs[(1, 5)] = arc_entre(POS[1], POS[5], angle=-2.6, couleur=LIEN, rayon=0.3, epaisseur=5)
        etiquettes = {k: etiquette_sur(arcs[k], LONGUEUR[k], taille=20) for k in arcs}
        return g, arcs, etiquettes

    # ---------- exécution ----------
    def executer(self, g, arcs, tab, detail, legende):
        depart, iterations = simuler()

        def pt(P, T):
            nouveau_p = tex_ensemble("P", P).move_to([-6.9, 2.45, 0], aligned_edge=LEFT)
            nouveau_t = tex_ensemble("T", T).move_to([-6.9, 1.95, 0], aligned_edge=LEFT)
            return nouveau_p, nouveau_t

        pi, pred = depart["pi"], depart["pred"]
        p_tex, t_tex = pt(depart["P"], depart["T"])
        self.play(FadeIn(p_tex), FadeIn(t_tex))
        legende = self.changer(legende, self.legende("Départ : π(s) = 0 ; π(j) est la longueur de l'arc (s, j) s'il existe, +∞ sinon", ["Départ"]))
        cellules = [tab.cellule(0, j, pi[j], pred[j], TEXTE) for j in ORDRE]
        self.play(LaggedStart(*[FadeIn(c) for c in cellules], lag_ratio=0.15), run_time=2.0)
        marques = {}
        marques[(0, "s")] = tab.carre(0, "s")
        self.play(Create(marques[(0, "s")]), colorier(g, "s", VERT))
        detail = self.detail(detail, tex(r"$P=\{s\},\quad T=V\setminus\{s\}\qquad\pi(1)=2,\ \pi(2)=4,\ \pi(3)=\pi(4)=\pi(5)=\infty$", 36))
        self.wait(4.5)

        k_suivant = minimum(depart["T"], pi)
        ronds = {}

        def montrer_minimum(r, pi_courant, T, k, legende, detail):
            ronds[(r, k)] = tab.rond(r, k)
            egal = [j for j in T if j != k and pi_courant[j] == pi_courant[k]]
            legende = self.changer(legende, self.legende(f"Étape 1 : le plus petit label parmi les sommets de T est π({k}) = {pi_courant[k]}", ["Étape 1"]))
            self.play(Create(ronds[(r, k)]))
            if egal:
                phrase = f"π({egal[0]}) = π({k}) = {pi_courant[k]} : égalité, la correction retient le sommet {k}"
                detail = self.detail(detail, phrase, ["égalité"])
            else:
                detail = self.detail(detail, tex(rf"$\min_{{j\in T}}\pi(j)=\pi({k})={pi_courant[k]}$", 40))
            self.wait(3.5)
            return legende, detail

        legende, detail = montrer_minimum(0, pi, depart["T"], k_suivant, legende, detail)

        for r, it in enumerate(iterations, start=1):
            k = it["k"]
            # --- étape 1 : k devient permanent (nouvelle ligne)
            ligne_label = Text(f"Itération {r}", font_size=19, color=TEXTE)
            precedent = {j: tab.cellules[(r - 1, j)] for j in ORDRE}
            nouvelles = {}
            for j in ORDRE:
                couleur = TEXTE if j in it["P"] else ARETE
                nouvelles[j] = tab.cellule(r, j, precedent_pi(r, j, depart, iterations), precedent_pred(r, j, depart, iterations), couleur)
            nouveau_p, nouveau_t = pt(it["P"], it["T"])
            legende = self.changer(legende, self.legende(f"Itération {r}, étape 1 : {k} devient permanent : P ← P ∪ {{{k}}}, T ← T ∖ {{{k}}}", [f"Itération {r}"]))
            anims = [FadeIn(c) for c in nouvelles.values()]
            for j in it["P"]:
                marques[(r, j)] = tab.carre(r, j)
            self.play(*anims, *[Create(marques[(r, j)]) for j in it["P"]], colorier(g, k, ACCENT),
                      *[colorier(g, j, VERT) for j in it["P"] if j != k], Transform(p_tex, nouveau_p), Transform(t_tex, nouveau_t), run_time=1.6)
            self.wait(1.5)

            # --- étape 2 : mise à jour des labels de T
            if it["T"]:
                legende = self.changer(legende, self.legende(f"Étape 2 : on met à jour les labels des sommets de T avec les arcs qui partent de {k}", ["Étape 2"]))
                for (j, ancien, l, terme, change) in it["majs"]:
                    formule = rf"$\pi({j})=\min\{{\pi({j}),\ \pi({k})+l_{{{k}{j}}}\}}=\min\{{{tex_val(ancien)},\ {it['valeur_k']}+{l}\}}={tex_val(it['pi'][j])}$"
                    detail = self.detail(detail, tex(formule, 38))
                    if change:
                        nouvelle = tab.cellule(r, j, it["pi"][j], it["pred"][j], ACCENT)
                        self.play(Indicate(arcs[(k, j)], color=ACCENT, scale_factor=1.0), Transform(nouvelles[j], nouvelle), run_time=1.2)
                        tab.cellules[(r, j)] = nouvelles[j]
                        phrase = f"Le minimum vient du second terme : pred({j}) = {k}"
                        detail_pred = self.detail(detail, phrase, [f"pred({j}) = {k}"])
                        detail = detail_pred
                    else:
                        self.play(Indicate(arcs[(k, j)], color=ARETE, scale_factor=1.0), run_time=0.9)
                        detail = self.detail(detail, f"Le premier terme est plus petit ou égal : π({j}) et pred({j}) ne changent pas", [f"ne changent pas"])
                    self.wait(3.0)
                for j in it["ignores"]:
                    detail = self.detail(detail, f"L'arc ({k}, {j}) existe, mais {j} est déjà permanent : on ne le modifie pas", ["déjà permanent"])
                    self.wait(3.0)
                if it["absents"]:
                    noms = ", ".join(str(j) for j in it["absents"])
                    detail = self.detail(detail, f"Pas d'arc de {k} vers {noms} : ce{'s' if len(it['absents']) > 1 else ''} label{'s' if len(it['absents']) > 1 else ''} ne change{'nt' if len(it['absents']) > 1 else ''} pas", ["Pas d'arc"])
                    self.wait(3.0)
                k_suivant = minimum(it["T"], it["pi"])
                legende, detail = montrer_minimum(r, it["pi"], it["T"], k_suivant, legende, detail)
            else:
                legende = self.changer(legende, self.legende("T est vide : STOP, tous les labels sont permanents", ["STOP"]))
                detail = self.detail(detail, tex(r"$T=\emptyset\;\Longrightarrow\;\text{STOP}\qquad\pi=\pi^*$", 44, {"STOP": ROUGE}))
                self.wait(5.0)
        return iterations[-1], legende, detail, marques

    # ---------- lecture du résultat ----------
    def arborescence(self, g, arcs, etiquettes, tab, final, legende, detail):
        legende = self.changer(legende, self.legende("Fin de la boucle : on lit la dernière ligne du tableau", ["dernière ligne"]))
        ligne = SurroundingRectangle(VGroup(*[tab.cellules[(5, j)] for j in ORDRE]), color=ACCENT, buff=0.1, stroke_width=3)
        self.play(Create(ligne))
        detail = self.detail(detail, tex(r"$\pi^*(1)=2\quad\pi^*(2)=3\quad\pi^*(3)=3\quad\pi^*(4)=4\quad\pi^*(5)=5$", 40, {r"\pi^*": VERT}))
        self.wait(5.0)
        choisis = [(final["pred"][j], j) for j in ORDRE if j != "s"]
        legende = self.changer(legende, self.legende("Les prédécesseurs donnent l'arborescence des plus courts chemins : s→1, 1→2, 1→3, 2→4, 3→5", ["arborescence"]))
        self.play(*[arcs[a].animate.set_color(ACCENT).set_stroke(width=9) for a in choisis],
                  *[arcs[a].animate.set_stroke(opacity=0.15) for a in arcs if a not in choisis],
                  *[etiquettes[a].animate.set_opacity(0.15) for a in arcs if a not in choisis], run_time=1.6)
        self.wait(6.0)
        legende = self.changer(legende, self.legende("Remarque : π(j) est la longueur d'un plus court chemin de s à j dans le graphe restreint à P et j", ["restreint à P"]))
        detail = self.detail(detail, tex(r"$\pi(j)=$ longueur d'un plus court chemin de $s$ à $j$ dans $G_{P\cup\{j\}}$", 38))
        self.wait(7.0)
        legende = self.changer(legende, self.legende("Exemple : π(5) = 6 tant que seul 1 est permanent, puis 5 quand 3 le devient (s, 1, 3, 5)", ["π(5)"]))
        self.wait(6.0)
        return legende

    # ---------- complexité ----------
    def complexite(self, titre, legende):
        matrice = Tex(
            r"$A=\begin{array}{r|cccccc} & s & 1 & 2 & 3 & 4 & 5 \\ \hline "
            r"s & 0 & 2 & 4 & \infty & \infty & \infty \\ 1 & \infty & 0 & 1 & 1 & \infty & 4 \\ "
            r"2 & \infty & \infty & 0 & \infty & 1 & \infty \\ 3 & \infty & \infty & 1 & 0 & \infty & 2 \\ "
            r"4 & \infty & \infty & \infty & 2 & 0 & 4 \\ 5 & \infty & \infty & \infty & \infty & \infty & 0 \end{array}$",
            font_size=56,
        ).move_to([0, 0.3, 0])
        legende = self.legende("Complexité : le graphe est stocké sous forme de matrice d'adjacence", ["matrice d'adjacence"])
        self.play(FadeIn(matrice), FadeIn(legende))
        detail = self.detail(None, tex(r"$a_{ij}=l_{ij}\ \text{si }(i,j)\in A,\quad 0\ \text{si }i=j,\quad\infty\ \text{sinon}$", 38))
        self.wait(6.0)

        self.play(matrice.animate.scale(0.68).move_to([-3.5, 0.3, 0]))
        legende = self.changer(legende, self.legende("On compte les opérations élémentaires : additions et comparaisons", ["opérations élémentaires"]))
        detail = self.detail(detail, "Départ : aucun calcul, les labels de départ sont déjà dans la ligne de s", ["aucun calcul"])
        self.wait(5.0)

        def bloc(titre_bloc, formule, couleur, y):
            nom = Text(titre_bloc, font_size=24, weight=BOLD, color=couleur)
            f = Tex(formule, font_size=36)
            if f.width > 6.4:
                f.scale_to_fit_width(6.4)
            groupe = VGroup(nom, f).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.4, y, 0])
            groupe.align_to([0.0, 0, 0], LEFT)
            return groupe

        etapes = [
            ("Étape 1 : à l'itération i, il reste n − i sommets dans T, soit n − i − 1 comparaisons pour trouver le minimum", ["Étape 1"],
             "Étape 1 : comparaisons", r"$0+1+\cdots+(n-3)+(n-2)=\dfrac{(n-2)(n-1)}{2}$", VERT, 1.7),
            ("Étape 2 : pour chaque sommet de T, une addition et une comparaison : 2(n − 2) opérations la première fois", ["Étape 2"],
             "Étape 2 : additions et comparaisons", r"$2(n-2)+\cdots+2\cdot 1+0=(n-1)(n-2)$", VIOLET, 0.35),
            ("Au total, de l'ordre de n² opérations : l'algorithme de Dijkstra est en O(n²)", ["O(n²)"],
             "Total", r"$\dfrac{3(n-1)(n-2)}{2}=O(n^2)$", ACCENT, -1.1),
        ]
        for phrase, cles, nom, formule, couleur, y in etapes:
            legende = self.changer(legende, self.legende(phrase, cles))
            b = bloc(nom, formule, couleur, y)
            self.play(FadeIn(b, shift=LEFT * 0.2))
            self.wait(7.0)
        legende = self.changer(legende, self.legende("Pour notre graphe, n = 6 : 10 comparaisons à l'étape 1 et 20 opérations à l'étape 2, soit 30", ["n = 6", "30"]))
        detail = self.detail(detail, tex(r"$\dfrac{3\times 5\times 4}{2}=30\ \text{opérations}$", 42, {"30": ACCENT}))
        self.wait(7.0)

    # ---------- scène ----------
    def construct(self):
        titre = self.intro("Dijkstra en tableau", 22)
        carte = self.theorie()
        g, arcs, etiquettes = self.dessiner_graphe()
        tab = TableauDijkstra()
        legende = self.legende("TD1, exercice 5 : les plus courts chemins de s vers tous les sommets", ["exercice 5"])
        self.dezoom(
            carte,
            Succession(
                LaggedStart(*[GrowFromCenter(v) for v in g.vertices.values()], lag_ratio=0.1),
                LaggedStart(*[Create(a) for a in arcs.values()], *[FadeIn(e) for e in etiquettes.values()], lag_ratio=0.05),
            ),
            FadeIn(legende),
        )
        self.wait(2.5)
        self.play(FadeIn(tab.cadre), FadeIn(tab.entetes))
        self.wait(1.5)
        final, legende, detail, marques = self.executer(g, arcs, tab, None, legende)
        legende = self.arborescence(g, arcs, etiquettes, tab, final, legende, detail)
        self.vider(titre)
        self.complexite(titre, legende)
        self.fin()


def precedent_pi(r, j, depart, iterations):
    """Valeur de π(j) recopiée sur la ligne r avant les mises à jour de l'itération r."""
    if r == 1:
        return depart["pi"][j]
    return iterations[r - 2]["pi"][j]


def precedent_pred(r, j, depart, iterations):
    if r == 1:
        return depart["pred"][j]
    return iterations[r - 2]["pred"][j]

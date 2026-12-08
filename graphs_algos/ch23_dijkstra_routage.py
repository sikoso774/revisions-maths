"""Chapitre 23 : Dijkstra dans Internet, le routage à état de liens (principe d'OSPF)."""
from algo import *

INF = float("inf")
ROUTEURS = ["A", "B", "C", "D", "E", "F", "G"]
# Liaisons du réseau : (routeur, routeur, coût). Une liaison est bidirectionnelle, avec le même coût dans les deux sens.
LIENS = [
    ("A", "B", 2), ("A", "C", 4), ("A", "D", 5), ("B", "C", 1), ("B", "E", 6), ("C", "D", 4),
    ("C", "E", 3), ("D", "F", 2), ("E", "F", 3), ("E", "G", 3), ("F", "G", 1),
]
COUT = {}
for _u, _v, _w in LIENS:
    COUT[(_u, _v)] = _w
    COUT[(_v, _u)] = _w
POS = {
    "A": np.array([-5.6, 0.4, 0]),
    "B": np.array([-4.2, 1.7, 0]),
    "C": np.array([-3.9, 0.4, 0]),
    "D": np.array([-4.2, -1.1, 0]),
    "E": np.array([-2.1, 1.7, 0]),
    "F": np.array([-2.3, -1.1, 0]),
    "G": np.array([-0.7, 0.4, 0]),
}
POS_PC = np.array([-6.65, 0.4, 0])
POS_SERVEUR = np.array([0.3, 0.4, 0])
PANNE = ("D", "F")


# ---------- calcul : Dijkstra depuis un routeur ----------
def voisins(u, retirees=()):
    res = {}
    for a, b, w in LIENS:
        if (a, b) in retirees or (b, a) in retirees:
            continue
        if a == u:
            res[b] = w
        elif b == u:
            res[a] = w
    return res


def dijkstra(source, retirees=()):
    """Dijkstra avec la notation du cours (π, pred, P, T) ; égalité : premier routeur dans l'ordre alphabétique."""
    v0 = voisins(source, retirees)
    pi = {j: v0.get(j, INF) for j in ROUTEURS}
    pi[source] = 0
    pred = {j: (source if j in v0 else None) for j in ROUTEURS}
    pred[source] = None
    P = [source]
    T = [j for j in ROUTEURS if j != source]
    depart = {"pi": dict(pi), "pred": dict(pred), "P": list(P), "T": list(T)}
    iterations = []
    while T:
        k = min(T, key=lambda j: (pi[j], ROUTEURS.index(j)))
        valeur_k = pi[k]
        P.append(k)
        T.remove(k)
        vk = voisins(k, retirees)
        majs, ignores = [], []
        for j in ROUTEURS:
            if j in vk:
                if j in T:
                    ancien, terme = pi[j], pi[k] + vk[j]
                    change = terme < ancien
                    if change:
                        pi[j], pred[j] = terme, k
                    majs.append((j, ancien, vk[j], terme, change))
                elif j != k:
                    ignores.append(j)
        iterations.append({"k": k, "valeur_k": valeur_k, "pi": dict(pi), "pred": dict(pred),
                           "P": list(P), "T": list(T), "majs": majs, "ignores": ignores})
    return depart, iterations


def premier_saut(pred, source, j):
    while pred[j] != source:
        j = pred[j]
    return j


def chemin_vers(pred, source, j):
    c = [j]
    while c[0] != source:
        c.insert(0, pred[c[0]])
    return c


def table_de(source, retirees=()):
    """Table de routage de `source` : {destination: (coût, prochain saut)}."""
    final = dijkstra(source, retirees)[1][-1]
    return {j: (final["pi"][j], premier_saut(final["pred"], source, j)) for j in ROUTEURS if j != source}


def tex_val(x):
    return r"\infty" if x == INF else str(x)


def tex_ensemble(nom, elements):
    if not elements:
        return Tex(rf"${nom}=\emptyset$", font_size=28)
    return Tex(r"$" + nom + r"=\{" + r",\,".join(str(e) for e in elements) + r"\}$", font_size=28)


# ---------- éléments graphiques ----------
def icone_pc(centre):
    ecran = RoundedRectangle(width=0.55, height=0.38, corner_radius=0.05, stroke_color=TEXTE, stroke_width=3, fill_color=FOND, fill_opacity=1)
    pied = Line(LEFT * 0.2, RIGHT * 0.2, stroke_color=TEXTE, stroke_width=3).next_to(ecran, DOWN, buff=0.06)
    nom = Text("PC", font_size=18, color=ARETE).next_to(pied, DOWN, buff=0.1)
    groupe = VGroup(ecran, pied, nom)
    groupe.shift(centre - ecran.get_center())
    return groupe


def icone_serveur(centre):
    boites = VGroup(*[
        RoundedRectangle(width=0.55, height=0.2, corner_radius=0.04, stroke_color=TEXTE, stroke_width=3, fill_color=FOND, fill_opacity=1)
        for _ in range(3)
    ]).arrange(DOWN, buff=0.05)
    leds = VGroup(*[Dot(radius=0.025, color=VERT).move_to(b.get_left() + RIGHT * 0.1) for b in boites])
    nom = Text("Serveur", font_size=18, color=ARETE).next_to(boites, DOWN, buff=0.1)
    groupe = VGroup(boites, leds, nom)
    groupe.shift(centre - boites.get_center())
    return groupe


class TableRoutage:
    """Table de A : destination | π | pred | prochain saut, une ligne par routeur."""

    X0 = 1.2
    L_DEST, L_PI, L_PRED, L_SAUT = 1.4, 1.1, 1.1, 2.0
    Y_ENTETE = 2.15
    PAS = 0.5

    def __init__(self):
        self.pi, self.pred, self.saut = {}, {}, {}
        xs = [self.X0]
        for L in (self.L_DEST, self.L_PI, self.L_PRED, self.L_SAUT):
            xs.append(xs[-1] + L)
        self.xs = xs
        largeur = xs[-1] - xs[0]
        haut = self.Y_ENTETE + 0.3
        bas = self.y("G") - 0.27
        self.cadre = VGroup(Rectangle(width=largeur, height=haut - bas, stroke_color=ARETE, stroke_width=2).move_to(
            [xs[0] + largeur / 2, (haut + bas) / 2, 0]))
        for x in xs[1:-1]:
            self.cadre.add(Line([x, haut, 0], [x, bas, 0], stroke_color=ARETE, stroke_width=1))
        for j in ROUTEURS:
            y = self.y(j) + self.PAS / 2
            self.cadre.add(Line([xs[0], y, 0], [xs[-1], y, 0], stroke_color=ARETE, stroke_width=1))
        self.entetes = VGroup(
            Text("Destination", font_size=19, color=TEXTE).move_to([self.cx(0), self.Y_ENTETE, 0]),
            Tex(r"$\pi$", font_size=32, color=TEXTE).move_to([self.cx(1), self.Y_ENTETE, 0]),
            Text("pred", font_size=19, color=TEXTE).move_to([self.cx(2), self.Y_ENTETE, 0]),
        )
        self.entete_saut = Text("prochain saut", font_size=17, color=VIOLET, weight=BOLD).move_to([self.cx(3), self.Y_ENTETE, 0])
        self.destinations = VGroup(*[
            Text(j, font_size=24, weight=BOLD, color=SOMMET).move_to([self.cx(0), self.y(j), 0]) for j in ROUTEURS
        ])

    def cx(self, col):
        return (self.xs[col] + self.xs[col + 1]) / 2

    def y(self, j):
        return self.Y_ENTETE - self.PAS * (ROUTEURS.index(j) + 1)

    def cree_pi(self, j, valeur, couleur):
        t = Tex(rf"${tex_val(valeur)}$", font_size=28, color=couleur).move_to([self.cx(1), self.y(j), 0])
        return t

    def cree_pred(self, j, pred, couleur):
        t = Text("–" if pred is None else pred, font_size=24, color=couleur).move_to([self.cx(2), self.y(j), 0])
        return t

    def cree_saut(self, j, saut, couleur=VIOLET):
        return Text("–" if saut is None else saut, font_size=24, weight=BOLD, color=couleur).move_to([self.cx(3), self.y(j), 0])

    def rond(self, j):
        c = self.pi[j]
        return Ellipse(width=0.9, height=0.5, color=VERT, stroke_width=3).move_to(c)


class DijkstraRoutage(SceneGraphes):
    # ---------- théorie ----------
    def theorie(self):
        carte = self.carte(
            "Internet vu comme un graphe",
            SOMMET,
            [
                tex(r"routeur $\to$ \textbf{sommet}\qquad liaison $\to$ \textbf{arête}", 42, {r"\textbf{sommet}": SOMMET, r"\textbf{arête}": ACCENT}),
                tex(r"$\text{coût d'une liaison}=\dfrac{\text{débit de référence}}{\text{débit de la liaison}}$", 40),
            ],
            [
                texte("Un routeur aiguille les paquets ; un câble ou une fibre entre deux routeurs est une liaison", 26, ["liaison"]),
                texte("Plus une liaison est rapide, plus son coût est faible : on cherche le chemin de coût minimal", 26, ["coût minimal"]),
                texte("Référence 1 Gbit/s : 1 Gbit/s donne le coût 1, 500 Mbit/s le coût 2, 100 Mbit/s le coût 10", 26, ["500 Mbit/s", "100 Mbit/s"]),
            ],
        )
        self.play(FadeOut(carte))
        carte = self.carte(
            "Le routage à état de liens (principe d'OSPF)",
            VERT,
            [
                tex(r"\textbf{1.} chaque routeur annonce ses liaisons à tous les autres", 36, {r"\textbf{1.}": VERT}),
                tex(r"\textbf{2.} chacun connaît donc la carte complète du réseau", 36, {r"\textbf{2.}": VERT}),
                tex(r"\textbf{3.} chacun lance Dijkstra depuis lui-même", 36, {r"\textbf{3.}": VERT}),
            ],
            [
                texte("Chaque routeur est la source de son propre calcul : un Dijkstra par routeur", 26, ["la source"]),
                texte("OSPF est utilisé à l'intérieur d'un réseau (entreprise, opérateur)", 26, ["OSPF"]),
                texte("Entre opérateurs, un autre protocole prend le relais (BGP) : ce n'est pas notre sujet", 26, ["BGP"]),
            ],
        )
        self.play(FadeOut(carte))
        return self.carte(
            "Le résultat : la table de routage",
            VIOLET,
            [
                tex(r"$\text{destination}\ \longmapsto\ (\,\text{coût total},\ \text{prochain saut}\,)$", 40, {r"\text{prochain saut}": VIOLET}),
            ],
            [
                texte("Pour chaque destination, le routeur ne garde que le coût et le prochain routeur à qui envoyer le paquet", 26, ["prochain routeur"]),
                texte("Il ne connaît pas le chemin entier : à chaque saut, le routeur suivant consulte sa propre table", 26, ["sa propre table"]),
                texte("Dijkstra donne pred(j) ; le prochain saut est le premier routeur du chemin, juste après la source", 26, ["premier routeur"]),
            ],
        )

    # ---------- dessin du réseau ----------
    def dessiner_reseau(self):
        g = creer_graphe(ROUTEURS, [(u, v) for u, v, _ in LIENS], POS, orientee=False, rayon=0.3)
        etiquettes = {(u, v): etiquette_poids(g, u, v, w) for u, v, w in LIENS}
        pc = icone_pc(POS_PC)
        serveur = icone_serveur(POS_SERVEUR)
        cables = VGroup(
            DashedLine(POS_PC + RIGHT * 0.32, POS["A"] + LEFT * 0.3, color=ARETE, stroke_width=3),
            DashedLine(POS["G"] + RIGHT * 0.3, POS_SERVEUR + LEFT * 0.3, color=ARETE, stroke_width=3),
        )
        return g, etiquettes, pc, serveur, cables

    # ---------- diffusion des liaisons (inondation) ----------
    def propagation(self, g, sources, retirees=(), duree=0.9):
        vus = set(sources)
        couche = list(sources)
        points = []
        while couche:
            paires = []
            for u in couche:
                for v in voisins(u, retirees):
                    if v not in vus:
                        paires.append((u, v))
            if not paires:
                break
            nouveaux = sorted({v for _, v in paires})
            dots = [Dot(radius=0.11, color=ACCENT).move_to(POS[u]).set_z_index(5) for u, _ in paires]
            self.add(*dots)
            self.play(*[d.animate.move_to(POS[v]) for d, (_, v) in zip(dots, paires)], run_time=duree, rate_func=linear)
            points += dots
            vus |= set(nouveaux)
            couche = nouveaux
        self.play(*[FadeOut(d) for d in points], run_time=0.5)

    # ---------- exécution de Dijkstra depuis A ----------
    def executer(self, g, lignes, tab, legende, detail):
        depart, iterations = dijkstra("A")

        def pt(P, T):
            return (tex_ensemble("P", P).move_to([-6.9, 2.4, 0], aligned_edge=LEFT),
                    tex_ensemble("T", T).move_to([-2.3, 2.4, 0], aligned_edge=LEFT))

        p_tex, t_tex = pt(depart["P"], depart["T"])
        self.p_tex, self.t_tex = p_tex, t_tex
        legende = self.changer(legende, self.legende("Départ : π(A) = 0 ; les voisins de A reçoivent le coût de leur liaison, les autres +∞", ["Départ"]))
        pis = {j: tab.cree_pi(j, depart["pi"][j], TEXTE if j == "A" else ARETE) for j in ROUTEURS}
        preds = {j: tab.cree_pred(j, depart["pred"][j], TEXTE if j == "A" else ARETE) for j in ROUTEURS}
        tab.pi, tab.pred = pis, preds
        self.play(FadeIn(p_tex), FadeIn(t_tex), LaggedStart(*[FadeIn(pis[j]) for j in ROUTEURS], lag_ratio=0.1),
                  LaggedStart(*[FadeIn(preds[j]) for j in ROUTEURS], lag_ratio=0.1), colorier(g, "A", VERT), run_time=2.0)
        detail = self.detail(detail, tex(r"$P=\{A\},\quad T=V\setminus\{A\}\qquad\pi(B)=2,\ \pi(C)=4,\ \pi(D)=5,\ \text{les autres}=\infty$", 34))
        self.wait(4.0)

        rond = None
        precedent = None
        for r, it in enumerate(iterations, start=1):
            k = it["k"]
            nouveau_p, nouveau_t = pt(it["P"], it["T"])
            legende = self.changer(legende, self.legende(
                f"Itération {r}, étape 1 : {k} a le plus petit label de T, π({k}) = {it['valeur_k']} : il devient permanent", [f"Itération {r}"]))
            nouveau_rond = tab.rond(k)
            sortie = [FadeOut(rond)] if rond else []
            self.play(*sortie, Create(nouveau_rond), colorier(g, k, ACCENT),
                      *([colorier(g, precedent, VERT)] if precedent else []),
                      pis[k].animate.set_color(TEXTE), preds[k].animate.set_color(TEXTE),
                      Transform(p_tex, nouveau_p), Transform(t_tex, nouveau_t), run_time=1.5)
            rond, precedent = nouveau_rond, k
            detail = self.detail(detail, tex(rf"$\min_{{j\in T}}\pi(j)=\pi({k})={it['valeur_k']}$", 40))
            self.wait(2.5)

            if it["majs"]:
                legende = self.changer(legende, self.legende(f"Étape 2 : on met à jour les labels des voisins de {k} encore dans T", ["Étape 2"]))
            for (j, ancien, l, terme, change) in it["majs"]:
                nouveau_pi_valeur = it["pi"][j] if change else ancien
                formule = (rf"$\pi({j})=\min\{{\pi({j}),\ \pi({k})+c_{{{k}{j}}}\}}=\min\{{{tex_val(ancien)},\ {it['valeur_k']}+{l}\}}={tex_val(nouveau_pi_valeur)}$")
                detail = self.detail(detail, tex(formule, 36))
                ligne = arete(g, k, j)
                if change:
                    pred_avant = (depart["pred"][j] if r == 1 else iterations[r - 2]["pred"][j])
                    n_pi = tab.cree_pi(j, it["pi"][j], ACCENT)
                    n_pred = tab.cree_pred(j, it["pred"][j], ACCENT)
                    self.play(Indicate(ligne, color=ACCENT, scale_factor=1.0), Transform(pis[j], n_pi), Transform(preds[j], n_pred), run_time=1.2)
                    self.wait(1.5)
                    if pred_avant == "A":
                        phrase = f"Passer par {k} coûte {terme}, moins que la liaison directe ({ancien}), malgré un saut de plus"
                        detail = self.detail(detail, phrase, ["moins que la liaison directe"])
                    else:
                        detail = self.detail(detail, f"Le second terme est plus petit : π({j}) diminue et pred({j}) = {k}", [f"pred({j}) = {k}"])
                    self.wait(3.0 if pred_avant == "A" else 2.0)
                else:
                    self.play(Indicate(ligne, color=ARETE, scale_factor=1.0), run_time=0.9)
                    detail = self.detail(detail, f"Le premier terme est plus petit : π({j}) et pred({j}) ne changent pas", ["ne changent pas"])
                    self.wait(2.0)
                # la cellule revient à la couleur « temporaire » une fois la mise à jour lue
                self.play(pis[j].animate.set_color(ARETE), preds[j].animate.set_color(ARETE), run_time=0.4)
            if it["ignores"]:
                noms = ", ".join(it["ignores"])
                pluriel = len(it["ignores"]) > 1
                detail = self.detail(detail, f"{noms} {'sont déjà permanents' if pluriel else 'est déjà permanent'} : on ne {'les ' if pluriel else 'le '}modifie pas", ["déjà permanent"])
                self.wait(2.0)
        legende = self.changer(legende, self.legende("T est vide : STOP, tous les labels sont permanents", ["STOP"]))
        self.play(FadeOut(rond), colorier(g, precedent, VERT))
        detail = self.detail(detail, tex(r"$T=\emptyset\;\Longrightarrow\;\text{STOP}\qquad\pi=\pi^*$", 44, {"STOP": ROUGE}))
        self.wait(3.5)
        return iterations[-1], legende, detail

    # ---------- de l'arbre au prochain saut ----------
    def table_de_routage(self, g, lignes, tab, final, legende, detail):
        # 1. arbre des plus courts chemins
        choisis = [(final["pred"][j], j) for j in ROUTEURS if j != "A"]
        legende = self.changer(legende, self.legende("Les prédécesseurs forment l'arbre des plus courts chemins issu de A", ["arbre"]))
        autres = [(u, v) for u, v, _ in LIENS if (u, v) not in choisis and (v, u) not in choisis]
        self.play(*[arete(g, *a).animate.set_color(ACCENT).set_stroke(width=9) for a in choisis],
                  *[arete(g, *a).animate.set_stroke(opacity=0.2) for a in autres], run_time=1.5)
        detail = self.detail(detail, tex(r"$\pi^*(B)=2\ \ \pi^*(C)=3\ \ \pi^*(D)=5\ \ \pi^*(E)=6\ \ \pi^*(F)=7\ \ \pi^*(G)=8$", 36, {r"\pi^*": VERT}))
        self.wait(5.0)

        # 2. prochain saut
        legende = self.changer(legende, self.legende("Mais A n'a pas besoin du chemin entier : seulement du premier routeur après lui", ["premier routeur"]))
        self.play(FadeIn(tab.entete_saut))
        self.wait(2.0)
        saut_cellules = {}
        for j in ROUTEURS:
            if j == "A":
                continue
            chemin = chemin_vers(final["pred"], "A", j)
            saut = chemin[1]
            fleche = r"\leftarrow "
            formule = "$" + fleche.join(reversed(chemin)) + r"\ \Longrightarrow\ \text{prochain saut}=" + saut + "$"
            detail = self.detail(detail, tex(formule, 40, {r"\text{prochain saut}": VIOLET}))
            cellule = tab.cree_saut(j, saut)
            saut_cellules[j] = cellule
            aretes_chemin = [(chemin[i], chemin[i + 1]) for i in range(len(chemin) - 1)]
            self.play(*[arete(g, *a).animate.set_color(VIOLET).set_stroke(width=11) for a in aretes_chemin],
                      colorier(g, saut, VIOLET), FadeIn(cellule), run_time=1.0)
            self.wait(1.6 if j != "G" else 3.0)
            self.play(*[arete(g, *a).animate.set_color(ACCENT).set_stroke(width=9) for a in aretes_chemin],
                      colorier(g, saut, VERT), run_time=0.5)
        tab.saut = saut_cellules
        cellule_a = tab.cree_saut("A", None, ARETE)
        tab.saut["A"] = cellule_a
        self.play(FadeIn(cellule_a))

        legende = self.changer(legende, self.legende("Voilà la table de routage de A : trois routeurs voisins, un seul prochain saut par destination", ["table de routage de A"]))
        cadre = SurroundingRectangle(tab.cadre, color=VIOLET, buff=0.08, stroke_width=4)
        self.play(Create(cadre))
        detail = self.detail(detail, "Les destinations B, C et E passent par B ; D, F et G passent par D", ["par B", "par D"])
        self.wait(5.5)
        self.play(FadeOut(cadre))
        # on retire la mise en valeur de l'arbre
        self.play(*[arete(g, u, v).animate.set_color(LIEN).set_stroke(width=5, opacity=1) for u, v, _ in LIENS], run_time=1.0)
        return legende, detail

    # ---------- un paquet traverse le réseau ----------
    def envoyer(self, g, legende, detail, retirees=(), serveur=None):
        tables = {x: table_de(x, retirees) for x in ROUTEURS if x != "G"}
        chemin = ["A"]
        while chemin[-1] != "G":
            chemin.append(tables[chemin[-1]]["G"][1])
        DEC = UP * 0.45
        paquet = Dot(radius=0.14, color=ACCENT).move_to(POS_PC + DEC).set_z_index(6)
        legende = self.changer(legende, self.legende("Ton PC envoie un paquet vers le serveur : il arrive d'abord chez A", ["paquet"]))
        self.play(FadeIn(paquet, scale=0.5))
        self.play(paquet.animate.move_to(POS["A"] + DEC), run_time=1.0)
        legende = self.changer(legende, self.legende("À chaque routeur, le paquet est aiguillé d'après la table de ce routeur seulement", ["table de ce routeur"]))
        cout = 0
        for x, suivant in zip(chemin[:-1], chemin[1:]):
            detail = self.detail(detail, texte(f"Routeur {x} : pour la destination G, le prochain saut est {suivant}", 28, [f"Routeur {x}", f"prochain saut est {suivant}"]))
            self.play(Indicate(g.vertices[x], scale_factor=1.25), run_time=0.8)
            self.wait(1.2)
            self.play(paquet.animate.move_to(POS[suivant] + DEC), run_time=1.2)
            cout += COUT[(x, suivant)]
        self.play(paquet.animate.move_to(POS_SERVEUR + DEC), run_time=0.8)
        self.play(Indicate(serveur, color=VERT, scale_factor=1.2))
        couts = "+".join(str(COUT[(x, y)]) for x, y in zip(chemin[:-1], chemin[1:]))
        legende = self.changer(legende, self.legende(f"Arrivé ! Le chemin suivi est {' → '.join(chemin)}, de coût {cout}", [f"coût {cout}"]))
        detail = self.detail(detail, tex("$" + couts + "=" + str(cout) + r"=\pi^*(G)$", 44))
        self.wait(4.0)
        self.play(FadeOut(paquet))
        return legende, detail, chemin

    # ---------- panne d'une liaison ----------
    def panne(self, g, etiquettes, tab, legende, detail, avant, serveur):
        u, v = PANNE
        ligne = arete(g, u, v)
        croix = Tex(r"$\times$", font_size=64, color=ROUGE).move_to(ligne.get_center()).set_z_index(6)
        legende = self.changer(legende, self.legende("Panne : la liaison D–F est coupée", ["Panne"]))
        self.play(ligne.animate.set_color(ROUGE), FadeOut(etiquettes[(u, v)]), FadeIn(croix, scale=2.0), run_time=1.2)
        detail = self.detail(detail, "Les routeurs D et F détectent que leur liaison ne répond plus", ["D et F"])
        self.wait(3.0)
        legende = self.changer(legende, self.legende("Ils l'annoncent aux autres, qui retransmettent : tout le monde met sa carte à jour", ["annoncent"]))
        self.propagation(g, [u, v], retirees={PANNE})
        detail = self.detail(detail, "Chaque routeur supprime l'arête D–F de son graphe et relance Dijkstra", ["relance Dijkstra"])
        self.wait(3.5)

        # nouvelle table de A
        depart, iterations = dijkstra("A", {PANNE})
        final = iterations[-1]
        legende = self.changer(legende, self.legende("Nouvelle table de A : seules les lignes qui passaient par D–F changent", ["changent"]))
        changements = []
        for j in ROUTEURS:
            if j == "A":
                continue
            nouveau_cout, nouveau_saut = final["pi"][j], premier_saut(final["pred"], "A", j)
            ancien_cout, ancien_saut = avant[j]
            if (nouveau_cout, nouveau_saut) != (ancien_cout, ancien_saut) or final["pred"][j] != self.dernier_pred[j]:
                changements.append((j, ancien_cout, ancien_saut, nouveau_cout, nouveau_saut))
        anims = []
        for (j, ancien_cout, ancien_saut, nouveau_cout, nouveau_saut) in changements:
            anims += [Transform(tab.pi[j], tab.cree_pi(j, nouveau_cout, ROUGE)),
                      Transform(tab.pred[j], tab.cree_pred(j, final["pred"][j], ROUGE)),
                      Transform(tab.saut[j], tab.cree_saut(j, nouveau_saut, ROUGE))]
        self.play(*anims, run_time=1.5)
        self.wait(2.0)
        for (j, ancien_cout, ancien_saut, nouveau_cout, nouveau_saut) in changements:
            texte_saut = rf"\text{{prochain saut}}\ {ancien_saut}\to {nouveau_saut}" if ancien_saut != nouveau_saut else rf"\text{{prochain saut}}={nouveau_saut}"
            detail = self.detail(detail, tex(rf"$\pi^*({j}):\ {ancien_cout}\to {nouveau_cout}\qquad {texte_saut}$", 40))
            self.wait(3.5)
        self.play(*[tab.pi[j].animate.set_color(TEXTE) for j in ROUTEURS], *[tab.pred[j].animate.set_color(TEXTE) for j in ROUTEURS],
                  *[tab.saut[j].animate.set_color(VIOLET) for j in ROUTEURS if j != "A"], run_time=0.6)
        return legende, detail, final

    # ---------- scène ----------
    def construct(self):
        titre = self.intro("Dijkstra dans Internet : le routage", 23)
        carte = self.theorie()
        g, etiquettes, pc, serveur, cables = self.dessiner_reseau()
        tab = TableRoutage()
        legende = self.legende("Un petit réseau de 7 routeurs : chaque liaison porte son coût", ["7 routeurs", "coût"])
        self.dezoom(
            carte,
            Succession(
                LaggedStart(*[GrowFromCenter(v) for v in g.vertices.values()], lag_ratio=0.1),
                LaggedStart(*[Create(e) for e in g.edges.values()], *[FadeIn(e) for e in etiquettes.values()], lag_ratio=0.05),
                AnimationGroup(FadeIn(pc), FadeIn(serveur), Create(cables)),
            ),
            FadeIn(legende),
        )
        self.wait(3.0)

        # étape 1 : tout le monde connaît la carte
        legende = self.changer(legende, self.legende("Étape 1 : chaque routeur annonce ses liaisons à ses voisins, qui les retransmettent", ["annonce ses liaisons"]))
        self.propagation(g, ["A"])
        legende = self.changer(legende, self.legende("Au bout de quelques instants, tous les routeurs connaissent la même carte du réseau", ["même carte"]))
        self.wait(3.0)

        # étape 2 : Dijkstra depuis A
        legende = self.changer(legende, self.legende("Étape 2 : A lance Dijkstra, avec lui-même pour source, et remplit sa table de routage", ["Dijkstra"]))
        self.play(FadeIn(tab.cadre), FadeIn(tab.entetes), FadeIn(tab.destinations))
        self.wait(1.5)
        final, legende, detail = self.executer(g, None, tab, legende, None)
        self.dernier_pred = dict(final["pred"])
        legende, detail = self.table_de_routage(g, None, tab, final, legende, detail)
        avant = table_de("A")

        # étape 3 : un paquet voyage
        self.play(FadeOut(self.p_tex), FadeOut(self.t_tex))
        legende, detail, _ = self.envoyer(g, legende, detail, serveur=serveur)

        # panne
        legende, detail, nouveau = self.panne(g, etiquettes, tab, legende, detail, avant, serveur)
        legende, detail, _ = self.envoyer(g, legende, detail, retirees={PANNE}, serveur=serveur)
        legende = self.changer(legende, self.legende("Sans intervention humaine : le réseau s'est adapté à la panne", ["s'est adapté"]))
        self.wait(4.0)

        # bilan
        self.vider(titre)
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"\textbf{Réseau} $=$ graphe pondéré : routeurs $=$ sommets, liaisons $=$ coûts", 32, {r"\textbf{Réseau}": SOMMET}),
                tex(r"\textbf{Table de $R$} $=$ Dijkstra depuis $R$, puis premier saut du chemin", 32, {r"\textbf{Table de $R$}": VIOLET}),
                tex(r"\textbf{Panne} $\Rightarrow$ on retire l'arête, chaque routeur relance Dijkstra", 32, {r"\textbf{Panne}": ROUGE}),
            ],
            [
                texte("Tous les routeurs partent de la même carte : leurs choix sont cohérents entre eux", 26, ["même carte"]),
                texte("Moins de sauts ne veut pas dire plus rapide : c'est le coût total qui compte", 26, ["coût total"]),
            ],
        )
        self.fin()

"""Chapitre 24 : Dijkstra dans un GPS, la carte des préfectures et sous-préfectures d'Île-de-France."""
import math

from algo import *

INF = float("inf")

# (nom affiché, type, département). Type : "A" Paris (départ), "P" préfecture (chef-lieu), "S" sous-préfecture.
VILLES = {
    "Paris": ("Paris", "A", "75"),
    "Melun": ("Melun", "P", "77"), "Meaux": ("Meaux", "S", "77"), "Provins": ("Provins", "S", "77"),
    "Torcy": ("Torcy", "S", "77"), "Fontainebleau": ("Fontainebleau", "S", "77"),
    "Versailles": ("Versailles", "P", "78"), "Mantes": ("Mantes-la-Jolie", "S", "78"),
    "Rambouillet": ("Rambouillet", "S", "78"), "St-Germain": ("St-Germain", "S", "78"),
    "Évry": ("Évry", "P", "91"), "Étampes": ("Étampes", "S", "91"), "Palaiseau": ("Palaiseau", "S", "91"),
    "Nanterre": ("Nanterre", "P", "92"), "Antony": ("Antony", "S", "92"), "Boulogne": ("Boulogne", "S", "92"),
    "Bobigny": ("Bobigny", "P", "93"), "Le Raincy": ("Le Raincy", "S", "93"), "St-Denis": ("St-Denis", "S", "93"),
    "Créteil": ("Créteil", "P", "94"), "L'Haÿ": ("L'Haÿ", "S", "94"), "Nogent": ("Nogent", "S", "94"),
    "Cergy": ("Cergy", "P", "95"), "Argenteuil": ("Argenteuil", "S", "95"), "Sarcelles": ("Sarcelles", "S", "95"),
}
DEPARTEMENTS = [
    ("75", "Paris", ["Paris"], "Paris : une seule ville, la préfecture de région"),
    ("77", "Seine-et-Marne", ["Melun", "Meaux", "Provins", "Torcy", "Fontainebleau"], "Seine-et-Marne (77) : Melun, puis Meaux, Provins, Torcy, Fontainebleau"),
    ("78", "Yvelines", ["Versailles", "Mantes", "Rambouillet", "St-Germain"], "Yvelines (78) : Versailles, puis Mantes-la-Jolie, Rambouillet, Saint-Germain-en-Laye"),
    ("91", "Essonne", ["Évry", "Étampes", "Palaiseau"], "Essonne (91) : Évry-Courcouronnes, puis Étampes, Palaiseau"),
    ("92", "Hauts-de-Seine", ["Nanterre", "Antony", "Boulogne"], "Hauts-de-Seine (92) : Nanterre, puis Antony, Boulogne-Billancourt"),
    ("93", "Seine-Saint-Denis", ["Bobigny", "Le Raincy", "St-Denis"], "Seine-Saint-Denis (93) : Bobigny, puis Le Raincy, Saint-Denis"),
    ("94", "Val-de-Marne", ["Créteil", "L'Haÿ", "Nogent"], "Val-de-Marne (94) : Créteil, puis L'Haÿ-les-Roses, Nogent-sur-Marne"),
    ("95", "Val-d'Oise", ["Cergy", "Argenteuil", "Sarcelles"], "Val-d'Oise (95) : Cergy, puis Argenteuil, Sarcelles"),
]
# Coordonnées géographiques réelles (latitude, longitude) : elles servent à estimer les distances.
GEO = {
    "Paris": (48.8566, 2.3522), "Melun": (48.5396, 2.6606), "Meaux": (48.9601, 2.8786), "Provins": (48.5597, 3.2993),
    "Torcy": (48.8505, 2.6508), "Fontainebleau": (48.4048, 2.7016), "Versailles": (48.8014, 2.1301),
    "Mantes": (48.9905, 1.7176), "Rambouillet": (48.6439, 1.8307), "St-Germain": (48.8985, 2.0940),
    "Évry": (48.6300, 2.4400), "Étampes": (48.4340, 2.1617), "Palaiseau": (48.7133, 2.2467),
    "Nanterre": (48.8924, 2.2071), "Antony": (48.7540, 2.2970), "Boulogne": (48.8397, 2.2399),
    "Bobigny": (48.9086, 2.4397), "Le Raincy": (48.8996, 2.5128), "St-Denis": (48.9362, 2.3574),
    "Créteil": (48.7904, 2.4556), "L'Haÿ": (48.7782, 2.3396), "Nogent": (48.8371, 2.4829),
    "Cergy": (49.0364, 2.0760), "Argenteuil": (48.9472, 2.2467), "Sarcelles": (48.9975, 2.3786),
}
# Routes retenues entre villes voisines (axes principaux, schéma simplifié).
ROUTES = [
    ("Paris", "Boulogne"), ("Paris", "Nanterre"), ("Paris", "St-Denis"), ("Paris", "Bobigny"),
    ("Paris", "Nogent"), ("Paris", "Créteil"), ("Paris", "L'Haÿ"),
    ("Boulogne", "Nanterre"), ("Boulogne", "Versailles"), ("Boulogne", "Antony"),
    ("Nanterre", "St-Denis"), ("Nanterre", "Argenteuil"), ("Nanterre", "St-Germain"),
    ("St-Denis", "Argenteuil"), ("St-Denis", "Sarcelles"), ("St-Denis", "Bobigny"),
    ("Argenteuil", "Cergy"), ("Argenteuil", "Sarcelles"), ("Sarcelles", "Cergy"), ("Sarcelles", "Le Raincy"),
    ("Cergy", "St-Germain"), ("Cergy", "Mantes"), ("Mantes", "St-Germain"), ("Mantes", "Rambouillet"),
    ("Bobigny", "Le Raincy"), ("Bobigny", "Nogent"), ("Le Raincy", "Torcy"), ("Le Raincy", "Meaux"),
    ("Nogent", "Créteil"), ("Nogent", "Torcy"), ("Torcy", "Meaux"), ("Torcy", "Melun"), ("Torcy", "Provins"),
    ("Créteil", "L'Haÿ"), ("Créteil", "Évry"), ("Créteil", "Melun"),
    ("L'Haÿ", "Antony"), ("L'Haÿ", "Évry"), ("Antony", "Palaiseau"),
    ("Palaiseau", "Évry"), ("Palaiseau", "Versailles"), ("Palaiseau", "Étampes"), ("Palaiseau", "Rambouillet"),
    ("Évry", "Étampes"), ("Évry", "Melun"), ("Évry", "Fontainebleau"),
    ("Melun", "Fontainebleau"), ("Melun", "Provins"),
    ("Versailles", "Rambouillet"), ("Versailles", "St-Germain"), ("Étampes", "Rambouillet"),
]
PANNE = ("Torcy", "Provins")
DEPART, ARRIVEE, PROCHE = "Paris", "Provins", "Versailles"


def vol_oiseau(a, b):
    la1, lo1 = map(math.radians, GEO[a])
    la2, lo2 = map(math.radians, GEO[b])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


COUT = {}
for _a, _b in ROUTES:
    COUT[(_a, _b)] = COUT[(_b, _a)] = max(3, round(vol_oiseau(_a, _b) * 1.25))

# Position sur l'écran : carte schématique (non à l'échelle), centre dilaté pour rester lisible.
POS = {k: np.array([x, y, 0.0]) for k, (x, y) in {
    "Paris": (-2.4, 0.4),
    "Melun": (-1.5, -1.4), "Meaux": (1.5, 1.9), "Provins": (2.9, -0.6), "Torcy": (0.5, 0.5), "Fontainebleau": (-1.6, -2.15),
    "Versailles": (-5.2, -0.1), "Mantes": (-6.3, 1.7), "Rambouillet": (-6.3, -0.9), "St-Germain": (-5.3, 1.0),
    "Évry": (-3.0, -1.7), "Étampes": (-5.4, -2.2), "Palaiseau": (-4.7, -1.7),
    "Nanterre": (-3.6, 0.9), "Antony": (-3.85, -1.2), "Boulogne": (-3.6, -0.05),
    "Bobigny": (-1.2, 1.3), "Le Raincy": (-0.2, 1.5), "St-Denis": (-2.4, 1.45),
    "Créteil": (-1.5, -0.45), "L'Haÿ": (-2.7, -0.7), "Nogent": (-0.9, 0.35),
    "Cergy": (-5.0, 2.2), "Argenteuil": (-3.7, 1.9), "Sarcelles": (-1.4, 2.1),
}.items()}
for _k in POS:  # on tasse un peu la carte en hauteur pour laisser de la place à la ligne de détail
    POS[_k][1] = (POS[_k][1] - 0.2) * 0.92 + 0.35
# Côté où poser le nom de chaque ville (réglé d'après l'aperçu).
COTE = {
    "Melun": "DR", "Meaux": "U", "Provins": "D", "Torcy": "D", "Fontainebleau": "R",
    "Versailles": "UL", "Mantes": "U", "Rambouillet": "D", "St-Germain": "D",
    "Évry": "D", "Étampes": "L", "Palaiseau": "D",
    "Nanterre": "L", "Antony": "L", "Boulogne": "U",
    "Bobigny": "U", "Le Raincy": "U", "St-Denis": "L",
    "Créteil": "R", "L'Haÿ": "L", "Nogent": "DR",
    "Cergy": "U", "Argenteuil": "U", "Sarcelles": "U",
}
RAYON = 0.25
RAYON_PARIS = 0.4
PANNEAU_X = 5.1


def ordre_villes(v):
    return VILLES[v][0]


# ---------- calcul : Dijkstra depuis une ville ----------
def voisins(u, retirees=()):
    res = {}
    for a, b in ROUTES:
        if (a, b) in retirees or (b, a) in retirees:
            continue
        if a == u:
            res[b] = COUT[(a, b)]
        elif b == u:
            res[a] = COUT[(a, b)]
    return res


def dijkstra(source, retirees=()):
    """Dijkstra avec π, pred, P, T ; égalité : ordre alphabétique des noms affichés."""
    v0 = voisins(source, retirees)
    pi = {v: v0.get(v, INF) for v in VILLES}
    pi[source] = 0
    pred = {v: (source if v in v0 else None) for v in VILLES}
    pred[source] = None
    P, T = [source], [v for v in VILLES if v != source]
    depart = {"pi": dict(pi), "pred": dict(pred), "P": list(P), "T": list(T), "voisins": list(v0)}
    iterations = []
    while T:
        k = min(T, key=lambda v: (pi[v], ordre_villes(v)))
        egalite = sorted([v for v in T if v != k and pi[v] == pi[k]], key=ordre_villes)
        valeur_k = pi[k]
        P.append(k)
        T.remove(k)
        vk = voisins(k, retirees)
        majs, ignores = [], []
        for j in sorted(vk, key=ordre_villes):
            if j in T:
                ancien, terme = pi[j], pi[k] + vk[j]
                change = terme < ancien
                if change:
                    pi[j], pred[j] = terme, k
                majs.append((j, ancien, vk[j], terme, change))
            elif j != k:
                ignores.append(j)
        iterations.append({"k": k, "valeur_k": valeur_k, "egalite": egalite, "pi": dict(pi), "pred": dict(pred),
                           "P": list(P), "T": list(T), "majs": majs, "ignores": ignores})
    return depart, iterations


def chemin_vers(pred, source, j):
    c = [j]
    while c[0] != source:
        c.insert(0, pred[c[0]])
    return c


def nom(v):
    return VILLES[v][0]


def tex_val(x):
    return r"\infty" if x == INF else str(x)


def tex_nom(v):
    return r"\text{" + nom(v) + "}"


# ---------- éléments graphiques ----------
def icone_voiture(centre):
    carrosserie = RoundedRectangle(width=0.62, height=0.2, corner_radius=0.06, stroke_color=TEXTE, stroke_width=3, fill_color=ROUGE, fill_opacity=1)
    cabine = RoundedRectangle(width=0.34, height=0.17, corner_radius=0.06, stroke_color=TEXTE, stroke_width=3, fill_color=ROUGE, fill_opacity=1)
    cabine.next_to(carrosserie, UP, buff=-0.02)
    roues = VGroup(*[Circle(radius=0.07, stroke_color=TEXTE, stroke_width=2, fill_color=FOND, fill_opacity=1).move_to(carrosserie.get_bottom() + RIGHT * dx) for dx in (-0.2, 0.2)])
    groupe = VGroup(cabine, carrosserie, roues)
    return groupe.move_to(centre).set_z_index(8)


def icone_epingle(centre):
    tete = Circle(radius=0.14, stroke_color=TEXTE, stroke_width=2, fill_color=ROUGE, fill_opacity=1)
    pointe = Triangle(stroke_width=0, fill_color=ROUGE, fill_opacity=1).scale(0.12).rotate(PI).next_to(tete, DOWN, buff=-0.07)
    trou = Dot(radius=0.045, color=FOND).move_to(tete)
    groupe = VGroup(pointe, tete, trou)
    return groupe.move_to(centre).set_z_index(8)


DECALAGE_VOITURE = UP * 0.5


class Carte:
    """La carte : sommets (cercle, nom, valeur du label), routes."""

    def __init__(self):
        self.cercles, self.noms, self.valeurs, self.liens = {}, {}, {}, {}
        for v, (nom_affiche, genre, _) in VILLES.items():
            if genre == "A":
                c = Circle(radius=RAYON_PARIS, fill_color=VERT, fill_opacity=1, stroke_color=TEXTE, stroke_width=4)
                n = Text("Paris", font_size=22, weight=BOLD, color=FOND).move_to(POS[v])
                self.noms[v] = n
            else:
                couleur = VIOLET if genre == "P" else TEXTE
                c = Circle(radius=RAYON, fill_color="#0F172A", fill_opacity=1, stroke_color=couleur, stroke_width=5 if genre == "P" else 3)
                txt = Text(nom_affiche, font_size=17, color=couleur, weight=BOLD if genre == "P" else NORMAL)
                self.noms[v] = self.pose_nom(v, txt)
            c.move_to(POS[v]).set_z_index(2)
            self.noms[v].set_z_index(5)
            self.cercles[v] = c
            self.valeurs[v] = None
        for a, b in ROUTES:
            self.liens[(a, b)] = self.trace(a, b)

    def pose_nom(self, v, txt):
        cote = COTE[v]
        dirs = {"U": UP, "D": DOWN, "L": LEFT, "R": RIGHT, "UL": UL, "UR": UR, "DL": DL, "DR": DR}
        d = dirs[cote]
        txt.next_to(self.cercle_virtuel(v), d, buff=0.04)
        # reste dans le cadre utile
        if txt.get_left()[0] < -6.95:
            txt.shift(RIGHT * (-6.95 - txt.get_left()[0]))
        fond = BackgroundRectangle(txt, color=FOND, fill_opacity=0.85, buff=0.03)
        return VGroup(fond, txt)

    @staticmethod
    def cercle_virtuel(v):
        return Circle(radius=RAYON).move_to(POS[v])

    def trace(self, a, b):
        ra = RAYON_PARIS if a == "Paris" else RAYON
        rb = RAYON_PARIS if b == "Paris" else RAYON
        d = POS[b] - POS[a]
        u = d / np.linalg.norm(d)
        ligne = Line(POS[a] + u * (ra - 0.02), POS[b] - u * (rb - 0.02), stroke_color=LIEN, stroke_width=4)
        return ligne

    def lien(self, a, b):
        return self.liens[(a, b)] if (a, b) in self.liens else self.liens[(b, a)]

    def valeur(self, v, x, couleur=FOND):
        t = Text(str(x), font_size=18, weight=BOLD, color=couleur).move_to(POS[v]).set_z_index(4)
        return t

    def etiquette(self, a, b, taille=22):
        t = Text(str(COUT[(a, b)]), font_size=taille, weight=BOLD, color=ACCENT)
        fond = BackgroundRectangle(t, color=FOND, fill_opacity=1, buff=0.05)
        groupe = VGroup(fond, t).move_to(self.lien(a, b).get_center())
        groupe.set_z_index(6)
        return groupe


def fond_etat(etat):
    return {"inconnu": "#0F172A", "temp": ARETE, "courant": ACCENT, "perm": VERT}[etat]


class DijkstraGPS(SceneGraphes):
    # ---------- théorie ----------
    def theorie(self):
        carte = self.carte(
            "Une carte routière est un graphe",
            SOMMET,
            [
                tex(r"ville $\to$ \textbf{sommet}\qquad route $\to$ \textbf{arête}", 42, {r"\textbf{sommet}": SOMMET, r"\textbf{arête}": ACCENT}),
                tex(r"$\text{longueur d'un itinéraire}=\text{somme des distances des routes}$", 36),
            ],
            [
                texte("Les sommets : Paris, les chefs-lieux des départements d'Île-de-France et leurs sous-préfectures", 26, ["chefs-lieux", "sous-préfectures"]),
                texte("Les arêtes : les grands axes entre deux villes voisines ; le poids est une distance en km", 26, ["distance en km"]),
                texte("Distances estimées (à vol d'oiseau × 1,25) sur une carte schématique : on étudie l'algorithme", 26, ["estimées"]),
            ],
        )
        self.play(FadeOut(carte))
        return self.carte(
            "Ce que calcule un GPS",
            VERT,
            [
                tex(r"\textbf{1.} le départ est la source $s$ (ici Paris)", 36, {r"\textbf{1.}": VERT}),
                tex(r"\textbf{2.} Dijkstra : $\pi(j)=\min\{\pi(j),\ \pi(k)+c_{kj}\}$", 36, {r"\textbf{2.}": VERT}),
                tex(r"\textbf{3.} arrêt dès que l'arrivée est permanente", 36, {r"\textbf{3.}": VERT}),
            ],
            [
                texte("pred(j) donne l'itinéraire : on remonte de l'arrivée jusqu'au départ", 26, ["pred(j)"]),
                texte("Les vrais GPS ajoutent une astuce, l'algorithme A*, pour explorer moins de villes", 26, ["A*"]),
            ],
        )

    # ---------- panneau de droite ----------
    def cadre_panneau(self):
        x = PANNEAU_X
        titre = Text("Légende", font_size=20, weight=BOLD, color=ACCENT).move_to([x, 2.4, 0])
        lignes = VGroup(
            VGroup(Circle(radius=0.1, fill_color=VERT, fill_opacity=1, stroke_color=TEXTE, stroke_width=3), Text("Paris, le départ", font_size=17)),
            VGroup(Circle(radius=0.1, fill_color="#0F172A", fill_opacity=1, stroke_color=VIOLET, stroke_width=4), Text("préfecture (chef-lieu)", font_size=17, color=VIOLET)),
            VGroup(Circle(radius=0.1, fill_color="#0F172A", fill_opacity=1, stroke_color=TEXTE, stroke_width=3), Text("sous-préfecture", font_size=17)),
        )
        for i, l in enumerate(lignes):
            l[0].move_to([x - 1.7, 2.05 - 0.33 * i, 0])
            l[1].next_to(l[0], RIGHT, buff=0.15)
        notes = VGroup(
            Text("Carte schématique, non à l'échelle", font_size=14, color=ARETE),
            Text("Distances estimées :", font_size=14, color=ARETE),
            Text("vol d'oiseau × 1,25", font_size=14, color=ARETE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([x - 0.0, -1.95, 0])
        notes.align_to([x - 1.8, 0, 0], LEFT)
        return VGroup(titre, lignes), notes

    def panneau_file(self, T, pi, nb_perm):
        x = PANNEAU_X
        entete = Text("À explorer ensuite (T)", font_size=20, weight=BOLD, color=ACCENT).move_to([x, 1.0, 0])
        candidats = sorted([v for v in T if pi[v] < INF], key=lambda v: (pi[v], ordre_villes(v)))[:5]
        lignes = VGroup()
        for i, v in enumerate(candidats):
            y = 0.62 - 0.36 * i
            a = Text(nom(v), font_size=19, color=TEXTE).move_to([x - 1.6, y, 0], aligned_edge=LEFT)
            b = Text(f"{pi[v]} km", font_size=19, color=ACCENT, weight=BOLD).move_to([x + 1.6, y, 0], aligned_edge=RIGHT)
            lignes.add(a, b)
        compteur = Text(f"Villes permanentes : {nb_perm} sur 25", font_size=17, color=VERT).move_to([x - 0.1, -1.3, 0])
        return VGroup(entete, lignes, compteur)

    # ---------- apparition de la carte, département par département ----------
    def presenter_carte(self, carte, legende):
        voiture = icone_voiture(POS["Paris"] + np.array([0.62, -0.22, 0]))
        for code, nom_dep, villes, phrase in DEPARTEMENTS:
            nouvelle = self.legende(phrase, {nom_dep: ACCENT}, taille=28)
            legende = self.changer(legende, nouvelle)
            anims = []
            for v in villes:
                anims += [GrowFromCenter(carte.cercles[v]), FadeIn(carte.noms[v])]
            self.play(LaggedStart(*anims, lag_ratio=0.12), run_time=1.4 + 0.2 * len(villes))
            if code == "75":
                self.play(FadeIn(voiture, shift=UP * 0.2), run_time=0.8)
            self.wait(1.2)
        legende = self.changer(legende, self.legende("Les routes relient les villes voisines : 25 villes, 51 routes", ["25 villes", "51 routes"]))
        self.play(LaggedStart(*[Create(l) for l in carte.liens.values()], lag_ratio=0.03), run_time=3.0)
        self.wait(2.5)
        return legende, voiture

    # ---------- Dijkstra depuis Paris ----------
    def executer(self, carte, panneau_x, legende, detail, voiture):
        depart, iterations = dijkstra(DEPART)
        pi = dict(depart["pi"])
        valeurs = carte.valeurs
        etats = {v: "inconnu" for v in VILLES}
        etats["Paris"] = "perm"

        def maj_fond(v, etat):
            return carte.cercles[v].animate.set_fill(fond_etat(etat), opacity=1)

        # départ : les voisins de Paris reçoivent leur distance
        panneau = self.panneau_file(depart["T"], pi, 1)
        legende = self.changer(legende, self.legende("Départ : π(Paris) = 0 ; les villes reliées à Paris reçoivent la distance de la route, les autres +∞", ["Départ"]))
        anims, nouveaux = [], []
        for j in depart["voisins"]:
            valeurs[j] = carte.valeur(j, pi[j])
            etats[j] = "temp"
            anims += [FadeIn(valeurs[j]), maj_fond(j, "temp")]
        self.play(*anims, FadeIn(panneau), run_time=1.5)
        detail = self.detail(detail, tex(r"$\pi(\text{Paris})=0\qquad\pi(\text{Boulogne})=11,\ \pi(\text{Nanterre})=14,\ \dots\qquad\text{autres}=\infty$", 34))
        self.wait(4.5)

        precedent = None
        total = len(iterations)
        legende_rapide = False
        for r, it in enumerate(iterations, start=1):
            k = it["k"]
            nouveau_panneau = self.panneau_file(it["T"], it["pi"], len(it["P"]))
            detaille = r <= 4
            if detaille:
                legende = self.changer(legende, self.legende(f"Itération {r}, étape 1 : {nom(k)} a le plus petit label de T ({it['valeur_k']} km) : elle devient permanente", [f"Itération {r}"]))
            elif not legende_rapide:
                legende = self.changer(legende, self.legende("Les itérations suivantes s'enchaînent de la même façon : choisir, rendre permanent, mettre à jour", ["s'enchaînent"]))
                legende_rapide = True
            # la ville choisie
            if k not in valeurs or valeurs[k] is None:
                valeurs[k] = carte.valeur(k, it["valeur_k"])
            anims = [maj_fond(k, "courant"), Transform(panneau, nouveau_panneau)]
            if precedent:
                anims.append(maj_fond(precedent, "perm"))
            self.play(*anims, run_time=1.2 if detaille else 0.9)
            etats[k] = "courant"
            if detaille:
                if it["egalite"]:
                    noms_egaux = ", ".join(nom(v) for v in [k] + it["egalite"])
                    detail = self.detail(detail, f"Égalité à {it['valeur_k']} km ({noms_egaux}) : on les prend dans l'ordre alphabétique", ["Égalité"])
                else:
                    detail = self.detail(detail, tex(rf"$\min_{{j\in T}}\pi(j)=\pi({tex_nom(k)})={it['valeur_k']}$", 38))
                self.wait(2.5)
                legende = self.changer(legende, self.legende(f"Étape 2 : on met à jour les villes voisines de {nom(k)} encore dans T", ["Étape 2"]))
            # mises à jour
            if detaille:
                for (j, ancien, c, terme, change) in it["majs"]:
                    gagnant = it["pi"][j]
                    formule = rf"$\pi({tex_nom(j)})=\min\{{{tex_val(ancien)},\ {it['valeur_k']}+{c}\}}={tex_val(gagnant)}$"
                    detail = self.detail(detail, tex(formule, 38))
                    etiquette = carte.etiquette(k, j)
                    self.play(FadeIn(etiquette), Indicate(carte.lien(k, j), color=ACCENT, scale_factor=1.0), run_time=0.9)
                    if change:
                        nv = carte.valeur(j, gagnant)
                        anc = valeurs[j]
                        if anc is None:
                            self.play(FadeIn(nv), maj_fond(j, "temp"), run_time=0.8)
                        else:
                            self.play(Transform(anc, nv), run_time=0.8)
                            nv = anc
                        valeurs[j] = nv
                        etats[j] = "temp"
                        detail_apres = f"{nom(j)} : {gagnant} km en passant par {nom(k)}"
                        if ancien < INF:
                            detail_apres += f" (au lieu de {ancien})"
                        detail = self.detail(detail, detail_apres, [f"{gagnant} km"])
                        self.wait(2.2)
                    else:
                        detail = self.detail(detail, f"{nom(j)} : {ancien} km, c'est déjà mieux : pas de changement", ["pas de changement"])
                        self.wait(1.8)
                    self.play(FadeOut(etiquette), run_time=0.4)
            else:
                anims = []
                for (j, ancien, c, terme, change) in it["majs"]:
                    if change:
                        nv = carte.valeur(j, it["pi"][j])
                        anc = valeurs[j]
                        if anc is None:
                            anims += [FadeIn(nv), maj_fond(j, "temp")]
                            valeurs[j] = nv
                        else:
                            anims += [Transform(anc, nv)]
                        anims.append(Indicate(carte.lien(k, j), color=ACCENT, scale_factor=1.0))
                if anims:
                    self.play(*anims, run_time=1.0)
                detail = self.detail(detail, f"Itération {r} sur {total} : {nom(k)} est permanente ({it['valeur_k']} km)", [nom(k)])
                self.wait(0.4)
            precedent = k
        # dernière ville
        self.play(maj_fond(precedent, "perm"), FadeOut(panneau), run_time=0.8)
        legende = self.changer(legende, self.legende("T est vide : STOP. π(j) est la plus courte distance de Paris à la ville j", ["STOP"]))
        detail = self.detail(detail, tex(r"$T=\emptyset\;\Longrightarrow\;\pi=\pi^*$", 44, {r"\pi=\pi^*": VERT}))
        self.wait(3.5)
        return iterations[-1], legende, detail

    # ---------- itinéraire et départ en voiture ----------
    def itineraire(self, carte, final, legende, detail, voiture, destination, retirees=()):
        chemin = chemin_vers(final["pred"], DEPART, destination)
        troncons = list(zip(chemin[:-1], chemin[1:]))
        epingle = icone_epingle(POS[destination] + UP * 0.5)
        legende = self.changer(legende, self.legende(f"Itinéraire Paris → {nom(destination)} : on remonte les prédécesseurs, de l'arrivée vers le départ", ["Itinéraire"]))
        self.play(FadeIn(epingle, shift=DOWN * 0.3), *[carte.lien(a, b).animate.set_stroke(opacity=0.25) for a, b in ROUTES], run_time=1.0)
        remonte = r"\leftarrow ".join(tex_nom(v) for v in reversed(chemin))
        detail = self.detail(detail, tex("$" + remonte + "$", 34))
        etiquettes = []
        for a, b in reversed(troncons):
            lien = carte.lien(a, b)
            e = carte.etiquette(a, b)
            etiquettes.append(e)
            self.play(lien.animate.set_color(ACCENT).set_stroke(width=9, opacity=1), FadeIn(e), run_time=0.8)
            self.wait(0.8)
        total = final["pi"][destination]
        somme = "+".join(str(COUT[t]) for t in troncons)
        detail = self.detail(detail, tex(f"${somme}={total}\\ \\text{{km}}=\\pi^*({tex_nom(destination)})$", 40, {str(total): ACCENT}))
        self.wait(2.0)
        legende = self.changer(legende, self.legende(f"En route ! Paris → {nom(destination)} : {total} km", [f"{total} km"]))
        self.play(voiture.animate.move_to(POS["Paris"] + DECALAGE_VOITURE), run_time=0.8)
        for a, b in troncons:
            self.play(voiture.animate.move_to(POS[b] + DECALAGE_VOITURE), run_time=1.2)
        self.wait(2.5)
        return legende, detail, epingle, etiquettes

    # ---------- arrêt anticipé ----------
    def arret_anticipe(self, carte, iterations, legende, detail):
        indice = next(i for i, it in enumerate(iterations) if it["k"] == PROCHE)
        explores = iterations[indice]["P"]
        legende = self.changer(legende, self.legende(f"Pour aller à {nom(PROCHE)}, le GPS s'arrête dès qu'elle est permanente : itération {indice + 1} sur 24", ["s'arrête"]))
        autres = [v for v in VILLES if v not in explores]
        self.play(*[carte.cercles[v].animate.set_opacity(0.2) for v in autres], *[carte.noms[v].animate.set_opacity(0.25) for v in autres],
                  *[carte.valeurs[v].animate.set_opacity(0.2) for v in autres if carte.valeurs[v] is not None], run_time=1.5)
        detail = self.detail(detail, f"{len(autres)} villes sur 25 n'ont même pas besoin d'être explorées", [f"{len(autres)} villes"])
        self.wait(5.0)
        self.play(*[carte.cercles[v].animate.set_opacity(1) for v in autres], *[carte.noms[v].animate.set_opacity(1) for v in autres],
                  *[carte.valeurs[v].animate.set_opacity(1) for v in autres if carte.valeurs[v] is not None], run_time=1.0)
        return legende, detail

    # ---------- route coupée ----------
    def coupure(self, carte, legende, detail, voiture, epingle, etiquettes_anciennes, final):
        a, b = PANNE
        lien = carte.lien(a, b)
        croix = Tex(r"$\times$", font_size=64, color=ROUGE).move_to(lien.get_center()).set_z_index(7)
        legende = self.changer(legende, self.legende(f"Accident : la route {nom(a)}–{nom(b)} est coupée, le GPS recalcule", ["Accident"]))
        self.play(voiture.animate.move_to(POS[DEPART] + DECALAGE_VOITURE), *[FadeOut(e) for e in etiquettes_anciennes], run_time=0.9)
        self.play(lien.animate.set_color(ROUGE).set_stroke(width=6, opacity=1), FadeIn(croix, scale=2.0), run_time=1.2)
        detail = self.detail(detail, "On supprime l'arête du graphe et on relance Dijkstra depuis Paris", ["relance Dijkstra"])
        self.wait(3.0)
        _, iterations = dijkstra(DEPART, {PANNE})
        nouveau = iterations[-1]
        chemin_avant = chemin_vers(final["pred"], DEPART, ARRIVEE)
        chemin_apres = chemin_vers(nouveau["pred"], DEPART, ARRIVEE)
        tr_avant = list(zip(chemin_avant[:-1], chemin_avant[1:]))
        tr_apres = list(zip(chemin_apres[:-1], chemin_apres[1:]))
        self.play(*[carte.lien(x, y).animate.set_color(LIEN).set_stroke(width=4, opacity=0.25) for x, y in tr_avant if (x, y) != PANNE and (y, x) != PANNE], run_time=0.8)
        legende = self.changer(legende, self.legende(f"Nouvel itinéraire : {' → '.join(nom(v) for v in chemin_apres)}", ["Nouvel itinéraire"]))
        nouvelles = []
        for x, y in tr_apres:
            e = carte.etiquette(x, y)
            nouvelles.append(e)
            self.play(carte.lien(x, y).animate.set_color(ACCENT).set_stroke(width=9, opacity=1), FadeIn(e), run_time=0.8)
        somme = "+".join(str(COUT[t]) for t in tr_apres)
        total_apres, total_avant = nouveau["pi"][ARRIVEE], final["pi"][ARRIVEE]
        detail = self.detail(detail, tex(f"${somme}={total_apres}\\ \\text{{km}}\\qquad({total_avant}\\to {total_apres})$", 40, {str(total_apres): ACCENT}))
        self.wait(2.0)
        for x, y in tr_apres:
            self.play(voiture.animate.move_to(POS[y] + DECALAGE_VOITURE), run_time=1.2)
        legende = self.changer(legende, self.legende(f"Arrivé à {nom(ARRIVEE)} : {total_apres - total_avant} km de plus, mais la route est libre", [f"{total_apres - total_avant} km de plus"]))
        self.wait(4.0)
        return legende, detail

    # ---------- scène ----------
    def construct(self):
        titre = self.intro("Dijkstra dans ton GPS : Île-de-France", 24)
        theorie = self.theorie()
        carte = Carte()
        legende = self.legende("Une carte réelle : Paris, les préfectures et les sous-préfectures d'Île-de-France", ["les préfectures", "sous-préfectures"])
        cle, notes = self.cadre_panneau()
        self.dezoom(theorie, FadeIn(legende), FadeIn(cle), FadeIn(notes))
        self.wait(1.5)
        legende, voiture = self.presenter_carte(carte, legende)
        final, legende, detail = None, legende, None
        final, legende, detail = self.executer(carte, None, legende, detail, voiture)
        depart, iterations = dijkstra(DEPART)
        legende, detail = self.arret_anticipe(carte, iterations, legende, detail)
        legende, detail, epingle, etiquettes = self.itineraire(carte, final, legende, detail, voiture, ARRIVEE)
        legende, detail = self.coupure(carte, legende, detail, voiture, epingle, etiquettes, final)
        self.vider(titre)
        self.carte(
            "À retenir",
            ACCENT,
            [
                tex(r"\textbf{Carte} $=$ graphe pondéré : villes $=$ sommets, routes $=$ distances", 32, {r"\textbf{Carte}": SOMMET}),
                tex(r"\textbf{Itinéraire} $=$ Dijkstra depuis le départ, puis on remonte \textbf{pred}", 32, {r"\textbf{Itinéraire}": VERT, r"\textbf{pred}": VERT}),
                tex(r"\textbf{Route coupée} $\Rightarrow$ on retire l'arête et on recalcule", 32, {r"\textbf{Route coupée}": ROUGE}),
            ],
            [
                texte("Dijkstra peut s'arrêter dès que la destination est permanente", 26, ["s'arrêter"]),
                texte("Les vrais GPS utilisent aussi les temps de trajet et l'algorithme A*", 26, ["A*"]),
            ],
        )
        self.fin()

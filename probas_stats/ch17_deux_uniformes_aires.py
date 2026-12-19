"""Chapitre 17 : deux uniformes indépendantes, la probabilité d'une condition est un rapport d'aires (+ π par Monte-Carlo)."""
from common import *
from proba import *
from math import pi, sqrt

GRAINE = 2026  # les points sont simulés en Python (le code R est seulement affiché)
N = 900
COTE = 3  # b et c suivent U([0 ; 3])
U = 1.2  # une unité de b ou de c = 1,2 unité d'écran
ORIGINE = np.array([0.6, -1.4, 0.0])


def teinte(couleur, force=0.5):
    return interpolate_color(ManimColor(FOND), ManimColor(couleur), force)


def tex_l(contenu, taille=36, cles=None, largeur=12.8):
    """Formule LaTeX qui reste toujours dans le cadre."""
    t = tex(contenu, taille, cles)
    if t.width > largeur:
        t.scale_to_fit_width(largeur)
    return t


def code_r(lignes, cles, taille=22, largeur_max=5.0, centre=(-4.0, 1.55)):
    bloc = bloc_code([(0, ligne) for ligne in lignes], "Programme R", cles, taille)
    if bloc.width > largeur_max:
        bloc.scale_to_fit_width(largeur_max)
    return bloc.move_to([centre[0], centre[1], 0])


def pt(b, c):
    """Point de l'écran qui représente le couple (b, c)."""
    return ORIGINE + U * np.array([b, c, 0.0])


rng = np.random.default_rng(GRAINE)
B = COTE * rng.random(N)
C = COTE * rng.random(N)


def surcouche(masque, couleur, rayon=0.034):
    return VGroup(*[Dot(pt(B[i], C[i]), radius=rayon, color=couleur) for i in range(N) if masque[i]]).set_z_index(5)


class Chapitre17(SceneProbas):
    def construct(self):
        titre = self.intro("Deux uniformes : la probabilité est une aire", 17)

        # ── Théorie ───────────────────────────────────────────────────────
        carte = self.carte(
            "Le point (b, c) est uniforme dans un carré",
            ACCENT,
            [
                tex_l(r"$b,\ c\sim\mathcal U([0\,;\,L])$ indépendantes", 38),
                tex_l(r"$\Longrightarrow\ (b,c)$ uniforme dans le carré $[0\,;\,L]^2$ d'aire $L^2$", 38, {r"L^2": ACCENT}),
                tex_l(r"$P(\text{condition})=\dfrac{\text{aire de la zone favorable}}{L^2}$", 40, {r"L^2": ACCENT}),
            ],
            [
                texte("Pas d'intégrale : on dessine la zone, puis on compare les aires", 26, ["dessine la zone"]),
                texte("Zones usuelles : triangle b + c < k, quart de disque b² + c² < r², moitié b ≥ c", 26, ["triangle", "quart de disque", "moitié"]),
            ],
        )

        # ── Mise en place : carré, points, programme ─────────────────────
        code = code_r(["n = 900", "b = runif(n, 0, 3)", "c = runif(n, 0, 3)"], {"runif": BLEU})
        carre = Rectangle(width=COTE * U, height=COTE * U, stroke_color=GRIS, stroke_width=3).move_to(pt(COTE / 2, COTE / 2))
        graduations = VGroup()
        grad_b, grad_c = {}, {}
        for v in range(COTE + 1):
            gb = Text(str(v), font_size=18, color=GRIS).move_to(pt(v, 0) + DOWN * 0.3)
            grad_b[v] = gb
            graduations.add(gb)
            if v > 0:
                gc = Text(str(v), font_size=18, color=GRIS).move_to(pt(0, v) + LEFT * 0.3)
                grad_c[v] = gc
                graduations.add(gc)
        lab_b = tex(r"$b$", 30, couleur=GRIS).move_to(pt(COTE, 0) + RIGHT * 0.45 + DOWN * 0.05)
        lab_c = tex(r"$c$", 30, couleur=GRIS).move_to(pt(0, COTE) + UP * 0.3 + LEFT * 0.05)
        points = VGroup(*[Dot(pt(B[i], C[i]), radius=0.028, color=GRIS) for i in range(N)]).set_opacity(0.85)
        legende = self.legende("b et c sont deux uniformes indépendantes sur [0 ; 3] : chaque paire (b, c) est un point du carré", ["[0 ; 3]", "point du carré"])
        self.dezoom(carte, FadeIn(code), FadeIn(legende), Create(carre), FadeIn(graduations), FadeIn(lab_b), FadeIn(lab_c))
        self.play(FadeIn(points, lag_ratio=0.003), run_time=3)
        note = texte("Points simulés en Python (graine 2026)", 18, couleur=GRIS).move_to([-4.0, -1.7, 0])
        self.play(FadeIn(note))
        self.wait(3.0)

        def poser(ancien, commande, calcul):
            """Remplace la question R (haut) et le calcul de probabilité (bas) de la colonne de gauche."""
            q = Text(commande, font=POLICE, font_size=26, color=ACCENT)
            if q.width > 5.0:
                q.scale_to_fit_width(5.0)
            q.move_to([-4.0, -0.05, 0])
            c = tex_l(calcul, 32, largeur=5.0).move_to([-4.0, -0.95, 0])
            self.play(*[FadeOut(m) for m in ancien], FadeIn(q), FadeIn(c), run_time=1.0)
            return [q, c]

        # ── Q1 : triangle b + c < 2 ──────────────────────────────────────
        legende = self.changer(legende, self.legende("Zone b + c < 2 : un triangle rectangle dont les côtés valent 2", ["b + c < 2", "triangle"]))
        gauche = poser([], "sum(b + c < 2)", r"$P=\dfrac{2\times 2/2}{3\times 3}=\dfrac{2}{9}$")
        triangle = Polygon(pt(0, 0), pt(2, 0), pt(0, 2), stroke_color=VERT, stroke_width=3,
                           fill_color=teinte(VERT, 0.5), fill_opacity=0.6).set_z_index(2)
        self.play(FadeIn(triangle), grad_b[2].animate.set_color(ACCENT), grad_c[2].animate.set_color(ACCENT), run_time=1.5)
        self.wait(2.0)
        vertes = surcouche(B + C < 2, VERT)
        self.play(FadeIn(vertes, lag_ratio=0.01), run_time=2)
        detail = self.detail(None, tex_l(r"$\texttt{sum(b + c < 2)} \approx n\,P=900\times\dfrac29=200$", 40, {r"200": ACCENT}))
        self.wait(6.0)
        self.play(FadeOut(triangle), FadeOut(vertes), grad_b[2].animate.set_color(GRIS), grad_c[2].animate.set_color(GRIS))

        # ── Q2 : moitié b >= c ───────────────────────────────────────────
        legende = self.changer(legende, self.legende("Zone b ≥ c : la moitié du carré, par symétrie entre b et c", ["b ≥ c", "symétrie"]))
        gauche = poser(gauche, "sum(b >= c)/n", r"$P=\dfrac{9/2}{9}=\dfrac12$")
        moitie = Polygon(pt(0, 0), pt(COTE, 0), pt(COTE, COTE), stroke_color=VERT, stroke_width=3,
                         fill_color=teinte(VERT, 0.5), fill_opacity=0.6).set_z_index(2)
        diagonale = DashedLine(pt(0, 0), pt(COTE, COTE), color=BLANC, stroke_width=3).set_z_index(3)
        self.play(FadeIn(moitie), Create(diagonale), run_time=1.5)
        vertes = surcouche(B >= C, VERT)
        self.play(FadeIn(vertes, lag_ratio=0.01), run_time=2)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(b >= c)/n} \approx \dfrac12=0{,}5$", 44, {r"0{,}5": ACCENT}))
        self.wait(6.0)
        self.play(FadeOut(moitie), FadeOut(vertes), FadeOut(diagonale))

        # ── Q3 : quart de disque b² + c² <= 4, puis le complémentaire ───────
        legende = self.changer(legende, self.legende("Zone b² + c² ≤ 4 : un quart de disque de rayon 2", ["b² + c² ≤ 4", "quart de disque"]))
        gauche = poser(gauche, "sum(b*b + c*c <= 4)/n", r"$P=\dfrac{\pi\times 2^2/4}{9}=\dfrac{\pi}{9}$")
        secteur = Sector(radius=2 * U, angle=PI / 2, start_angle=0, arc_center=ORIGINE, stroke_color=VERT,
                         stroke_width=3, fill_color=teinte(VERT, 0.5), fill_opacity=0.6).set_z_index(2)
        self.play(FadeIn(secteur), grad_b[2].animate.set_color(ACCENT), grad_c[2].animate.set_color(ACCENT), run_time=1.5)
        vertes = surcouche(B * B + C * C <= 4, VERT)
        self.play(FadeIn(vertes, lag_ratio=0.01), run_time=2)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(b*b + c*c <= 4)/n} \approx \dfrac{\pi}{9}\approx 0{,}35$", 40, {r"0{,}35": ACCENT}))
        self.wait(6.0)

        legende = self.changer(legende, self.legende("Avec ≥ au lieu de ≤ : le reste du carré, donc le complémentaire", ["≥", "complémentaire"]))
        gauche = poser(gauche, "sum(b*b + c*c >= 4)/n", r"$P=1-\dfrac{\pi}{9}$")
        reste = Rectangle(width=COTE * U, height=COTE * U, stroke_width=0, fill_color=teinte(VERT, 0.5),
                          fill_opacity=0.6).move_to(pt(COTE / 2, COTE / 2)).set_z_index(1)
        vertes_reste = surcouche(B * B + C * C >= 4, VERT)
        self.play(FadeOut(vertes), FadeIn(reste),
                  secteur.animate.set_fill(teinte(GRIS, 0.35), 1).set_stroke(GRIS), run_time=1.5)
        self.play(FadeIn(vertes_reste, lag_ratio=0.01), run_time=2)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(b*b + c*c >= 4)/n} \approx 1-\dfrac{\pi}{9}\approx 0{,}65$", 40, {r"0{,}65": ACCENT}))
        self.wait(6.0)
        self.play(FadeOut(secteur), FadeOut(reste), FadeOut(vertes_reste),
                  grad_b[2].animate.set_color(GRIS), grad_c[2].animate.set_color(GRIS))

        # ── Q4 : l'égalité b == c ────────────────────────────────────────
        legende = self.changer(legende, self.legende("b == c : la droite diagonale a une aire nulle, donc la probabilité est 0", ["b == c", "aire nulle"]))
        gauche = poser(gauche, "sum(b == c)/n", r"$P=\dfrac{0}{9}=0$")
        droite = Line(pt(0, 0), pt(COTE, COTE), color=ROUGE, stroke_width=6).set_z_index(3)
        self.play(Create(droite), run_time=1.5)
        detail = self.detail(detail, tex_l(r"$\texttt{sum(b == c)/n} \approx 0$", 44, {r"0": ACCENT}))
        self.wait(5.0)
        self.play(FadeOut(droite), FadeOut(note))

        # ── Monte-Carlo : estimer π ──────────────────────────────────────
        k = int(np.sum(B * B + C * C < COTE * COTE))
        estimation = 4 * k / N
        p_th = pi / 4
        sigma = 4 * sqrt(p_th * (1 - p_th) / N)
        legende = self.changer(legende, self.legende("Zone b² + c² < 9 : un quart de disque de rayon 3, donc π apparaît dans la probabilité", ["b² + c² < 9", "π"]))
        gauche = poser(gauche, "4*sum(b*b + c*c < 9)/n", r"$P=\dfrac{\pi\times 3^2/4}{3^2}=\dfrac{\pi}{4}$")
        grand = Sector(radius=COTE * U, angle=PI / 2, start_angle=0, arc_center=ORIGINE, stroke_color=BLEU,
                       stroke_width=3, fill_color=teinte(BLEU, 0.35), fill_opacity=0.5).set_z_index(1)
        dedans = surcouche(B * B + C * C < COTE * COTE, VERT)
        dehors = surcouche(B * B + C * C >= COTE * COTE, ROUGE)
        self.play(FadeIn(grand), run_time=1.5)
        self.play(FadeIn(dedans, lag_ratio=0.01), FadeIn(dehors, lag_ratio=0.01), run_time=2.5)
        detail = self.detail(detail, tex_l(r"$P=\dfrac{\pi}{4}\ \Longrightarrow\ \pi=4P$", 42, {r"\pi=4P": ACCENT}))
        self.wait(5.0)
        virgule = f"{estimation:.3f}".replace(".", "{,}")
        detail = self.detail(detail, tex_l(rf"$4\times\dfrac{{{k}}}{{{N}}}\approx {virgule}\qquad(\pi\approx 3{{,}}142)$", 42, {virgule: ACCENT}))
        self.wait(5.0)
        legende = self.changer(legende, self.legende(f"Plus n est grand, plus l'estimation est précise : écart-type ≈ {sigma:.3f}".replace(".", ",") + " pour n = 900", ["écart-type"]))
        self.wait(5.0)
        self.vider(titre)

        # ── Récapitulatif ────────────────────────────────────────────────
        entete = Text("La méthode en trois gestes", font_size=38, weight=BOLD, color=ACCENT).move_to(UP * 2.25)
        lignes = VGroup(
            texte("1. Dessiner le carré [0 ; L]² et la zone décrite par la condition", 28, ["Dessiner"]),
            texte("2. Probabilité = aire de la zone divisée par L², pas par 1", 28, ["aire de la zone", "L²"]),
            texte("3. sum sans « /n » : multiplier par n", 28, ["multiplier par n"]),
            texte("Triangle b + c < k : k²/2   ·   quart de disque b² + c² < r² : πr²/4", 28, ["k²/2", "πr²/4"]),
            texte("Moitié b ≥ c : L²/2   ·   droite b == c : aire 0", 28, ["L²/2", "aire 0"]),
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

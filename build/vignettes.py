"""Génère une illustration (vignette) par article : static/vignettes/<nom>.jpg.

Formes organiques générées à partir du nom de l'article (toujours les mêmes pour
un même article), couleurs du thème, et un mot-clé lisible.
Lancer : python3 build/vignettes.py
"""
import hashlib, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "static" / "vignettes"
POLICE = RACINE / "build" / "polices" / "poppins-latin-700-normal.ttf"
L, H = 1200, 750

# fond, formes (2 couleurs), texte
PALETTES = {
    "emotions": ("#00716b", ["#ffd84a", "#3fb8ad"], "#ffffff"),
    "deprime":  ("#dff1ee", ["#00716b", "#ffd84a"], "#0d3b38"),
    "corps":    ("#ffd84a", ["#00716b", "#ff9f43"], "#0d3b38"),
    "sens":     ("#2f9e94", ["#ffe680", "#0d3b38"], "#ffffff"),
    "aide":     ("#1a5c56", ["#ffd84a", "#3fb8ad"], "#ffffff"),
}

# nom de fichier : (thème, mot-clé)
VIGNETTES = {
    "gratitude-reguler-systeme-nerveux": ("emotions", "Gratitude"),
    "alchimie-emotionnelle-transmutation-directe": ("emotions", "Transmutation"),
    "comment-fonctionnent-les-emotions": ("emotions", "Émotions"),
    "alchimie-emotionnelle-le-scenario-de-guerison": ("emotions", "Scénario de guérison"),
    "le-travail-the-work-byron-katie": ("emotions", "The Work"),
    "pourquoi-je-mange-trop": ("emotions", "Pourquoi je mange trop"),
    "dialogue-imago-guide-pratique": ("emotions", "Dialogue Imago"),
    "yoga-du-rire-emotions": ("emotions", "Yoga du rire"),
    "compulsions-alimentaires-hyperphagie": ("emotions", "Hyperphagie"),
    "ifs-therapie-des-parts": ("emotions", "IFS, les parts"),
    "psychotraumatisme-memoire-traumatique": ("emotions", "Psycho-traumatisme"),
    "surmonter-la-depression": ("deprime", "Surmonter la dépression"),
    "difference-tristesse-fatigue-depression": ("deprime", "Tristesse ou dépression ?"),
    "perte-de-plaisir-anhedonie-depression": ("deprime", "Anhédonie"),
    "biais-negativite-depression-perception-realite": ("deprime", "Biais de négativité"),
    "et-si-ta-deprime-ton-manque-denergie-actuels-etaient-des-cadeaux": ("deprime", "Et si c'était un cadeau ?"),
    "il-existe-tellement-de-plaisirs-dans-la-vie": ("deprime", "Les petits plaisirs"),
    "mouvements-spontanes-exercices-tre-trauma-releasing-exercices": ("corps", "TRE"),
    "mouvement-regenerateur-katsugen-undo": ("corps", "Katsugen Undo"),
    "education-somatique": ("corps", "Éducation somatique"),
    "rsft-flexibilite-resistance-qualites-profondes": ("corps", "RSFT"),
    "automassage-cuisses": ("corps", "Automassage"),
    "transe-comment-entrer-en-transe": ("corps", "Transe"),
    "article-massage-hawaien-lomi-lomi": ("corps", "Lomi Lomi"),
    "fight-club": ("corps", "Fight club"),
    "theorie-polyvagale": ("corps", "Théorie polyvagale"),
    "somatic-experiencing": ("corps", "Somatic Experiencing"),
    "respiration-consciente-rebirth-holotropique": ("corps", "Respiration"),
    "mission-de-vie-quete-de-sens-vide-existentiel": ("sens", "Mission de vie"),
    "creation-de-realite": ("sens", "Création de réalité"),
    "ecologie-interieure-pourquoi": ("sens", "Écologie intérieure"),
    "ecologie-interieure-trouver-ta-propre-voie": ("sens", "Ta propre voie"),
    "therapie-et-non-dualite": ("sens", "Non-dualité"),
    "je-reviens-de-cuba": ("sens", "Retour de Cuba"),
    "integrer-seance-stage-therapeutique": ("sens", "Intégrer"),
    "souvenirs-ecrans": ("sens", "Souvenirs-écrans"),
    "les-5-corps-carte-experience-humaine": ("sens", "Les 5 corps"),
    "comment-trouver-therapeute-qui-me-convienne": ("aide", "Trouver son thérapeute"),
    "tcc-therapie-cognitivo-comportementale": ("aide", "Les TCC"),
    "qui-consulter-quand-on-va-mal": ("aide", "Qui consulter ?"),
    "therapies-alternatives-ce-qui-marche-vraiment": ("aide", "Alternatif ou prouvé ?"),
    "charte-ethique": ("aide", "Charte éthique"),
}


def hexa(c, a=255):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def tache(rng, cx, cy, r, n=9):
    """Polygone organique (forme de galet) autour d'un centre."""
    pts, decal = [], rng.random() * math.tau
    ray = [r * (0.75 + 0.5 * rng.random()) for _ in range(n)]
    for i in range(n * 8):
        t = i / (n * 8)
        k = t * n
        a, b = int(k) % n, (int(k) + 1) % n
        f = (1 - math.cos((k - int(k)) * math.pi)) / 2
        rr = ray[a] * (1 - f) + ray[b] * f
        ang = decal + t * math.tau
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


def lignes_texte(txt, police, largeur, draw):
    mots, lignes, cur = txt.split(), [], ""
    for m in mots:
        essai = (cur + " " + m).strip()
        if draw.textlength(essai, font=police) <= largeur:
            cur = essai
        else:
            lignes.append(cur); cur = m
    lignes.append(cur)
    return lignes


def generer(nom, theme, mot):
    fond, formes, encre = PALETTES[theme]
    rng = random.Random(int(hashlib.md5(nom.encode()).hexdigest(), 16))
    img = Image.new("RGBA", (L, H), hexa(fond))
    calque = Image.new("RGBA", (L, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    # grand soleil / galet principal, toujours à droite
    d.polygon(tache(rng, L * (0.72 + 0.12 * rng.random()), H * (0.25 + 0.4 * rng.random()), 230 + 80 * rng.random()), fill=hexa(formes[0]))
    # formes secondaires
    for _ in range(2 + rng.randint(0, 2)):
        d.polygon(tache(rng, L * (0.45 + 0.6 * rng.random()), H * rng.random(), 60 + 120 * rng.random()),
                  fill=hexa(formes[1], 190))
    # petits points
    for _ in range(rng.randint(6, 14)):
        x, y, r = L * (0.5 + 0.5 * rng.random()), H * rng.random(), 6 + 12 * rng.random()
        d.ellipse((x - r, y - r, x + r, y + r), fill=hexa(formes[rng.randint(0, 1)]))
    # vague en bas
    amp, per, ph = 18 + 20 * rng.random(), 300 + 200 * rng.random(), rng.random() * math.tau
    base = H * 0.86
    vague = [(x, base + amp * math.sin(x / per * math.tau + ph)) for x in range(0, L + 10, 10)] + [(L, H), (0, H)]
    d.polygon(vague, fill=hexa(formes[1], 120))
    calque = calque.filter(ImageFilter.GaussianBlur(1.2))
    img = Image.alpha_composite(img, calque)
    # mot-clé, sur un fond pour la lisibilité
    d = ImageDraw.Draw(img)
    taille = 112
    while True:
        pol = ImageFont.truetype(str(POLICE), taille)
        lignes = lignes_texte(mot, pol, L * 0.62, d)
        if len(lignes) <= 3 or taille <= 64:
            break
        taille -= 8
    # équilibrer les lignes (pas de mot orphelin)
    n, w = len(lignes), L * 0.25
    while n > 1 and w < L * 0.62:
        essai = lignes_texte(mot, pol, w, d)
        if len(essai) == n:
            lignes = essai
            break
        w += 10
    if max(d.textlength(l, font=pol) for l in lignes) > L * 0.8:
        taille, pol = 72, ImageFont.truetype(str(POLICE), 72)
        lignes = lignes_texte(mot, pol, L * 0.8, d)
    hl = taille * 1.12
    y = H * 0.5 - hl * len(lignes) / 2
    larg = max(d.textlength(l, font=pol) for l in lignes)
    pad = 36
    d.rounded_rectangle((70 - pad, y - pad * 0.7, 70 + larg + pad, y + hl * len(lignes) + pad * 0.5),
                        radius=28, fill=hexa(fond, 225))
    for i, l in enumerate(lignes):
        d.text((70, y + i * hl), l, font=pol, fill=hexa(encre))
    SORTIE.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(SORTIE / f"{nom}.jpg", quality=82, optimize=True, progressive=True)


if __name__ == "__main__":
    for nom, (theme, mot) in VIGNETTES.items():
        generer(nom, theme, mot)
    print(len(VIGNETTES), "vignettes")

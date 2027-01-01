#!/usr/bin/env python3
"""Écrit la page du site à partir de donnees_p<période>.json.

Usage : python page.py <période> <dossier du site>
"""
import html, json, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
P, SITE = int(sys.argv[1]), sys.argv[2]
ADRESSE = "https://simoala.github.io/rem6/"
D = json.load(open(f"{ICI}/donnees_p{P}.json", encoding="utf-8"))
MAT = {"fr": ("Français", "", "Français"), "ma": ("Mathématiques", "الرياضيات", "Mathématiques"), "es": ("Activité scientifique", "النشاط العلمي", "Activité scientifique")}
# étiquettes par page, comptées sur les feuilles
PAR_PAGE = {(3, 1, "ma"): 14, (4, 1, "ma"): 14, (3, 2, "ma"): 8, (4, 2, "ma"): 8}
ORAL = json.load(open(f"{ICI}/oral_p{P}.json", encoding="utf-8")) if os.path.exists(f"{ICI}/oral_p{P}.json") else {}

e = lambda s: html.escape(s, quote=True)
fr = lambda s: s.replace("'", "’").replace(" :", "\u00a0:").replace(" ?", "\u00a0?")
taille = lambda o: (f"{o / 1e6:.1f}".replace(".", ",") if o < 9.95e6 else str(round(o / 1e6))) + "\u00a0Mo"
ann = lambda n: f"{n}<sup>e</sup> année"
FLECHE = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3v9m0 0 4-4m-4 4-4-4M4 16.5h12"/></svg>'
ECRAN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 4h19M4 4v11.5h16V4M12 15.5V20M8 20.5l4-3.2 4 3.2M10 7.2v5l4.2-2.5z"/></svg>'
SON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4zM15.6 9a4.2 4.2 0 0 1 0 6M18.3 6.3a8 8 0 0 1 0 11.4"/></svg>'
MAIN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18 11v-1a2 2 0 0 0-4 0M14 10V9a2 2 0 0 0-4 0v1M10 9.5V4a2 2 0 0 0-4 0v10'
        'M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>')

G = {}
for r in D:
    n, s, m, g = r["genre"]; G.setdefault((n, s, m), {}).setdefault(g, []).append(r)
NIV = sorted({k[0] for k in G}); SEM = sorted({k[1] for k in G if k[1]})
VOIR, ZIP = {}, {}


def bouton(f, lab):
    nom = os.path.basename(f[0])
    return f'<a class="b" href="{e(f[0])}" download="{e(nom)}">{FLECHE}{lab}</a>'


# la bande du titre : une couleur par type de document
TYPE = {"prog": "prog", "cartes": "cartes", "dialogue": "oral", "prise_de_parole": "oral", "ex1": "exo", "ex": "exo", "cahier": "cahier", "lecture": "lec"}


def ligne(i, titre, detail, sous, vues, mini, fichiers, plus=""):
    """Un document : titre sur une bande, vignette, boutons."""
    VOIR[i] = {"t": fr(titre), "s": sous, "p": vues, "f": [[l, f[0]] for l, f in fichiers]}
    pile = " pile" if len(vues) > 1 else ""
    lien = f'href="{e(fichiers[0][1][0])}" data-voir="{i}"'
    return (f'<article class="doc {TYPE[i.rsplit("-", 1)[1]]}"><h4><a {lien}>{fr(titre)}</a></h4><a class="feuille{pile}" {lien} tabindex="-1" aria-hidden="true"><img src="{e(mini[0])}" width="{mini[1]}" height="{mini[2]}" alt="" loading="lazy"></a>'
            f'<div><p>{fr(detail)}</p><p class="act"><a class="b v" {lien} aria-label="Voir : {e(fr(titre))}">Voir</a>{"".join(bouton(f, l) for l, f in fichiers)}{plus}</p></div></article>')


def nom_image(t):
    """« Lecon3_partie1 » -> « Leçon 3 (1) »"""
    t = re.sub(r"^\d_", "", t); m = re.match(r"(.+?)_partie(\d)$", t); part = f" ({m[2]})" if m else ""; t = m[1] if m else t
    t = {"Ecriture": "Écriture", "Revision": "Révision", "Devoir_lecon_precedente": "Devoir"}.get(t, t)
    return re.sub(r"^Lecon(\d)$", r"Leçon \1", re.sub(r"^Devoir_p(\d+)$", "Devoir p.\u00a0\\1", t)) + part


def matiere(n, s, m):
    g, cle = G.get((n, s, m), {}), f"n{n}-s{s}-{m}"; sous = f"{MAT[m][0]}, {n}e année, semaine {s}"; out = []
    zf = lambda r, dos: [[f, dos, o] for f, o in r["fichiers"]]
    Z = []
    for r in g.pop("Programme_semaine", []):
        out.append(ligne(cle + "-prog", "Programme de la semaine", "1 page", sous, r["vues"], r["mini"], [("PDF", r["fichiers"][0]), ("Word", r["fichiers"][1])])); Z += zf(r, MAT[m][2])
    for r in g.pop("Cartes_mentales", []):
        k = len(r["vues"]) - 1; det = f"Page de garde et {k} séance{'s' if k > 1 else ''}"
        out.append(ligne(cle + "-cartes", "Cartes mentales", det, sous, r["vues"], r["mini"], [("PDF", r["fichiers"][0]), ("Word", r["fichiers"][1])])); Z += zf(r, MAT[m][2])
    for r in g.pop("Lecture_ppsx", []):                   # tableau de lecture : il se lance dans lecture.html ; le diaporama sert sans Internet
        f, h = r["fichiers"][0], f"lecture.html#n{n}-s{s}-tableau"; Z += zf(r, MAT[m][2] + "/Lecture")
        out.append(f'<article class="doc tabl"><h4><a href="{h}">Tableau de lecture</a></h4><a class="feuille" href="{h}" tabindex="-1" aria-hidden="true"><img src="{e(r["mini"][0])}" width="{r["mini"][1]}" height="{r["mini"][2]}" alt="" loading="lazy"></a>'
                   f'<div><p>À projeter au début de chaque séance, en très grand</p><p class="act"><a class="b v" href="{h}">{ECRAN}Lancer</a>{bouton(f, "PowerPoint")}</p></div></article>')
    if "Lecture_png" in g:                                # feuille à imprimer ; les sons (mp3) se lisent et se téléchargent dans lecture.html
        a, b = sorted(g.pop("Lecture_png"), key=lambda r: r["tige"]), g.pop("Lecture_pdf")[0]; pages = [r["vues"][0] + [t, r["fichiers"][0][0]] for r, t in zip(a, ("Les sons et les mots", "Les phrases"))]
        out.append(ligne(cle + "-lecture", "Lecture : sons, mots, phrases", "2 pages à imprimer, et la voix d'Ariane", sous, pages, a[0]["mini"], [("PDF", b["fichiers"][0])], f'<a class="b" href="lecture.html#n{n}-s{s}">{SON}Écouter</a>'))
        for r in a + [b] + g.pop("Lecture_mp3", []): Z += zf(r, MAT[m][2] + "/Lecture")
    for t, lab, num in (("Dialogue", "Dialogue", 4), ("Prise_de_parole", "Prise de parole", 5)):
        if t + "_png" in g:
            a, b = g.pop(t + "_png")[0], g.pop(t + "_pdf")[0]
            out.append(ligne(f"{cle}-{t.lower()}", ORAL.get(f"{n}-{s}-{t}", lab), f"Séance {num}", sous, a["vues"], a["mini"], [("Image", a["fichiers"][0]), ("PDF", b["fichiers"][0])])); Z += zf(a, MAT[m][2] + "/Oral") + zf(b, MAT[m][2] + "/Oral")
    for t in ("Un_exercice_par_lecon", "Exercices", "Exercices_3-4"):
        if t in g:
            nb, co = g.pop(t)[0], g.pop(t + "_couleur")[0]
            if m == "fr": tit, det = "Exercices à coller", "16 étiquettes par page"
            elif t == "Un_exercice_par_lecon": tit, det = "Exercices à coller", "Un exercice par leçon, avec la place pour répondre"
            else: tit, det = "Exercices à coller" + (", autre version" if cle + "-ex1" in VOIR else ""), f"2 exercices par étiquette, {PAR_PAGE[(n, s, m)]} étiquettes par page"
            vues = [v + (["Noir et blanc"] if not i else []) for i, v in enumerate(nb["vues"])] + [v + (["Couleur"] if not i else []) for i, v in enumerate(co["vues"])]
            out.append(ligne(f"{cle}-{'ex1' if t.startswith('Un') else 'ex'}", tit, det, sous, vues, co["mini"], [("Noir et blanc", nb["fichiers"][0]), ("Couleur", co["fichiers"][0])])); Z += zf(nb, MAT[m][2] + "/Exercices à coller") + zf(co, MAT[m][2] + "/Exercices à coller")
    cah = G.get((n, 0, m), {}).get("Cahier", [])
    for r in cah:
        out.append(ligne(f"{cle}-cahier", "Cahier d'investigation", f"Toute la période, {len(r['vues'])} leçons", f"{MAT[m][0]}, {n}e année, période {P}", r["vues"], r["mini"], [("PDF", r["fichiers"][0])])); Z += zf(r, MAT[m][2])
    cor = g.pop("Correction", [])
    if cor:
        i = cle + "-cor"; labs = [nom_image(re.sub(rf"^\w+?_N{n}_P{P}_S{s}_", "", r["tige"])) for r in cor]
        VOIR[i] = {"t": "Corrections des exercices", "s": sous, "p": [r["vues"][0] + [l, r["fichiers"][0][0]] for r, l in zip(cor, labs)], "f": []}
        ZIP[i] = [f"Corrections_{ {'fr': 'Francais', 'ma': 'Maths', 'es': 'ES'}[m] }_N{n}_P{P}_S{s}", [x for r in cor for x in zf(r, "")]]
        tu = "".join(f'<li><a href="{e(r["fichiers"][0][0])}" data-voir="{i}" data-page="{k}"><img src="{e(r["mini"][0])}" width="{r["mini"][1]}" height="{r["mini"][2]}" alt="" loading="lazy"><span>{l}</span></a></li>' for k, (r, l) in enumerate(zip(cor, labs)))
        lab = f"Télécharger les {len(cor)} images" if len(cor) > 1 else "Télécharger l’image"
        out.append(f'<article class="cor"><h4><a href="{e(cor[0]["fichiers"][0][0])}" data-voir="{i}">Corrections des exercices</a></h4><ul>{tu}</ul><p class="act"><button class="b" type="button" data-zip="{i}">{FLECHE}<span>{lab}</span></button></p></article>'); Z += [x for r in cor for x in zf(r, MAT[m][2] + "/Corrections")]
    assert not g, (n, s, m, list(g))
    return out, Z


SECT, POIDS = [], {}
for n in NIV:
    tout = []
    for s in SEM:
        cols, zs = [], []
        for m in MAT:
            docs, z = matiere(n, s, m); zs += z
            ar = f'<span lang="ar" dir="rtl">{MAT[m][1]}</span>' if MAT[m][1] else ""
            cols.append(f'<section class="fiche {m}" id="n{n}-s{s}-{m}"><h3><span>{MAT[m][0]}{ar}</span></h3>{"".join(docs)}</section>')
        ZIP[f"n{n}-s{s}"] = [f"Periode{P}_Niveau{n}_Semaine{s}", zs]
        tout += [[u, ("" if "/periode/" in u else f"Semaine {s}/") + d, o] for u, d, o in zs]
        saut = "".join(f'<a class="{m}" href="#n{n}-s{s}-{m}">{"Maths" if m == "ma" else MAT[m][0]}</a>' for m in MAT)
        SECT.append(f'<section class="semaine" id="n{n}-s{s}" data-n="{n}" data-s="{s}"><div class="tete"><h2>{ann(n)}, semaine {s}</h2>'
                    f'<button class="tout" type="button" data-zip="n{n}-s{s}">{FLECHE}<span>Télécharger toute la semaine <small>{taille(sum(x[2] for x in zs))}</small></span></button></div>'
                    f'<nav class="saut" aria-label="Aller à une matière">{saut}</nav><div class="cols">{"".join(cols)}</div>'
                    f'<p class="periode"><button class="b" type="button" data-zip="n{n}">{FLECHE}<span>Télécharger toute la période {P}, {ann(n)} <small>@@{n}@@</small></span></button></p></section>')
    vus = {}; [vus.setdefault(x[0], x) for x in tout]; ZIP[f"n{n}"] = [f"Periode{P}_Niveau{n}", list(vus.values())]; POIDS[n] = taille(sum(x[2] for x in vus.values()))
corps = "".join(SECT)
for n in NIV: corps = corps.replace(f"@@{n}@@", POIDS[n])
defaut = f"n{NIV[0]}-s{SEM[-1]}"
touches = lambda L, a: '<div class="groupe">' + "".join(f'<a href="#{h}" data-{a}="{v}"><span>{lab}</span></a>' for v, h, lab in L) + "</div>"
choix = (f'<p id="consigne">{MAIN}Choisissez le niveau et la semaine</p><div class="groupes">'
         + touches([(n, f"n{n}-s{SEM[-1]}", ann(n)) for n in NIV], "n") + touches([(s, f"n{NIV[0]}-s{s}", f"Semaine {s}") for s in SEM], "s") + "</div>")
page = open(f"{ICI}/modele.html", encoding="utf-8").read()
donnees = json.dumps({"d": defaut, "v": VOIR, "z": ZIP}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
for a, b in {"%P%": str(P), "%ADRESSE%": ADRESSE, "%CHOIX%": choix, "%CORPS%": corps, "%DONNEES%": donnees}.items(): page = page.replace(a, b)
open(f"{SITE}/index.html", "w", encoding="utf-8", newline="\n").write(page)

# contrôle : chaque fichier publié est accessible depuis la page, et chaque lien existe
pub = {f for r in D for f, _ in r["fichiers"]}; L = f"{SITE}/lecture.html"; lecture = open(L, encoding="utf-8").read() if os.path.exists(L) else ""
liens = {x.split("#")[0] for x in re.findall(r'(?:href|src)="([^"#][^"]*)"', corps + "".join(re.findall(r"<main>.*</main>", lecture, re.S)))} | {x[4] for v in VOIR.values() for x in v["p"] if len(x) > 4}; zips = {x[0] for z in ZIP.values() for x in z[1]}
manque = [x for x in liens | zips | {p[0] for v in VOIR.values() for p in v["p"]} if not os.path.exists(f"{SITE}/{html.unescape(x)}")]
print("page", os.path.getsize(f"{SITE}/index.html") // 1000, "Ko ;", len(pub), "fichiers ; pas dans les zips :", pub - zips, "; sans bouton direct :", len(pub - liens), "; liens cassés :", manque[:5], ";", POIDS)

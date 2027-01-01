#!/usr/bin/env python3
"""Rassemble les documents d'une période pour le site : copies, PDF des Word, aperçus.

Usage : python fichiers.py <période> <dossier du site>
Écrit <site>/p<période>/… et donnees_p<période>.json (à côté de ce script).
Un document qui n'a pas changé n'est pas refait. Lancer ensuite page.py.
"""
import filecmp, glob, io, json, os, re, shutil, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops

RACINE = "E:/Cours 2027/Cartes mentales et programmes - Niveau {n}/Période {p}"
MAT = {"Francais": "fr", "Maths": "ma", "ES": "es"}


def images_word(chemin):
    z = zipfile.ZipFile(chemin)
    m = sorted((x for x in z.namelist() if x.startswith("word/media/")), key=lambda x: int(re.sub(r"\D", "", x.split("/")[-1])))
    return [z.read(x) for x in m]


def apercus(ims, base, larg, ratio=1.414):
    """Une vue lisible par page (webp) et une vignette de la première page."""
    vues = []
    for i, im in enumerate(ims, 1):
        im = im.convert("RGB")
        if im.width > larg: im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        im.save(f"{base}-{i}.webp", "WEBP", quality=82, method=4); vues.append([f"{base}-{i}.webp", im.width, im.height])
        if i == 1:
            h = round(im.width * ratio); v = Image.new("RGB", (im.width, h), "white"); v.paste(im, (0, 0)); v = v.resize((260, round(260 * ratio)), Image.LANCZOS)   # toute la largeur, haut de la page
            v.save(f"{base}-m.webp", "WEBP", quality=80, method=6); mini = [f"{base}-m.webp", v.width, v.height]
    return vues, mini


def traiter(t):
    import pymupdf
    genre, src, dest = t                                   # dest : dossier de sortie
    nom = os.path.basename(src); tige, ext = os.path.splitext(nom); os.makedirs(dest + "/vues", exist_ok=True)
    fichiers = [f"{dest}/{nom}"]; shutil.copyfile(src, fichiers[0]); base = f"{dest}/vues/{tige}"
    if ext == ".docx":
        doc, ims = pymupdf.open(), []
        for b in images_word(src):
            im = Image.open(io.BytesIO(b)).convert("RGB"); r, g, bl = im.split()
            if not ImageChops.difference(r, g).getbbox() and not ImageChops.difference(g, bl).getbbox():
                q = io.BytesIO(); r.save(q, "PNG", optimize=True); b = q.getvalue()      # page grise : même image, plus légère
            pg = doc.new_page(width=595.276, height=841.89); pg.insert_image(pg.rect, stream=b); ims.append(im)
        doc.set_metadata({"title": tige.replace("_", " ")}); pdf = f"{dest}/{tige}.pdf"; doc.save(pdf, garbage=3, deflate=True); fichiers.insert(0, pdf)
        vues, mini = apercus(ims, base, 1240)
    elif ext == ".ppsx":                                   # diaporama : sa petite image
        v = Image.open(io.BytesIO(zipfile.ZipFile(src).read("docProps/thumbnail.jpeg"))).convert("RGB").resize((260, 195), Image.LANCZOS)
        v.save(f"{base}-m.webp", "WEBP", quality=80, method=6); vues, mini = [], [f"{base}-m.webp", 260, 195]
    elif genre[3].endswith(("_pdf", "_mp3")): vues, mini = [], []             # même page que l'image, ou un son : pas d'aperçu
    elif ext == ".pdf":
        ims = []
        for pg in pymupdf.open(src):
            x = pg.get_pixmap(matrix=pymupdf.Matrix(1240 / pg.rect.width, 1240 / pg.rect.width)); ims.append(Image.frombytes("RGB", (x.width, x.height), x.samples))
        vues, mini = apercus(ims, base, 1240)
    else:
        vues, mini = apercus([Image.open(src)], base, 1240, 1.25 if genre[3] == "Correction" else 1.414)
    return {"genre": genre, "tige": tige, "fichiers": [[f, os.path.getsize(f)] for f in fichiers], "vues": vues, "mini": mini}


def taches(p, site):
    T, reste = [], []
    for n in (3, 4):
        r = RACINE.format(n=n, p=p)
        for f in sorted(x.replace("\\", "/") for x in glob.glob(r + "/**/*.*", recursive=True)):
            nom = os.path.basename(f)
            if nom.startswith("~$") or nom.lower() in ("desktop.ini", "thumbs.db"): continue
            if re.search(rf"^ES_N{n}_Un_exercice_par_lecon_", nom): continue                  # étiquettes d'activité scientifique : pas sur le site
            m = re.search(rf"^(Programme_semaine|Cartes_mentales)_(\w+?)_N{n}_P{p}_(?:S|Semaine)(\d)\.docx$", nom)
            k = re.search(rf"^(Francais|Maths)_N{n}_(Exercices_3-4|Exercices|Un_exercice_par_lecon)_P{p}_S(\d)(_couleur)?\.pdf$", nom)
            c = re.search(rf"^(Francais|Maths|ES)_N{n}_P{p}_S(\d)_(.+)\.png$", nom) if "/Corrections/" in f else None
            o = re.search(rf"^(Dialogue|Prise_de_parole)_N{n}_P{p}_S(\d)\.(png|pdf)$", nom)
            h = re.search(rf"^Cahier_investigation_ES_N{n}_P{p}\.pdf$", nom)
            l = re.search(rf"^Lecture_N{n}_P{p}_S(\d)(?:_\w+)?\.(png|pdf|mp3|ppsx)$", nom)
            if m: g, mat, s = m[1], m[2], m[3]
            elif k: g, mat, s = k[2] + (k[4] or ""), k[1], k[3]
            elif c: g, mat, s = "Correction", c[1], c[2]
            elif o: g, mat, s = o[1] + "_" + o[3], "Francais", o[2]
            elif h: g, mat, s = "Cahier", "ES", "0"
            elif l: g, mat, s = "Lecture_" + l[2], "Francais", l[1]
            else: reste.append(f); continue
            T.append(((n, int(s), MAT[mat], g), f, f"p{p}/n{n}/" + (f"s{s}" if s != "0" else "periode")))
    return T, reste


if __name__ == "__main__":
    ici = os.path.dirname(os.path.abspath(__file__)); p, site = int(sys.argv[1]), sys.argv[2]
    T, reste = taches(p, site)
    if reste: sys.exit("Fichiers non reconnus :\n" + "\n".join(reste))
    noms = [d + "/" + os.path.basename(f) for _, f, d in T]; assert len(noms) == len(set(noms)), "deux fichiers du même nom"
    cle = lambda nom, g: (nom, g[3]); d = f"{ici}/donnees_p{p}.json"
    vieux = {cle(r["tige"], r["genre"]): r for r in json.load(open(d, encoding="utf-8"))} if os.path.exists(d) else {}
    os.chdir(site)

    def garde(t):
        nom = os.path.basename(t[1]); r = vieux.get(cle(os.path.splitext(nom)[0], t[0])); copie = f"{t[2]}/{nom}"
        return r if r and all(os.path.exists(x[0]) for x in r["fichiers"] + r["vues"]) and os.path.exists(copie) and filecmp.cmp(t[1], copie, shallow=False) else None

    R = [garde(t) for t in T]; faire = [i for i, r in enumerate(R) if r is None]
    with ProcessPoolExecutor(6) as ex:
        for i, r in zip(faire, ex.map(traiter, [T[i] for i in faire], chunksize=2)): R[i] = r
    json.dump(R, open(f"{ici}/donnees_p{p}.json", "w", encoding="utf-8"), ensure_ascii=False)
    tot = sum(s for r in R for _, s in r["fichiers"]); v = sum(os.path.getsize(x[0]) for r in R for x in r["vues"] + [r["mini"]] if x)
    print(len(T), "documents, dont", len(faire), "nouveaux ou modifiés,", sum(len(r["fichiers"]) for r in R), "fichiers à télécharger :", tot // 10**6, "Mo ; aperçus :", sum(len(r["vues"]) for r in R), "pages,", v // 10**6, "Mo")

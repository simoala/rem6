#!/usr/bin/env python3
"""Après la publication : chaque fichier du site répond, avec la bonne taille et le bon type (environ 20 secondes).

Usage, dans le dossier du site : python outils/verifier.py
"""
import http.client, os, queue, subprocess, threading, time

TYPES = {".html": "text/html", ".pdf": "application/pdf", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".woff": "font/woff", ".mp3": "audio/mp3", ".json": "application/json",
         ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", ".ppsx": "application/vnd.openxmlformats-officedocument.presentationml.slideshow"}
L = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files"], capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
F = [f for f in L if f.endswith(".html") and "/" not in f or f.startswith("style/") or f[:1] == "p" and f[1:2].isdigit()]
q = queue.Queue(); [q.put(f) for f in F]; ko, n, t0 = [], [0], time.time()


def travail():
    c = None
    while time.time() - t0 < 100:
        try: f = q.get_nowait()
        except queue.Empty: return
        for _ in range(4):
            try:
                c = c or http.client.HTTPSConnection("simoala.github.io", timeout=15)
                c.request("HEAD", "/rem6/" + f, headers={"User-Agent": "verification-site", "Accept-Encoding": "identity"}); r = c.getresponse(); r.read()
                v = (r.status, int(r.getheader("Content-Length") or -1), (r.getheader("Content-Type") or "").split(";")[0]); break
            except Exception as e: c = None; v = (0, 0, repr(e)[:80])
        if v != (200, os.path.getsize(f), TYPES.get(os.path.splitext(f)[1])): ko.append((f, v))
        n[0] += 1


T = [threading.Thread(target=travail) for _ in range(12)]; [t.start() for t in T]; [t.join() for t in T]
print(n[0], "fichiers contrôlés sur", len(F), "en", round(time.time() - t0), "s ; problèmes :", len(ko), ko[:5])

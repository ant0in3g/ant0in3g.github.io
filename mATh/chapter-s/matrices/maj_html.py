# -*- coding: utf-8 -*-
"""
Met à jour les flipbooks HTML de ce dossier à partir des PDF.

Pour chaque fichier X.pdf qui a un X.html à côté (chapter-s, td-exos…),
le paramètre ?v=... de tous les liens vers X.pdf dans X.html ET dans les
autres .html du dossier est remplacé par la date de modification du PDF
(format AAAAMMJJhhmm). Le navigateur et GitHub Pages rechargent alors
le nouveau PDF au lieu de la version en cache.

Usage (depuis ce dossier) :  py maj_html.py
"""

import re
from datetime import datetime
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent


def version_pdf(pdf: Path) -> str:
    """Version = date/heure de dernière modification du PDF."""
    return datetime.fromtimestamp(pdf.stat().st_mtime).strftime("%Y%m%d%H%M")


def maj_liens(html: Path, nom_pdf: str, version: str) -> int:
    """Remplace (ou ajoute) ?v=... après chaque lien vers nom_pdf. Renvoie le nb de liens modifiés."""
    with open(html, "r", encoding="utf-8", newline="") as f:
        texte = f.read()

    # nom_pdf suivi éventuellement d'un ?v=... existant, jusqu'au guillemet
    motif = re.compile(r'(?<![\w.-])(' + re.escape(nom_pdf) + r')(\?v=[^"\'&#\s]*)?(?=["\'#])')
    nouveau, n = motif.subn(lambda m: f"{m.group(1)}?v={version}", texte)

    if nouveau != texte:
        with open(html, "w", encoding="utf-8", newline="") as f:
            f.write(nouveau)
        return n
    return 0


def main():
    pdfs = sorted(p for p in DOSSIER.glob("*.pdf") if p.with_suffix(".html").exists())
    if not pdfs:
        print("Aucun couple .pdf / .html trouvé dans", DOSSIER)
        return

    htmls = sorted(DOSSIER.glob("*.html"))
    for pdf in pdfs:
        version = version_pdf(pdf)
        print(f"{pdf.name}  ->  v={version}")
        for html in htmls:
            n = maj_liens(html, pdf.name, version)
            if n:
                print(f"   {html.name} : {n} lien(s) mis à jour")
    print("Terminé.")


if __name__ == "__main__":
    main()

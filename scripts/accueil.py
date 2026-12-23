"""Reconstituer la figure de couverture à partir des trajectoires publiées."""
import json
from pathlib import Path

from scripts.panel import panel

ACCUEIL = Path(__file__).resolve().parents[1] / "site_frontiere" / "index.html"
BALISE = '<script id="chroniques" type="application/json">'


def chroniques():
    """Conserver les bornes, la nature et l'identifiant de chaque observation."""
    lignes = []
    for code, tache in panel()["taches"].items():
        observations = sorted(
            [o["debut"], o["fin"], o["horloge"], o["id"]] for o in tache["observations"]
        )
        lignes.append([code, tache["unite"], tache["nom"], observations])
    return sorted(lignes, key=lambda ligne: (ligne[3][0][0], ligne[0]))


def actualiser(page):
    if page.count(BALISE) != 1:
        raise ValueError("Figure de couverture absente ou répétée")
    avant, reste = page.split(BALISE)
    _, apres = reste.split("</script>", 1)
    texte = json.dumps(chroniques(), ensure_ascii=False, separators=(",", ":"))
    return avant + BALISE + texte.replace("<", r"\u003c") + "</script>" + apres


if __name__ == "__main__":
    ACCUEIL.write_text(actualiser(ACCUEIL.read_text(encoding="utf-8")), encoding="utf-8")

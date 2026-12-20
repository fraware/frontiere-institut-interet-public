"""Comparer l’ordre des avis à celui des mises en ligne, année par année."""
from collections import Counter
from datetime import date
from itertools import combinations
import json
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

DONNEES = Path(__file__).resolve().parents[1] / "donnees/avis_has_dates_2024_2025.json"


def analyser(lignes):
    """Les dates identiques dans un couple sont comptées séparément des inversions."""
    if len(lignes) < 2:
        raise ValueError("Deux avis au minimum sont nécessaires")
    dates = {}
    pages = set()
    for ligne in lignes:
        cle = ligne["reference"]
        page = urlsplit(ligne["url"])
        if page.scheme != "https" or page.netloc != "www.has-sante.fr" or not page.path.startswith("/jcms/p_"):
            raise ValueError("Notice HAS attendue")
        identifiant = page.path.split("/")[2]
        if cle in dates or identifiant in pages:
            raise ValueError("Référence ou notice en double")
        acte, publication = (date.fromisoformat(ligne[c]) for c in ("avis", "mise_en_ligne"))
        if not cle.startswith(str(acte.year) + ".") or acte > publication:
            raise ValueError(f"Chronologie à vérifier pour {cle}")
        dates[cle] = acte, publication
        pages.add(identifiant)
    if len({a.year for a, _ in dates.values()}) != 1:
        raise ValueError("Analyser une seule année d’avis à la fois")
    ecarts = {k: (b-a).days for k, (a, b) in dates.items()}
    effectifs = Counter()
    inversions = []
    for i, j in combinations(sorted(dates, key=lambda k: (dates[k][0], k)), 2):
        a, b = dates[i]
        c, d = dates[j]
        if a == c:
            effectifs["meme_jour_avis"] += 1
        elif b == d:
            effectifs["meme_jour_publication"] += 1
        elif b > d:
            inversions.append([i, j])
        else:
            effectifs["ordre_conserve"] += 1
    return {
        "jours": ecarts, "mediane": median(ecarts.values()),
        "meme_jour_avis": effectifs["meme_jour_avis"],
        "meme_jour_publication_seulement": effectifs["meme_jour_publication"],
        "ordre_conserve": effectifs["ordre_conserve"], "inversions": inversions,
        "annee_de_publication_differente": [k for k, (a, b) in dates.items() if a.year != b.year],
    }


def comparer_actes(lignes):
    """Séparer les projets sans rattachement des notices hors périmètre."""
    resultat = {}
    for ligne in lignes:
        if "arrete" not in ligne:
            continue
        cle = ligne["reference"]
        arrete = ligne["arrete"]
        if arrete is None:
            resultat[cle] = None
            continue
        avis = date.fromisoformat(ligne["avis"])
        depot = date.fromisoformat(ligne["mise_en_ligne"])
        acte = date.fromisoformat(arrete["date"])
        jo = date.fromisoformat(arrete["journal_officiel"])
        if not avis <= acte <= jo:
            raise ValueError(f"Vérifier le rattachement de {cle}")
        resultat[cle] = {"avis_vers_acte": (acte - avis).days,
                         "mise_en_ligne_vers_acte": (acte - depot).days,
                         "mise_en_ligne_vers_jo": (jo - depot).days}
    return resultat


def bilan():
    lignes = json.loads(DONNEES.read_text(encoding="utf-8"))
    resultat = {}
    for an in sorted({x["avis"][:4] for x in lignes}):
        serie = [x for x in lignes if x["avis"][:4] == an]
        rapport = analyser(serie)
        rapport["projets"] = comparer_actes(serie)
        retraits = [analyser(serie[:i] + serie[i+1:]) for i in range(len(serie))]
        rapport["inversions_apres_retrait"] = {
            x["reference"]: len(r["inversions"]) for x, r in zip(serie, retraits, strict=True)
        }
        resultat[an] = rapport
    return resultat


if __name__ == "__main__":
    print(json.dumps(bilan(), ensure_ascii=False, indent=2))

"""Reproduit les dénombrements et intervalles de l’étude sur les délais."""
import calendar
import json
from collections import Counter
from datetime import date
from pathlib import Path

DONNEES = Path(__file__).resolve().parents[1] / "donnees"


def mesurer():
    def lire(nom):
        return json.loads((DONNEES / nom).read_text(encoding="utf-8"))

    cas = lire("chronologies_v9.json")["chronologies"]
    faits = [e for c in cas for e in c["evenements"]]
    fiches = lire("passages_sources_evenements_v6.json")["entrees"]
    dates = {e["id_evenement"]: e["date"] for e in faits}
    if (len(dates) != len(faits) or len(fiches) != len(faits)
            or set(dates) != {f["identifiant_evenement"] for f in fiches}):
        raise ValueError("Événements et fiches discordants")
    sources = Counter(f["source_principale"]["url"] for f in fiches)

    def ecart(debut, fin):
        return (date.fromisoformat(dates[fin]) - date.fromisoformat(dates[debut])).days

    an, mois = map(int, dates["S001-E01"].split("-"))
    audition = date.fromisoformat(dates["S001-E02"])
    bornes = [(audition - date(an, mois, j)).days
              for j in (calendar.monthrange(an, mois)[1], 1)]
    return {
        "dossiers": len(cas), "evenements": len(faits),
        "precision": Counter(e["precision"] for e in faits),
        "adresses_principales": len(sources),
        "adresses_reutilisees": sum(n > 1 for n in sources.values()),
        "evenements_sur_adresses_reutilisees": sum(n for n in sources.values() if n > 1),
        "debut_audition_jours": bornes,
        "audition_rapport_jours": ecart("S001-E02", "S001-E03"),
        "arrete_prise_de_fonctions_jours": ecart("S038-E09", "S038-E10"),
        "remise_signature_jours": ecart("S027-E02", "S027-E03"),
        "remise_publication_jours": ecart("S027-E02", "S027-E04"),
    }


if __name__ == "__main__":
    print(json.dumps(mesurer(), ensure_ascii=False, indent=2))

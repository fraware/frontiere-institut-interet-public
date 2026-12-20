"""Relever le catalogue consolidé du ministère pour une nouvelle observation datée."""
from datetime import datetime, timezone
import json
from pathlib import Path

from scripts.balayer_fichiers_consolides_decp import CATALOGUE_URL, SOURCE
from scripts.collecter_catalogues_decp import CONFIG, reduire_fiche, telecharger, verifier_catalogue


def inventorier():
    sources = verifier_catalogue(json.loads(Path(CONFIG).read_bytes()))
    source = next(s for s in sources if s["id"] == SOURCE)
    if source["url"] != CATALOGUE_URL:
        raise ValueError("Origine du catalogue modifiée")
    fiche = reduire_fiche(source, telecharger(source))
    if fiche["jeu_id"] != "5cd57bf68b4c4179299eb0e9":
        raise ValueError("Identifiant du catalogue consolidé modifié")
    fiche["observe_le"] = datetime.now(timezone.utc).isoformat()
    return {"catalogues": [fiche]}


if __name__ == "__main__":
    print(json.dumps(inventorier(), ensure_ascii=False, indent=2))

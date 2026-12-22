"""Corpus documentaire et qualification séparée des épreuves de relève."""
import argparse
import csv
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parents[1] / "capacites"
COUPE = date(2026, 12, 22)
CHAMPS = {
    "sources": "id producteur titre date_repere type url",
    "taches": "id unite nom perimetre appui epreuve critere limite",
    "observations": "id tache date horloge trace source complement repere fait",
}
TRACES = {"delegation", "formation", "deploiement", "execution", "obstacle",
          "reprise", "decision", "declaration", "constat", "production", "diffusion",
          "sans_objet", "essai"}
ETAPES = {"routine": (0, 0), "incident": (0, 30), "releve": (75, 105),
          "maintien": (150, 210)}


def table(base, nom):
    with (base / (nom + ".csv")).open(encoding="utf-8", newline="") as f:
        lecteur = csv.DictReader(f, delimiter=";")
        if lecteur.fieldnames != CHAMPS[nom].split():
            raise ValueError(f"Colonnes incorrectes dans {nom}")
        lignes = list(lecteur)
    for ligne in lignes:
        if None in ligne or any(v is None or v != v.strip() or
                                (not v and k not in {"complement", "date_repere"})
                                for k, v in ligne.items()):
            raise ValueError(f"Champs manquants ou excédentaires dans {nom}")
    index = {x["id"]: x for x in lignes}
    if not lignes or len(index) != len(lignes):
        raise ValueError(f"Table vide ou doublon dans {nom}")
    return index


def date_documentaire(s):
    """La borne gauche sert seulement au contrôle de la date de coupe."""
    if not re.fullmatch(r"[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?", s):
        raise ValueError("Précision de date invalide")
    if date.fromisoformat(s + "-01" * (2 - s.count("-"))) > COUPE:
        raise ValueError("Observation postérieure à la coupe")


def corpus(base=BASE):
    sources, taches, observations = (table(base, nom) for nom in CHAMPS)
    for k, s in sources.items():
        url = urlsplit(s["url"])
        if (not re.fullmatch("P[0-9]{2}", k) or url.scheme != "https" or not url.hostname
                or url.username or url.password or s["type"] not in
                {"controle", "operateur", "audition", "reprise", "calendrier"}):
            raise ValueError(f"Source invalide {k}")
        if s["date_repere"]:
            date_documentaire(s["date_repere"])
    if len({s["url"] for s in sources.values()}) != len(sources):
        raise ValueError("Une adresse ne peut pas compter deux fois")
    cites = set()
    for k, o in observations.items():
        date_documentaire(o["date"])
        if (o["tache"] not in taches or not re.fullmatch("[A-Z]{3}[0-9]{2}", k)
                or k[:3] != o["tache"] or o["trace"] not in TRACES
                or o["horloge"] not in {"fait", "document"}
                or o["source"] not in sources or o["source"] == o["complement"]):
            raise ValueError(f"Observation incohérente {k}")
        s = sources[o["source"]]
        if s["type"] == "calendrier" or (o["horloge"] == "document" and o["date"] != s["date_repere"]):
            raise ValueError(f"Date ou pièce inadaptée pour {k}")
        if (s["type"] == "reprise" or o["trace"] == "reprise") and o["horloge"] != "document":
            raise ValueError(f"Reprise comptée comme fait {k}")
        cites.add(o["source"])
        if o["complement"]:
            cites.add(o["complement"])
    if cites != set(sources) or {o["tache"] for o in observations.values()} != set(taches):
        raise ValueError("Source ou tâche orpheline, ou complément inconnu")
    return dict(sources=sources, taches=taches, observations=list(observations.values()))


def bilan(data):
    """La couverture compte des lignes, jamais des succès d'autonomie."""
    rows = data["observations"]
    faits = [o for o in rows if o["horloge"] == "fait"]

    def suivies(groupe):
        return sorted(k for k in data["taches"]
                      if len({o["date"] for o in groupe if o["tache"] == k}) >= 2)

    executions = [o for o in faits if o["trace"] == "execution"]

    def origines(cle):
        # Exiger que la date et l’origine changent ensemble.
        return sorted({x["tache"] for x in executions for y in executions
                       if x["tache"] == y["tache"] and x["date"] != y["date"]
                       and cle(x) != cle(y)})

    return dict(taches=len(data["taches"]), sources=len(data["sources"]),
                horloges=dict(Counter(o["horloge"] for o in rows)),
                deux_dates=suivies(rows), deux_dates_faits=suivies(faits),
                deux_dates_avec_objet=suivies([o for o in faits if o["trace"] != "sans_objet"]),
                executions_repetees=suivies(executions),
                executions_pieces_distinctes=origines(lambda o: o["source"]),
                executions_producteurs_distincts=origines(
                    lambda o: data["sources"][o["source"]]["producteur"]),
                retrait_piece={k: suivies([o for o in faits if k not in (o["source"], o["complement"])])
                               for k in data["sources"]})


def jour(s):
    if not isinstance(s, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
        raise ValueError("Jour précis requis")
    return date.fromisoformat(s)


def qualifier(dossier):
    """Contrôler la cohérence de comptes rendus déjà arbitrés, sans authentifier les pièces."""
    if (not isinstance(dossier, dict)
            or set(dossier) != {"tache", "protocole", "debut", "arret", "essais"}
            or not isinstance(dossier["tache"], str) or dossier["tache"] not in corpus()["taches"]):
        raise ValueError("Périmètre incomplet ou inconnu")
    debut, arret = jour(dossier["debut"]), jour(dossier["arret"])
    if arret < debut:
        raise ValueError("Arrêt avant le début")
    if (not isinstance(dossier["protocole"], str) or not dossier["protocole"].strip()
            or not isinstance(dossier["essais"], list)):
        raise ValueError("Plan ou liste d’essais absent")
    etats = dict.fromkeys(ETAPES, "non_observe")
    lots, pieces, pilotes = set(), set(), {}
    champs = set("etape date lot pilote piece execution qualite delai sans_appui controle temoin usage_reel".split())
    for essai in dossier["essais"]:
        if not isinstance(essai, dict) or set(essai) != champs or any(not isinstance(essai[k], str) or not essai[k].strip()
                                      or essai[k] != essai[k].strip()
                                      for k in ("etape", "date", "lot", "pilote", "piece")):
            raise ValueError("Essai mal renseigné")
        if any(not re.fullmatch("[A-Z0-9_-]+", essai[k]) for k in ("lot", "piece", "pilote")):
            raise ValueError("Identifiants normalisés requis")
        e = essai["etape"]
        if e not in ETAPES or e in pilotes or essai["lot"] in lots or essai["piece"] in pieces:
            raise ValueError("Étape inconnue ou réutilisation d’un essai")
        lots.add(essai["lot"])
        pieces.add(essai["piece"])
        pilotes[e] = essai["pilote"]
        if jour(essai["date"]) > arret:
            raise ValueError("Essai postérieur à la clôture")
        jours = (jour(essai["date"]) - debut).days
        a, b = ETAPES[e]
        valeurs = [essai[k] for k in ("execution", "qualite", "delai", "sans_appui")]
        if not all(v is None or type(v) is bool for v in valeurs + [essai["controle"], essai["temoin"], essai["usage_reel"]]):
            raise ValueError("Critère non booléen")
        if not a <= jours <= b:
            etats[e] = "hors_fenetre"
        elif essai["controle"] is not True:
            etats[e] = "non_arbitre"
        elif essai["temoin"] is not True:
            etats[e] = "comparaison_invalide"
        elif False in valeurs:
            etats[e] = "echec"
        elif None in valeurs:
            etats[e] = "incomplet"
        elif e != "incident" and essai["usage_reel"] is not True:
            etats[e] = "usage_non_etabli"
        else:
            etats[e] = "succes"
    if "releve" in pilotes and pilotes["releve"] in {pilotes.get("routine"), pilotes.get("incident")}:
        etats["releve"] = "pilote_non_remplace"
    if "releve" in pilotes and "routine" not in pilotes:
        etats["releve"] = "pilote_initial_inconnu"
    verdict = "indetermine"
    if "echec" in etats.values():
        verdict = "critere_non_satisfait"
    elif all(v == "succes" for v in etats.values()):
        verdict = "autonomie_demontree_sur_le_perimetre"
    return dict(tache=dossier["tache"], etapes=etats, verdict=verdict)


def hypotheses(dossiers):
    """Prédictions finies, sans substitution d'une tâche manquante."""
    resultats = {}
    for d in dossiers:
        r = qualifier(d)
        if r["tache"] in resultats:
            raise ValueError("Plusieurs dossiers pour une tâche")
        resultats[r["tache"]] = r["etapes"]

    def synthese(cibles, etapes):
        etats = {}
        for k in cibles:
            lignes = resultats.get(k, {})
            if etapes == ["releve"] and lignes.get("routine") == "echec":
                etats[k] = "hors_condition"
            elif etapes == ["releve"] and lignes.get("routine") != "succes":
                etats[k] = "indetermine"
            elif any(lignes.get(e) == "echec" for e in etapes):
                etats[k] = "contre_exemple"
            elif all(lignes.get(e) == "succes" for e in etapes):
                etats[k] = "compatible"
            else:
                etats[k] = "indetermine"
        valeurs = set(etats.values())
        verdict = "indetermine"
        if "contre_exemple" in valeurs:
            verdict = "refutee"
        elif "compatible" in valeurs and "indetermine" not in valeurs:
            verdict = "compatible_sur_ce_panel"
        return dict(verdict=verdict, taches=etats)

    return dict(H1=synthese(["PAY", "FON", "ESP"], list(ETAPES)),
                H2=synthese(sorted(corpus()["taches"]), ["releve"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    groupe = parser.add_mutually_exclusive_group()
    groupe.add_argument("--essais", type=Path)
    groupe.add_argument("--panel", nargs="*", type=Path)
    args = parser.parse_args()
    if args.panel is not None:
        resultat = hypotheses(json.loads(p.read_text(encoding="utf-8")) for p in args.panel)
    elif args.essais:
        resultat = qualifier(json.loads(args.essais.read_text(encoding="utf-8")))
    else:
        resultat = bilan(corpus())
    print(json.dumps(resultat, ensure_ascii=False, indent=2))

"""Contrôler le registre des relevés datés et, sur demande, leurs objets Git locaux."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import subprocess

from scripts.publier_mise_a_jour_institutionnelle import verifier_portee

RACINE = Path(__file__).resolve().parents[1]
REGISTRE = RACINE / "donnees/archives/releves_2026_10_11.json"
GUIDE = REGISTRE.with_name("README.md")
DEPOT = "https://github.com/fraware/frontiere-institut-interet-public"


def lire_registre():
    """Valider les métadonnées avant toute utilisation des identifiants par Git."""
    lignes = json.loads(REGISTRE.read_text(encoding="utf-8"))
    if not isinstance(lignes, list) or not lignes:
        raise ValueError("Registre vide ou illisible")
    revisions = set()
    for ligne in lignes:
        for champ in ("revision", "parent", "arbre"):
            if not re.fullmatch(r"[a-f0-9]{40}", ligne[champ]):
                raise ValueError(f"Identifiant Git incorrect pour {champ}")
        if ligne["revision"] in revisions:
            raise ValueError("Révision en double")
        revisions.add(ligne["revision"])
        date.fromisoformat(ligne["date_revision"])
        if type(ligne["fichiers_modifies"]) is not int or ligne["fichiers_modifies"] < 1:
            raise ValueError("Nombre de fichiers incorrect")
    return lignes


def verifier_objets(ligne):
    """Exiger la révision identifiée et son parent, sans téléchargement implicite."""
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-replace-objects", *args], cwd=RACINE, text=True
        ).strip()

    revision = ligne["revision"]
    attendu = [ligne["parent"], ligne["arbre"], ligne["date_revision"]]
    if git("show", "-s", "--format=%P %T %cs", revision).split() != attendu:
        raise ValueError(f"Filiation ou date différente pour {revision}")
    chemins = git("diff", "--no-renames", "--name-only", ligne["parent"], revision).splitlines()
    if len(chemins) != ligne["fichiers_modifies"]:
        raise ValueError(f"Nombre de fichiers différent pour {revision}")
    verifier_portee(ligne["source"], chemins)


def tableau(lignes):
    """Produire les liens vers les différences exactes, indépendamment des branches."""
    texte = ["| Date de révision | Source | Fichiers modifiés | Interprétation |",
             "| --- | --- | ---: | --- |"]
    for ligne in lignes:
        lien = f"{DEPOT}/commit/{ligne['revision']}"
        texte.append(f"| {ligne['date_revision']} | [{ligne['titre']}]({lien}) "
                     f"| {ligne['fichiers_modifies']} | {ligne['portee']} |")
    return "\n".join(texte)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objets", action="store_true", help="Contrôler aussi les révisions locales")
    args = parser.parse_args()
    try:
        lignes = lire_registre()
        if tableau(lignes) not in GUIDE.read_text(encoding="utf-8"):
            raise ValueError("Tableau historique différent du registre")
        if args.objets:
            for ligne in lignes:
                verifier_objets(ligne)
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Contrôle interrompu : {exc}\n")
    print(json.dumps({"releves": len(lignes), "objets_git_controles": args.objets}))


if __name__ == "__main__":
    main()

from pathlib import Path
import re
from urllib.parse import unquote

RACINE = Path(__file__).resolve().parents[1]

DOCUMENTS = [
    RACINE / "README.md",
    *(RACINE / "donnees").rglob("*.md"),
    RACINE / "institutionnel/README.md",
    RACINE / "CONTRIBUTING.md",
    RACINE / "CHANGELOG.md",
    RACINE / "SECURITE.md",
    *(RACINE / "docs").glob("*.md"),
    *(RACINE / "evaluation").glob("*.md"),
    *(RACINE / "capacites").rglob("*.md"),
    *(RACINE / ".github").glob("*.md"),
]

LIEN = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def test_liens_relatifs_de_documentation_resolus():
    erreurs = []
    for document in sorted(DOCUMENTS):
        texte = document.read_text(encoding="utf-8")
        for cible_brute in LIEN.findall(texte):
            cible = cible_brute.strip().strip("<>")
            if not cible or cible.startswith(("#", "http://", "https://", "mailto:")):
                continue

            chemin_brut = unquote(cible.split("#", 1)[0].split("?", 1)[0])
            if not chemin_brut:
                continue

            chemin = (document.parent / chemin_brut).resolve()
            try:
                chemin.relative_to(RACINE)
            except ValueError:
                erreurs.append(f"{document.relative_to(RACINE)} -> {cible} sort du dépôt")
                continue

            if not chemin.exists():
                erreurs.append(f"{document.relative_to(RACINE)} -> {cible}")

    assert not erreurs, "Liens relatifs introuvables :\n" + "\n".join(erreurs)


def test_repertoire_couvre_chaque_document_une_fois():
    """Un classement principal par étude, indépendamment des renvois dans le texte."""
    index = RACINE / "docs/INDEX.md"
    texte = index.read_text(encoding="utf-8")
    titres = re.findall(r"^## (.+)$", texte, re.MULTILINE)
    assert titres == ["Recherche", "Méthodes", "Résultats", "Données", "Logiciel", "Reproduction"]
    attendus = {p for p in DOCUMENTS if p.parent.name in {"docs", "evaluation", "capacites", "panel", "suivi", "releve"}}
    attendus -= {index, RACINE / "docs/README.md"}
    liens = re.findall(r"^- \[.*?\]\(([^)]+\.md)\)$", texte, re.MULTILINE)
    chemins = [(index.parent / lien).resolve() for lien in liens]
    assert set(chemins) == attendus
    assert len(chemins) == len(attendus)
    for accueil in [RACINE / "README.md", RACINE / "docs/README.md"]:
        page = accueil.read_text(encoding="utf-8")
        for titre in titres:
            assert f"INDEX.md#{titre.lower()})" in page

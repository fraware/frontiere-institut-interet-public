"""Construire les explorations, hors réseau, à partir des registres du dépôt."""
import argparse
import base64
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
import unicodedata

from scripts.lecture import incorporer_style
from scripts.mesurer_visas import charger, ecart
from scripts.ordre_publication import population
from scripts.atlas_preuves import preuves
from scripts.capacites import corpus

ROOT = Path(__file__).resolve().parents[1]
INST = ROOT / "institutionnel"
SITE = ROOT / "site_frontiere"


def lignes(nom):
    for fichier in sorted((INST / nom).glob("*.jsonl")):
        with fichier.open(encoding="utf-8") as flux:
            for i, ligne in enumerate(flux, 1):
                yield json.loads(ligne), fichier.stem, i


def canon(nom):
    nom = unicodedata.normalize("NFKD", (nom or "").lower().replace("œ", "oe"))
    nom = "".join(c for c in nom if not unicodedata.combining(c))
    nom = re.sub(r"\bcedex.*", "", nom)
    nom = " ".join(re.findall("[a-z0-9]+", nom))
    return re.sub(r"^st(e?) ", r"saint\1 ", nom)


def zone(code):
    return code[:3] if code.startswith(("97", "98")) else code[:2]


def communes():
    """Un point de repère par mairie dans les six cadres géographiques retenus."""
    cadres = {"971": (-62, -60, 15, 17), "972": (-62, -60, 14, 15),
              "973": (-55, -51, 2, 6), "974": (55, 56, -22, -20),
              "976": (44, 46, -14, -12)}
    noms = {e["code"]: e["nom_officiel"] for e, _, _ in lignes("territoires/cog")
            if e["type_territoire"] == "COM"}
    villes = {}
    for e, _, _ in lignes("entites/locales"):
        if "mairie" not in e.get("types_service_local", []) or len(e.get("territoires", [])) != 1:
            continue
        code = e["territoires"][0]
        if code not in noms:
            continue
        dep = zone(code)
        if dep.startswith(("97", "98")) and dep not in cadres:
            continue
        for a in e.get("coordonnees", []):
            if a.get("type") != "ADRESSE" or not a.get("nom_commune"):
                continue
            try:
                x, y = float(a["longitude"]), float(a["latitude"])
            except (KeyError, ValueError, TypeError):
                continue
            ouest, est, sud, nord = cadres.get(dep, (-5.5, 10, 41, 51.3))
            if ouest <= x <= est and sud <= y <= nord:
                villes.setdefault(code, [noms[code], round(x, 3), round(y, 3)])
                break
    return villes


def carte():
    villes = communes()
    index = defaultdict(set)
    for code, (nom, _, _) in villes.items():
        postal = "20" if code.startswith(("2A", "2B")) else zone(code)
        index[postal, canon(nom)].add(code)
    structures, points, champs = [], {}, set()
    for e, fichier, ligne in lignes("entites/rnsr"):
        cp = e.get("code_postal") or ""
        ville = e.get("commune_declaree") or ""
        ids = index.get((zone(cp), canon(ville)), set()) if re.fullmatch(r"[0-9]{5}", cp) and ville else set()
        cle = next(iter(ids)) if len(ids) == 1 else ""
        if cle:
            points[cle] = villes[cle]
        disciplines = sorted({d["texte"] for d in e["domaines_recherche"]
                              if d["classification"] == "domaine_scientifique"})
        champs.update(disciplines)
        structures.append([e["identifiants"]["rnsr"], e["nom_officiel"], e.get("sigle") or "",
                           cle, ville, cp, disciplines, fichier, ligne])
    champs = sorted(champs)
    for r in structures:
        r[6] = [champs.index(d) for d in r[6]]
    fond = defaultdict(list)
    for code, (_, x, y) in villes.items():
        fond[zone(code) if code.startswith("97") else "FR"].append([x, y])
    return dict(rows=structures, points=points, fond=fond, fields=champs)


def hierarchie():
    """Le sujet dépend de la cible. Les doublons d'arcs gardent toutes leurs pièces."""
    labels, arcs = {}, []
    for repertoire in ("roae", "locales"):
        for r, f, i in lignes("relations/" + repertoire):
            if r["type_relation"] == "DEPEND_DE":
                a, b = r["source_entite"], r["cible_entite"]
                labels[a] = labels[b] = None
                arcs.append([a, b, repertoire + "/" + f, i])
    for repertoire in ("roae", "locales"):
        for e, _, _ in lignes("entites/" + repertoire):
            if e["id"] in labels:
                labels[e["id"]] = e["nom_officiel"]
    if not all(labels.values()):
        raise ValueError("Extrémité hiérarchique inconnue")
    # La liste ordonnée sert uniquement de dictionnaire de compression.
    ids = sorted(labels)
    pos = {k: i for i, k in enumerate(ids)}
    return dict(ids=ids, labels=[labels[k] for k in ids],
                arcs=[[pos[a], pos[b], f, i] for a, b, f, i in arcs])


def contrats():
    """Un arc par acheteur et fournisseur, avec références aux lignes sources."""
    base = INST / "marches_attribues/quotidiens"
    labels, arcs, audit = {}, [], Counter()
    for f in sorted(base.glob("2026-*.csv")):
        if not "2026-09-01" <= f.stem <= "2026-12-19":
            continue
        with f.open(encoding="utf-8-sig", newline="") as flux:
            lecteur = csv.DictReader(flux, delimiter=";")
            for r in lecteur:
                audit["lignes"] += 1
                if r["decision"] != "attribue":
                    continue
                audit["attribue"] += 1
                if not all(re.fullmatch(r"[0-9]{9}", r["siren_"+k]) and r["siren_"+k+"_connu"] == "True"
                           and r.get("nom_siren_"+k, "").strip()
                           and re.fullmatch(r"[3-9]\d{3}(?:\.0)?", r.get("code_statut_juridique_"+k, ""))
                           for k in ("acheteur", "fournisseur")):
                    continue
                a, b = r["siren_acheteur"], r["siren_fournisseur"]
                if a == b or not re.fullmatch(r"\d{2}-\d+", r["id_boamp_attribution"]):
                    continue
                labels[a], labels[b] = r["nom_siren_acheteur"].strip(), r["nom_siren_fournisseur"].strip()
                arcs.append([a, b, f.stem, lecteur.line_num, r["id_boamp_attribution"], r["id_lot"]])
    return dict(labels=labels, arcs=arcs, audit=audit)


def delais():
    _, _, couples = charger(ROOT / "donnees/jorf")
    return [dict(id=c["id"], org=c["organisme"], dates=c["dates"], acte=c["acte"],
                 pub=c["publication"], manque=c["incertain"], g=ecart(c["acte"], c["publication"]))
            for c in couples]


def generer(sortie):
    sortie.mkdir(parents=True, exist_ok=True)
    for nom, calcul in [("carte", carte), ("liens", hierarchie), ("achats", contrats), ("delais", delais), ("temps", population), ("preuves", preuves), ("capacites", corpus)]:
        brut = json.dumps(calcul(), ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
        # Fixer l'octet du système hôte pour rendre la compression portable.
        compresse = bytearray(gzip.compress(brut, compresslevel=9, mtime=0))
        compresse[9] = 255
        enc = base64.b64encode(compresse).decode()
        (sortie / f"{nom}.js").write_text(f'window.atlasData.{nom}="{enc}";\n', encoding="ascii")
        print(nom, len(brut), len(enc))


def autonome(sortie):
    """Réunir les scripts locaux et les données vérifiées dans un seul fichier."""
    page = incorporer_style((SITE / "atlas.html").read_text(encoding="utf-8"))
    for src in re.findall(r'<script src="([^"]+)"></script>', page):
        contenu = (SITE / src).read_text(encoding="utf-8")
        if "</script" in contenu.lower():
            raise ValueError(f"Balise de fermeture dans {src}")
        page = page.replace(f'<script src="{src}"></script>', f"<script>{contenu}</script>")
    if "<script src" in page:
        raise ValueError("Script externe résiduel")
    sortie.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    groupe = parser.add_mutually_exclusive_group()
    groupe.add_argument("--sortie", type=Path, default=SITE / "atlas")
    groupe.add_argument("--autonome", type=Path)
    options = parser.parse_args()
    if options.autonome:
        autonome(options.autonome)
    else:
        generer(options.sortie)

"""Recomposer les planches de Frontière depuis les relevés versionnés."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path

from scripts.mesurer_visas import charger, ecart, medianes_possibles, resumer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
INK, GREEN, RUST, GRAY = "#122e2b", "#126856", "#b44121", "#445f59"
PALE, RULE = "#e7eeea", "#cbd8d2"
JO = "Journal officiel  ·  16 novembre au 13 décembre 2026"
SOURCE = "DILA, Journal officiel  /  Calculs Frontière"
NAMES = ("paire", "ordre", "actes", "mediane", "chronologies", "annuaire")


def nombre(n):
    return f"{n:,g}".replace(",", " ").replace(".", ",") if n % 1 else f"{int(n):,}".replace(",", " ")


def taux(n, d):
    return f"{100*n/d:.1f}".replace(".", ",") + " %"


class Planche:
    """Format commun, marges prévues pour les légendes et la citation."""

    def __init__(self, index, rubrique, titre, contexte, description):
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="960" '
            'viewBox="0 0 1200 960" role="img" aria-labelledby="titre description" xml:lang="fr">',
            f'<title id="titre">{escape(" ".join(titre))}</title>',
            f'<desc id="description">{escape(description)}</desc>',
            '<defs><pattern id="hachures" patternUnits="userSpaceOnUse" width="10" height="10">'
            '<path d="M-1 1L1 -1M0 10L10 0M9 11L11 9" stroke="#90b5a7" stroke-width="3"/></pattern></defs>',
            '<g font-family="Arial, Liberation Sans, sans-serif">',
        ]
        self.rect(0, 0, 1200, 960, "#ffffff")
        self.text(62, 62, "FRONTIÈRE", 26, GREEN, 700)
        self.text(1138, 62, f"{rubrique.upper()}     /     {index:02}", 22, GRAY, 700, "end")
        self.rect(62, 87, 1076, 2, INK)
        for i, line in enumerate(titre):
            self.text(60, 156 + i*62, line, 55, INK, 700)
        self.text(62, 267, contexte, 26, GRAY)

    def text(self, x, y, label, size=26, color=INK, weight=400, align="start"):
        self.parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}" '
                          f'font-weight="{weight}" text-anchor="{align}">{escape(str(label))}</text>')

    def rect(self, x, y, w, h, color):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{color}"/>')

    def dot(self, x, y, r, color):
        self.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>')

    def finish(self, lines, source=SOURCE):
        self.rect(62, 758, 1076, 2, RULE)
        for i, line in enumerate(lines):
            self.text(62, 803 + 35*i, line, 25, INK if i == 0 else GRAY, 700 if i == 0 else 400)
        self.rect(62, 878, 1076, 2, GREEN)
        self.text(62, 921, source, 21, GRAY)
        self.text(1138, 921, "github.com/fraware/frontiere-interet-public", 21, GREEN, 700, "end")
        return "\n".join(self.parts + ["</g></svg>", ""])


def inversions(actes):
    """Les actes qui ont les mêmes dates ont les mêmes comparaisons externes."""
    dates = Counter((a["acte"], a["publication"]) for a in actes)
    groupes = [Counter() for _ in range(6)]
    for (d, p), n in dates.items():
        for (e, q), m in dates.items():
            if d < e:
                distance = ecart(d, e)
                k = sum(distance > borne for borne in (1, 3, 7, 14, 28))
                groupes[k][(p > q) - (p < q)] += n*m
    return groupes


def fig_paire(actes):
    """Deux arrêtés choisis pour illustrer une inversion extrême de la série."""
    a, b = (actes["JORFTEXT000055223386"], actes["JORFTEXT000055094916"])
    if ecart(a["acte"], b["acte"]) != 1 or a["nature"] != b["nature"] or a["nature"] != "ARRETE":
        raise ValueError("Paire d’arrêtés à réexaminer")
    retard = ecart(b["publication"], a["publication"])
    p = Planche(1, "Deux arrêtés",
                ("Daté un jour plus tôt, cet arrêté", f"paraît {retard} jours plus tard."),
                "Journal officiel  ·  Novembre et décembre 2026",
                "L’arrêté du 4 novembre paraît le 10 décembre. Celui du 5 novembre paraît le 17 novembre.")
    p.text(62, 348, "DATE DE L’ARRÊTÉ", 24, GRAY, 700)
    p.text(1138, 348, "PARUTION AU JOURNAL OFFICIEL", 24, GRAY, 700, "end")
    for item, y, z, couleur in [(a, 439, 657, RUST), (b, 657, 439, GREEN)]:
        def libelle(champ):
            jour = date.fromisoformat(item[champ])
            mois = {11: "novembre", 12: "décembre"}[jour.month]
            return f"{jour.day} {mois}"

        p.text(62, y+1, libelle("acte"), 38, couleur, 700)
        p.text(62, y+38, item["id"], 20, GRAY)
        p.text(1138, z+1, libelle("publication"), 38, couleur, 700, "end")
        p.text(1138, z+38, f"N° {int(item['numero'])}, texte {item['rang']}", 23, GRAY, 400, "end")
        for epaisseur, trait in [(27, "#ffffff"), (11, couleur)]:
            p.parts.append(f'<path d="M338 {y}L855 {z}" stroke="{trait}" stroke-width="{epaisseur}"/>')
        for x, hauteur in [(338, y), (855, z)]:
            if couleur == GREEN:
                p.dot(x, hauteur, 15, couleur)
            else:
                p.rect(x-14, hauteur-14, 28, 28, couleur)
    return p.finish(["Deux arrêtés distincts, choisis pour l’écart exceptionnel de leurs dates de publication.",
                     "Chaque colonne classe les dates de la plus ancienne à la plus récente, à intervalles égaux."])


def fig_ordre(actes):
    groupes = inversions(actes)
    inv = sum(g[1] for g in groupes)
    total = sum(g[1]+g[-1] for g in groupes)
    egales = sum(g[0] for g in groupes)
    p = Planche(2, "Calendrier des actes", ("À un jour d’écart, le plus récent", f"paraît en premier dans {taux(groupes[0][1], groupes[0][1]+groupes[0][-1])} des cas."),
                "Décrets et arrêtés parus à des dates distinctes  ·  16 nov. au 13 déc. 2026", f"{inv} inversions sur {total} paires strictement ordonnées aux deux étapes.")
    p.text(62, 340, "Écart entre les actes", 22, GRAY)
    p.text(328, 340, "Ordre de parution inversé", 22, GRAY)
    p.text(1138, 340, "Paires inversées / comparables", 22, GRAY, 400, "end")
    for j, (label, g) in enumerate(zip(("1 jour", "2 à 3 jours", "4 à 7 jours", "8 à 14 jours",
                                         "15 à 28 jours", "29 jours ou plus"), groupes, strict=True)):
        y = 390 + j*61
        n = g[1] + g[-1]
        w = 420*g[1]/n/0.4
        p.text(62, y, label, 28, INK, 700 if not j else 400)
        p.rect(328, y-24, w, 26, RUST if not j else GREEN)
        p.text(343+w, y, taux(g[1], n), 26, INK, 700)
        p.text(1138, y, f"{nombre(g[1])} / {nombre(n)}", 26, INK, 400, "end")
    return p.finish([f"Tous écarts réunis, {nombre(inv)} paires sur {nombre(total)} changent d’ordre ({taux(inv, total)}).",
                     f"Dates d’acte distinctes uniquement. {nombre(egales)} paires publiées le même jour sont écartées."])


def fig_actes(actes, couples):
    ids = {x["id"] for x in couples}
    lignes = sorted(actes.values(), key=lambda a: (a["publication"], int(a["rang"]), a["id"]))
    p = Planche(3, "Lecture des visas", (f"Sur {nombre(len(lignes))} actes, {len(ids)} citent un avis",
                "de l’un des six organismes étudiés."), JO,
                "Un carré par décret ou arrêté, par date de publication puis par rang dans le numéro.")
    p.rect(62, 313, 18, 18, GREEN)
    p.text(93, 330, f"{len(ids)} avec avis repéré", 24)
    p.rect(415, 313, 18, 18, RULE)
    p.text(446, 330, f"{nombre(len(lignes)-len(ids))} autres actes", 24)
    p.text(1138, 330, "Un carré par acte", 23, GRAY, 400, "end")
    # Regrouper les carrés dans deux tracés pour garder un fichier léger.
    chemins = {True: [], False: []}
    for i, a in enumerate(lignes):
        y, x = divmod(i, 64)
        chemins[a["id"] in ids].append(f"M{63+16.8*x:g} {361+15*y}h13v12h-13z")
    for oui, marques in chemins.items():
        p.parts.append(f'<path fill="{GREEN if oui else RULE}" d="{"".join(marques)}"/>')
    p.text(62, 743, "Ordre de publication, de gauche à droite puis de haut en bas.", 21, GRAY)
    return p.finish([f"Un décret cite deux organismes. Les {len(ids)} actes donnent ainsi {len(couples)} couples acte-organisme.",
                     "La recherche porte sur les visas. Une consultation informelle peut échapper au relevé."])


def fig_mediane(couples):
    r = resumer(couples)
    a, b = medianes_possibles(couples)
    m = r["mediane_avis_acte"]
    n, k = len(couples), r["dates_exploitables"]
    p = Planche(4, "Dates manquantes", (f"{nombre(m)} jours du dernier avis à l’acte.",
                f"Et les {n-k} couples incomplets ?"), JO,
                f"Médiane des {k} couples datés et bornes de la médiane des {n} couples, de {a} à {b} jours.")
    x = lambda j: 90+4.4*j
    for j in (0, 50, 100, 150, 200):
        p.rect(x(j), 377, 1, 290, RULE)
        p.text(x(j), 706, j, 23, GRAY, 400, "middle")
    p.text(1138, 706, "jours", 23, GRAY, 400, "end")
    p.text(62, 349, f"Médiane des {k} couples acte-organisme entièrement datés", 27, GREEN, 700)
    p.rect(x(0), 424, x(m)-x(0), 4, GREEN)
    p.dot(x(m), 426, 13, GREEN)
    p.text(x(m)+24, 437, nombre(m), 34, GREEN, 700)
    p.text(62, 527, f"{n} couples, dates manquantes comprises", 27, INK, 700)
    p.rect(x(a), 598, x(b)-x(a), 40, "url(#hachures)")
    for v in (a, b):
        p.rect(x(v)-3, 592, 6, 52, GREEN)
        p.text(x(v), 579, nombre(v), 34, GREEN, 700, "middle")
    return p.finish([f"Sur l’ensemble, la médiane est comprise entre {nombre(a)} et {nombre(b)} jours.",
                     "Ces bornes supposent que chaque avis est antérieur à l’acte ou daté du même jour."])


def fig_dates():
    chronos = json.loads((ROOT / "donnees/chronologies_v9.json").read_text(encoding="utf-8"))
    labels = {"S001": "France compétences · données", "S011": "DGA · recrutement",
              "S016": "IGN · intelligence artificielle", "S018": "Météo-France · intelligence artificielle",
              "S024": "Saint-Brieuc · éolien", "S038": "Mayotte · eau",
              "S042": "IRSN et ASNR · recrutement", "S049": "Météo-France · outre-mer",
              "S027": "Fertilisants · PFAS", "S050": "Météo-France · calcul intensif"}
    groupes = chronos["chronologies"]
    counts = Counter(e["precision"] for g in groupes for e in g["evenements"])
    p = Planche(5, "Précision des sources",
                (f"Sur {counts.total()} événements, {counts['jour']} sont datés",
                 "au jour près."), "Dix chronologies de la mobilisation des compétences  ·  8 octobre 2026",
                "Un symbole par événement dans l’ordre du dossier. Les espacements ne mesurent pas les durées.")

    def symbole(x, y, code):
        if code == "jour":
            p.dot(x, y, 13, GREEN)
        elif code == "mois":
            p.rect(x-11, y-11, 22, 22, "#669f90")
        elif code == "annee":
            p.parts.append(f'<path fill="{GRAY}" d="M{x} {y-15}l15 15-15 15-15-15z"/>')
        elif code == "intervalle":
            p.rect(x-16, y-4, 32, 8, RUST)
        else:
            raise ValueError(code)

    for x, code, label in [(78, "jour", "jour"), (304, "mois", "mois"), (532, "annee", "année"),
                           (828, "intervalle", "intervalle")]:
        symbole(x, 325, code)
        p.text(x+29, 333, f"{label} ({counts[code]})", 24)
    for i, g in enumerate(groupes):
        y = 386+i*38
        p.text(62, y, labels[g["id_signal"]], 24)
        for j, e in enumerate(g["evenements"]):
            symbole(590+73*j, y-8, e["precision"])
    return p.finish(["Chaque symbole représente un événement, dans l’ordre du dossier.",
                     "L’espacement est uniforme. Les dates incluent des échéances annoncées."],
                    "Frontière  /  Chronologies, version 9")


def croisement(dossier):
    """Compter la présence simultanée des champs, y compris les clés absentes."""
    c = Counter()
    for f in dossier.glob("*.jsonl"):
        with f.open(encoding="utf-8") as flux:
            for ligne in flux:
                e = json.loads(ligne)
                c[bool(e.get("coordonnees")), bool(e.get("missions"))] += 1
    return c


def fig_annuaire():
    groupes, dates = [], set()
    for code, source, nom in [("locales", "annuaire_local", "Services et guichets locaux"),
                              ("roae", "roae", "Organisation de l’État")]:
        racine = ROOT / "institutionnel"
        stat = json.loads((racine / f"statistiques_{source}.json").read_text(encoding="utf-8"))
        dates.add(stat["observe_le"][:10])
        c = croisement(racine / "entites" / code)
        if (c.total() != stat["nombre_entites_canoniques"]
                or c[True, True]+c[True, False] != stat["couverture"]["avec_coordonnees"]
                or c[True, True]+c[False, True] != stat["couverture"]["avec_mission"]):
            raise ValueError(f"Couverture discordante pour {code}")
        groupes.append((nom, c))
    total = sum((c for _, c in groupes), Counter())
    seul = total[True, False]
    jours = " et ".join(date.fromisoformat(d).strftime("%d/%m/%Y") for d in sorted(dates))
    p = Planche(6, "Annuaire de l’administration",
                (f"{nombre(seul)} fiches indiquent des coordonnées", "et laissent la mission en blanc."),
                f"{nombre(total.total())} fiches de l’Annuaire de l’administration  ·  Relevé du {jours}",
                "Part des fiches avec coordonnées et champ mission vide, pour chaque ensemble.")
    for i, (nom, c) in enumerate(groupes + [("Ensemble", total)]):
        y = 363+139*i
        v, n = c[True, False], c.total()
        p.text(62, y, nom, 28, INK, 700)
        p.text(920, y, f"{nombre(v)} sur {nombre(n)}", 25, GRAY, 400, "end")
        p.rect(62, y+21, 858, 36, PALE)
        p.rect(62, y+21, 858*v/n, 36, GREEN)
        p.text(1138, y+52, taux(v, n), 40, GREEN, 700, "end")
    return p.finish(["Part des fiches avec au moins une coordonnée et aucune mission renseignée.",
                     "Le calcul décrit les champs de l’annuaire. Les compétences des équipes restent à vérifier."],
                    "DILA, Annuaire de l’administration  /  Frontière")


def planches():
    _, actes, couples = charger(ROOT / "donnees/jorf")
    return [fig_paire(actes), fig_ordre(actes.values()), fig_actes(actes, couples), fig_mediane(couples),
            fig_dates(), fig_annuaire()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verifier", action="store_true")
    args = parser.parse_args()
    for nom, contenu in zip(NAMES, planches(), strict=True):
        fichier = OUT / (nom + ".svg")
        if args.verifier:
            if fichier.read_bytes() != contenu.encode():
                raise SystemExit(f"Figure à régénérer : {fichier.name}")
        else:
            fichier.write_bytes(contenu.encode())


if __name__ == "__main__":
    main()

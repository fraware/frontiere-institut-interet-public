"""Comparer les ordres dans quatre semaines de parution, sans hypothèse d'indépendance."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
from fractions import Fraction

from scripts.mesurer_visas import charger

BASE = Path(__file__).resolve().parents[1] / "donnees/jorf"
DEBUT = date(2026, 11, 16)
GROUPES = ("S1", "S2", "S3", "S4", "même semaine", "semaines distinctes", "ensemble")


def population(base=BASE, debut=DEBUT):
    """Exiger des numéros consécutifs, un identifiant par acte et quatre semaines."""
    textes, actes, _ = charger(base)
    if sum(t["nature"] in ("ARRETE", "DECRET") for t in textes) != len(actes):
        raise ValueError("Identifiant répété")
    with (base / "sommaires.csv").open(encoding="utf-8") as flux:
        numeros = list(csv.DictReader(flux))
    ids = sorted(int(r["numero"]) for r in numeros)
    if not ids or ids != list(range(ids[0], ids[0] + len(ids))):
        raise ValueError("Numéros absents ou répétés")
    semaines = {r["numero"]: (date.fromisoformat(r["publication"]) - debut).days // 7
                for r in numeros}
    if set(semaines.values()) != set(range(4)) or debut.weekday() != 0:
        raise ValueError("Période incompatible")
    return [[r["id"], r["acte"], r["publication"], r["nature"], semaines[r["numero"]]]
            for r in actes.values()]


def mesures(actes):
    """Comparer chaque paire une fois. Les colonnes séparent les trois ordres."""
    for nature in ("TOUS", "ARRETE", "DECRET"):
        lignes = sorted((date.fromisoformat(d), p, w) for _, d, p, k, w in actes
                        if nature in ("TOUS", k))
        compte = defaultdict(lambda: [0, 0, 0])
        for i, (d, p, w) in enumerate(lignes):
            for e, q, v in lignes[i+1:]:
                ecart = (e-d).days
                if ecart > 14:
                    break
                if not ecart:
                    continue
                ordre = 0 if p > q else 1 if p < q else 2
                for g in ((w, 4, 6) if w == v else (5, 6)):
                    compte[ecart, g][ordre] += 1
        for jour in range(1, 15):
            for g, libelle in enumerate(GROUPES):
                yield (nature, jour, libelle, *compte[jour, g])


def comparaison(actes, ecart=2):
    """Deux écarts adjacents, mêmes actes initiaux, hors égalités de parution."""
    if not 1 <= ecart <= 13:
        raise ValueError("Écart initial hors plage")
    par_date = defaultdict(list)
    for _, d, p, _, _ in actes:
        par_date[date.fromisoformat(d).toordinal()].append(p)
    communs = []
    for _, d, p, _, _ in actes:
        jour = date.fromisoformat(d).toordinal()
        groupes = [[q < p for q in par_date[jour + j] if q != p]
                   for j in (ecart, ecart + 1)]
        if all(groupes):
            communs.append([(sum(v), len(v)) for v in groupes])
    if not communs:
        return 0, (), ()
    par_paire, par_acte = [], []
    for groupe in zip(*communs):
        par_paire.append(Fraction(sum(a for a, _ in groupe), sum(b for _, b in groupe)))
        par_acte.append(sum(Fraction(a, b) for a, b in groupe) / len(communs))
    return len(communs), tuple(par_paire), tuple(par_acte)


def replication(actes, tableau):
    """Décider les deux prédictions conditionnellement à la couverture documentaire."""
    n, paires, poids = comparaison(actes)
    a, b = [r[3:5] for r in tableau if r[0:2] == ("TOUS", 1)
            and r[2] in GROUPES[4:6]]
    premier = (paires[1] > paires[0] and poids[1] < poids[0]) if n else None
    second = (Fraction(b[0], sum(b)) > Fraction(a[0], sum(a))
              if sum(a) and sum(b) else None)
    print("Actes initiaux communs", n)
    print("Taux par paire et par acte", [float(x) for x in paires + poids])
    print("Prédictions sous réserve de couverture documentaire")
    for nom, resultat in (("Principale", premier), ("Secondaire", second)):
        print(nom, {True: "vérifiée dans la fenêtre", False: "réfutée",
                    None: "indéterminée"}[resultat])
    for jour in sorted({x[2] for x in actes}):
        taille, brut, egal = comparaison([x for x in actes if x[2] != jour])
        print("Retrait", jour, taille,
              [float(t[1]-t[0]) for t in (brut, egal)] if taille else "indéterminé")
    return premier, second


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sortie", type=Path)
    parser.add_argument("--base", type=Path, default=BASE)
    parser.add_argument("--debut", type=date.fromisoformat, default=DEBUT)
    args = parser.parse_args()
    source = population(args.base, args.debut)
    tableau = list(mesures(source))
    replication(source, tableau)
    with args.sortie.open("x", encoding="utf-8", newline="") as flux:
        writer = csv.writer(flux, lineterminator="\n")
        writer.writerow(("nature", "ecart_jours", "publication", "inverse", "conserve", "simultane"))
        writer.writerows(tableau)

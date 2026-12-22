"""Diagnostic local de la relève. Aucune donnée individuelle dans la publication."""
import argparse
import csv
from datetime import date
import json
from pathlib import Path
from re import fullmatch

from scripts.lecture import incorporer_style
from scripts.panel import PANEL, panel, periode
from scripts.suivi import decaler

BASE = PANEL.parent / "releve"
BRAS = ("deux", "ancien", "prestataire", "seul")
ISSUES = ("réussi", "échoué", "inconnu")
I, E, S = "indéterminé", "échec", "succès"


def comparer(deux, ancien, prestataire, seul):
    """Résultats arbitrés sur lots équivalents. Le témoin à deux appuis doit réussir."""
    if any(v not in ISSUES for v in (deux, ancien, prestataire, seul)):
        raise ValueError("Issue non prévue")
    if deux != "réussi":
        return dict(releve=I, retrait=I, profil="Témoin non concluant")
    # Retirer le prédécesseur seul laisse le prestataire disponible.
    verdict = dict(zip(ISSUES, (S, E, I)))
    if seul == "réussi" and "échoué" in (ancien, prestataire):
        profil = "Résultats discordants, vérifier les lots et l’effet de l’aide"
    elif seul == "réussi":
        profil = "Réussite sans les deux appuis sur ce lot"
    elif seul == "inconnu" or "inconnu" in (ancien, prestataire):
        profil = "Profil incomplet"
    elif ancien == prestataire:
        profil = ("Chaque appui suffit séparément sur les lots testés" if ancien == "réussi"
                  else "Seule la configuration avec les deux appuis réussit")
    else:
        profil = ("Seul le maintien du prédécesseur préserve la réussite"
                  if ancien == "réussi" else "Seul le maintien du prestataire préserve la réussite")
    return dict(releve=verdict[prestataire], retrait=verdict[seul], profil=profil)


def jour(s):
    if not isinstance(s, str) or not fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValueError("Date attendue au format AAAA-MM-JJ")
    return date.fromisoformat(s)


def reprise(perte, arret, controles, ressources, reference_validee, cloture_couts):
    """Premier couple de succès consécutifs espacés d’au moins trente jours."""
    if reference_validee is not True:
        raise ValueError("Référence et perte à établir avant le calcul")
    debut, fin = jour(perte), jour(arret)
    if debut > fin or not isinstance(controles, list):
        raise ValueError("Période ou contrôles invalides")
    dernier, premier, precedent = debut, None, debut
    confirmation = candidat = None
    rechute = False
    for essai in controles:
        if not isinstance(essai, dict) or set(essai) != {"date", "issue"}:
            raise ValueError("Contrôle invalide")
        j, issue = jour(essai["date"]), essai["issue"]
        if not precedent < j <= fin or issue not in ISSUES:
            raise ValueError("Contrôles non ordonnés, hors période ou invalides")
        precedent = j
        if confirmation:
            rechute |= issue == "échoué"
        elif issue == "réussi":
            premier = premier or j
            if (j - premier).days >= 30:
                candidat, confirmation = premier, j
        else:
            premier = None
            if issue == "échoué":
                dernier = j
    if jour(cloture_couts) != (confirmation or fin):
        raise ValueError("Les ressources doivent être arrêtées à la confirmation ou à la fin du suivi")
    champs = {"heures_internes", "heures_externes", "depenses_centimes"}
    if not isinstance(ressources, dict) or set(ressources) != champs:
        raise ValueError("Ressources incomplètes, utiliser null si inconnu")
    if any(v is not None and (type(v) is not int or v < 0) for v in ressources.values()):
        raise ValueError("Quantités entières positives ou nulles attendues")
    return dict(dernier_echec_j=(dernier - debut).days,
                premier_succes_confirme_j=(candidat - debut).days if candidat else None,
                confirmation_j=(confirmation - debut).days if confirmation else None,
                echec_apres_confirmation=rechute if confirmation else None,
                suivi_j=(fin - debut).days, ressources_jusqu_au=(confirmation or fin).isoformat(),
                ressources=ressources)


def analyser(registre):
    """Une tâche sentinelle par service dans une cohorte fixée avant les résultats."""
    if not isinstance(registre, list) or not registre:
        raise ValueError("Cohorte vide")
    vus, pieces, sorties = set(), set(), []
    for r in registre:
        if not isinstance(r, dict) or set(r) != {"service", "paire", "reconstitution"}:
            raise ValueError("Une ligne par service est requise")
        cle, paire, suivi = r["service"], r["paire"], r["reconstitution"]
        if not isinstance(cle, str) or not fullmatch("[A-Z0-9_-]{1,48}", cle) or cle in vus:
            raise ValueError("Identifiant de service invalide ou dupliqué")
        vus.add(cle)
        resultat = comparer(*(["inconnu"] * 4))
        if paire is not None:
            if not isinstance(paire, dict) or set(paire) != {*BRAS, "admissible", "lots"}:
                raise ValueError("Quatre configurations, lots et admissibilité requis")
            lots = paire["lots"]
            if (not isinstance(lots, list) or len(lots) != 4
                    or any(not isinstance(x, str) or not x.strip() for x in lots)
                    or len(set(lots)) != 4 or pieces.intersection(lots)
                    or type(paire["admissible"]) is not bool):
                raise ValueError("Lots réutilisés ou admissibilité invalide")
            pieces.update(lots)
            brut = comparer(*(paire[b] for b in BRAS))
            if paire["admissible"]:
                resultat = brut
        if suivi is not None:
            if not isinstance(suivi, dict) or set(suivi) != {
                    "perte", "arret", "controles", "ressources", "reference_validee", "cloture_couts"}:
                raise ValueError("Suivi invalide")
            suivi = reprise(**suivi)
        sorties.append(dict(service=cle, **resultat, reconstitution=suivi))

    def bornes(champ):
        valeurs = [x[champ] for x in sorties]
        return dict(succes=valeurs.count(S), echecs=valeurs.count(E), inconnus=valeurs.count(I),
                    echecs_min=valeurs.count(E), echecs_max=len(valeurs) - valeurs.count(S))

    return dict(effectif=len(vus), releve=bornes("releve"), retrait=bornes("retrait"), services=sorties)


def bilan():
    d = panel()
    with (BASE / "lectures.csv").open(encoding="utf-8") as f:
        lectures = {r["cas"]: r for r in csv.DictReader(f, delimiter=";")}
    lignes = []
    for k, t in sorted(d["taches"].items()):
        obs = t["observations"]

        def traces(indice):
            return ",".join(o["id"] for o in obs if indice in o["indices"])

        lignes.append(dict(cas=k, unite=t["unite"], transmission=traces("transmission"),
                           personne=traces("personne"), infrastructure=traces("infrastructure"),
                           perte=",".join(o["id"] for o in obs if "perte" in o["episodes"]),
                           lecture_ciblee="oui" if k in lectures else "non", epreuve=t["epreuve"]))
    sources = {i: d["sources"][i]["url"] for r in lectures.values() for i in r["pieces"].split()}
    obs = {o["id"]: o["date"] for t in d["taches"].values() for o in t["observations"]}
    borne = [jour(x) for x in periode(obs["FCR01"])]
    audition = jour(obs["FCR02"])
    return dict(lignes=lignes, lectures=lectures, sources=sources,
                durees=[(audition - j).days for j in reversed(borne)],
                horizons=[dict(mois=m, debut=str(decaler(borne[0], m)), fin=str(decaler(borne[1], m)))
                          for m in (3, 6, 12, 24)],
                bascules=[(jour(obs[i]) - jour(obs["FAC01"])).days for i in ("FAC03", "FAC04")])


def page(d):
    from itertools import product
    table = {"|".join(xs): comparer(*xs) for xs in product(ISSUES, repeat=4)}
    texte = json.dumps(dict(d, table=table), ensure_ascii=False).replace("<", "\\u003c")
    modele = (BASE / "modele.html").read_text(encoding="utf-8")
    return incorporer_style(modele).replace("__DATA__", texte)


def sans_doublons(paires):
    objet = dict(paires)
    if len(objet) != len(paires):
        raise ValueError("Clé JSON dupliquée")
    return objet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registre", type=Path)
    args = parser.parse_args()
    if args.registre:
        try:
            resultats = analyser(json.loads(args.registre.read_text(encoding="utf-8"),
                                            object_pairs_hook=sans_doublons))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        print(json.dumps(resultats, ensure_ascii=False, indent=2))
        return
    d = bilan()
    with (BASE / "reperage.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(d["lignes"][0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(d["lignes"])
    cible = Path("site_frontiere/releve.html")
    cible.parent.mkdir(exist_ok=True)
    cible.write_text(page(d), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# Nouvelle observation. Les originaux et leurs contrôles historiques sont conservés.
set -euo pipefail
index=${1:?Index extrait requis}
out=${2:?Répertoire de sortie requis}
mkdir -p "$out"
python -m scripts.verifier_reprise_acheteurs "$index" "$out/avis.zip"
cp "$index/echantillon-independant-technique.json" "$index/audit-identifiants-acheteurs-36.json" "$out/"
audit="$out/audit-identifiants-acheteurs-36.json"
chaines="$out/chaines-documentaires-17.json"
python scripts/verifier_identifiants_acheteurs_api_entreprises.py \
  --audit-boamp "$audit" --sortie "$out/administration"
sources=(--tirage "$out/echantillon-independant-technique.json" --releve "$index/releve-issues-36"
         --audit-boamp "$audit" --administration "$out/administration")
python scripts/reconstituer_chaines_acheteurs_boamp_decp.py "${sources[@]}" \
  --aife institutionnel/decp/sonde_aife_json.json --dgfip institutionnel/decp/lot_dgfip_xml.json \
  --sortie "$chaines"
python -m scripts.constituer_correspondances_siret_boamp_decp "${sources[@]}" \
  --sortie "$out/correspondances-siret-17.json"

# Les deux branches exploitent les mêmes preuves et échouent séparément.
liens=(--archive-boamp "$out/avis.zip" --chaines "$chaines")
statut=0
if python scripts/suivre_avis_lies_independants_boamp.py "${liens[@]}" --sortie "$out/lies" &&
   python scripts/suivre_avis_lies_independants_boamp.py "${liens[@]}" --verifier "$out/lies"; then
  python scripts/inventorier_pieces_17_et_3_avis_boamp.py "${liens[@]}" \
    --avis-lies "$out/lies" --sortie "$out/rapport-pieces-20.json" || statut=1
else
  statut=1
fi
etat="$out/catalogue.json"
python -m scripts.inventorier_reprise_decp > "$etat"
if python scripts/balayer_fichiers_consolides_decp.py --chaines "$chaines" \
   --etat "$etat" --sortie "$out/trois-mois"; then
  python scripts/balayer_fichiers_consolides_decp.py --chaines "$chaines" \
    --archives "$out/trois-mois" --sortie "$out/relecture.json" || statut=1
  python scripts/etendre_balayage_decp_sept_mois.py --chaines "$chaines" \
    --archives-precedentes "$out/trois-mois" --inventaire "$etat" --sortie "$out/extension" || statut=1
else
  statut=1
fi
exit "$statut"

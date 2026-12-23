"""Produire la figure du README à partir des seuils de l’étude des trajectoires."""
from pathlib import Path

from scripts.panel import couverture, panel

SORTIE = Path(__file__).resolve().parents[1] / "atlas" / "couverture.svg"
SEUILS = [
    ("toutes", "Deux périodes distinctes"),
    ("faits", "Deux faits datés"),
    ("pieces", "Deux pièces principales"),
    ("producteurs", "Deux producteurs"),
]


def figure() -> str:
    groupes = {k: set(v) for k, v in couverture(panel()).items()}
    niveaux = [groupes[k] for k, _ in SEUILS]
    if len(niveaux[0]) != 50 or any(not b <= a for a, b in zip(niveaux, niveaux[1:])):
        raise ValueError("Revoir les dimensions ou la comparabilité des seuils")
    # Conserver les mêmes dossiers en colonne, groupés par dernier seuil atteint.
    codes = sorted(niveaux[0], key=lambda c: (-sum(c in n for n in niveaux), c))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 244" role="img">',
        '<title>Couverture documentaire des cinquante tâches</title>',
        '<desc>Une colonne par tâche. Les marques noires indiquent les critères cumulés satisfaits.</desc>',
        '<rect width="920" height="244" fill="white"/>',
        '<g font-family="Arial, sans-serif" fill="#171717">',
        '<g font-size="16" fill="#505050">',
        '<text x="16" y="27">Critères cumulés</text>',
        '<text x="297" y="27">Une colonne par tâche</text>',
        '<text x="904" y="27" text-anchor="end">Effectif</text></g>',
        '<path d="M16 42H904" stroke="#181818"/>',
    ]
    for i, (k, titre) in enumerate(SEUILS):
        y = 69 + i * 48
        svg.extend([
            f'<text x="16" y="{y+6}" font-size="20">{titre}</text>',
            f'<path d="M16 {y+23}H904" stroke="#d2d2d2"/>',
            f'<text x="904" y="{y+7}" font-size="22" font-weight="bold" text-anchor="end">{len(groupes[k])}</text>',
        ])
        for j, code in enumerate(codes):
            couleur = "#171717" if code in groupes[k] else "#e8e8e8"
            svg.append(f'<rect x="{297 + j*10}" y="{y-11}" width="7" height="22" fill="{couleur}"><title>{code}</title></rect>')
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    SORTIE.write_text(figure(), encoding="utf-8")

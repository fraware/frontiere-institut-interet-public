"""Incorporer la typographie commune pour les quatre lectures hors ligne."""
from pathlib import Path


def incorporer_style(page: str) -> str:
    lien = '<link rel="stylesheet" href="lecture.css">'
    if page.count(lien) != 1:
        raise ValueError("Feuille de lecture absente ou répétée")
    css = (Path(__file__).resolve().parents[1] / "site_frontiere" / "lecture.css")
    return page.replace(lien, "<style>\n" + css.read_text(encoding="utf-8") + "</style>")

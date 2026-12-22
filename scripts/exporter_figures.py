"""Exporter les SVG du dépôt en PNG haute définition avec Chromium et Playwright."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from playwright.sync_api import sync_playwright

from scripts.figures import OUT, NAMES


def exporter(sortie: Path, chromium=None):
    sortie.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        empreintes = {}
        browser = pw.chromium.launch(executable_path=chromium)
        page = browser.new_page(viewport={"width": 1200, "height": 960}, device_scale_factor=2)
        for nom in NAMES:
            page.goto((OUT / f"{nom}.svg").as_uri())
            erreurs = page.evaluate("""async () => {
                await document.fonts.ready;
                const boxes = [...document.querySelectorAll("text")].map(t=>t.getBBox());
                if (!boxes.length) return ["SVG illisible"];
                return boxes.flatMap((b,i) => {
                    if (b.x < 38 || b.x + b.width > 1162 || b.y < 0 || b.y+b.height > 960)
                        return [i];
                    return boxes.slice(i+1).some(c =>
                        b.x < c.x+c.width && c.x < b.x+b.width &&
                        b.y < c.y+c.height && c.y < b.y+b.height) ? [i] : [];
                });
            }""")
            if erreurs:
                raise ValueError(f"{nom} : légendes à contrôler {erreurs}")
            page.screenshot(path=sortie / f"{nom}.png")
            empreintes[nom] = {ext: sha256(f.read_bytes()).hexdigest() for ext, f in (
                ("svg", OUT / f"{nom}.svg"), ("png", sortie / f"{nom}.png"))}
        (sortie / "empreintes.json").write_text(json.dumps(empreintes, indent=2) + "\n", encoding="utf-8")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium")
    parser.add_argument("--sortie", type=Path, default=OUT / "png")
    args = parser.parse_args()
    exporter(args.sortie, args.chromium)

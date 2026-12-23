import { test } from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
test("Relève, scénarios et bornes calendaires hors ligne", async (t) => {
  const b = await chromium.launch({
    executablePath: process.env.ATLAS_CHROMIUM || undefined,
  });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  p.setDefaultTimeout(4000);
  const erreurs = [];
  p.on("pageerror", (e) => erreurs.push(e.message));
  await p.goto(pathToFileURL("site_frontiere/releve.html").href + "#TEL");
  assert.equal(await p.locator("details[open]").count(), 1);
  assert.equal(await p.innerText("#one"), "succès");
  assert.equal(await p.innerText("#two"), "échec");
  await p.getByText("Témoin en échec", { exact: true }).click();
  assert.equal(await p.innerText("#one"), "indéterminé");
  await p.getByText("Tout effacer", { exact: true }).click();
  assert.equal(await p.innerText("#two"), "indéterminé");
  for (let [key, n] of [
    ["Home", 184],
    ["End", 154],
  ]) {
    await p.locator("#jour").press(key);
    assert.equal(await p.innerText("#duree"), n + " jours");
  }
  assert.match(await p.innerText("#mois"), /30 avril 2025/);
  await p.locator("#jour").press("Home");
  for (let j = 1; j <= 31; j++) {
    if (j > 1) await p.locator("#jour").press("ArrowRight");
    const s = await p.innerText("#mois");
    assert.ok(s.includes(Math.min(j, 30) + " avril 2025"));
    assert.equal(s.includes("échéance atteinte"), j <= 3);
  }
  assert.equal(await p.locator("article").count(), 50);
  for (let width of [360, 1280]) {
    await p.setViewportSize({ width, height: 800 });
    for (let el of await p.locator("details").all()) {
      await el.evaluate((d) => (d.open = true));
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
  }
  assert.deepEqual(erreurs, []);
});

test("Lecture commune sur les six pages, au clavier et sur petit écran", async (t) => {
  const b = await chromium.launch({ executablePath: process.env.ATLAS_CHROMIUM || undefined });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  for (const nom of ["index", "releve", "suivi", "trajectoires", "atlas", "recherche-etendue"]) {
    await p.goto(pathToFileURL("site_frontiere/" + nom + ".html").href);
    assert.equal(await p.locator(".sommaire a").count(), 6);
    assert.equal(await p.locator('.sommaire [aria-current="page"]').count(), 1);
    for (const width of [360, 1280]) {
      await p.setViewportSize({ width, height: 800 });
      const erreurs = await p.evaluate(() => {
        const ecarts = [];
        if (document.documentElement.scrollWidth > innerWidth) ecarts.push("largeur");
        for (const e of document.querySelectorAll("body *:not(svg *)")) {
          if (!e.offsetWidth || !e.textContent.trim()) continue;
          const s = getComputedStyle(e);
          if (s.fontStyle !== "normal" || !s.fontFamily.startsWith("Arial") ||
              parseFloat(s.fontSize) > 16) ecarts.push(e.tagName);
          for (const c of [s.color, s.backgroundColor, s.borderTopColor]) {
            const rgb = c.match(/\d+/g);
            if (rgb && new Set(rgb.slice(0, 3)).size > 1) ecarts.push(c);
          }
        }
        return [...new Set(ecarts)];
      });
      assert.deepEqual(erreurs, [], nom + " à " + width + " px");
    }
    if (nom === "index") {
      const choix = p.locator("#tache");
      assert.equal(await choix.inputValue(), "FAC");
      assert.equal(await p.locator("#chronologie [data-observation]").count(), 145);
      assert.equal(await p.locator("#chronologie").evaluate(svg => svg.viewBox.baseVal.width), 540);
      const codes = await choix.locator("option").evaluateAll(options => options.map(o => o.value));
      assert.equal(new Set(codes).size, 50);
      for (const code of codes) {
        await choix.selectOption(code);
        assert.equal(await p.locator("#ouvrir").getAttribute("href"), "./trajectoires.html#cas=" + code);
      }
      await p.locator("#apres").press("Enter");
      assert.equal(await choix.inputValue(), codes[0]);
      await p.locator("#avant").press("Enter");
      assert.equal(await choix.inputValue(), codes.at(-1));
    }
    if (nom === "releve") {
      await p.locator('a[href="#FAC"]').focus();
      await p.keyboard.press("Enter");
      await p.waitForSelector("#FAC[open]");
    }
  }
});
